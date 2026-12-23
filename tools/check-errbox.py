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

It also holds the box's own furniture: every error block must carry the
output wrapper (a <div class="out rust"> around the captured text) and the
stamp line under it. A port or an edit that drops either one turns the compiler
message into a right-to-left paragraph with the rustc version line running into
the last sentence, which is exactly what happened once: the check below only
looked at headings, so the loss passed. And a capture older than the sample it
came from shows output the code no longer produces, so that fails too.

Exit code 1 means at least one heading names something its own code lacks, a box
lost its wrapper or stamp, or a capture is stale.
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
WRAPPED = re.compile(r'<div class="out rust">\s*\{\{ERRTEXT:[a-z0-9-]+\}\}\s*</div>')
STAMPED = re.compile(r'<p class="stamp">\{\{STAMP\}\}</p>')
BUILT_OUT = re.compile(r'<div class="out rust">')
BUILT_STAMP = re.compile(r'<p class="stamp">')
BUILD = ROOT.parent / "_build" / "errors"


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


def check_furniture(label, block, problems):
    """A demo box needs the output wrapper and the stamp, or it renders as prose."""
    if not WRAPPED.search(block):
        problems.append((label, "-", "error box lost its <div class=\"out rust\"> wrapper"))
    if not STAMPED.search(block):
        problems.append((label, "-", "error box lost its <p class=\"stamp\"> line"))


def check_capture(stem, problems, label):
    """A capture must be newer than the sample it was taken from."""
    src = source_for(stem)
    cap = BUILD / (stem + ".txt")
    if src is None:
        return
    if not cap.exists():
        problems.append((label, stem, "no captured output in _build/errors"))
        return
    sample = None
    for folder in (CODE, ROOT / "code" / "panics"):
        cand = folder / (stem + ".rs")
        if cand.exists():
            sample = cand
    if sample and sample.stat().st_mtime > cap.stat().st_mtime + 1:
        problems.append((label, stem, "capture is older than its sample: re-run verify-samples.sh"))


def plain(text):
    """Reader-visible text of a rendered block: no tags, entities resolved."""
    text = html.unescape(re.sub(r"<[^>]+>", "", text))
    return re.sub(r"\s+", " ", text).strip()


def manifest():
    """The shipped copy's record of every captured output: stem -> normalised text.

    _build does not ship, so without this the guard could only ever say "built
    pages only" from a zip - which is a skip, not a check.
    """
    path = ROOT / "tools" / "errtext-manifest.json"
    if not path.exists():
        return None
    import json
    return json.loads(path.read_text(encoding="utf-8"))


def captures():
    """Every captured output as the reader sees it, keyed by sample stem."""
    man = manifest()
    if man is not None and not BUILD.is_dir():
        return man
    out = {}
    for path in BUILD.glob("*.txt"):
        txt = re.sub(r"\S*code/[^\s:]+\.rs", "src/main.rs", path.read_text(encoding="utf-8"))
        out[path.stem] = re.sub(r"\s+", " ", txt).strip()
    if not out and man is not None:
        return man
    return out


def check_built(problems):
    """The rendered pages are what the reader sees, so check them too."""
    pages = list((ROOT / "chapters").glob("*.html")) + list((ROOT / "errors").glob("*.html"))
    known = captures()
    by_text = {}
    for stem, text in known.items():
        # two captures can carry the same text; prefer the stem that has a sample
        if text not in by_text or source_for(stem) is not None:
            by_text[text] = stem
    n = 0
    for page in pages:
        text = page.read_text(encoding="utf-8")
        for block in ERRLINE.findall(text):
            n += 1
            if not BUILT_OUT.search(block):
                problems.append((page.name, "-", "built box has no output wrapper"))
                continue
            if not BUILT_STAMP.search(block):
                problems.append((page.name, "-", "built box has no stamp line"))
            m = re.search(r'<div class="out rust">(.*?)</div>', block, re.S)
            if not m:
                continue
            shown = plain(m.group(1))
            stem = by_text.get(shown)
            if stem is None:
                problems.append((page.name, "-", "built box shows text no captured sample produces"))
                continue
            head = HEAD.search(block)
            if head:
                # a built heading carries <bdi> around Latin terms; the names are
                # what the reader sees, not the markup
                check_block(page.name, re.sub(r"<[^>]+>", "", head.group(1)), stem, problems, set())
    return n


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
            check_furniture(path.name, block, problems)
            for key in keys:
                check_block(path.name, head.group(1), key, problems, exempt)
                check_capture(key, problems, path.name)
        if path.name.startswith("err-"):
            h1 = H1.search(text)
            keys = CODE_TOKEN.findall(text)
            if h1 and keys:
                blocks += 1
                check_block(path.name, h1.group(1), keys[0], problems, exempt)

    built = check_built(problems)
    from_zip = not SRC.is_dir()

    if problems:
        print("error boxes that do not hold up:")
        for label, stem, why in problems:
            print("  %-26s %-28s %s" % (label, stem, why))
        print("\n%d problem(s) in %d demo block(s)." % (len(problems), blocks))
        return 1
    if from_zip:
        print("check-errbox: no source tree beside this copy; checked the %d built "
              "boxes against the shipped manifest, headings match their code, "
              "wrapper and stamp on every box." % built)
    else:
        print("check-errbox: %d demo blocks in source, %d in the built pages, "
              "headings match their code, wrapper and stamp on every box, %d exempt."
              % (blocks, built, len(exempt)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
