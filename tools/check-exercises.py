#!/usr/bin/env python3
"""Fails when an exercise list stutters.

Two defects shipped this session that no other guard could see, because both are
valid markup and valid Arabic:

  «أصلح أصلح الكود في التمرين الأول»  the label and the text both start with the
                                      same verb
  an exercise printed twice            an edit left the old sentence in place

Both are mechanical: an exercise label equals the first word of its own text, or
the same exercise text appears twice on one page.

A wider rule, flagging any repeated word in prose, was tried and dropped: it
fires on «سطرًا سطرًا» and on ordinary lists, and a guard that fails on good
prose is worse than no guard.

Exit 1 means a stutter. Exit 2 means no pages were found.
"""
import html
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

pages = list((ROOT / "chapters").glob("*.html"))
if not pages:
    print("check-exercises: found no pages; refusing to report clean")
    raise SystemExit(2)

# An item may carry a snippet under its sentence — «<li><b>label</b><span>…</span>
# <pre class="snippet">…</pre></li>» — and the first version of this pattern
# demanded «</span></li>», so those items were never counted or checked. The
# pre is optional here; the sentence is still what the stutter rule reads.
EX = re.compile(r"<li><b>([^<]{1,20})</b><span>(.*?)</span>(?:\s*<(?:pre|p)\b[^>]*>.*?</(?:pre|p)>)*\s*</li>", re.S)
WORD = re.compile(r"[\u0621-\u064A]+")
DIACRITICS = dict.fromkeys(range(0x064B, 0x0653))


def plain(fragment):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


problems = []
checked = 0
for page in sorted(pages):
    text = page.read_text(encoding="utf-8")
    seen = set()
    # only the ladder's items are exercises: the chapter summary uses the same
    # <li><b>…</b><span>… shape, and counting those inflated the total
    ladder = re.search(r'(?is)<ol class="ladder">(.*?)</ol>', text)
    scope = ladder.group(1) if ladder else ""
    for m in EX.finditer(scope):
        checked += 1
        # both sides lose their diacritics: «ابنِ» and «ابن» are one word
        label, body = plain(m.group(1)).translate(DIACRITICS), plain(m.group(2))
        words = WORD.findall(body.translate(DIACRITICS))
        if words and words[0] == label:
            problems.append((page.stem, "label and text both start with «%s»" % label, body[:60]))
        key = body[:60]
        if key in seen:
            problems.append((page.stem, "the same exercise text appears twice", body[:60]))
        seen.add(key)

print("check-exercises: %d exercises, %d stutter(s)" % (checked, len(problems)))
for slug, why, around in problems[:12]:
    print("  %s  %s  ...%s..." % (slug, why, around))
raise SystemExit(1 if problems else 0)
