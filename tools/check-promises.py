#!/usr/bin/env python3
"""Fails when a promise to explain something later is not kept.

The cold read of chapter 06 found nine things the reader was told he would meet
later and then carried: &str promised in 02 and unanswered in 06, the semicolon
exception in 01 with its reason two chapters on, Option asked about in 06 and
taught in 08. A promise is honest only if it says where, the chapter it names
answers it, and the reader does not need the answer before then.

This check holds every promise sentence to three things:

  1. it names a chapter with a link, not just a word («فصل لاحق» fails);
  2. the linked chapter is the one the manifest says answers it;
  3. that chapter contains the words the manifest says are the answer.

A promise with no manifest entry fails: an unchecked promise is how those nine
were carried. To add one, put the promise's page, the chapter it points at, and
the words that prove the answer in tools/promises-manifest.json.

Exit 1 means an unkept or unchecked promise. Exit 2 means no pages were found.
"""
import html
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "tools" / "promises-manifest.json"

pages = list((ROOT / "chapters").glob("*.html"))
if not pages:
    print("check-promises: found no pages; refusing to report clean")
    raise SystemExit(2)

VERB = r"(?:سنشرح|سنتعلّم|ستفهم|ستراه|ستراها|سنعود|يُشرح|تُشرح|شرحها|شرحه|سيأتي|يأتي|ستجد)[هها]{0,2}"
PROMISE = re.compile(VERB + r"\s*(?:كلها|كاملًا|بالتفصيل)?\s*في")
# «بعد قليل» is a promise the same page keeps a few paragraphs later, not a
# deferred one: it names no chapter because it needs none.
VAGUE = re.compile(VERB + r"[^.]{0,40}?(لاحقًا|لاحق|في موضع آخر|في فصل لاحق)")
LINK = re.compile(r'<a href="([a-z0-9-]+)\.html"')

manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
promises = manifest.get("promises", {})


def plain(fragment):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


texts = {p.stem: p.read_text(encoding="utf-8") for p in pages}
problems = []
seen = 0

for slug, text in sorted(texts.items()):
    for m in re.finditer(r"(?is)<(p|li)\b[^>]*>(.*?)</\1>", text):
        raw, body = m.group(2), plain(m.group(2))
        if PROMISE.search(body) and "فصل" in body:
            seen += 1
            links = LINK.findall(raw)
            if not links:
                problems.append((slug, "promise with no chapter link", body[:70]))
                continue
            target = links[0]
            entry = promises.get("%s->%s" % (slug, target))
            if entry is None:
                problems.append((slug, "promise to %s has no manifest entry" % target, body[:70]))
                continue
            answer = plain(texts.get(target, ""))
            missing = [w for w in entry["must_contain"] if w not in answer]
            if missing:
                problems.append((slug, "chapter %s does not answer it: missing %s"
                                 % (target, ", ".join(missing)), body[:70]))
        elif VAGUE.search(body):
            seen += 1
            problems.append((slug, "promise names no chapter", body[:70]))

print("check-promises: %d promises, %d problem(s)" % (seen, len(problems)))
for slug, why, around in problems[:12]:
    print("  %s  %s  ...%s..." % (slug, why, around))
raise SystemExit(1 if problems else 0)
