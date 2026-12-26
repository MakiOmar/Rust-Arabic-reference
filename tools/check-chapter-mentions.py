#!/usr/bin/env python3
"""Fails when a chapter is named without its number.

The site numbers chapters from the page list, and a sentence that says «فصل
struct» while the one beside it says «الفصل الثامن: struct» reads as two
different conventions on one page. Worse, the bare form goes stale silently when
a chapter is inserted, which is exactly what the generated references exist to
prevent.

A mention counts as named when it sits inside a link to a chapter page: that is
the generated form, number and title together. A bare «فصل <name>» outside a link
fails, unless it is listed in the manifest as scheduled debt for a chapter that
has not had its pass yet.

Exit 1 means a bare mention. Exit 2 means no pages were found.
"""
import html
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "tools" / "chapter-mentions-manifest.json"

# The homepage names chapters too, and a mention written in English («فصل
# control flow») was invisible to this guard while it read 0: the names it knew
# were the Arabic h1 heads plus a short hand-written list. Both halves are fixed
# here — the homepage is scanned, and every chapter's slug is a name.
pages = list((ROOT / "chapters").glob("*.html")) + [ROOT / "index.html"]
if not pages:
    print("check-chapter-mentions: found no pages; refusing to report clean")
    raise SystemExit(2)

# Chapter names come from the pages themselves: the part of each h1 before the
# colon or the comma is how the prose refers to that chapter.
NAMES = set()
for page in pages:
    text = page.read_text(encoding="utf-8")
    m = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", text)
    if not m:
        continue
    title = html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip()
    head = re.split(r"[:،]", title)[0].strip()
    if len(head) >= 3:
        NAMES.add(head)
NAMES |= {"ownership", "struct", "enum", "cargo", "traits", "lifetimes", "generics",
          "iterators", "modules", "collections", "concurrency", "macros", "async"}
# The short forms the prose actually used. Each one was found in a live mention
# («فصل الوحدات» for «الحزم والوحدات», «فصل التزامن» for concurrency, «فصل الأنواع»
# for «المتغيّرات والأنواع»), not guessed — a list of plausible synonyms would
# flag good prose, and a guard that fails on good prose is worse than none.
NAMES |= {"الوحدات", "التزامن", "الأنواع", "الملكية", "التعداد", "السمات",
          "الدوال", "الذاكرة", "الاختبارات", "المجموعات"}

# Every slug, with its hyphens read as spaces: «control flow», «advanced traits».
for _page in (ROOT / "chapters").glob("*.html"):
    NAMES.add(_page.stem.replace("-", " "))

# A link to a chapter is not proof that the reader sees a number: three
# hand-written ones read «فصل التحكم في المسار», «فصل الـ match» and «فصل
# المؤشرات». Any link whose text starts with «فصل» must carry the number.
ORDINALS = ("صفر|الأول|الثاني|الثالث|الرابع|الخامس|السادس|السابع|الثامن|التاسع|العاشر"
            "|الحادي عشر|الثاني عشر|الثالث عشر|الرابع عشر|الخامس عشر|السادس عشر"
            "|السابع عشر|الثامن عشر|التاسع عشر|العشرين|الحادي والعشرين|الثاني والعشرين"
            "|الثالث والعشرين|الرابع والعشرين|الخامس والعشرين|السادس والعشرين"
            "|السابع والعشرين|الثامن والعشرين|التاسع والعشرين")
NUMBERED = re.compile(r"^الفصل\s+(" + ORDINALS + r")\s*:")
LINKLABEL = re.compile(r'<a\b[^>]*>(.*?)</a>', re.S)

MENTION = re.compile(r"فصل\s+([^<،.:؛]{2,30})")
LINK = re.compile(r"<a\b[^>]*>.*?</a>", re.S)

manifest = json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.exists() else {}
scheduled = set(manifest.get("scheduled", []))

problems = []
findings = []
debt = 0
for page in sorted(pages):
    text = page.read_text(encoding="utf-8")
    main = re.search(r"(?is)<main\b.*?</main>", text)
    body = main.group(0) if main else text
    body = re.sub(r"(?is)<(pre|code)\b.*?</\1>", " ", body)
    linked_spans = [m.span() for m in LINK.finditer(body)]
    for lm in LINKLABEL.finditer(body):
        label = html.unescape(re.sub(r"<[^>]+>", "", lm.group(1))).strip()
        if label.startswith("فصل") and not NUMBERED.match(label):
            findings.append((page.stem, label, "a link names a chapter without its number"))
            problems.append((page.stem, label, "a chapter link carries no number"))

    plain = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", body)))
    for m in MENTION.finditer(plain):
        name = m.group(1).strip()
        if not any(name.startswith(n) or n.startswith(name) for n in NAMES if len(n) > 3):
            continue
        if re.match(r"(هذا|التالي|السابق|القادم|لاحق|سابق|كله|الأول|الثاني|الثالث|الرابع|الخامس|السادس|السابع|الثامن|التاسع|العاشر)", name):
            continue
        key = "%s|%s" % (page.stem, name)
        findings.append((page.stem, name, plain[max(0, m.start() - 60):m.end() + 60]))
        if key in scheduled:
            debt += 1
        else:
            problems.append((page.stem, name, plain[max(0, m.start() - 60):m.end() + 60]))

if "--write-scheduled" in sys.argv:
    keys = sorted({"%s|%s" % (p, n) for p, n, _ in findings})
    manifest["scheduled"] = keys
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("wrote %d scheduled entries" % len(keys))
    raise SystemExit(0)

print("check-chapter-mentions: %d bare mentions, %d scheduled" % (len(problems) + debt, debt))
for slug, name, around in problems[:15]:
    print("  %s  فصل %s  ...%s..." % (slug, name, around.strip()))
raise SystemExit(1 if problems else 0)
