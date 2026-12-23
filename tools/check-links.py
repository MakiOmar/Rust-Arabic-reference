#!/usr/bin/env python3
"""Fails on a broken internal link or a fragment that points at nothing.

Reads every built page, resolves each internal href against the file system, and
checks that a #fragment exists as an id on the page it points to. Also compares
the numbers the site prints with what is actually on disk.

Exit code 1 means at least one link, anchor or count disagrees with the site.
"""
import pathlib
import re
import sys
import json

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from site_pages import pages as site_pages  # noqa: E402


# A check that finds nothing to check has not passed. This runs on an unzipped
# copy, a half-copied tree or a renamed folder, and an empty glob looks exactly
# like a clean result, so say so and fail instead of printing "clean".
def _require_input(items, label):
    items = list(items)
    if not items:
        print("%s: found no input to check; refusing to report clean" % label)
        raise SystemExit(2)
    return items

HREF = re.compile(r'(?:href|src)="([^"]+)"')
ID = re.compile(r'\bid="([^"]+)"')


def main():
    ids = {}
    for rel in site_pages(ROOT):
        text = (ROOT / rel).read_text(encoding="utf-8")
        ids[rel] = set(ID.findall(text))

    problems = []
    for rel in site_pages(ROOT):
        page = ROOT / rel
        text = page.read_text(encoding="utf-8")
        for href in HREF.findall(text):
            if href.startswith(("http://", "https://", "mailto:", "tel:", "data:")):
                continue
            if href.startswith("#"):
                target, frag = rel, href[1:]
            else:
                path, _, frag = href.partition("#")
                target = str((page.parent / path).resolve().relative_to(ROOT))
            if not (ROOT / target).exists():
                problems.append((rel, href, "no such file: " + target))
                continue
            if frag and frag not in ids.get(target, set()):
                problems.append((rel, href, "no such anchor in " + target))

    # the numbers the site prints must match the disk
    chapters = len(_require_input((ROOT / "chapters").glob("*.html"), 'check-links'))
    errors = len([p for p in (ROOT / "errors").glob("*.html") if p.name != "index.html"])
    index = (ROOT / "index.html").read_text(encoding="utf-8")
    m = re.search(r"([0-9]+) فصلًا", index)
    if not m or int(m.group(1)) != chapters:
        problems.append(("index.html", "count", "says %s chapters, disk has %d" % (m.group(1) if m else "?", chapters)))

    m = re.search(r'card__kicker">([0-9]+) خطأً', index)
    if not m or int(m.group(1)) != errors:
        problems.append(("index.html", "count", "says %s error pages, disk has %d" % (m.group(1) if m else "?", errors)))

    ex_page = (ROOT / "exercises.html").read_text(encoding="utf-8")
    m = re.search(r"العدد: ([0-9]+) تمرينًا", ex_page)
    # Count by the sample's own path, not by the header text: the header shows
    # the file name alone now, so a reader is not handed a repository path.
    on_page = len(re.findall(r'data-sample="exercises/', ex_page))
    if not m or int(m.group(1)) != on_page:
        problems.append(("exercises.html", "count", "says %s exercises, page shows %d" % (m.group(1) if m else "?", on_page)))

    search = json.loads((ROOT / "assets" / "search-index.json").read_text(encoding="utf-8"))
    entries = search if isinstance(search, list) else search.get("entries", [])
    if len(entries) == 0:
        problems.append(("search-index.json", "count", "empty index"))
    indexed_pages = {e.get("p") for e in entries}
    for rel in site_pages(ROOT):
        if rel not in indexed_pages:
            problems.append(("search-index.json", rel, "page missing from the index"))

    if problems:
        print("link check: %d problem(s)" % len(problems))
        for rel, href, why in problems[:40]:
            print("  %-32s %-28s %s" % (rel, href[:28], why))
        return 1
    print("link check: clean (%d pages, %d chapters, %d error pages, %d search entries)"
          % (len(site_pages(ROOT)), chapters, errors, len(entries)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
