import re
from html import escape, unescape

LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
IMAGE = re.compile(r"!\[([^\]]*)\]\(([^)\s]*)\)")
CAPTION = re.compile(r"\*(?!\*)([^*]+)(?<!\*)\*")   # a whole paragraph in single asterisks: the line under a table


def inline_html(text, link):
    html = escape(text, quote=False)
    html = re.sub(r"`([^`]+)`", r"<code>\1</code>", html)
    html = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", html)
    return LINK.sub(lambda m: f'<a href="{escape(link(unescape(m.group(2))))}">{m.group(1)}</a>', html)


def plain_text(text):
    text = LINK.sub(r"\1", text)
    return re.sub(r"\*+|`", "", text).strip()


def table_rows(lines):
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in lines]
    return [row for row in rows if not all(re.fullmatch(r":?-+:?", cell) for cell in row)]


def table_html(lines, link):
    rows = table_rows(lines)
    head = "".join(f"<th>{inline_html(cell, link)}</th>" for cell in rows[0])
    body = "".join(
        "<tr>" + "".join(f"<td>{inline_html(cell, link)}</td>" for cell in row) + "</tr>" for row in rows[1:]
    )
    return f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


def line_kind(line):
    if not line.strip():
        return "blank"
    if line.startswith("<!--"):
        return "comment"
    if line.startswith("## "):
        return "heading"
    if IMAGE.fullmatch(line.strip()):
        return "image"
    if line.startswith("|"):
        return "table"
    if line.startswith("- "):
        return "list"
    return "text"


def blocks(body):
    kind, lines = None, []
    for line in body.splitlines():
        current = line_kind(line)
        if lines and (current != kind or current == "heading"):
            yield kind, lines
            lines = []
        kind = current
        if current != "blank":
            lines.append(line)
    if lines:
        yield kind, lines


def block_html(kind, lines, link, heading, table, image):
    if kind == "image":
        return "".join(image(*IMAGE.fullmatch(line.strip()).groups()) for line in lines) if image else ""
    if kind == "heading":
        return heading(lines[0][3:])
    if kind == "table":
        return table(table_html(lines, link))
    if kind == "list":
        return "<ul>" + "".join(f"<li>{inline_html(line[2:], link)}</li>" for line in lines) + "</ul>"
    if kind == "text":
        text = " ".join(lines)
        caption = CAPTION.fullmatch(text)
        if caption:
            return f'<p class="caption">{inline_html(caption.group(1), link)}</p>'
        return f"<p>{inline_html(text, link)}</p>"
    return ""


def markdown_html(body, link, heading, table=lambda html: html, image=None):
    body = "\n".join(line for line in body.splitlines() if not line.startswith("# "))
    return "".join(block_html(kind, lines, link, heading, table, image) for kind, lines in blocks(body))


def section_lines(body, name):
    match = re.search(rf"^## {re.escape(name)}\n(.*?)(?=^## |\Z)", body, re.DOTALL | re.MULTILINE)
    return match.group(1).splitlines() if match else []
