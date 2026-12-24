# Beginner pass: what a chapter is checked against before it ships

The cold read of chapter 00 returned 20 items. Most were local to that page, but
five classes of failure kept repeating, and the same failures will be on every
page that has not had this pass. This is the list to apply to a chapter before
its batch is called done, plus the guards that now catch what a machine can see.

## The classes, and where each is caught

**A. A name used before any page explains it.**
`rustup`, `curl`, `cargo`, `rustc`, the linker: four of them reached the reader
before they were introduced. The page still rendered and the code still ran.
- Guard: `tools/check-terms.py` reads the pages in reading order against
  `tools/terms-manifest.json` and fails when a term appears on an earlier page,
  or when the page the manifest names never says it. Wired into the build.
- Adding a term is one manifest line: the chapter that first explains it and how
  the page names it. A landing-page signpost (the homepage lists chapter titles)
  is declared per term, never skipped quietly.

**B. An instruction that lands before the thing it acts on.**
Chapter 00 asked for `curl … | sh` two sections before it said what rustup is,
what the flags do, and where the files go. The reader is asked to act on trust.
- Checklist: read the page top to bottom and, for every command or click, ask
  "does the sentence before this one say what this is?" If not, move the
  explanation up. Nothing is explained after the reader has already run it.
- No guard can see prose order. `check-prereqs.py` covers code, not sentences.

**C. A platform-specific block with no platform identification.**
Three operating systems, three sets of steps, and nothing that told the reader
which set was theirs.
- Checklist: the first page that splits by platform must say how to tell the
  machine, and every block must carry its platform in its own heading or label,
  in the same order on every page.

**D. A pointer the reader cannot follow.**
«أدناه», «أعلاه», «الدرس الخامس»: positions break when prose moves, and the
reader has no way to jump.
- Guards: `check-chapter-refs.py` fails on a typed chapter number, so the number
  is always derived; `check-links.py` fails on a fragment that points at nothing.
- Checklist: a pointer names a heading, or is derived at build time. Position
  words are not pointers.

**E. An end-of-chapter check that can be passed by guessing.**
A question whose answer is "the option that looks least scary" tests nothing.
- Guard: `check-predict.py` fails when a prediction names a value the sample
  never prints.
- Checklist: every wrong option must be wrong for a stated reason, and the page
  must show that reason after the reader answers.

**F. Reassurance where an explanation belongs.**
«لا تغيّر فيه حرفًا» tells the reader to trust a line that pipes a download into
a shell. The fix is never a stronger reassurance; it is naming the thing, its
flags one by one, what it writes, and how to undo it.
- Checklist: every imperative that asks for trust is followed by what the thing
  is, what it does, and how to reverse it. "This is safe" is not a sentence that
  may appear in place of that.

## The pass, in order

1. Read the page as a reader with no history, top to bottom, on the rendered
   site, on a phone width. Write down every place you had to guess.
2. For each place, decide which class it is (A to F) and fix the class, not the
   sentence: a page with one unexplained name usually has four.
3. Run the guards. A guard that cannot find its input exits 2; that is not a
   pass.
4. Report the measurement: pages read, items found, items fixed, guards run.

## Open gap, closed by the 09-plus passes

The promise guard (`tools/check-promises.py`) holds nine promises to their
answers, and its verb set does not yet include «يأتي في». Widening it surfaced a
dozen more promises across chapters 09 to 29, each linked but with no manifest
entry, and the build failed on them, which is the guard working.

So the widening is part of the pass on those chapters, not a separate chore: for
each chapter from 09 on, when the pass reaches it, add «يأتي» to `VERB` in the
guard and write the manifest entries for that chapter's promises in the same
change, with the words that prove the target chapter answers them. The manifest
already carries entries written this way (`testing->cargo`, `structs->traits`,
`traits->advanced-traits`, `variables->enums`), waiting for the wider verb set.

Until then, promises phrased with «يأتي في» are unchecked. That is a known hole,
written here so it closes with the work rather than with someone's memory.
