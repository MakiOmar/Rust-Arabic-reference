#!/usr/bin/env python3
"""Fails when a page uses a tool's name before any page has explained it.

A beginner meets `rustup`, `cargo`, `curl` and the linker as bare words. The
cold read of the intro found four of them used before they were introduced, and
that failure is invisible to every other check: the page renders, the code runs,
and only the reader stops.

The manifest records, for each term, the chapter that first explains it. The
guard reads the built pages in reading order and fails when a term shows up on
an earlier page, or when the page named in the manifest does not actually
contain it (a manifest that points at the wrong page would otherwise pass).

Exit 1 means a term runs ahead of its explanation. Exit 2 means the check found
no pages to read, which is not a pass.
"""
import html
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "tools" / "terms-manifest.json"
EYEBROW = re.compile(r'class="eyebrow">الفصل\s+(\d+)')


def _require_input(items, label):
    items = list(items)
    if not items:
        print("%s: found no input to check; refusing to report clean" % label)
        raise SystemExit(2)
    return items


def reading_order():
    """Landing page first, then chapters in the order their eyebrow prints."""
    out = []
    index = ROOT / "index.html"
    if index.exists():
        out.append(("index", index))
    chapters = _require_input((ROOT / "chapters").glob("*.html"), "check-terms")
    numbered = []
    for page in chapters:
        m = EYEBROW.search(page.read_text(encoding="utf-8"))
        if m:
            numbered.append((int(m.group(1)), page.stem, page))
    numbered.sort()
    out += [(slug, page) for _, slug, page in numbered]
    return out


def text_of(path):
    raw = path.read_text(encoding="utf-8")
    raw = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", raw)
    raw = re.sub(r"<[^>]+>", " ", raw)
    return re.sub(r"\s+", " ", html.unescape(raw))


ORDER = reading_order()
TEXT = {slug: text_of(page) for slug, page in ORDER}
POS = {slug: i for i, (slug, _) in enumerate(ORDER)}

terms = json.loads(MANIFEST.read_text(encoding="utf-8"))["terms"]
failures = []
exempt = 0
for entry in terms:
    term, declared = entry["term"], entry["explained_in"]
    pattern = re.compile(entry["pattern"])
    if declared not in TEXT:
        failures.append("%s: manifest names chapter %r, which is not published" % (term, declared))
        continue
    if not pattern.search(TEXT[declared]):
        failures.append("%s: manifest says %s explains it, but that page never says it"
                        % (term, declared))
        continue
    early = []
    for slug, _ in ORDER:
        if POS[slug] >= POS[declared] or not pattern.search(TEXT[slug]):
            continue
        # The landing page names chapters, and a chapter's name is the tool it
        # teaches, so the term is unavoidable there. That is a signpost, not a
        # lesson, and it is declared as such per term rather than skipped
        # quietly; the count is printed on every run.
        if slug == "index" and entry.get("landing_ok"):
            exempt += 1
            continue
        early.append(slug)
    if early:
        failures.append("%s: used on %s before %s explains it"
                        % (term, ", ".join(early), declared))

print("%d terms declared, %d pages read, %d landing-page signposts allowed"
      % (len(terms), len(ORDER), exempt))
if failures:
    for line in failures:
        print("  " + line)
    raise SystemExit(1)
print("every declared term is explained before its first use")
