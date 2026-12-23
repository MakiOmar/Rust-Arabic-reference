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

SRC = pathlib.Path(__file__).resolve().parent.parent.parent / "_src"
RUN = pathlib.Path(__file__).resolve().parent.parent.parent / "_build" / "run"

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
    if not SRC.is_dir():
        print("check-predict: no source tree beside this copy (%s); cannot check" % SRC)
        return 2
    problems = []
    checked = skipped = 0
    for page in sorted(SRC.glob("*.body.html")):
        text = page.read_text(encoding="utf-8")
        codes = outputs_for(text)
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
            question = re.sub(r"<[^>]+>", " ", question)
            before = [c for c in codes if c[0] < block.start()]
            if not before:
                continue
            _, stem, printed, raw = before[-1]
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
                continue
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
    print("predict check: clean (%d blocks with a number, %d opted out)" % (checked, skipped))
    return 0


if __name__ == "__main__":
    sys.exit(main())
