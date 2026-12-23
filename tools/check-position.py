#!/usr/bin/env python3
"""Fails when prose points at a place on the page instead of naming it.

«أعلاه», «أدناه», «الدرس السابق», «الدرس التالي» all mean "somewhere other than
here". They break the moment prose is reordered or a section is split, and the
reader cannot jump. A pointer names a heading, or is generated from the section
list.

Some of these are honest: «البرنامج يفحص الشروط من أعلى» is about the order of
execution, not about a place on the page. Those are listed in KNOWN with the
reason, so the debt is visible and counted on every run instead of the check
being loosened.

Exit 1 means an unlisted pointer. Exit 2 means no pages were found.
"""
import html
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
KNOWN_JSON = ROOT / "tools" / "position-manifest.json"
POINTER = re.compile(r"(أعلاه|أدناه|الدرس السابق|الدرس التالي)")

pages = list((ROOT / "chapters").glob("*.html"))
if not pages:
    print("check-position: found no pages; refusing to report clean")
    raise SystemExit(2)

known = {}
if KNOWN_JSON.exists():
    known = json.loads(KNOWN_JSON.read_text(encoding="utf-8")).get("allowed", {})

found = []
for page in sorted(pages):
    text = page.read_text(encoding="utf-8")
    text = re.sub(r"(?is)<(nav|figure|pre|script|style)\b.*?</\1>", " ", text)
    for m in re.finditer(r"(?is)<(p|li)\b[^>]*>(.*?)</\1>", text):
        body = re.sub(r"<[^>]+>", " ", m.group(2))
        body = re.sub(r"\s+", " ", html.unescape(body))
        for hit in POINTER.finditer(body):
            found.append((page.stem, hit.group(1),
                          body[max(0, hit.start() - 40):hit.end() + 40].strip()))

if "--write-known" in sys.argv:
    allowed = {}
    for slug, phrase, around in found:
        allowed["%s|%s" % (slug, phrase)] = around[:70]
    KNOWN_JSON.write_text(json.dumps({"note": "Pointers still to be fixed, by chapter pass. Each entry is a place on the page that the prose has to name instead.", "allowed": allowed}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("wrote %d entries to %s" % (len(allowed), KNOWN_JSON.name))
    raise SystemExit(0)

problems = [(s, p, a) for s, p, a in found if "%s|%s" % (s, p) not in known]
debt = len(found) - len(problems)
print("check-position: %d pointers, %d scheduled, %d to fix now" % (len(found), debt, len(problems)))
for slug, phrase, around in problems[:12]:
    print("  %s  %s  ...%s..." % (slug, phrase, around))
raise SystemExit(1 if problems else 0)
