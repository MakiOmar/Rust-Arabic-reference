#!/usr/bin/env python3
"""Fails when a link's visible text is a position phrase instead of a chapter name.

«وهو في <a href="unsafe.html">الفصل التالي</a>» tells the reader where the chapter
sits, not what it is. The same sentence written with the generated reference
reads «وهو في الفصل السابع والعشرون: unsafe، دوال كقيم» — the reader knows both
the place and the subject, and the number comes from the page order.

The prose shape that has no link at all («شرح كتابة الماكرو في الفصل التالي»)
cannot be told apart mechanically from «كما في الفصل السابق», which the prose
uses as ordinary back-reference, so this guard covers the link half only.

Exit 1 means a position-phrase link. Exit 2 means no pages were found.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
pages = (sorted((ROOT / "chapters").glob("*.html"))
         + sorted((ROOT / "errors").glob("*.html"))
         + [ROOT / "index.html"])
pages = [p for p in pages if p.exists()]
if not pages:
    print("check-pointers: found no pages; refusing to report clean")
    raise SystemExit(2)

PHRASES = ("الفصل التالي", "الفصل القادم", "الفصل السابق", "الدرس التالي", "الدرس السابق")
LINK = re.compile(r'<a\b[^>]*>(.*?)</a>', re.S)

problems = []
for page in pages:
    text = page.read_text(encoding="utf-8")
    main = re.search(r"(?is)<main\b.*?</main>", text)
    body = main.group(0) if main else text
    for m in LINK.finditer(body):
        label = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", m.group(1))).strip()
        if label in PHRASES:
            problems.append((page.name, label, re.sub(r"\s+", " ", m.group(0))[:90]))

print("check-pointers: %d link(s) whose text is a position phrase" % len(problems))
for name, label, frag in problems[:10]:
    print("  %-24s %s  %s" % (name, label, frag))
raise SystemExit(1 if problems else 0)
