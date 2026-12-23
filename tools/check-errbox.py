#!/usr/bin/env python3
"""Fails when a compiler-error demo's heading names something its code does not.

A demo block prints a captured compiler message under a heading the writer typed.
The two can drift: the ownership chapter headed a block «borrow of moved value:
`s1`» while the captured output underneath was about `s`, so the reader was told
one thing and shown another. The compiler output cannot be edited to match a
heading, so the heading is what this check holds to the code that produced it.

For every <div class="errbox"> block it reads the names in backticks from the
heading and requires each one to appear in the sample behind {{ERRTEXT:key}}.
Error pages are checked the same way: names in the page's <h1> must appear in
the bad sample the page shows.

Exit code 1 means at least one heading names something its own code lacks.
"""
import html
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT.parent / "_src"
CODE = ROOT / "code" / "errors"

# Blocks whose heading legitimately names something that is not in the code,
# keyed by "file:sample" with the reason. Keep this short and say why: the count
# is printed on every run so an exemption cannot hide.
EXEMPT = {}

ERRLINE = re.compile(r'<div class="errbox">(.*?)\n</div>', re.S)
HEAD = re.compile(r'<div class="head">(.*?)</div>', re.S)
ERRTEXT = re.compile(r"\{\{ERRTEXT:([a-z0-9-]+)\}\}")
CODE_TOKEN = re.compile(r"\{\{CODE:errors/([a-z0-9-]+)\.rs")
H1 = re.compile(r"<h1>(.*?)</h1>", re.S)


def names(text):
    """The identifiers a heading names, one per backticked span."""
    out = []
    for span in re.findall(r"`([^`]+)`", html.unescape(text)):
        for part in span.split(": "):
            part = part.strip()
            if part:
                out.append(part)
    return out


def source_for(stem):
    """The sample behind a demo: compiler errors live in code/errors, panics in
    code/panics."""
    for folder in (CODE, ROOT / "code" / "panics"):
        path = folder / (stem + ".rs")
        if path.exists():
            return path.read_text(encoding="utf-8")
    return None


def check_block(label, heading, stem, problems, exempt):
    code = source_for(stem)
    if code is None:
        problems.append((label, stem, "no sample at code/errors/%s.rs" % stem))
        return
    for name in names(heading):
        if name in code:
            continue
        key = "%s:%s" % (label, stem)
        if key in EXEMPT:
            exempt.add(key)
            continue
        problems.append((label, stem, "heading names `%s`, code does not" % name))


def main():
    problems = []
    exempt = set()
    blocks = 0

    for path in sorted(SRC.glob("*.body.html")):
        text = path.read_text(encoding="utf-8")
        for block in ERRLINE.findall(text):
            head = HEAD.search(block)
            keys = ERRTEXT.findall(block)
            if not head or not keys:
                continue
            blocks += 1
            for key in keys:
                check_block(path.name, head.group(1), key, problems, exempt)
        if path.name.startswith("err-"):
            h1 = H1.search(text)
            keys = CODE_TOKEN.findall(text)
            if h1 and keys:
                blocks += 1
                check_block(path.name, h1.group(1), keys[0], problems, exempt)

    if problems:
        print("headings that name something their own sample lacks:")
        for label, stem, why in problems:
            print("  %-26s %-28s %s" % (label, stem, why))
        print("\n%d problem(s) in %d demo block(s)." % (len(problems), blocks))
        return 1
    print("check-errbox: %d demo blocks, headings match their code, %d exempt."
          % (blocks, len(exempt)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
