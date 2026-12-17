import re

from markdown_html import IMAGE, section_lines

MAX_BYTES = 100_000
FORMATS = (".svg", ".png")
UNSAFE_SVG = (
    (re.compile(r"<\s*script\b", re.IGNORECASE), "a <script> element"),
    (re.compile(r"<[^>]*\son[a-z]+\s*=", re.IGNORECASE), "an on* event attribute"),
    (re.compile(r"foreignObject", re.IGNORECASE), "a foreignObject element"),
)


def allowed_names(slug):
    return [slug + suffix for suffix in FORMATS]


def dark_version(light):
    return light.with_name(f"{light.stem}-dark{light.suffix}")


def figure_files(record):
    found = IMAGE.findall(record.body)
    if len(found) != 1 or found[0][1] not in allowed_names(record.path.stem):
        return None
    light = record.path.parent / found[0][1]
    if not light.is_file():
        return None
    dark = dark_version(light)
    return light, dark if dark.is_file() else None


def size_errors(paths):
    return [
        f"{path.name} is {path.stat().st_size / 1000:.0f} KB; a figure file must be under 100 KB"
        for path in paths
        if path.is_file() and path.stat().st_size >= MAX_BYTES
    ]


def svg_errors(paths):
    errors = []
    for path in paths:
        if path.suffix == ".svg" and path.is_file():
            text = path.read_text(encoding="utf-8", errors="replace")
            errors += [f"{path.name} contains {what}; a figure SVG may not" for pattern, what in UNSAFE_SVG if pattern.search(text)]
    return errors


def figure_errors(record):
    found = IMAGE.findall(record.body)
    if not found:
        return []
    if len(found) > 1:
        return [f"{len(found)} images; a record may have one figure"]
    alt, src = found[0]
    slug = record.path.stem
    errors = []
    if not alt.strip():
        errors.append("the figure has no alt text: say what it shows between ![ and ]")
    if not any(IMAGE.fullmatch(line.strip()) for line in section_lines(record.body, "Result")):
        errors.append("put the figure on a line of its own in ## Result")
    if src not in allowed_names(slug):
        return errors + [f"the figure is {src or 'empty'}; name it {slug}.svg ({slug}.png only when SVG isn't possible), next to the record"]
    light = record.path.parent / src
    if not light.is_file():
        return errors + [f"figure file {src} is missing"]
    return errors + size_errors([light, dark_version(light)]) + svg_errors([light, dark_version(light)])
