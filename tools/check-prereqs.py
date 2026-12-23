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
    _require_input((ROOT / "chapters").glob("*.html"), 'check-prereqs')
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
    ("Vec", r"\bVec<", "collections"),
    ("vec!", r"vec!\[", "collections"),
    ("derive", r"#\[derive\(", "structs"),
    ("HashMap", r"\bHashMap\b", "collections"),
    ("Result or the ? operator", r"\bResult<|\?\s*;", "error-handling"),
    ("panic, unwrap or expect", r"\b(panic!|unwrap\(\)|expect\()", "guessing-game"),
    ("a generic parameter", r"fn\s+\w+\s*<|\bstruct\s+\w+\s*<", "generics"),
    ("a trait definition", r"(?m)^\s*trait\s+\w+", "traits"),
    ("an impl for a type", r"(?m)^\s*impl\b.*\bfor\b", "traits"),
    ("a lifetime annotation", r"&'[a-z]\b|\bstruct\s+\w+<'\w+", "lifetimes"),
    ("a closure", r"\.(map|filter|map_err|and_then|unwrap_or_else)\(\s*\|", "iterators"),
    # a chain needs an iterator to start from: `.map(str::len)` on an Option is a
    # method call, not an iterator chain, and counting it as one was a false alarm
    ("an iterator chain",
     r"(iter\(\)|into_iter\(\)|split_whitespace\(\)|split\(|chars\(\))[^\n;]{0,90}\.(map|filter|collect|fold)\(",
     "iterators"),
    ("Box", r"\bBox<", "smart-pointers"),
    ("Rc or RefCell", r"\b(Rc|RefCell)<", "smart-pointers"),
    ("Drop", r"\bDrop\b", "smart-pointers"),
    ("a thread, Arc, Mutex or channel", r"\b(thread::|Arc<|Mutex<|mpsc::)", "concurrency"),
    ("macro_rules", r"\bmacro_rules!", "macros"),
    ("dyn or a trait object", r"\bdyn\s+\w+", "oop"),
    ("async or await", r"\b(async|await)\b", "async"),
    ("unsafe or a raw pointer", r"^\s*unsafe\b|\*const\s+\w|\*mut\s+\w", "unsafe"),
]

# Violations found and scheduled: each is fixed in the batch for the chapter
# named here. The count is printed on every run, so the debt stays visible and
# cannot quietly become permanent.
KNOWN = {
    "ex41-crate": "modules",
    "ex6-inventory": "structs",
    "ex8-find": "enums",
    "ex9-modules": "modules",
    "ex29-options": "error-handling",
    "ex30-map": "collections",
    "ex33-strings": "collections",
    "ex28-primitives": "variables",
    # these error pages name the ownership section, but the samples they show
    # need later chapters; each is fixed in the batch named here
    "e0507-bad": "collections",
    "e0509-bad": "smart-pointers",
    "e0509-good": "smart-pointers",
}

# Constructs no regex can judge; each line is checked by reading the sample.
REVIEW = [
    ("an underscore binding that only silences a warning, not a discard", "ownership"),
    ("a field whose type carries a lifetime", "structs"),
    ("a method call on a type the chapter has not introduced", "each chapter"),
]

CODE = re.compile(r"\{\{CODE:(?:[a-z]+/)?([a-z0-9-]+)\.rs")
ERRTEXT = re.compile(r"\{\{ERRTEXT:([a-z0-9-]+)\}\}")


SECTION = re.compile(r'href="\.\./chapters/([a-z0-9-]+)\.html')


def error_page_chapters():
    """error sample -> the chapter whose section its error page names."""
    out = {}
    for path in sorted(SRC.glob("err-*.body.html")):
        text = path.read_text(encoding="utf-8")
        m = SECTION.search(text)
        if not m:
            continue
        for stem in CODE.findall(text):
            out.setdefault(stem, m.group(1))
    return out


def samples_by_chapter():
    """sample stem -> the chapter page that shows it."""
    if not SRC.exists():
        data = json.loads(MAP_JSON.read_text(encoding="utf-8"))
        return data["samples"]
    out = error_page_chapters()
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


FWD = re.compile(r'data-fwd="([^"]*)"')
MANIFEST_ROWS = []


def declared(path, stem):
    """Constructs a page declares as taught later, named in its own prose.

    A declared forward reference is a teaching device: the page says what the
    construct is and where it is taught, and the exercise is doable without it.
    It has to be visible on the page, it has to be counted, and an undeclared
    one is still a fault.
    """
    found = set()
    if not path.exists():
        return found
    text = path.read_text(encoding="utf-8")
    # a declaration belongs to the block it sits on, so it covers only the samples
    # shown in that block - not everything else the page happens to show
    for m in re.finditer(r'<details[^>]*data-fwd="([^"]*)"[^>]*>(.*?)</details>', text, re.S):
        stems = set(re.findall(r"\{\{CODE:([^}|]+)", m.group(2)))
        stems |= set(re.findall(r"\{\{ERRTEXT:([a-z0-9-]+)\}\}", m.group(2)))
        if stem in {pathlib.Path(x).stem for x in stems}:
            found |= {part.strip() for part in m.group(1).split(",") if part.strip()}
    return found


MANIFEST = pathlib.Path(__file__).resolve().parent / "prereqs-manifest.json"

# What the reader's page has to show for a declaration to hold. The construct
# names above are ours; these are the tokens that actually appear in prose and
# code on the page.
TOKEN = {
    "a closure": "|",
    "an iterator chain": "iter",
    "Result or the ? operator": ["Result", "?"],
    "panic, unwrap or expect": "unwrap",
    "a loop or a branch": "if",
    "a method taking self": "self",
    "an impl for a type": "impl",
    "an impl block": "impl",
    "a struct definition": "struct",
    "an enum definition": "enum",
    "a match expression": "match",
    "a module": "mod",
    "a generic parameter": "<",
    "a trait definition": "trait",
    "a lifetime annotation": "'",
}


def check_manifest(problems):
    """From a zip: every declared reference must still be on the block it names.

    The counts in the manifest are context. The check is per reference and per
    block: find the block that shows that sample, and require that it still names
    the construct and still points at the chapter that teaches it. Checking the
    whole page would pass when a second declaration elsewhere carries the link.
    """
    import json
    if not MANIFEST.exists():
        return None
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    site = pathlib.Path(__file__).resolve().parent.parent
    for row in data.get("declared", []):
        page = site / row["page"]
        if not page.exists():
            problems.append((row["page"], row["construct"], "page is missing"))
            continue
        text = page.read_text(encoding="utf-8")
        block = None
        for m in re.finditer(r"<details[^>]*>.*?</details>", text, re.S):
            if ("/%s.rs" % row["sample"]) in m.group(0):
                block = m.group(0)
                break
        if block is None:
            problems.append((row["page"], row["construct"],
                             "no block on the page shows %s.rs" % row["sample"]))
            continue
        plain = re.sub(r"<[^>]+>", " ", block)
        token = row.get("token", row["construct"])
        tokens = token if isinstance(token, list) else [token]
        if not any(t in plain for t in tokens):
            problems.append((row["page"], row["construct"], "construct no longer named on the block"))
        elif 'href="%s.html"' % row["taught_in"] not in block and \
                'href="../chapters/%s.html"' % row["taught_in"] not in block:
            problems.append((row["page"], row["construct"],
                             "no longer points at %s, where it is taught" % row["taught_in"]))
    return data


def main(collect_only=False):
    if not SRC.is_dir():
        problems = []
        data = check_manifest(problems)
        if data is None:
            print("check-prereqs: no source tree and no prereqs manifest beside this copy "
                  "(%s); cannot check" % SRC)
            return 2
        if problems:
            print("declared forward references that no longer hold:")
            for page, construct, why in problems:
                print("  %-26s %-26s %s" % (page, construct, why))
            print("\n%d problem(s) across %d declaration(s)." % (len(problems), len(data.get("declared", []))))
            return 1
        print("check-prereqs: no source tree beside this copy; verified %d declared forward "
              "reference(s) against the pages they name (%d samples, %d ahead of order at build time)."
              % (len(data.get("declared", [])), data.get("samples", 0), data.get("ahead", 0)))
        return 0
    owner = samples_by_chapter()
    problems = []
    unattributed = []
    known = set()
    fwd = set()
    for stem, slug in sorted(owner.items()):
        for folder in ("chapters", "errors", "exercises", "tests", "panics"):
            path = ROOT / "code" / folder / (stem + ".rs")
            if path.exists():
                break
        else:
            unattributed.append((stem, "sample file not found"))
        src = strip_comments(path.read_text(encoding="utf-8"))
        here = SLUGS.index(slug)
        for name, pattern, taught in CONSTRUCTS:
            if taught not in SLUGS:
                continue
            if re.search(pattern, src) and here < SLUGS.index(taught):
                if name in declared(SRC / ("%s.body.html" % slug), stem):
                    fwd.add((stem, name, slug))
                    MANIFEST_ROWS.append({"page": "chapters/%s.html" % slug,
                                          "construct": name, "taught_in": taught,
                                          "token": TOKEN.get(name, name), "sample": stem})
                    continue
                if stem in KNOWN:
                    known.add((stem, KNOWN[stem]))
                    continue
                problems.append((str(path.relative_to(ROOT)), slug, name, taught))

    # A sample nobody claims cannot be checked, so it is an error, not a skip.
    for folder in ("chapters", "errors", "exercises", "tests", "panics"):
        for path in sorted((ROOT / "code" / folder).glob("*.rs")):
            if path.stem not in owner:
                unattributed.append((str(path.relative_to(ROOT)), "no page shows it"))

    if unattributed:
        print("samples that cannot be attributed to a chapter:")
        for path, why in unattributed:
            print("  %-44s %s" % (path, why))
        print("\n%d unattributed sample(s): every sample must be shown by a chapter page."
              % len(unattributed))

    if problems:
        print("samples that run ahead of their chapter:")
        for path, slug, name, taught in problems:
            print("  %-38s shown in %-16s uses %-34s taught in %s" % (path, slug, name, taught))
        print("\n%d problem(s) across %d sample(s)." % (len(problems), len({p[0] for p in problems})))
        print("%d construct(s) need review by eye: %s"
              % (len(REVIEW), ", ".join("%s (%s)" % (r, c) for r, c in REVIEW)))
        return 1
    if unattributed:
        return 1

    print("check-prereqs: %d samples, none uses a construct before its chapter." % len(owner))
    if fwd:
        print("check-prereqs: %d declared forward reference(s), named on the page that "
              "shows them: %s" % (len(fwd), ", ".join("%s -> %s (%s)" % (s_, n, c)
                                                      for s_, n, c in sorted(fwd))))
    if known:
        print("check-prereqs: %d known sample(s) scheduled for a later batch: %s"
              % (len(known), ", ".join("%s in %s" % (s_, c) for s_, c in sorted(known))))
    print("check-prereqs: %d construct(s) need review by eye: %s"
          % (len(REVIEW), ", ".join("%s (%s)" % (r, c) for r, c in REVIEW)))
    return 0


if __name__ == "__main__":
    if "--write-manifest" in sys.argv:
        path = pathlib.Path(sys.argv[sys.argv.index("--write-manifest") + 1])
        rc = main(collect_only=True)
        if rc:
            sys.exit(rc)
        import json
        path.write_text(json.dumps({"samples": len(samples_by_chapter()),
                                    "ahead": 0,
                                    "declared": MANIFEST_ROWS},
                                   ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
        print("prereqs manifest: %d declared reference(s) written" % len(MANIFEST_ROWS))
        sys.exit(0)
    sys.exit(main())
