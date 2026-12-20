#!/usr/bin/env python3
"""CI check for the static site: the page parses, every local file it names exists,
and nothing is loaded from another site."""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "site"
# Served by the web server but not kept in git.
NOT_IN_GIT = ("/downloads/",)
errors = []


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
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
            loads = tag in ("img", "script", "source") or (tag == "link" and name == "href")
            if v.startswith("#"):
                self.anchors.append(v[1:])
            elif v.startswith("/"):
                self.refs.append(v)
            elif loads:
                self.loads.append(v)
        for url in re.findall(r"url\(([^)]+)\)", a.get("style", "")):
            self.refs.append(url.strip("'\""))
        if tag == "img" and "alt" not in a:
            errors.append(f"index.html: <img src={a.get('src')}> has no alt")

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            errors.append(f"index.html line {self.getpos()[0]}: </{tag}> closes <{self.stack[-1] if self.stack else 'nothing'}>")
        else:
            self.stack.pop()


def exists(ref, source):
    path = ref.split("#")[0].split("?")[0]
    if path.startswith(NOT_IN_GIT):
        return
    if not (SITE / path.lstrip("/")).is_file():
        errors.append(f"{source}: {ref} does not exist in site/")


page = Page()
page.feed((SITE / "index.html").read_text(encoding="utf-8"))
if page.stack:
    errors.append(f"index.html: unclosed tags {page.stack}")
for ref in page.refs:
    exists(ref, "index.html")
for load in page.loads:
    errors.append(f"index.html: loads {load} from outside the site")
for anchor in page.anchors:
    if anchor not in page.ids:
        errors.append(f"index.html: #{anchor} points at no id")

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
print(f"{len(page.refs)} local references, {len(page.anchors)} anchors checked")
sys.exit(1 if errors else 0)
