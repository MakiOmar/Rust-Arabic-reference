#!/usr/bin/env python3
"""Checks the Arabic prose against docs/arabic-writing-rules.md.

Reads the teaching prose only (chapter and error pages, inside <main>), skips
code blocks, inline code and quoted compiler output, and fails on:

  1. an Arabic stand-in used as the running term instead of the English one;
  2. a second Arabic gloss of a term that was already glossed on that page;
  3. an Arabic ending or adjective built on an English word (ownerين, referenceي);
  4. a glossary term written in a different form in the body;
  5. Arabic-Indic and Western numerals mixed in one page.

Exit code 0 means clean.
"""
import pathlib
import re
import sys


# A check that finds nothing to check has not passed.
def _require_input(items, label):
    items = list(items)
    if not items:
        print("%s: found no input to check; refusing to report clean" % label)
        raise SystemExit(2)
    return items

# The running form is English. These Arabic words may appear only once per page,
# inside the gloss parentheses that explain the term.
FORBIDDEN = {
    "المكدس": "stack",
    "الكومة": "heap",
    "النطاق": "scope",
    "المرجع": "reference",
    "المراجع": "reference",
    "المؤشر": "pointer",
    "الصلاحية": "lifetime",
    "القرض": "borrow",
    "الاستعارة": "borrow",
    "الاقتراض": "borrow",
    "النسخ السطحي": "shallow copy",
    "الملكية": "ownership",
    "المقطع": "slice",
    "الهيكل": "struct",
    "السمة": "trait",
    "العنوان": "address",
    "الاستنساخ": "clone",
    "الموزّع": "allocator",
    "الصف": "tuple",
    "جامع المهملات": "garbage collector",
    "جامع مهملات": "garbage collector",
    "الجامع": "garbage collector",
    "المصفوفة": "array",
    "التعداد": "enum",
}

# The glossary: running form -> (Arabic meaning, gender). tools/audit-arabic.py
# keeps the body on these forms; glossary.html is the human-readable copy.
GLOSSARY = {
    "ownership": ("الملكية", "مؤنث"),
    "owner": ("المالك", "مذكر"),
    "move": ("نقل الملكية", "مذكر"),
    "clone": ("الاستنساخ", "مذكر"),
    "Copy": ("النسخ التلقائي", "مذكر"),
    "borrow": ("الاستعارة", "مؤنث"),
    "reference": ("المرجع", "مذكر"),
    "stack": ("المكدس", "مذكر"),
    "heap": ("الكومة", "مؤنث"),
    "address": ("العنوان", "مذكر"),
    "pointer": ("المؤشر", "مذكر"),
    "allocator": ("الموزّع", "مذكر"),
    "scope": ("النطاق", "مذكر"),
    "drop": ("التحرير التلقائي", "مذكر"),
    "slice": ("المقطع", "مذكر"),
    "struct": ("الهيكل", "مذكر"),
    "lifetime": ("مدة الصلاحية", "مؤنث"),
    "tuple": ("الصف", "مذكر"),
    "array": ("المصفوفة", "مؤنث"),
    "generics": ("التعميم", "مذكر"),
    "elision": ("الإغفال", "مذكر"),
    "trait bound": ("القيد على النوع", "مذكر"),
    "iterator": ("المكرِّر", "مذكر"),
    "closure": ("الدالة المُغلَقة", "مؤنث"),
}

ROOT = pathlib.Path(__file__).resolve().parent.parent
TARGETS = _require_input(sorted((ROOT / "chapters").glob("*.html")) + sorted((ROOT / "errors").glob("*.html")), "audit-arabic")

AR = r"\u0621-\u064A\u064B-\u0652"
STRIP = [
    re.compile(r'<figure class="code".*?</figure>', re.S | re.I),
    re.compile(r'<figure class="compiler".*?</figure>', re.S | re.I),
    re.compile(r"<pre\b.*?</pre>", re.S | re.I),
    re.compile(r"<svg\b.*?</svg>", re.S | re.I),
    re.compile(r"</?code\b[^>]*>", re.I),
    re.compile(r"<script\b.*?</script>", re.S | re.I),
    re.compile(r"<style\b.*?</style>", re.S | re.I),
    re.compile(r"<!--.*?-->", re.S),
]
GLOSS_AFTER = re.compile(r"\(([^()<>]{2,40})\)")          # English (Arabic)
GLOSS_BEFORE = re.compile(r"([\u0621-\u064A][^()<>]{1,30})\s*\(\s*([A-Za-z][A-Za-z ]{2,20})\s*\)")
NUM_AR = re.compile(r"[\u0660-\u0669]")
NUM_EN = re.compile(r"[0-9]")


def prose(path):
    raw = path.read_text(encoding="utf-8")
    m = re.search(r"<main\b.*?</main>", raw, re.S | re.I)
    if m:
        raw = m.group(0)
    for rx in STRIP:
        raw = rx.sub(" ", raw)
    return raw


def word_rx(word):
    return re.compile(r"(?<![" + AR + r"])" + re.escape(word) + r"(?![" + AR + r"])")


GLOSSARY_PAGE = ROOT / "glossary.html"
FEM_OK = {"مدة الصلاحية"}


def norm(ar):
    ar = ar.strip().strip("«»\"")
    for pre in ("بال", "كال", "فال", "وال", "لل", "ال"):
        if ar.startswith(pre) and len(ar) > len(pre) + 2:
            return ar[len(pre):]
    return ar


PREFIX = r"(?:[\u0648\u0641\u0628\u0643\u0644])?"

# Arabic meanings that are also ordinary Arabic words in their own right.
ALLOW_STANDIN = set()


def meaning_rx(meaning):
    """Match the Arabic meaning however it is inflected at the front
    (بال، وال، ال، ب) so جامع المهملات and جامع مهملات are one rule."""
    words = [w for w in meaning.split() if w]
    if not words:
        return None
    parts = []
    for i, w in enumerate(words):
        body = w[2:] if w.startswith("ال") and len(w) > 3 else w
        pre = PREFIX + ("(?:ال)?" if i == 0 else "(?:ال)?")
        parts.append(pre + re.escape(body))
    return re.compile(r"(?<![" + AR + r"])" + r"\s+".join(parts) + r"(?![" + AR + r"])")


ROW_RX = r"<tr>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*<td>(.*?)</td>"


def _rows(chunk):
    return [(t.strip(), m.strip(), g.strip()) for t, m, g in re.findall(ROW_RX, chunk, re.S)]


def _page():
    return GLOSSARY_PAGE.read_text(encoding="utf-8") if GLOSSARY_PAGE.exists() else ""


def glossary_rows():
    """Rust terms: English runs, the Arabic meaning is glossed once."""
    return _rows(_page().split('id="general"')[0])


def general_rows():
    """Everyday programming words: Arabic runs, the English term is glossed once."""
    parts = _page().split('id="general"')
    return _rows(parts[1]) if len(parts) > 1 else []


def check_glossary():
    """The glossary table is the source of truth: meaning, gender, and form."""
    out = []
    if not GLOSSARY_PAGE.exists():
        return out
    raw = GLOSSARY_PAGE.read_text(encoding="utf-8")
    rows = re.findall(r"<tr>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*<td>(.*?)</td>", raw, re.S)
    body = " ".join(prose(p) for p in TARGETS)
    for term, meaning, gender in rows:
        term, meaning, gender = term.strip(), meaning.strip(), gender.strip()
        # gender must follow the Arabic word's own gender
        if gender in ("مذكر", "مؤنث"):
            head = meaning.split()[0] if meaning.split() else meaning
            looks_fem = head.endswith("ة") or meaning in FEM_OK
            if gender == "مؤنث" and not looks_fem:
                out.append((GLOSSARY_PAGE.name, 0, "%s marked مؤنث but %s is not feminine" % (term, meaning), "fix the gender"))
            if gender == "مذكر" and head.endswith("ة"):
                out.append((GLOSSARY_PAGE.name, 0, "%s marked مذكر but %s is feminine" % (term, meaning), "write مؤنث"))
        # the form glossed in the body must be the glossary's form
        m = re.search(re.escape(term) + r"\s*\(([^()<>]{2,40})\)", body)
        if m:
            got = norm(m.group(1))
            want = norm(meaning)
            if got and want and got != want:
                out.append((GLOSSARY_PAGE.name, 0, "%s glossed as %s in the body, %s in the glossary" % (term, got, want), "use one form"))
    return out


def check_general():
    """The general vocabulary only has its gender checked: the Arabic word runs."""
    out = []
    for term, meaning, gender in general_rows():
        if gender not in ("مذكر", "مؤنث"):
            continue
        head = meaning.split()[0] if meaning.split() else meaning
        looks_fem = head.endswith("ة") or meaning in FEM_OK
        if gender == "مؤنث" and not looks_fem:
            out.append((GLOSSARY_PAGE.name, 0, "%s marked مؤنث but %s is not feminine" % (term, meaning), "fix the gender"))
        if gender == "مذكر" and head.endswith("ة"):
            out.append((GLOSSARY_PAGE.name, 0, "%s marked مذكر but %s is feminine" % (term, meaning), "write مؤنث"))
    return out


def main():
    problems = []
    for path in TARGETS:
        text = prose(path)
        rel = path.relative_to(ROOT)

        # --- 1. collect glosses, in both directions: English (Arabic) and Arabic (English)
        spans = []
        glossed = {}
        for m in GLOSS_BEFORE.finditer(text):
            term = m.group(2).strip()
            if term in GLOSSARY:
                line = text.count("\n", 0, m.start()) + 1
                problems.append((rel, line, "Arabic-first gloss of %s" % term,
                                 "write %s (Arabic meaning)" % term))
                spans.append(m.span())
        for term in GLOSSARY:
            for m in re.finditer(r"\b" + re.escape(term) + r"\s*\(([^()<>]{2,40})\)", text):
                glossed.setdefault(term, []).append(m.start())
                spans.append(m.span())
        for term, positions in glossed.items():
            if len(positions) > 1:
                line = text.count("\n", 0, positions[1]) + 1
                problems.append((rel, line, "second gloss of %s" % term, "gloss it once"))

        # --- 2. drop the gloss spans and every tag, leaving running prose only
        plain = list(text)
        for a, b in spans:
            for i in range(a, min(b, len(plain))):
                plain[i] = " "
        plain = re.sub(r"<[^>]+>", " ", "".join(plain))

        # --- 3. an Arabic stand-in left in the running prose
        # Parentheses are the gloss slot: a meaning inside them is the one allowed
        # explanation, not the running term.
        run = re.sub(r"\([^()]{1,60}\)", " ", plain)
        for word, term in FORBIDDEN.items():
            for m in word_rx(word).finditer(run):
                line = run.count("\n", 0, m.start()) + 1
                problems.append((rel, line, "%s used as the running term" % word, "write %s" % term))

        # --- 3b. any Arabic meaning from the glossary used as the running term
        for term, meaning, _gender in glossary_rows():
            if meaning in ALLOW_STANDIN:
                continue
            rx = meaning_rx(meaning)
            if rx is None:
                continue
            for m in rx.finditer(run):
                line = run.count("\n", 0, m.start()) + 1
                problems.append((rel, line, "%s used as the running term" % meaning,
                                 "write %s" % term))

        # --- 4. an Arabic ending or adjective built on an English word
        for term in GLOSSARY:
            rx = re.compile(r"(?<![A-Za-z0-9_-])" + re.escape(term) + r"([\u0621-\u064A]{1,3})(?![A-Za-z])")
            for m in rx.finditer(plain):
                suffix = m.group(1)
                if suffix in {"ا", "ة", "ه"}:
                    continue
                line = plain.count("\n", 0, m.start()) + 1
                problems.append((rel, line, "Arabic ending on %s: %s%s" % (term, term, suffix),
                                 "rephrase in Arabic"))

        # --- 5. numeral style: one per page
        if NUM_AR.search(plain) and NUM_EN.search(plain):
            problems.append((rel, 1, "Arabic-Indic and Western numerals mixed", "pick one style"))

        # --- 6. a capitalised glossary term must keep its case
        for term in GLOSSARY:
            if term[0].isupper():
                for m in re.finditer(r"(?<![A-Za-z0-9_-])" + term.lower() + r"(?![A-Za-z0-9_-])", plain):
                    before = plain[max(0, m.start() - 9):m.start()]
                    if before.rstrip().endswith("shallow"):
                        continue
                    line = plain.count("\n", 0, m.start()) + 1
                    problems.append((rel, line, "%s written as %s" % (term, term.lower()),
                                     "keep %s" % term))

    problems.extend(check_glossary())
    problems.extend(check_general())

    if not problems:
        print("arabic audit: clean (%d files)" % len(TARGETS))
        return 0
    print("arabic audit: %d problems" % len(problems))
    for rel, line, what, fix in problems:
        print("  %s:%d  %s  ->  %s" % (rel, line, what, fix))
    return 1


if __name__ == "__main__":
    sys.exit(main())
