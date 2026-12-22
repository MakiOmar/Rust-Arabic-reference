# مرجع Rust بالعربية — Arabic Rust reference

A static, right-to-left Arabic reference for learning Rust, built from the two
official sources:

- [The Rust Programming Language](https://doc.rust-lang.org/stable/book/) — the
  order of chapters, and the concepts each one covers.
- [Rust by Example](https://doc.rust-lang.org/stable/rust-by-example/) — the
  exercises at the end of each chapter.

It is **not** a translation. The Arabic is written from scratch, every technical
term stays in English, and every compiler error gets its own page: the code that
was rejected, the real `rustc` message, what it means in Arabic, and the fix.

Status: **building in order.** The beginner part, the ownership block, and the
generic-typing block are written; the remaining chapters are added in batches.
The counts on the site are derived at build time, never typed, so the home page
and `VERIFICATION.md` are always the current state.

## The Arabic standard

All Arabic in this repository follows `docs/arabic-writing-rules.md`, the
writing standard the owner set for every Arabic text. Read it before writing or
editing a chapter. Two consequences worth knowing:

- A technical term is glossed once, at its first mention in the prose:
  «ownership (الملكية)». After that the English term is the only running form.
- `tools/audit-arabic.py` enforces the mechanical part of the standard and fails
  the check on an Arabic stand-in used as a running term, a second gloss, an
  Arabic ending or adjective built on an English word, or a term that changes
  form between the glossary and the body.

## What is in here

```
index.html                 home / chapter list
about.html                 how the site was built and verified
chapters/*.html            one page per chapter, in reading order
errors/index.html          index of compiler errors
errors/e0382.html …        one page per error, generated from code + real rustc output
assets/css/site.css        all styling, light + dark + print
assets/js/site.js          theme, line numbers, copy, contents rail, search
assets/search-index.json   generated search index (no server needed)
code/chapters/*.rs         every sample shown in the chapter
code/exercises/*.rs        exercise solutions used by the chapters
code/errors/*-bad.rs       the code each error page rejects
code/errors/*-good.rs      the fix each error page recommends
tools/verify-samples.sh    re-checks every code file and rewrites VERIFICATION.md
tools/audit-arabic.py      fails if Arabic prose stands in for an English term
tools/check-mobile.py      fails if any page is wider than a 390px phone screen
tools/check-spacing.py     fails if Arabic text touches a Latin word or an inline element,
                           anywhere in the page: prose, title tag and meta description
rustfmt.toml               max_width = 72, so samples fit the page column
```

There is no build step. Every page is plain HTML; open `index.html` and it works.
One thing needs a server rather than a double-clicked file: the search box, which
loads `assets/search-index.json` with `fetch` and browsers block that on `file://`.
The fonts are stored in `assets/fonts/` and declared in `assets/css/fonts.css`, so
nothing is fetched from another domain. On GitHub Pages everything works; without
it the pages still read, print and copy normally.

## Publish on GitHub Pages

1. Create an empty repository on GitHub, for example `rust-ar`.
2. From this folder:

   ```bash
   git init
   git add .
   git commit -m "Arabic Rust reference: shell + ownership chapter"
   git branch -M main
   git remote add origin https://github.com/<your-username>/rust-ar.git
   git push -u origin main
   ```

3. On GitHub: **Settings → Pages → Build and deployment → Source: Deploy from a
   branch**, branch `main`, folder `/ (root)`, then **Save**.
4. Wait a minute; the site appears at
   `https://<your-username>.github.io/rust-ar/`.

Notes:

- `.nojekyll` is included, so GitHub serves the files as they are instead of
  running Jekyll over them.
- To use a custom domain, add a `CNAME` file containing the domain, and point a
  `CNAME` DNS record at `<your-username>.github.io`.
- All internal links are relative, so the site works from a sub-path such as
  `/rust-ar/` without any change.

## Verify the samples yourself

Requires a Rust toolchain (`rustup` installs `rustc`, `clippy`, `rustfmt`).

```bash
bash tools/verify-samples.sh
```

For every compiling sample it runs `rustfmt --check`, `clippy-driver -D warnings`,
`rustc --edition 2021`, then executes the binary. For every `*-bad.rs` it asserts
that compilation fails **with the error code in the filename**. A sample that
stops producing its error after a toolchain update fails the script instead of
quietly going stale.

`VERIFICATION.md` is written by that script on every run: the per-file record,
the toolchain versions, and the totals. It is the only place the numbers live.

## Check the Arabic

```bash
python3 tools/audit-arabic.py
```

The rule for this reference: technical nouns stay English inside the Arabic
sentence. Arabic carries the verbs, the reasoning and the examples; it never
supplies a word for `stack`, `heap`, `scope`, `reference`, `borrow`, `ownership`,
`slice`, `struct` or `lifetime`. The script reads the prose inside `<main>` on the chapter and error pages,
skips code blocks, inline code and quoted compiler output, and fails on:

1. an Arabic stand-in used as the running term (المكدس، الكومة، النطاق، المرجع، المؤشر …);
2. a second Arabic gloss of a term already glossed on that page;
3. an Arabic ending or adjective built on an English word (ownerين، referenceي);
4. a glossary term written in a different form in the body (`Copy` as `copy`);
5. Arabic-Indic and Western numerals mixed in one page.

Both gloss directions are accepted at the first mention, Arabic-first or
English-first, but only one per term per page. `FORBIDDEN` and `GLOSSARY` at the
top of the file are the two lists to edit.

## Adding the next chapter

1. Put its samples in `code/chapters/` (two-digit prefix keeps the order).
2. Write the chapter body as HTML, using the same shell as
   `chapters/ownership.html`; code blocks are `<figure class="code">` with a
   `.code__bar` (filename + copy button) and a `<pre><code>`.
3. Add any new compiler errors as `code/errors/eNNNN-bad.rs` and
   `eNNNN-good.rs`, plus a page under `errors/`.
4. Re-run `tools/verify-samples.sh`, then update `assets/search-index.json` by
   hand or regenerate it (one object per section: `t` page title, `u` url,
   `s` section title, `x` snippet).

## Sources and licence

Typography: IBM Plex Sans Arabic for Arabic, JetBrains Mono for code. Both faces are stored in `assets/fonts/` and served by the site itself; nothing is fetched at runtime.

Prose and layout: original. Concepts and chapter order follow the official Rust
Book and Rust by Example, both dual-licensed MIT / Apache-2.0 by the Rust
Project. Code samples here are written for this reference and are MIT licensed.

## How a chapter is written

Every chapter follows the same shape, taken from the sample the owner approved:

- one idea per paragraph, never more than two lines;
- the example comes before the rule: code first, then the explanation;
- a diagram whenever the idea is spatial (inline SVG, theme colours, English labels inside the figure);
- a question before the answer, so the reader guesses and then checks;
- no theory until the reader has seen something break;
- every section opens with one line under its heading: `ماذا ستتعلّم: ...`, and so does every error page.
