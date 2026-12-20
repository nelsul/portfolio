"""The English page is made from the Portuguese one.

site/index.html (pt-BR) is the page that is written by hand. i18n/en.json says how each piece of
its text reads in English, and build() writes site/en/index.html from the two.

A "unit" is a piece of text as it is in the HTML: the inside of the innermost element that holds
text directly, inline tags included (<b>, <br>, <span>, <a>, <i>), or the value of an alt,
aria-label or description attribute. en.json has three parts:

  "text":   {unit in Portuguese: the same unit in English}
  "same":   [units that read the same in both languages: names, numbers]
  "markup": [[snippet in the Portuguese page, what replaces it in the English one], ...]
            for what isn't text: the lang attribute, the language switch's address
"""
import json
import re
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "site" / "index.html"
TARGET = ROOT / "site" / "en" / "index.html"
STRINGS = ROOT / "i18n" / "en.json"

INLINE = {"b", "br", "span", "a", "i", "em", "strong"}
VOID = {"meta", "link", "img", "br", "hr", "input", "source"}
SKIP = {"script", "style", "svg"}
ATTRS = ("alt", "aria-label")
META = ("description", "og:title", "og:description")


class Node:
    def __init__(self, tag, inner_start):
        self.tag, self.inner_start, self.inner_end = tag, inner_start, None
        self.children, self.direct_text = [], False


class Units(HTMLParser):
    """Finds every unit of text in a page, with where it starts and ends in the source."""

    def __init__(self, html):
        super().__init__(convert_charrefs=False)
        self.html = html
        self.line_starts = [0] + [m.end() for m in re.finditer("\n", html)]
        self.root = Node("#root", 0)
        self.stack = [self.root]
        self.attrs = []
        self.feed(html)
        self.close()

    def where(self):
        line, col = self.getpos()
        return self.line_starts[line - 1] + col

    def handle_starttag(self, tag, attrs):
        start, text = self.where(), self.get_starttag_text()
        a = dict(attrs)
        names = list(ATTRS)
        if tag == "meta" and (a.get("name") in META or a.get("property") in META):
            names.append("content")
        for name in names:
            m = re.search(rf'\s{name}="([^"]*)"', text)
            if m and m.group(1).strip():
                self.attrs.append((start + m.start(1), start + m.end(1)))
        node = Node(tag, start + len(text))
        self.stack[-1].children.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        node = self.stack.pop()
        if node.tag != tag:
            raise ValueError(f"line {self.getpos()[0]}: </{tag}> closes <{node.tag}>")
        node.inner_end = self.where()

    def handle_data(self, data):
        if data.strip():
            self.stack[-1].direct_text = True

    handle_entityref = handle_charref = lambda self, name: setattr(self.stack[-1], "direct_text", True)

    def spans(self):
        found = list(self.attrs)

        def only_inline(node):
            return all(c.tag in INLINE and only_inline(c) for c in node.children)

        def walk(node):
            if node.tag in SKIP:
                return
            if node.direct_text:
                if not only_inline(node):
                    line = self.html.count("\n", 0, node.inner_start) + 1
                    raise ValueError(f"line {line}: <{node.tag}> mixes text with block elements; wrap the text in its own element")
                found.append((node.inner_start, node.inner_end))
                return
            for child in node.children:
                walk(child)

        walk(self.root)
        return sorted(found)


def has_words(unit):
    return bool(re.search(r"[^\W\d_]", re.sub(r"<[^>]*>", "", unit)))


def render():
    """Returns (the English page, the problems found)."""
    html = SOURCE.read_text(encoding="utf-8")
    strings = json.loads(STRINGS.read_text(encoding="utf-8"))
    text, same = strings["text"], set(strings["same"])
    problems, used, out, at = [], set(), [], 0
    for start, end in Units(html).spans():
        unit = html[start:end]
        if unit in text:
            used.add(unit)
            out += [html[at:start], text[unit]]
            at = end
        elif unit in same:
            used.add(unit)
        elif has_words(unit):
            problems.append(f"no English for: {unit!r}")
    out.append(html[at:])
    page = "".join(out)
    for unit in list(text) + list(same):
        if unit not in used:
            problems.append(f"en.json has a text the page no longer has: {unit!r}")
    for old, new in strings["markup"]:
        if page.count(old) != 1:
            problems.append(f"markup snippet found {page.count(old)} times, not once: {old!r}")
        page = page.replace(old, new)
    return page, problems


def build():
    page, problems = render()
    if not problems:
        TARGET.parent.mkdir(exist_ok=True)
        TARGET.write_text(page, encoding="utf-8")
    return problems


if __name__ == "__main__":
    import sys

    if sys.argv[1:] == ["--list"]:  # every unit of the Portuguese page, to start or review a translation
        html = SOURCE.read_text(encoding="utf-8")
        for start, end in Units(html).spans():
            if has_words(html[start:end]):
                print(html[start:end])
        sys.exit(0)
    problems = build()
    for p in problems:
        print("error:", p)
    print("site/en/index.html", "not written" if problems else "written")
    sys.exit(1 if problems else 0)
