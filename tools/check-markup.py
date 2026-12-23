#!/usr/bin/env python3
"""Fails when a built page has an unclosed inline tag.

An unclosed <code> does not break the text, because the browser closes it at the
end of the block: it silently swallows everything after it, so the rest of the
page inherits the code styling, the LTR direction and the nowrap rule. That is
how the contents rail started rendering its numbers at the wrong end.

Exit code 1 means at least one page is unbalanced.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from site_pages import pages as site_pages  # noqa: E402


# A check that finds nothing to check has not passed. This runs on an unzipped
# copy, a half-copied tree or a renamed folder, and an empty glob looks exactly
# like a clean result, so say so and fail instead of printing "clean".
def _require_input(items, label):
    items = list(items)
    if not items:
        print("%s: found no input to check; refusing to report clean" % label)
        raise SystemExit(2)
    return items
PAGES = site_pages(ROOT)
TAGS = ("code", "bdi", "strong", "em", "details")


def main():
    _require_input(PAGES, 'check-markup')
    bad = []
    for page in PAGES:
        path = ROOT / page
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        for tag in TAGS:
            depth = 0
            for m in re.finditer(r"<%s\b[^>]*>|</%s>" % (tag, tag), text):
                depth += 1 if m.group(0).startswith("<" + tag) else -1
                if depth < 0:
                    line = text.count("\n", 0, m.start()) + 1
                    bad.append((page, tag, "closes without opening", line))
                    break
            if depth > 0:
                bad.append((page, tag, "%d left open" % depth, 0))
    if bad:
        print("markup check: %d problem(s)" % len(bad))
        for page, tag, why, line in bad[:20]:
            print("  %-34s <%s> %s%s" % (page, tag, why, (" line %d" % line) if line else ""))
        return 1
    print("markup check: clean (%d pages)" % len(PAGES))
    return 0


if __name__ == "__main__":
    sys.exit(main())
