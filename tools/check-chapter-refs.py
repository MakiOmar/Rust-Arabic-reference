#!/usr/bin/env python3
"""Fails when a page types a chapter number instead of resolving it at build time.

Chapter numbers have drifted twice: the site numbers its chapters 00-27, the
Book numbers them 1-20, and a number typed into prose silently points at the
wrong page when a chapter is inserted or reordered. The fix is structural, so
the guard is too: prose must say {{REF:slug}} or {{REFN:slug}} and let the build
read the real number from the page list.

This check scans the page sources (the fragments the build renders, plus the
title and description strings in the page list) for a literal «الفصل» followed
by a digit or an ordinal word. Relative forms - «هذا الفصل», «الفصل القادم»,
«الفصل السابق», «الفصل الماضي», «الفصل الأخير» - carry no number and pass.

Exit code 1 means at least one source file still types a number.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT.parent / "_src"
PAGES_PY = ROOT.parent / "_gen" / "pages.py"

ORDINALS = [
    "صفر", "الأول", "الثاني", "الثالث", "الرابع", "الخامس", "السادس", "السابع",
    "الثامن", "التاسع", "العاشر", "الحادي عشر", "الثاني عشر", "الثالث عشر",
    "الرابع عشر", "الخامس عشر", "السادس عشر", "السابع عشر", "الثامن عشر",
    "التاسع عشر", "العشرون", "الحادي والعشرون", "الثاني والعشرون",
    "الثالث والعشرون", "الرابع والعشرون", "الخامس والعشرون", "السادس والعشرون",
    "السابع والعشرون", "الثامن والعشرون", "التاسع والعشرون", "الثلاثون",
]
WORDS = "|".join(sorted(ORDINALS, key=len, reverse=True))
LITERAL = re.compile(r"الفصل\s+(?:%s|\d+)(?![\u0621-\u064A])" % WORDS)
# The homepage grid numbers its own cards. Those numbers are generated from the
# page list now, so a digit typed back into a card kicker is the same defect.
KICKER = re.compile(r'card__kicker">\s*\d')

STRIP = [
    re.compile(r"<pre\b.*?</pre>", re.S | re.I),
    re.compile(r"<code\b.*?</code>", re.S | re.I),
    re.compile(r"<!--.*?-->", re.S),
]


def plain(text):
    for rx in STRIP:
        text = rx.sub(lambda m: "\n" * m.group(0).count("\n"), text)
    return text


def hits(text, extra=()):
    for rx in (LITERAL,) + tuple(extra):
        for match in rx.finditer(text):
            line = text.count("\n", 0, match.start()) + 1
            around = re.sub(r"\s+", " ", text[max(0, match.start() - 50):match.end() + 40])
            yield line, match.group(0), around.strip()


def _old_hits(text):
    for match in LITERAL.finditer(text):
        line = text.count("\n", 0, match.start()) + 1
        around = re.sub(r"\s+", " ", text[max(0, match.start() - 50):match.end() + 40])
        yield line, match.group(0), around.strip()


def main():
    if not SRC.is_dir():
        print("check-chapter-refs: no source tree beside this copy (%s); cannot check" % SRC)
        return 2
    problems = []
    sources = sorted(SRC.glob("*.body.html"))
    for path in sources:
        extra = (KICKER,) if path.name == "index.body.html" else ()
        for line, token, around in hits(plain(path.read_text(encoding="utf-8")), extra):
            problems.append((path.name, line, token, around))

    # The page list carries the titles and descriptions the build renders, so a
    # number typed there drifts the same way a number typed in a fragment does.
    pages_text = PAGES_PY.read_text(encoding="utf-8")
    for line, token, around in hits(pages_text):
        problems.append((PAGES_PY.name, line, token, around))

    if problems:
        print("chapter numbers typed instead of resolved (use {{REF:slug}} or {{REFN:slug}}):")
        for name, line, token, around in problems:
            print("  %s:%d  %s" % (name, line, token))
            print("      %s" % around)
        print("\n%d literal reference(s) in %d source file(s)." % (len(problems), len({p[0] for p in problems})))
        return 1
    print("check-chapter-refs: %d source files, no typed chapter numbers." % (len(sources) + 1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
