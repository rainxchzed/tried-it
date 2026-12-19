#!/usr/bin/env python3
import argparse
import json
import posixpath
import re
import shutil
import struct
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from urllib.parse import urlencode
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit

from build_index import (
    NO_RECORDS_YET,
    OTHER_RECORDS,
    REPOSITORY,
    ROOT,
    SUBJECTS,
    VERDICTS,
    by_title,
    code_url,
    display_title,
    doi_url,
    family_given,
    github_url,
    load_topics,
    rel,
    topic_title,
    verdict,
)
from figures import figure_files
from markdown_html import IMAGE, blocks, inline_html, markdown_html, plain_text, section_lines, table_rows

SITE_URL = "https://rainxchzed.dev/tried-it/"
SITE_NAME = "tried-it"
DESCRIPTION_LENGTH = 155
MAX_DESCRIPTION = 160
LICENSE_URL = "https://creativecommons.org/licenses/by/4.0/"
DEFAULT_OUT = ROOT / "_site"
STYLESHEET = Path(__file__).with_name("site.css")
SEARCH_SCRIPT = Path(__file__).with_name("search.js")
NEWEST_COUNT = 10
RECORDS_PAGE = "records/"
SEARCH_INDEX_LIMIT = 100 * 1024
UNSEARCHED_SECTIONS = ("Links", "See also")
REPO_URL = f"https://github.com/{REPOSITORY}"


def correction_url(path):
    """The correction form on GitHub, with the page's file already filled in."""
    return f"{REPO_URL}/issues/new?" + urlencode({"template": "correction.yml", "record": rel(path)})


@dataclass(frozen=True)
class Site:
    paths: dict
    history: dict

    def absolute(self, path):
        return SITE_URL + path

    def page(self, source):
        return self.paths[rel(source)]


def site_path(repo_path):
    if repo_path == "README.md":
        return ""
    if repo_path.endswith("/README.md"):
        return repo_path[: -len("README.md")]
    return repo_path[: -len(".md")] + "/"


def relative(target, here):
    # Every page is a folder ("" is the home page), so links stay valid wherever the site is served.
    path = posixpath.relpath(target.rstrip("/") or ".", here.rstrip("/") or ".")
    if target and not target.endswith("/"):
        return path
    return "./" if path == "." else path + "/"


def git_history():
    # For each file, the dates of its first and of its latest commit; empty without git history.
    log = subprocess.run(
        ["git", "log", "--format=%x00%cI", "--name-only", "--no-renames", "--relative"],
        capture_output=True, text=True, cwd=ROOT,
    )
    history, current = {}, ""
    for line in log.stdout.splitlines() if log.returncode == 0 else []:
        if line.startswith("\x00"):
            current = line[1:]
        elif line.strip():
            latest = history.get(line.strip(), ("", current))[1]
            history[line.strip()] = (current, latest)
    return history


def make_site(topics):
    pages = [t.folder / "README.md" for t in topics]
    pages += [p.path for t in topics for p in (*t.records, *t.problems)]
    return Site({rel(p): site_path(rel(p)) for p in pages}, git_history())


def resolver(site, source, here):
    def link(href):
        if href.startswith("#") or re.match(r"[a-z][a-z0-9+.-]*:", href, re.IGNORECASE):
            return href
        target, mark, anchor = href.partition("#")
        path = posixpath.normpath(posixpath.join(posixpath.dirname(source), target))
        page = site.paths.get(path) if path in site.paths else site.paths.get(f"{path}/README.md")
        if page is None:
            return f"{REPO_URL}/blob/main/{path}{mark}{anchor}"
        return relative(page, here) + mark + anchor

    return link


def absolute_resolver(site, path):
    here = site.page(path)
    link = resolver(site, rel(path), here)
    return lambda href: urljoin(site.absolute(here), link(href))


def added_at(site, page):
    # Commits carry their committer's time zone, so the first commit time is compared in UTC.
    first = site.history.get(rel(page.path), ("", ""))[0]
    return datetime.fromisoformat(first.replace("Z", "+00:00")).astimezone(timezone.utc).isoformat() if first else ""


def by_newest(site, pages):
    # Date added (from git); without git history, the month the experiment was run. Ties by title.
    ordered = sorted(pages, key=lambda p: display_title(p).lower())
    return sorted(ordered, key=lambda p: added_at(site, p) or str(p.meta.get("run", "")), reverse=True)


def published(site, record):
    first = site.history.get(rel(record.path), ("", ""))[0]
    return first[:10] or str(record.meta.get("run", ""))


def last_changed(site, paths):
    return max((site.history[rel(p)][1][:10] for p in paths if rel(p) in site.history), default="")


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", plain_text(text).lower()).strip("-")


def body_html(site, page, here, image=None):
    link = resolver(site, rel(page.path), here)
    return markdown_html(
        page.body,
        link,
        heading=lambda text: f'<h2 id="{slug(text)}">{inline_html(text, link)}</h2>',
        table=lambda html: f'<div class="table">{html}</div>',
        image=image,
    )


def image_size(path):
    if path.suffix == ".png":
        return struct.unpack(">II", path.read_bytes()[16:24])
    box = re.search(r'viewBox="\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)[\s,]+([\d.]+)', path.read_text(encoding="utf-8"))
    return (round(float(box.group(1))), round(float(box.group(2)))) if box else None


def figure_renderer(record, here):
    def image(alt, src):
        files = figure_files(record)
        if not files:
            return ""
        light, dark = files
        size = image_size(light)
        dimensions = f' width="{size[0]}" height="{size[1]}"' if size else ""
        source = f'<source media="(prefers-color-scheme: dark)" srcset="{relative(rel(dark), here)}">' if dark else ""
        return (f'<figure><picture>{source}<img src="{relative(rel(light), here)}" alt="{escape(alt)}"{dimensions} '
                f'loading="lazy" decoding="async"></picture></figure>')

    return image


def verdict_word(meta, suffix=""):
    value = str(verdict(meta) or "")
    return f'<span class="v v-{value.lower()}">{escape(value)}{suffix}</span>'


def snippet(text, limit=DESCRIPTION_LENGTH):
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    return text[: limit - 1].rsplit(" ", 1)[0].rstrip(" ,;:.") + "…"


def shell(site, here, name, content, description, home=False, script="", head=(), og_type="website"):
    title = name if home else f"{name} | {SITE_NAME}"
    url = escape(site.absolute(here))
    description = escape(snippet(description))
    tags = "\n".join([
        f"<title>{escape(title)}</title>",
        f'<meta name="description" content="{description}">',
        f'<link rel="canonical" href="{url}">',
        f'<meta property="og:type" content="{og_type}">',
        f'<meta property="og:title" content="{escape(name)}">',
        f'<meta property="og:description" content="{description}">',
        f'<meta property="og:url" content="{url}">',
        '<meta name="twitter:card" content="summary">',
        *head,
    ])
    header = "" if home else f'<header><a class="name" href="{relative("", here)}">tried-it</a></header>\n'
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{tags}
<link rel="stylesheet" href="{relative("style.css", here)}">
</head>
<body>
{header}<main>
{content}
</main>
<footer><a href="{REPO_URL}/blob/main/LICENSE">CC BY 4.0</a> · \
<a href="{REPO_URL}#add-a-record">Add a record</a> · <a href="{REPO_URL}">Source on GitHub</a></footer>{script}
</body>
</html>
"""


def crumb(site, topic, here):
    href = relative(site.page(topic.folder / "README.md"), here)
    name = topic_title(topic.folder)
    return f'<p class="crumbs"><a href="{href}">{name}</a></p>'


def main_result(record):
    lines = [line.strip() for line in section_lines(record.body, "Result") if line.strip()]
    text = next((plain_text(line) for line in lines if not line.startswith(("|", "!["))), "")
    # A line that opens with the verdict ("Mixed: ...") is shown after the verdict word, without a second copy of it.
    value = str(verdict(record.meta) or "")
    opening = re.match(rf"{re.escape(value)}\b[\s.,:;]*", text, re.IGNORECASE) if value else None
    if opening and len(text) > opening.end():
        text = text[opening.end()].upper() + text[opening.end() + 1:]
    return text


def record_description(record):
    return f"{verdict(record.meta)}. {main_result(record)}".strip()


def link_label(url):
    parts = urlsplit(url)
    return parts.path.rstrip("/").rsplit("/", 1)[-1] or parts.netloc


def authors_html(meta):
    people = []
    for author in meta.get("authors") or []:
        name = escape(str(author.get("name", "")))
        orcid = author.get("orcid")
        people.append(f'<a href="https://orcid.org/{escape(str(orcid))}">{name}</a>' if orcid else name)
    return ", ".join(people)


def quiet_html(site, topic, record, here):
    meta = record.meta
    lines = []
    problem = next((p for p in topic.problems if p.path.stem == meta.get("problem")), None)
    if problem:
        href = relative(site.page(problem.path), here)
        lines.append(f'Everything tried for this problem: <a href="{href}">{escape(display_title(problem))}</a>')
    run = f"run {escape(str(meta.get('run', '')))}" + (" by an agent" if meta.get("run_by") == "agent" else "")
    parts = [authors_html(meta), run]
    code = code_url(record)
    if code:
        parts.append(f'code: <a href="{escape(code)}">{escape(link_label(code))}</a>')
    if meta.get("doi"):
        doi = str(meta["doi"])
        parts.append(f'DOI <a href="{escape(doi_url(doi))}">{escape(doi)}</a>')
    parts.append(f'<a href="{github_url(record.path)}">Markdown source</a>')
    parts.append(f'<a href="{escape(correction_url(record.path))}">Report a mistake</a>')
    lines.append(" · ".join(p for p in parts if p))
    return '<div class="about">' + "".join(f"<p>{line}</p>" for line in lines) + "</div>"


def citation_tags(record, date):
    meta = record.meta
    tags = [("citation_title", display_title(record))]
    tags += [("citation_author", family_given(str(a["name"]))) for a in meta.get("authors") or []]
    tags.append(("citation_publication_date", date.replace("-", "/")))
    if meta.get("doi"):
        tags.append(("citation_doi", str(meta["doi"])))
    return [f'<meta name="{name}" content="{escape(value)}">' for name, value in tags]


def scholarly_article(record, date):
    meta = record.meta
    authors = []
    for author in meta.get("authors") or []:
        person = {"@type": "Person", "name": str(author["name"])}
        if author.get("orcid"):
            person["sameAs"] = f"https://orcid.org/{author['orcid']}"
        authors.append(person)
    data = {
        "@context": "https://schema.org",
        "@type": "ScholarlyArticle",
        "headline": display_title(record),
        "author": authors,
        "datePublished": date,
    }
    if meta.get("doi"):
        data["identifier"] = doi_url(str(meta["doi"]))
    data["license"] = LICENSE_URL
    text = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    return f'<script type="application/ld+json">{text}</script>'


def record_page(site, topic, record):
    here = site.page(record.path)
    answer = f'<p class="answer">{verdict_word(record.meta, ".")} {escape(main_result(record))}</p>'
    content = "\n".join([
        crumb(site, topic, here),
        f"<h1>{escape(display_title(record))}</h1>",
        answer,
        body_html(site, record, here, figure_renderer(record, here)),
        quiet_html(site, topic, record, here),
    ])
    date = published(site, record)
    head = [*citation_tags(record, date), scholarly_article(record, date)]
    return shell(site, here, display_title(record), content, record_description(record), head=head, og_type="article")


def problem_page(site, topic, problem):
    here = site.page(problem.path)
    statement = next((plain_text(line) for line in problem.body.splitlines() if line.strip() and line[0] not in "#|-"), "")
    content = "\n".join([
        crumb(site, topic, here),
        f"<h1>{escape(display_title(problem))}</h1>",
        body_html(site, problem, here),
        f'<div class="about"><p><a href="{github_url(problem.path)}">Markdown source</a> · '
        f'<a href="{escape(correction_url(problem.path))}">Report a mistake</a></p></div>',
    ])
    return shell(site, here, display_title(problem), content, statement)


def record_line(site, record, here, note=""):
    link = f'<a href="{relative(site.page(record.path), here)}">{escape(display_title(record))}</a>'
    note = f' <span class="note">{note}</span>' if note else ""
    return f"<li>{verdict_word(record.meta)}<span>{link}{note}</span></li>"


def doi_note(record):
    doi = str(record.meta.get("doi") or "")
    return f'DOI <a href="{escape(doi_url(doi))}">{escape(doi)}</a>' if doi else ""


def topic_page(site, topic):
    here = site.page(topic.folder / "README.md")
    title = topic_title(topic.folder)
    parts = [f'<p class="crumbs">{SUBJECTS[topic.subject]}</p>', f"<h1>{escape(title)}</h1>"]
    problems = by_title(topic.problems)
    slugs = {p.path.stem for p in problems}
    for problem in problems:
        grouped = by_title(r for r in topic.records if r.meta.get("problem") == problem.path.stem)
        parts.append(f'<h2><a href="{relative(site.page(problem.path), here)}">{escape(display_title(problem))}</a></h2>')
        lines = "".join(record_line(site, r, here, doi_note(r)) for r in grouped)
        parts.append(f'<ul class="lines">{lines}</ul>' if grouped else f"<p>{NO_RECORDS_YET}</p>")
    other = by_title(r for r in topic.records if r.meta.get("problem") not in slugs)
    if other:
        if problems:
            parts.append(f"<h2>{OTHER_RECORDS}</h2>")
        parts.append(f'<ul class="lines">{"".join(record_line(site, r, here, doi_note(r)) for r in other)}</ul>')
    description = f"Ideas tried in {SUBJECTS[topic.subject].lower()}, {title.lower()}: each question with its verdict."
    return shell(site, here, title, "\n".join(parts), description)


def readme_opening():
    lines = (ROOT / "README.md").read_text(encoding="utf-8").split("\n## ", 1)[0].splitlines()
    return [line.strip() for line in lines if line.strip() and not line.startswith("#")][:2]


def all_records(topics):
    return [r for t in topics for r in t.records]


def has_records_page(topics):
    return len(all_records(topics)) > NEWEST_COUNT


def newest_lines(site, topics, here, limit=None):
    topic_of = {r.path: t for t in topics for r in t.records}
    shown = by_newest(site, all_records(topics))[:limit]
    return "".join(record_line(site, r, here, topic_title(topic_of[r.path].folder)) for r in shown)


def toggles(name, label, values):
    buttons = ['<button type="button" data-value="" aria-pressed="true">All</button>']
    buttons += [f'<button type="button" data-value="{escape(v)}" aria-pressed="false">{escape(v)}</button>' for v in values]
    joined = "".join(buttons)
    return (f'<div class="filter" data-filter="{name}" role="group" aria-label="{label}">'
            f'<span class="label">{label}:</span>{joined}</div>')


def search_html(topics):
    return f"""<form class="search" role="search" action="#" data-add="{REPO_URL}#add-a-record">
<label class="hidden-label" for="q">Search the records</label>
<input id="q" type="search" placeholder="Try “rescale weights”" autocomplete="off" spellcheck="false">
<div class="filters" hidden>
{toggles("verdict", "Verdict", VERDICTS)}
{toggles("topic", "Topic", [topic_title(t.folder) for t in topics])}
</div>
</form>
<div id="results" hidden><p id="count" aria-live="polite"></p><ul class="lines" id="hits"></ul></div>"""


def browse_html(site, topics):
    problems = []
    for topic in topics:
        for problem in by_title(topic.problems):
            count = sum(r.meta.get("problem") == problem.path.stem for r in topic.records)
            link = f'<a href="{relative(site.page(problem.path), "")}">{escape(display_title(problem))}</a>'
            note = f'{topic_title(topic.folder)} · {count} record{"" if count == 1 else "s"}'
            problems.append(f'<li>{link} <span class="note">{note}</span></li>')
    more = ""
    if has_records_page(topics):
        more = f'\n<p><a href="{relative(RECORDS_PAGE, "")}">All {len(all_records(topics))} records</a></p>'
    return f"""<div id="browse">
<h2>Problems</h2>
<ul class="plain">{"".join(problems)}</ul>
<h2>Newest records</h2>
<ul class="lines">{newest_lines(site, topics, "", NEWEST_COUNT)}</ul>{more}
</div>"""


def records_page(site, topics):
    content = "\n".join([
        f"<h1>All {len(all_records(topics))} records</h1>",
        f'<ul class="lines">{newest_lines(site, topics, RECORDS_PAGE)}</ul>',
    ])
    description = "Every record in tried-it, newest first: each question with its verdict and topic."
    return shell(site, RECORDS_PAGE, "All records", content, description)


def search_text(page):
    kept, section = [], ""
    for kind, lines in blocks(page.body):
        if kind == "heading":
            section = lines[0][3:].strip()
        elif section in UNSEARCHED_SECTIONS:
            continue
        elif kind == "table":
            kept += [plain_text(IMAGE.sub("", cell)) for row in table_rows(lines) for cell in row]
        elif kind in ("text", "list"):
            kept += [plain_text(IMAGE.sub("", line).removeprefix("- ")) for line in lines if not line.startswith("# ")]
    return " ".join(line for line in kept if line)


def search_entry(site, topic, page, problem_titles):
    meta = page.meta
    return {
        "url": relative(site.page(page.path), ""),
        "title": display_title(page),
        "also": [str(p) for p in meta.get("also_searched_as") or []],
        "verdict": str(verdict(meta) or ""),
        "topic": topic_title(topic.folder),
        "problem": problem_titles.get(meta.get("problem"), ""),
        "authors": [str(a["name"]) for a in meta.get("authors") or [] if a.get("name")],
        "text": search_text(page),
    }


def search_index(site, topics):
    entries = {}
    for topic in topics:
        problem_titles = {p.path.stem: display_title(p) for p in topic.problems}
        for page in (*topic.records, *topic.problems):
            entries[page.path] = search_entry(site, topic, page, problem_titles)
    # Newest first: a filter with no query lists its results in this order.
    pages = by_newest(site, [p for t in topics for p in (*t.records, *t.problems)])
    ordered = [entries[p.path] for p in pages]
    return json.dumps(ordered, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


def home_page(site, topics, index):
    opening = readme_opening()[:1]
    lede = f'<p class="lede">{inline_html(opening[0], resolver(site, "README.md", ""))}</p>' if opening else ""
    content = "\n".join(['<h1 class="name">tried-it</h1>', lede, search_html(topics), browse_html(site, topics)])
    script = (f'\n<script type="application/json" id="search-index">{index}</script>'
              f"\n<script>\n{SEARCH_SCRIPT.read_text(encoding='utf-8').strip()}\n</script>")
    return shell(site, "", "tried-it", content, plain_text(opening[0]) if opening else "", home=True, script=script)


def record_files(record):
    return [record.path, *(path for path in figure_files(record) or () if path)]


def lastmods(site, topics):
    # A page changes when its source does; a list page also when a page it lists does. Without git, records use `run`.
    dates = {}
    for topic in topics:
        for record in topic.records:
            dates[site.page(record.path)] = last_changed(site, record_files(record)) or str(record.meta.get("run", ""))
        for problem in topic.problems:
            listed = [dates[site.page(r.path)] for r in topic.records if r.meta.get("problem") == problem.path.stem]
            dates[site.page(problem.path)] = last_changed(site, [problem.path]) or max(listed, default="")
        children = [dates[site.page(p.path)] for p in (*topic.records, *topic.problems)]
        dates[site.page(topic.folder / "README.md")] = max([last_changed(site, [topic.folder / "README.md"]), *children])
    dates[RECORDS_PAGE] = max((dates[site.page(r.path)] for r in all_records(topics)), default="")
    dates[""] = max([last_changed(site, [ROOT / "README.md"]), *dates.values()])
    return dates


def sitemap(site, pages, dates):
    urls = "".join(
        f"<url><loc>{escape(site.absolute(path))}</loc>"
        + (f"<lastmod>{dates[path]}</lastmod>" if dates.get(path) else "")
        + "</url>\n"
        for path in pages
    )
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n'


def llms_txt(site, topics):
    opening = [plain_text(line) for line in readme_opening()]
    lines = ["# tried-it", ""]
    if opening:
        lines += [f"> {opening[0]}", "", *opening[1:], ""]
    lines += ["## Records", ""]
    for topic in topics:
        for record in by_title(topic.records):
            lines.append(f"- [{display_title(record)}]({site.absolute(site.page(record.path))}): {verdict(record.meta)}")
    return "\n".join(lines) + "\n"


class HeadTags(HTMLParser):
    def __init__(self):
        super().__init__()
        self.canonical = 0
        self.meta = {}

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "link" and values.get("rel") == "canonical":
            self.canonical += 1
        if tag == "meta" and values.get("name"):
            self.meta.setdefault(values["name"], []).append(values.get("content") or "")


def head_errors(page):
    tags = HeadTags()
    tags.feed(page)
    errors = []
    if tags.canonical != 1:
        errors.append(f"its web page has {tags.canonical} canonical links; it needs one")
    descriptions = tags.meta.get("description", [])
    if len(descriptions) != 1 or not descriptions[0]:
        errors.append("its web page needs one meta description")
    elif len(descriptions[0]) >= MAX_DESCRIPTION:
        errors.append(f"its web page description is {len(descriptions[0])} characters; it must be under {MAX_DESCRIPTION}")
    if not any(tags.meta.get("citation_title", [])):
        errors.append("its web page has no citation_title")
    return errors


def record_head_errors(topics):
    site = make_site(topics)
    return [
        f"{rel(record.path)}: {error}"
        for topic in topics
        for record in topic.records
        for error in head_errors(record_page(site, topic, record))
    ]


def prepare(out):
    if out.exists() and any(out.iterdir()):
        if out == ROOT or out in ROOT.parents or not (out / "style.css").is_file():
            sys.exit(f"{out} is not empty and is not an earlier site build; choose another --out")
        shutil.rmtree(out)
    out.mkdir(parents=True, exist_ok=True)


def write(out, path, content):
    target = out / path / "index.html" if path == "" or path.endswith("/") else out / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


def copy_figure(out, record):
    for path in figure_files(record) or ():
        if path:
            target = out / rel(path)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, target)


def build(out):
    topics = load_topics()
    broken = [rel(p.path) for t in topics for p in (*t.records, *t.problems) if p.error]
    if broken:
        sys.exit("fix these first (python scripts/build_index.py --check): " + ", ".join(broken))
    site = make_site(topics)
    out = out.resolve()
    prepare(out)
    shutil.copyfile(STYLESHEET, out / "style.css")
    index = search_index(site, topics)
    size = len(index.encode("utf-8"))
    print(f"search index: {size / 1024:.1f} KB in the home page")
    if size > SEARCH_INDEX_LIMIT:
        print(f"warning: the search index is {size / 1024:.1f} KB, over {SEARCH_INDEX_LIMIT // 1024} KB; "
              "the home page gets slower to load as it grows", file=sys.stderr)
    write(out, "", home_page(site, topics, index))
    pages = ["", *sorted(site.paths.values())]
    if has_records_page(topics):
        write(out, RECORDS_PAGE, records_page(site, topics))
        pages.insert(1, RECORDS_PAGE)
    for topic in topics:
        write(out, site.page(topic.folder / "README.md"), topic_page(site, topic))
        for record in topic.records:
            write(out, site.page(record.path), record_page(site, topic, record))
            copy_figure(out, record)
        for problem in topic.problems:
            write(out, site.page(problem.path), problem_page(site, topic, problem))
    write(out, "sitemap.xml", sitemap(site, pages, lastmods(site, topics)))
    write(out, "llms.txt", llms_txt(site, topics))
    print(f"site: {len(pages)} pages in {out}, for {SITE_URL}")


def main():
    parser = argparse.ArgumentParser(description="Build the tried-it website from the records.")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="output folder (default _site)")
    args = parser.parse_args()
    build(args.out)


if __name__ == "__main__":
    main()
