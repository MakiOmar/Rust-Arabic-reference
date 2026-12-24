#!/usr/bin/env python3
"""Fails when the site root holds something that is not part of the site.

The site root is what gets zipped and deployed, so anything left in it is
published. A build artefact once landed there - _build/run/ex28-primitives.txt -
and would have been served at /_build/run/ex28-primitives.txt: a working file on
a public URL, which is how a private note ends up readable by anyone.

The allowlist is the site itself: the pages, the four trees that ship with them,
and the repository's own top-level files. A new entry at the root has to be added
here on purpose, which is the moment to ask whether it should ship at all.

Exit 1 means something is sitting in the root that does not belong. Exit 2 means
the root was not found.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
if not ROOT.is_dir():
    print("check-site-root: no site root; refusing to report clean")
    raise SystemExit(2)

FILES = {".nojekyll", "README.md", "VERIFICATION.md", "robots.txt", "sitemap.xml", "rustfmt.toml"}
TREES = {"assets", "chapters", "code", "docs", "errors", "tools"}

stray = []
for entry in sorted(ROOT.iterdir()):
    name = entry.name
    if entry.is_dir():
        if name not in TREES:
            stray.append(name + "/")
        continue
    if name in FILES or name.endswith(".html"):
        continue
    stray.append(name)

if stray:
    print("check-site-root: %d entr%s in the site root that would be published:"
          % (len(stray), "y" if len(stray) == 1 else "ies"))
    for name in stray[:12]:
        print("  " + name)
    print("Move it out of the site root, or add it to FILES/TREES here if it ships on purpose.")
    raise SystemExit(1)

print("check-site-root: the site root holds only site files (%d entries)"
      % len(list(ROOT.iterdir())))
