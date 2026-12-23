#!/usr/bin/env python3
"""Fails when a page states a verification date that is not the captured one.

Every page carries the verification date twice: in the homepage stats line and
in the footer of the shell. Both must come from _build/stamp.txt, which
tools/verify-samples.sh writes. A hand-typed date once survived a
re-verification and left the homepage claiming one date while every footer
claimed another, on the same site.

This check reads the stamp, works out the date string independently, and
requires every Arabic date on every built page to be that string. A page with no
date at all fails too, because the footer is part of the shell.

Exit code 1 means at least one page disagrees with the stamp.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
BUILD = ROOT.parent / "_build"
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

MONTHS = [
    "يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو",
    "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر",
]
DATE = re.compile(r"(\d{1,2}) (%s) (\d{4})" % "|".join(MONTHS))


def expected():
    """The verification date the stamp implies, as the pages should print it."""
    for line in (BUILD / "stamp.txt").read_text(encoding="utf-8").splitlines():
        if line.startswith("captured "):
            raw = line.split(" ", 1)[1].strip()
            year, month, day = int(raw[0:4]), int(raw[5:7]), int(raw[8:10])
            return "%d %s %d" % (day, MONTHS[month - 1], year)
    raise SystemExit("check-dates: no 'captured' line in %s" % (BUILD / "stamp.txt"))


def main():
    if not (BUILD / "stamp.txt").exists():
        shipped = ROOT / "tools" / "stamp.txt"
        if not shipped.exists():
            print("check-dates: no stamp beside this copy (%s); cannot check" % BUILD)
            return 2
        globals()["BUILD"] = shipped.parent

    want = expected()
    problems = []
    seen = 0
    pages = [ROOT / rel for rel in site_pages(ROOT)]
    _require_input(pages, 'check-dates')
    for page in pages:
        text = page.read_text(encoding="utf-8")
        found = DATE.findall(text)
        if not found:
            problems.append((page.relative_to(ROOT), "no verification date at all"))
            continue
        for day, month, year in found:
            seen += 1
            got = "%s %s %s" % (day, month, year)
            if got != want:
                problems.append((page.relative_to(ROOT), "says %s, stamp says %s" % (got, want)))

    if problems:
        print("pages that disagree with the verification stamp (%s):" % want)
        for page, why in problems:
            print("  %-40s %s" % (page, why))
        print("\n%d problem(s)." % len(problems))
        return 1
    print("check-dates: %d pages, %d dates, all %s." % (len(pages), seen, want))
    return 0


if __name__ == "__main__":
    sys.exit(main())
