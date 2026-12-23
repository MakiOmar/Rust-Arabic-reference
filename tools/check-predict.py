#!/usr/bin/env python3
"""Fails when a prediction block names a number its sample does not print.

A prediction block asks the reader to guess a value the code produces. The number
in the question is written by hand, so it can drift from the sample. This script
ties every such number to the recorded run output of the sample above it:

  - a block may declare what it claims with data-value="7" (space separated);
  - with no declaration, every number in the question is treated as a claim;
  - data-value="none" says the block names no value at all.

Exit code 1 means at least one question names a number the sample never prints.
"""
import pathlib
import re
import sys

SITE = pathlib.Path(__file__).resolve().parent.parent
SRC = SITE.parent / "_src"
RUN = SITE.parent / "_build" / "run"

WORDS = {
    "صفر": 0, "واحد": 1, "واحدة": 1, "اثنان": 2, "اثنين": 2, "اثنتين": 2,
    "ثلاث": 3, "ثلاثة": 3, "أربع": 4, "أربعة": 4, "خمس": 5, "خمسة": 5,
    "ست": 6, "ستة": 6, "سبع": 7, "سبعة": 7, "ثمان": 8, "ثمانية": 8,
    "تسع": 9, "تسعة": 9, "عشر": 10, "عشرة": 10, "عشرون": 20, "ثلاثون": 30,
    "أربعون": 40, "خمسون": 50, "مئة": 100, "مائة": 100,
}
CODE = re.compile(r"\{\{CODE:([^}|]+)\|out\}\}")
PREDICT = re.compile(r'<div class="predict"([^>]*)>(.*?)</div>', re.S)
QUESTION = re.compile(r'<p class="q">(.*?)</p>', re.S)


def numbers_in(text):
    """Digits and Arabic number words, in the order they appear."""
    found = []
    for m in re.finditer(r"\d+", text):
        found.append((m.start(), int(m.group(0))))
    for word, value in WORDS.items():
        for m in re.finditer(r"(?<![\u0621-\u064A])" + word + r"(?![\u0621-\u064A])", text):
            found.append((m.start(), value))
    return [v for _, v in sorted(found)]


def shipped_run():
    """From a zip: stem -> recorded output, shipped as tools/run-manifest.json."""
    import json
    path = SITE / "tools" / "run-manifest.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def built_outputs(page_text, run):
    """(position, stem, printed numbers) for each built code figure.

    The built figure names its own file in .code__name, so the shipped run
    manifest ties the figure to the output it really produced.
    """
    out = []
    for m in re.finditer(r'<figure class="code"[^>]*>\s*<div class="code__bar">'
                         r'<span class="code__name">([^<]+)</span>', page_text):
        stem = pathlib.Path(m.group(1).strip()).stem
        if stem not in run:
            continue
        text = run[stem]
        out.append((m.start(), stem, set(numbers_in(text)), text))
    return out


def outputs_for(fragment):
    """Every {{CODE:...|out}} in the fragment, in order, with its printed numbers."""
    out = []
    for m in CODE.finditer(fragment):
        stem = pathlib.Path(m.group(1)).stem
        path = RUN / (stem + ".txt")
        text = path.read_text(encoding="utf-8") if path.exists() else ""
        out.append((m.start(), stem, set(numbers_in(text)), text))
    return out


def main():
    zip_mode = False
    pages = sorted(SRC.glob("*.body.html"))
    if not pages:
        # From a zip: the built chapters carry the same predict blocks, because the
        # block and the sample beside it are both rendered into the page.
        site = pathlib.Path(__file__).resolve().parent.parent
        built = sorted((site / "chapters").glob("*.html"))
        if not built:
            print("check-predict: no sources and no built chapters beside this copy; cannot check")
            return 2
        pages = built
        zip_mode = True
        run = shipped_run()
        if not run:
            print("check-predict: no run manifest beside this copy; cannot check")
            return 2
    problems = []
    checked = skipped = conceptual = unbacked = 0
    for page in pages:
        text = page.read_text(encoding="utf-8")
        codes = outputs_for(text) if not zip_mode else built_outputs(text, run)
        for block in PREDICT.finditer(text):
            attrs, body = block.group(1), block.group(2)
            q = QUESTION.search(body)
            if not q:
                continue
            # code spans and quoted examples are part of the code, not a claim
            # about what the sample prints
            question = re.sub(r"<(code|bdi)\b[^>]*>.*?</\1>", " ", q.group(1), flags=re.S)
            question = re.sub(r"«[^»]*»", " ", question)
            # a pointer at a block names a sample, not a number the sample prints
            question = re.sub(r"\{\{BLOCK:[^}]*\}\}", " ", question)
            # the built form of that pointer is a link whose text names the block
            question = re.sub(r'<a class="ref-block".*?</a>', " ", question, flags=re.S)
            question = question.replace("&#8288;", " ").replace("\u2060", " ")
            question = re.sub(r"<[^>]+>", " ", question)
            before = [c for c in codes if c[0] < block.start()]
            declared = re.search(r'data-value="([^"]*)"', attrs)
            if declared:
                value = declared.group(1).strip()
                if value == "none":
                    skipped += 1
                    continue
                claims = [int(n) for n in re.findall(r"\d+", value)]
            else:
                claims = numbers_in(question)
            if not claims:
                conceptual += 1
                continue
            if not before:
                # it names a value, so there has to be a sample above it to check
                # that value against; without one the claim is unverified
                unbacked += 1
                problems.append((page.name, "-", " ".join(str(n) for n in claims),
                                 re.sub(r"\s+", " ", question)[:90],
                                 "no code sample with output above this block"))
                continue
            _, stem, printed, raw = before[-1]
            missing = [n for n in claims if n not in printed]
            if missing:
                problems.append((
                    page.name, stem,
                    " ".join(str(n) for n in missing),
                    re.sub(r"\s+", " ", question)[:90],
                    re.sub(r"\s+", " ", raw).strip()[:70],
                ))
            else:
                checked += 1
    if problems:
        print("predict check: %d problem(s)" % len(problems))
        for page, stem, missing, question, out in problems:
            print("  %s  sample=%s  not printed: %s" % (page, stem, missing))
            print("    q: %s" % question)
            print("    out: %s" % out)
        return 1
    total = checked + skipped + conceptual + unbacked
    print("predict check: clean - %d of %d prediction blocks validated against recorded output "
          "(%d opted out, %d name no value, %d unbacked)"
          % (checked, total, skipped, conceptual, unbacked))
    return 0


if __name__ == "__main__":
    sys.exit(main())
