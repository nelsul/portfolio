#!/usr/bin/env python3
"""CI check for the static site: both pages parse, every local file they name exists, nothing is
loaded from another site, every text has its English, and site/en/index.html is what
scripts/i18n.py makes from site/index.html and i18n/en.json."""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

import i18n

SITE = Path(__file__).resolve().parent.parent / "site"
# Served by the web server but not kept in git.
NOT_IN_GIT = ("/downloads/",)
errors = []


class Page(HTMLParser):
    def __init__(self, name):
        super().__init__()
        self.name = name
        self.refs, self.loads, self.ids, self.anchors, self.stack = [], [], set(), [], []

    VOID = {"meta", "link", "img", "br", "hr", "input", "source"}

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag not in self.VOID:
            self.stack.append(tag)
        if "id" in a:
            self.ids.add(a["id"])
        for name in ("src", "href"):
            v = a.get(name)
            if not v:
                continue
            loads = tag in ("img", "script", "source") or (tag == "link" and a.get("rel") in ("stylesheet", "icon", "preload"))
            if v.startswith("#"):
                self.anchors.append(v[1:])
            elif v.startswith("/"):
                self.refs.append(v)
            elif loads:
                self.loads.append(v)
        for url in re.findall(r"url\(([^)]+)\)", a.get("style", "")):
            self.refs.append(url.strip("'\""))
        if tag == "img" and "alt" not in a:
            errors.append(f"{self.name}: <img src={a.get('src')}> has no alt")

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            errors.append(f"{self.name} line {self.getpos()[0]}: </{tag}> closes <{self.stack[-1] if self.stack else 'nothing'}>")
        else:
            self.stack.pop()


def exists(ref, source):
    path = ref.split("#")[0].split("?")[0]
    if path.startswith(NOT_IN_GIT):
        return
    if path.endswith("/"):  # a folder is its index.html
        path += "index.html"
    if not (SITE / path.lstrip("/")).is_file():
        errors.append(f"{source}: {ref} does not exist in site/")


refs = anchors = 0
for name in ("index.html", "en/index.html"):
    page = Page(name)
    page.feed((SITE / name).read_text(encoding="utf-8"))
    if page.stack:
        errors.append(f"{name}: unclosed tags {page.stack}")
    for ref in page.refs:
        exists(ref, name)
    for load in page.loads:
        errors.append(f"{name}: loads {load} from outside the site")
    for anchor in page.anchors:
        if anchor not in page.ids:
            errors.append(f"{name}: #{anchor} points at no id")
    refs, anchors = refs + len(page.refs), anchors + len(page.anchors)

english, problems = i18n.render()
errors += problems
if not problems and english != i18n.TARGET.read_text(encoding="utf-8"):
    errors.append("site/en/index.html is out of date: run python3 scripts/i18n.py")

css = (SITE / "style.css").read_text(encoding="utf-8")
for url in re.findall(r"url\(([^)]+)\)", css):
    url = url.strip("'\"")
    if url.startswith("/"):
        exists(url, "style.css")
    elif not url.startswith("data:"):
        errors.append(f"style.css: loads {url} from outside the site")
if css.count("{") != css.count("}"):
    errors.append("style.css: unbalanced braces")

for e in errors:
    print("error:", e)
print(f"{refs} local references and {anchors} anchors checked in 2 pages")
sys.exit(1 if errors else 0)
