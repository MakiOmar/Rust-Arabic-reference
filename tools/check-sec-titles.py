#!/usr/bin/env python3
"""Fails when a section reference repeats the number or the word «القسم».

The reference token writes the number as the link and the section's title in
the brackets. Reading the whole heading instead produced

    قسم 2 (القسم 2. البرنامج سطرًا سطرًا)

on the live page: the number twice, «القسم» twice, and the heading's own dot
inside the bracket. A reader sees it immediately; no other guard did, because
every link still pointed at the right place.

Exit 1 means a bracket repeats what stands before it. Exit 2 means no pages
were found to read.
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOUBLE = re.compile(r"\(\s*(?:القسم\s*)?\d+\s*[.)]|\(\s*القسم\b|\)\s*\(\s*\d")

pages = list((ROOT / "chapters").glob("*.html"))
if not pages:
    print("check-sec-titles: found no pages; refusing to report clean")
    raise SystemExit(2)

bad = []
checked = 0
for page in sorted(pages):
    text = page.read_text(encoding="utf-8")
    for m in re.finditer(r'<a href="#[a-z0-9-]+">(\d+)</a>([^<]{0,40})', text):
        checked += 1
        tail = m.group(2)
        if DOUBLE.search(tail):
            bad.append((page.name, m.group(0)[:80]))
            continue
        # A bare number with a title in brackets reads «في 2 (...)", which is not
        # a sentence. The word that names a section has to be in front of it.
        before = text[max(0, m.start() - 14):m.start()]
        # Only a reference that carries a title needs the word in front of it.
        # A bare number link in a table cell is a pointer, not a sentence.
        if tail.lstrip().startswith("(") and "قسم" not in before:
            bad.append((page.name, "no «قسم» before: ...%s%s" % (before, m.group(0)[:40])))

print("check-sec-titles: %d section references, %d repeated" % (checked, len(bad)))
for name, sample in bad[:10]:
    print("  %s  %s" % (name, sample))
raise SystemExit(1 if bad else 0)
