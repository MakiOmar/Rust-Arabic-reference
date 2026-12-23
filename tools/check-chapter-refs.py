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

The same rule covers section numbers. Their prose points at a section as
«في الدرس الخامس», and after ownership was split in two, sixteen of those
pointed at the wrong section. Prose must say {{SEC:anchor}} (a digit) or
{{SECW:anchor}} (the word), and the build reads the number from the section's
position in the page it is written in. A {{SEC}} or {{SECW}} naming a section
that is not on the same page fails too, so a token cannot quietly resolve to
nothing.

From an unzipped copy there are no sources to scan, so the check runs on the
built pages instead: every in-page number link must show the number of the
heading it points at.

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
SECTION_LITERAL = re.compile(r"الدرس\s+(?:%s|\d+)(?![\u0621-\u064A])" % WORDS)
# The build numbers every h2 from its position and drops whatever digit was typed
# there, so a typed digit is invisible until the order changes. Flag it in source.
H2_NUM = re.compile(r'<h2 id="[^"]+">\s*\d+\s*\.')
SEC_TOKEN = re.compile(r"\{\{(SECW?):([a-z0-9-]+)\}\}")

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


def check_built_refs(problems):
    """From a zip: every in-page number link must show its target's number."""
    n = 0
    for page in sorted((ROOT / "chapters").glob("*.html")):
        text = page.read_text(encoding="utf-8")
        numbers = {}
        for i, m in enumerate(re.finditer(r'<h2 id="([^"]+)"', text)):
            numbers[m.group(1)] = i + 1
        for m in re.finditer(r'<a href="#([a-z0-9-]+)">([^<]{1,24})</a>', text):
            anchor, shown = m.group(1), m.group(2).strip()
            if anchor not in numbers:
                continue
            n += 1
            want = str(numbers[anchor])
            if shown != want and shown not in ORDINALS:
                problems.append((page.name, 0, shown, "link to #%s should show %s" % (anchor, want)))
            elif shown in ORDINALS and ORDINALS.index(shown) != numbers[anchor]:
                problems.append((page.name, 0, shown, "word link to #%s should be %s"
                                 % (anchor, ORDINALS[numbers[anchor]])))
    return n


def main():
    if not SRC.is_dir():
        problems = []
        checked = check_built_refs(problems)
        if problems:
            print("built pages whose section links disagree with their headings:")
            for name, line, token, why in problems:
                print("  %-28s %s" % (name, why))
            print("\n%d problem(s) in %d link(s)." % (len(problems), checked))
            return 1
        print("check-chapter-refs: no source tree beside this copy; checked %d in-page "
              "section links in the built pages against their headings." % checked)
        return 0
    problems = []
    sources = sorted(SRC.glob("*.body.html"))
    for path in sources:
        extra = (KICKER,) if path.name == "index.body.html" else ()
        source = path.read_text(encoding="utf-8")
        for line, token, around in hits(plain(source), extra + (SECTION_LITERAL, H2_NUM)):
            problems.append((path.name, line, token, around))
        # a token must name a section on its own page
        ids = set(re.findall(r'<h2 id="([^"]+)"', source))
        for m in SEC_TOKEN.finditer(source):
            if m.group(2) not in ids:
                line = source.count("\n", 0, m.start()) + 1
                problems.append((path.name, line, m.group(0),
                                 "names a section this page does not have"))

    # The page list carries the titles and descriptions the build renders, so a
    # number typed there drifts the same way a number typed in a fragment does.
    pages_text = PAGES_PY.read_text(encoding="utf-8")
    for line, token, around in hits(pages_text):
        problems.append((PAGES_PY.name, line, token, around))

    if problems:
        print("numbers typed instead of resolved (chapters: {{REF:slug}}, {{REFN:slug}}; "
              "sections: {{SEC:anchor}}, {{SECW:anchor}}):")
        for name, line, token, around in problems:
            print("  %s:%d  %s" % (name, line, token))
            print("      %s" % around)
        print("\n%d literal reference(s) in %d source file(s)." % (len(problems), len({p[0] for p in problems})))
        return 1
    print("check-chapter-refs: %d source files, no typed chapter or section numbers, "
          "every section token resolves on its own page." % (len(sources) + 1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
