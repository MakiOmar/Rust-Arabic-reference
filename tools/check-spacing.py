#!/usr/bin/env python3
"""Fails when Arabic text touches a Latin word or an inline element with no space.

The browser lays an Arabic conjunction and a following Latin word as one visual
run: «و<code>for</code>» renders as «forg», because the isolated و beside the
Latin word reads like a Latin letter. The same happens in the other direction
with an Arabic ending glued to an English term.

Scans the prose of every built page and reports, for each hit, the page and the
offending text. Exit code 1 means at least one page has the defect.
"""
import pathlib
import re
import sys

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
AR = "\u0621-\u064A"
INLINE = "code|b|strong|em|bdi|i"

STRIP = [
    re.compile(r"<pre\b.*?</pre>", re.S | re.I),
    re.compile(r"<script\b.*?</script>", re.S | re.I),
    re.compile(r"<style\b.*?</style>", re.S | re.I),
    re.compile(r"<svg\b.*?</svg>", re.S | re.I),
    re.compile(r"<!--.*?-->", re.S),
]

LAT = r"(?:</(?:code|b|strong|em|bdi)>|[A-Za-z0-9_!\]\)])"
CHECKS = [
    # a lone waw between two Latin runs reads as a Latin "g"
    ("waw between two Latin runs", re.compile(LAT + r"\s*و\s*(?=<(?:code|b|strong|em|bdi)\b|[A-Za-z])")),
    # a sentence that opens with a standalone waw before a Latin term: «. و Rust»
    ("waw opens a sentence before a Latin run",
     re.compile(r"(?:^|(?<=[.؟!])|(?<=\n))\s*و\s+(?=<(?:code|b|strong|em|bdi)\b|[A-Za-z])", re.M)),
    ("Arabic letter touches an inline element", re.compile(r"[%s]<(?:%s)\b" % (AR, INLINE))),
    ("inline element touches an Arabic letter", re.compile(r"</(?:%s)>[%s]" % (INLINE, AR))),
    ("Arabic letter touches a Latin word", re.compile(r"[%s][A-Za-z]" % AR)),
    ("Latin letter touches an Arabic letter", re.compile(r"[A-Za-z][%s]" % AR)),
]


def quoted(text):
    """Spans inside «» are examples, quoted on purpose."""
    spans, start = [], None
    for i, ch in enumerate(text):
        if ch == "«":
            start = i
        elif ch == "»" and start is not None:
            spans.append((start, i))
            start = None
    return spans


def pages():
    return [ROOT / rel for rel in site_pages(ROOT)]


def main():
    problems = []
    _require_input(pages(), 'check-spacing')
    for page in pages():
        raw = page.read_text(encoding="utf-8")
        # the whole document: header, footer and prose alike, because the footer
        # carries the same sentence on every page
        text = raw
        for rx in STRIP:
            text = rx.sub(" ", text)
        # the title tag is the browser tab, the search result and the link preview
        for tag in re.finditer(r"<title>(.*?)</title>", raw, re.S):
            content = tag.group(1)
            for label, rx in CHECKS:
                for hit in rx.finditer(content):
                    problems.append((page.relative_to(ROOT), "title: " + label,
                                     content[max(0, hit.start() - 30):hit.end() + 30]))
        # meta descriptions are what a search result or a link preview shows
        for tag in re.finditer(r'<meta[^>]+(?:name="description"|property="og:description")[^>]*content="([^"]*)"', raw):
            content = tag.group(1)
            for label, rx in CHECKS:
                for hit in rx.finditer(content):
                    problems.append((page.relative_to(ROOT), "meta: " + label,
                                     content[max(0, hit.start() - 30):hit.end() + 30]))
        spans = quoted(text)
        for label, rx in CHECKS:
            for hit in rx.finditer(text):
                if any(a <= hit.start() <= b for a, b in spans):
                    continue
                around = re.sub(r"\s+", " ", text[max(0, hit.start() - 40):hit.end() + 40])
                problems.append((page.relative_to(ROOT), label, around))
    if problems:
        print("spacing check: %d problem(s)" % len(problems))
        for rel, label, around in problems[:40]:
            print("  %s  %s  ...%s..." % (rel, label, around))
        return 1
    print("spacing check: clean (%d pages)" % len(pages()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
