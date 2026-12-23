#!/usr/bin/env python3
"""Fails when a chapter's sample uses something a later chapter introduces.

The site promises a beginner order: no chapter may use an idea an earlier
chapter has not taught. A snippet that leaks a later construct breaks that
promise quietly, because the page still compiles and still prints the right
thing; only the reader is lost.

Chapter order comes from the page list. Each sample is attributed to the page
that shows it, so the check follows what the reader actually meets, not the
number in the file name.

Some constructs cannot be recognised mechanically (an underscore binding that
looks like a discard, a field carrying a lifetime). Those are listed in REVIEW
with the chapter that must be checked by eye, and the count is printed so the
list cannot be forgotten.

Exit code 1 means at least one sample runs ahead of its chapter.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT.parent / "_src"
sys.path.insert(0, str(ROOT / "tools"))

MAP_JSON = ROOT / "tools" / "prereqs-map.json"
EYEBROW = re.compile(r'class="eyebrow">الفصل\s+(\d+)')


def chapter_order():
    """Chapter order as the built pages state it, so the guard runs from a zip.

    Every chapter page prints its own number in the eyebrow, which is generated
    from the page list at build time; sorting by it gives the reading order
    without needing the source tree.
    """
    order = []
    for page in sorted((ROOT / "chapters").glob("*.html")):
        m = EYEBROW.search(page.read_text(encoding="utf-8"))
        if m:
            order.append((int(m.group(1)), page.stem))
    order.sort()
    return [slug for _, slug in order]


SLUGS = chapter_order()

# construct -> (regex, slug of the chapter that introduces it)
CONSTRUCTS = [
    ("a loop or a branch", r"\b(loop|while|for)\b|\bif\b", "control-flow"),
    ("a struct definition", r"(?m)^\s*struct\s+\w+", "structs"),
    ("an impl block", r"(?m)^\s*impl\b", "structs"),
    ("a method taking self", r"fn\s+\w+\s*\(\s*&(?:mut\s+)?self", "structs"),
    ("an enum definition", r"(?m)^\s*enum\s+\w+", "enums"),
    ("a match expression", r"\bmatch\b", "enums"),
    ("Option", r"\bOption<", "enums"),
    ("a module", r"(?m)^\s*mod\s+\w+", "modules"),
    ("pub", r"\bpub\b", "modules"),
    ("Vec", r"\bVec<|vec!\[", "collections"),
    ("HashMap", r"\bHashMap\b", "collections"),
    ("Result or the ? operator", r"\bResult<|\?\s*;", "error-handling"),
    ("panic, unwrap or expect", r"\b(panic!|unwrap\(\)|expect\()", "guessing-game"),
    ("a generic parameter", r"fn\s+\w+\s*<|\bstruct\s+\w+\s*<", "generics"),
    ("a trait definition", r"(?m)^\s*trait\s+\w+", "traits"),
    ("an impl for a type", r"(?m)^\s*impl\b.*\bfor\b", "traits"),
    ("a lifetime annotation", r"&'[a-z]\b|\bstruct\s+\w+<'\w+", "lifetimes"),
    ("a closure", r"\.(map|filter|map_err|and_then|unwrap_or_else)\(\s*\|", "iterators"),
    ("an iterator chain", r"\.(map|filter|collect|fold)\(", "iterators"),
    ("Box", r"\bBox<", "smart-pointers"),
    ("Rc or RefCell", r"\b(Rc|RefCell)<", "smart-pointers"),
    ("Drop", r"\bDrop\b", "smart-pointers"),
    ("a thread, Arc, Mutex or channel", r"\b(thread::|Arc<|Mutex<|mpsc::)", "concurrency"),
    ("macro_rules", r"\bmacro_rules!", "macros"),
    ("dyn or a trait object", r"\bdyn\s+\w+", "oop"),
    ("async or await", r"\b(async|await)\b", "async"),
    ("unsafe or a raw pointer", r"^\s*unsafe\b|\*const\s+\w|\*mut\s+\w", "unsafe"),
]

# Constructs no regex can judge; each line is checked by reading the sample.
REVIEW = [
    ("an underscore binding that only silences a warning, not a discard", "ownership"),
    ("a field whose type carries a lifetime", "structs"),
]

CODE = re.compile(r"\{\{CODE:(?:chapters|errors)/([a-z0-9-]+)\.rs")
ERRTEXT = re.compile(r"\{\{ERRTEXT:([a-z0-9-]+)\}\}")


def samples_by_chapter():
    """sample stem -> the chapter page that shows it."""
    if not SRC.exists():
        data = json.loads(MAP_JSON.read_text(encoding="utf-8"))
        return data["samples"]
    out = {}
    for path in sorted(SRC.glob("*.body.html")):
        slug = path.name[:-len(".body.html")]
        if slug not in SLUGS:
            continue
        text = path.read_text(encoding="utf-8")
        for stem in CODE.findall(text) + ERRTEXT.findall(text):
            if stem not in out or SLUGS.index(slug) < SLUGS.index(out[stem]):
                out[stem] = slug
    return out


def strip_comments(src):
    """Prose in a comment is not a construct: «for the compiler» is not a loop."""
    src = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
    return re.sub(r"//[^\n]*", "", src)


def main():
    owner = samples_by_chapter()
    problems = []
    for stem, slug in sorted(owner.items()):
        for folder in ("chapters", "errors"):
            path = ROOT / "code" / folder / (stem + ".rs")
            if path.exists():
                break
        else:
            continue
        src = strip_comments(path.read_text(encoding="utf-8"))
        here = SLUGS.index(slug)
        for name, pattern, taught in CONSTRUCTS:
            if taught not in SLUGS:
                continue
            if re.search(pattern, src) and here < SLUGS.index(taught):
                problems.append((str(path.relative_to(ROOT)), slug, name, taught))

    if problems:
        print("samples that run ahead of their chapter:")
        for path, slug, name, taught in problems:
            print("  %-38s shown in %-16s uses %-34s taught in %s" % (path, slug, name, taught))
        print("\n%d problem(s) across %d sample(s)." % (len(problems), len({p[0] for p in problems})))
        print("%d construct(s) need review by eye: %s"
              % (len(REVIEW), ", ".join("%s (%s)" % (r, c) for r, c in REVIEW)))
        return 1
    print("check-prereqs: %d samples, none uses a construct before its chapter." % len(owner))
    print("check-prereqs: %d construct(s) need review by eye: %s"
          % (len(REVIEW), ", ".join("%s (%s)" % (r, c) for r, c in REVIEW)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
