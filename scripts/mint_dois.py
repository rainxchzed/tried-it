#!/usr/bin/env python3
import argparse
import os
import re
import sys
import time
from dataclasses import dataclass
from datetime import date
from html import escape
from functools import lru_cache
from urllib.parse import urlsplit

import requests

from build_index import (
    ROOT,
    SANDBOX_DOI_PREFIX,
    ZENODO_DOI_PREFIX,
    code_url,
    family_given,
    load_topics,
    read_page,
    rel,
    topic_title,
)
from build_site import absolute_resolver, make_site
from figures import figure_files
from markdown_html import inline_html, markdown_html

USER_AGENT = "tried-it-doi-minter/1.0 (+https://github.com/rainxchzed/tried-it)"
TIMEOUT_SECONDS = 60
RETRIES = 3
RETRY_STATUSES = {429, 500, 502, 503, 504}


@dataclass(frozen=True)
class Target:
    api: str
    token_variable: str
    doi_prefix: str


PRODUCTION = Target("https://zenodo.org/api", "ZENODO_TOKEN", ZENODO_DOI_PREFIX)
SANDBOX = Target("https://sandbox.zenodo.org/api", "ZENODO_SANDBOX_TOKEN", SANDBOX_DOI_PREFIX)


class ZenodoError(Exception):
    pass


class Zenodo:
    def __init__(self, target, token):
        self.api = target.api
        self.session = requests.Session()
        self.session.headers.update({"Authorization": f"Bearer {token}", "User-Agent": USER_AGENT})

    def send(self, method, url, **kwargs):
        url = url if url.startswith("http") else self.api + url
        for attempt in range(RETRIES):
            response = self.session.request(method, url, timeout=TIMEOUT_SECONDS, **kwargs)
            if response.status_code not in RETRY_STATUSES or attempt == RETRIES - 1:
                return response
            time.sleep(int(response.headers.get("Retry-After", 0)) or 10 * (attempt + 1))
        return response

    def call(self, method, url, expected, **kwargs):
        response = self.send(method, url, **kwargs)
        if response.status_code not in expected:
            raise ZenodoError(f"{method} {url.split('?')[0]} returned {response.status_code}: {reason(response)}")
        return response.json() if response.content else {}

    def depositions(self):
        found, page = [], 1
        while True:
            params = {"size": 100, "page": page, "all_versions": "true"}
            batch = self.call("GET", "/deposit/depositions", (200,), params=params)
            found += batch
            if len(batch) < 100:
                return found
            page += 1


def reason(response):
    try:
        data = response.json()
    except ValueError:
        return response.text[:200]
    details = [f"{e.get('field', '')}: {e.get('message', e.get('messages', ''))}" for e in data.get("errors") or []]
    return "; ".join([str(data.get("message", ""))] + details)


@lru_cache(maxsize=1)
def website():
    return make_site(load_topics())


def page_url(path):
    site = website()
    page = site.paths.get(rel(path))
    return site.absolute(page) if page is not None else None


def description_html(record):
    link = absolute_resolver(website(), record.path)
    url = page_url(record.path)
    html = markdown_html(record.body, link, heading=lambda text: f"<p><strong>{inline_html(text, link)}</strong></p>")
    return html + f'<p>This record on tried-it: <a href="{escape(url)}">{escape(url)}</a></p>'


def related_identifiers(record):
    related = [{"identifier": page_url(record.path), "relation": "isIdenticalTo"}]
    code = code_url(record)
    if code:
        related.append({"identifier": code, "relation": "isSupplementedBy", "resource_type": "software"})
    problem = record.meta.get("problem")
    problem_url = page_url(record.path.parent / "problems" / f"{problem}.md") if problem else None
    if problem_url:
        related.append({"identifier": problem_url, "relation": "isPartOf"})
    return related


def creators(record):
    people = []
    for author in record.meta.get("authors") or []:
        person = {"name": family_given(str(author["name"]))}
        if author.get("orcid"):
            person["orcid"] = str(author["orcid"])
        people.append(person)
    return people or [{"name": str(record.meta.get("added_by"))}]


def metadata(record, community):
    data = {
        "upload_type": "publication",
        "publication_type": "technicalnote",
        "publication_date": date.today().isoformat(),
        "title": record.title,
        "creators": creators(record),
        "description": description_html(record),
        "access_right": "open",
        "license": "cc-by-4.0",
        "keywords": [str(k) for k in record.meta.get("also_searched_as") or []] + [topic_title(record.path.parent)],
        "related_identifiers": related_identifiers(record),
        "language": "eng",
    }
    if community:
        data["communities"] = [{"identifier": community}]
    return data


def zenodo_community():
    # Records join a Zenodo community only when ZENODO_COMMUNITY names one.
    return os.environ.get("ZENODO_COMMUNITY", "").strip() or None


def file_bytes(record):
    text = record.path.read_text(encoding="utf-8").replace("\r\n", "\n")
    return re.sub(r"^doi:.*\n", "", text, count=1, flags=re.MULTILINE).encode("utf-8")


def set_doi(path, doi):
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    end = text.index("\n---\n", 3)
    front, rest = text[:end], text[end:]
    if re.search(r"^doi:.*$", front, re.MULTILINE):
        front = re.sub(r"^doi:.*$", f"doi: {doi}", front, count=1, flags=re.MULTILINE)
    else:
        front += f"\ndoi: {doi}"
    path.write_text(front + rest, encoding="utf-8")


def clear_sandbox():
    cleared = 0
    for record in (r for t in load_topics() for r in t.records):
        text = record.path.read_text(encoding="utf-8")
        pattern = r"^doi: *" + re.escape(SANDBOX_DOI_PREFIX) + r"/.*\n"
        stripped = re.sub(pattern, "", text, count=1, flags=re.MULTILINE)
        if stripped != text:
            record.path.write_text(stripped, encoding="utf-8")
            cleared += 1
            print(f"{rel(record.path)}: sandbox doi removed")
    print(f"{cleared} sandbox DOI(s) removed")
    return 0


def needs_doi(record, target):
    doi = str(record.meta.get("doi") or "")
    if not doi:
        return True
    # A sandbox DOI from testing is replaced by a real one; a real DOI is never replaced.
    return target is PRODUCTION and doi.startswith(SANDBOX_DOI_PREFIX + "/")


def upload_and_publish(zenodo, deposition, record, community):
    old_files = zenodo.call("GET", f"/deposit/depositions/{deposition['id']}/files", (200,))
    for old in old_files:
        zenodo.call("DELETE", f"/deposit/depositions/{deposition['id']}/files/{old['id']}", (204,))
    bucket = deposition["links"]["bucket"]
    uploads = [(record.path.name, file_bytes(record))]
    figure = figure_files(record)
    if figure:
        uploads.append((figure[0].name, figure[0].read_bytes()))
    for name, data in uploads:
        zenodo.call("PUT", f"{bucket}/{name}", (200, 201), data=data, headers={"Content-Type": "application/octet-stream"})
    zenodo.call("PUT", f"/deposit/depositions/{deposition['id']}", (200,),
                json={"metadata": metadata(record, community)})
    return zenodo.call("POST", f"/deposit/depositions/{deposition['id']}/actions/publish", (200, 202))


def concept_doi(zenodo, deposition):
    concept = deposition.get("conceptdoi") or zenodo.call("GET", f"/records/{deposition['id']}", (200,)).get("conceptdoi")
    if not concept:
        raise ZenodoError(f"deposition {deposition['id']} has no concept DOI")
    return concept


def record_key(path):
    return rel(path).removesuffix(".md")


def holds(deposition, record):
    # Matched by the record's path (ml/<topic>/<slug>) at the end of its isIdenticalTo link, so a change of
    # address (an older GitHub file link included) never makes a record look new and get a second DOI.
    key = record_key(record.path)
    for related in deposition.get("metadata", {}).get("related_identifiers", []):
        if related.get("relation") == "isIdenticalTo":
            path = urlsplit(str(related.get("identifier") or "")).path.rstrip("/").removesuffix(".md")
            if "/".join(path.split("/")[-len(key.split("/")):]) == key:
                return True
    return False


def published_versions(existing, record, concept=None):
    return [
        d for d in existing
        if d.get("submitted") and d.get("doi") and (holds(d, record) or (concept and d.get("conceptdoi") == concept))
    ]


def mint(zenodo, record, existing, community):
    versions = published_versions(existing, record)
    if versions:
        newest = max(versions, key=lambda d: d["id"])
        print(f"{rel(record.path)}: already published as deposition {newest['id']}, reusing its concept DOI")
        return concept_doi(zenodo, newest), True
    drafts = [d for d in existing if not d.get("submitted") and holds(d, record)]
    if drafts:
        deposition = zenodo.call("GET", f"/deposit/depositions/{drafts[0]['id']}", (200,))
        print(f"{rel(record.path)}: resuming unpublished deposition {deposition['id']}")
    else:
        deposition = zenodo.call("POST", "/deposit/depositions", (201,), json={})
        print(f"{rel(record.path)}: created deposition {deposition['id']}")
    published = upload_and_publish(zenodo, deposition, record, community)
    print(f"{rel(record.path)}: version doi {published['doi']}")
    return concept_doi(zenodo, published), False


def leftover_draft(existing, record, current_id):
    drafts = [d for d in existing if not d.get("submitted") and d["id"] > current_id and holds(d, record)]
    return max(drafts, key=lambda d: d["id"]) if drafts else None


def open_new_version(zenodo, current_id, existing, record):
    # Zenodo's docs: the new draft's link is in the newversion response; a later GET of the old version may not show it.
    try:
        response = zenodo.call("POST", f"/deposit/depositions/{current_id}/actions/newversion", (201,))
        draft_url = response.get("links", {}).get("latest_draft")
    except ZenodoError as exc:
        print(f"newversion was refused ({exc}); looking for an unpublished draft left by an earlier run")
        draft_url = None
    if not draft_url:
        leftover = leftover_draft(existing, record, current_id)
        draft_url = f"/deposit/depositions/{leftover['id']}" if leftover else None
    draft = zenodo.call("GET", draft_url, (200,)) if draft_url else {}
    if not draft or draft.get("id") == current_id:
        found = draft.get("id") if draft else None
        raise ZenodoError(f"no new draft of deposition {current_id} (latest_draft: {draft_url}, found id {found})")
    return draft


def new_version(zenodo, record, community):
    concept = str(record.meta.get("doi") or "")
    if not concept:
        raise ZenodoError("the record has no doi yet; mint it first")
    existing = zenodo.depositions()
    versions = published_versions(existing, record, concept)
    if not versions:
        raise ZenodoError(f"no published deposition found for concept DOI {concept}")
    current_id = max(versions, key=lambda d: d["id"])["id"]
    current = zenodo.call("GET", f"/deposit/depositions/{current_id}", (200,))
    if concept_doi(zenodo, current) != concept:
        raise ZenodoError(f"latest deposition {current_id} belongs to another concept DOI, not {concept}")
    draft = open_new_version(zenodo, current_id, existing, record)
    print(f"{rel(record.path)}: new version draft {draft['id']} of deposition {current_id}")
    published = upload_and_publish(zenodo, draft, record, community)
    if concept_doi(zenodo, published) != concept:
        raise ZenodoError(f"new version {published['doi']} did not keep concept DOI {concept}")
    print(f"{rel(record.path)}: new version doi {published['doi']}, concept DOI {concept} unchanged")
    return concept


def records_needing_dois(target):
    records = [r for t in load_topics() for r in t.records]
    for broken in [r for r in records if r.error]:
        print(f"skipping {rel(broken.path)}: {broken.error}", file=sys.stderr)
    return [r for r in records if not r.error and needs_doi(r, target)]


def connect(target):
    token = os.environ.get(target.token_variable)
    if not token:
        sys.exit(f"Set {target.token_variable} in the environment.")
    return Zenodo(target, token)


def dry_run(records):
    for record in records:
        data = metadata(record, None)
        print(f"{rel(record.path)}: {data['title']}")
        print(f"  creators: {data['creators']}")
        print(f"  keywords: {data['keywords']}")
        for related in data["related_identifiers"]:
            print(f"  {related['relation']}: {related['identifier']}")


def mint_all(target):
    records = records_needing_dois(target)
    if not records:
        print("Every record has a DOI; nothing to mint.")
        return 0
    zenodo = connect(target)
    community = zenodo_community()
    if community:
        print(f"adding each record to the Zenodo community {community}")
    existing = zenodo.depositions()
    failures = reused = 0
    for record in records:
        try:
            doi, was_reused = mint(zenodo, record, existing, community)
        except (ZenodoError, requests.RequestException, KeyError) as exc:
            failures += 1
            print(f"FAILED {rel(record.path)}: {exc}; it will be retried on the next run", file=sys.stderr)
            continue
        set_doi(record.path, doi)
        reused += was_reused
        print(f"{rel(record.path)}: doi {doi}")
    print(f"{len(records) - failures - reused} minted, {reused} reused, {failures} failed")
    return 1 if failures else 0


def mint_new_version(target, path):
    record = read_page((ROOT / path).resolve())
    if record.error:
        sys.exit(f"{path}: {record.error}")
    zenodo = connect(target)
    try:
        doi = new_version(zenodo, record, zenodo_community())
    except (ZenodoError, requests.RequestException, KeyError) as exc:
        sys.exit(f"FAILED {path}: {exc}")
    set_doi(record.path, doi)
    return 0


def main():
    parser = argparse.ArgumentParser(description="Mint Zenodo DOIs for tried-it records.")
    parser.add_argument("--sandbox", action="store_true", help="use sandbox.zenodo.org and ZENODO_SANDBOX_TOKEN")
    parser.add_argument("--new-version", metavar="RECORD", help="publish a new Zenodo version of one record")
    parser.add_argument("--dry-run", action="store_true", help="list the records that would get a DOI; no network")
    parser.add_argument("--clear-sandbox", action="store_true", help="remove every sandbox (10.5072) DOI from the records")
    args = parser.parse_args()
    if args.clear_sandbox:
        return clear_sandbox()
    target = SANDBOX if args.sandbox else PRODUCTION
    if args.dry_run:
        dry_run(records_needing_dois(target))
        return 0
    if args.new_version:
        return mint_new_version(target, args.new_version)
    return mint_all(target)


if __name__ == "__main__":
    sys.exit(main())
