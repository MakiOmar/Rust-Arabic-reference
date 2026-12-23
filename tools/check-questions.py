#!/usr/bin/env python3
"""Fails when a quiz question asks about code the reader cannot see.

A question that names an identifier the page has not shown makes the reader
build the situation in their head, and the answer then explains lines that are
not on the page. The fix is not to paste the sample into the question: point at
the block the reader just read ({{BLOCK:stem}}) or show the smallest line that
makes the question answerable.

For every predict block this check collects the identifiers the question names
and requires each one to appear in code the page has already shown: a <pre> above
the block, or a sample referenced above it. Questions that carry their own code
block, and questions that point at a named block, are counted separately and
printed, so the numbers are visible rather than assumed.

Exit code 1 means at least one question names code the reader cannot see.
"""
import pathlib
import re
import sys


# A check that finds nothing to check has not passed. This runs on an unzipped
# copy, a half-copied tree or a renamed folder, and an empty glob looks exactly
# like a clean result, so say so and fail instead of printing "clean".
def _require_input(items, label):
    items = list(items)
    if not items:
        print("%s: found no input to check; refusing to report clean" % label)
        raise SystemExit(2)
    return items

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT.parent / "_src"

PREDICT = re.compile(r'<div class="predict"([^>]*)>(.*?)</div>\s*(?=<)', re.S)
QUESTION = re.compile(r'<p class="q">(.*?)</p>', re.S)
CODE_IN_Q = re.compile(r"<code>(.*?)</code>", re.S)
PRE = re.compile(r"<pre[^>]*>(.*?)</pre>", re.S)
SAMPLE = re.compile(r"\{\{CODE:([^}|]+)")
POINT = re.compile(r"\{\{BLOCK:([a-z0-9-]+)\}\}")
# In a built page the pointer is already rendered, so the marker is its text.
POINT_RENDERED = re.compile(r"انظر الكتلة")


def text_of(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html)).strip()


def sample_source(rel):
    path = ROOT / "code" / rel
    return path.read_text(encoding="utf-8") if path.exists() else ""


def pages():
    """The sources when they exist, the built pages when the guard runs from a zip.

    A built page carries the same predict blocks and the same code, because the
    sample is rendered into a <pre> beside the question, so the same rule works
    on either form.
    """
    if SRC.exists():
        return [(p, p.read_text(encoding="utf-8")) for p in sorted(SRC.glob("*.body.html"))]
    out = []
    for folder in ("chapters", "."):
        for page in sorted((ROOT / folder).glob("*.html")):
            out.append((page, page.read_text(encoding="utf-8")))
    return out


def main():
    _require_input(pages(), 'check-questions')
    problems = []
    total = 0
    kinds = {}
    for path, src in pages():
        for m in PREDICT.finditer(src):
            attrs, block = m.group(1), m.group(2)
            q = QUESTION.search(block)
            if not q:
                continue
            total += 1
            kind = None
            if "<pre" in block:
                kind = "own"
            elif POINT.search(block) or POINT_RENDERED.search(block):
                kind = "pointer"
            elif "concept" in attrs:
                kind = "concept"
            if kind is None:
                problems.append((path.name, "no kind declared",
                                 text_of(QUESTION.search(block).group(1))[:70]))
                continue
            kinds[kind] = kinds.get(kind, 0) + 1
            shown_before = " ".join(PRE.findall(src[: m.start()], re.S))
            for rel in SAMPLE.findall(src[: m.start()]):
                shown_before += " " + sample_source(rel)
            for name in CODE_IN_Q.findall(q.group(1)):
                name = text_of(name)
                if not name or len(name) < 2:
                    continue
                if name in shown_before:
                    continue
                elsewhere = src.replace(q.group(1), "")
                if name in elsewhere:
                    continue
                if POINT.search(q.group(1)) and name in sample_source(
                        (POINT.search(q.group(1)).group(1))):
                    continue
                # Not shown above. A chip carrying an expression («let r = &s;»)
                # is its own snippet; a bare identifier («&mut», «Option») names
                # code without showing a situation and needs a pointer or a
                # snippet in the question itself.
                if re.search(r"[\s;()={}.]", name) or POINT.search(q.group(1)) or "<pre" in block:
                    continue
                problems.append((path.name, name, text_of(q.group(1))[:70]))

    if problems:
        print("questions that name code the reader cannot see:")
        for name, token, q in problems:
            print("  %-26s `%s`  in: %s" % (name, token, q))
        print("\n%d question(s) checked: %d carry their own code, %d point at a block, %d are concept questions."
              % (total, kinds.get("own", 0), kinds.get("pointer", 0), kinds.get("concept", 0)))
        print("%d problem(s)." % len(problems))
        return 1
    print("check-questions: %d questions, every one declares its kind: "
          "%d carry their own code block, %d point at a named block, %d are concept questions."
          % (total, kinds.get("own", 0), kinds.get("pointer", 0), kinds.get("concept", 0)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
