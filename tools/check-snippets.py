#!/usr/bin/env python3
"""Fails when an exercise snippet sits under the ladder instead of inside its item.

The shape that shipped five times: the ladder item says «الشيفرة تحت السلّم»
and the snippet it means sits after </ol>, next to the hints, so the reader is
sent to a place and finds six items in between. The fix each time was to move the
snippet inside the <li> it belongs to.

Exit 1 means a detached snippet. Exit 2 means no pages were found.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
pages = sorted((ROOT / "chapters").glob("*.html"))
if not pages:
    print("check-snippets: found no pages; refusing to report clean")
    raise SystemExit(2)

problems = []
for page in pages:
    text = page.read_text(encoding="utf-8")
    for m in re.finditer(r'<ol class="ladder">(.*?)</ol>', text, re.S):
        # a snippet can also sit between two items, inside the list itself
        inner = m.group(1)
        stripped = re.sub(r"<li\b.*?</li>", " ", inner, flags=re.S)
        for s in re.finditer(r'<pre class="snippet">', stripped):
            problems.append((page.stem + " (between items)",
                             stripped[s.start():s.start() + 120]))
        tail = text[m.end():]
        # the ladder is followed by hints and solutions; a snippet that appears
        # before the first <details> belongs to an item and was left outside it
        stop = tail.find("<details")
        region = tail[:stop] if stop != -1 else tail
        for s in re.finditer(r'<pre class="snippet">', region):
            problems.append((page.stem, region[s.start():s.start() + 120]))

print("check-snippets: %d chapter(s) with a snippet outside the ladder's items" % len(problems))
for slug, frag in problems[:12]:
    first = re.sub(r"\s+", " ", frag)
    print("  %-22s %s" % (slug, first[:90]))
raise SystemExit(1 if problems else 0)
