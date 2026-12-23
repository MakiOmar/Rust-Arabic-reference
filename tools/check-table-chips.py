#!/usr/bin/env python3
"""Fails when a code chip inside a table breaks across two lines on a phone.

A chip is a value, not prose. When the column is too narrow the chip wraps, and
`String` renders as «Strin» over «g», which reads as a typo in the type name
rather than as a layout problem. Overflow is visible; this is not, so it needs
its own measurement.

Renders each page in a 390px iframe and counts the client rects of every inline
chip inside a table. One rect means the chip sits on one line; more than one
means it broke. Code blocks (<pre>) are excluded: they scroll on their own.

Usage: python3 tools/check-table-chips.py [width]     (default 390)
Needs google-chrome on PATH. Exit code 1 means at least one chip broke.
"""
import pathlib
import re
import subprocess
import sys

WIDTH = sys.argv[1] if len(sys.argv) > 1 else "390"
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from site_pages import pages as site_pages  # noqa: E402
PAGES = site_pages(ROOT)

WRAPPER = """<!doctype html><html><head><meta charset="utf-8">
<style>html,body{{margin:0;padding:0}}iframe{{width:{w}px;height:1400px;border:0;display:block}}</style>
</head><body><iframe id="f" src="{url}"></iframe>
<script>
var f = document.getElementById('f');
f.addEventListener('load', function () {{
  var d = f.contentDocument, broken = [], chips = 0;
  d.querySelectorAll('table :not(pre) > code').forEach(function (e) {{
    chips++;
    if (e.getClientRects().length > 1) {{ broken.push((e.textContent || '').trim()); }}
  }});
  document.title = 'CHIPS=' + chips + ' BROKEN=' + broken.slice(0, 4).join('|');
}});
</script></body></html>"""

bad = []
total = 0
for page in PAGES:
    path = ROOT / page
    if not path.exists():
        continue
    wrapper = pathlib.Path("/tmp/table-chips-check.html")
    wrapper.write_text(WRAPPER.format(w=WIDTH, url=path.as_uri()), encoding="utf-8")
    out = subprocess.run(
        ["google-chrome", "--headless=new", "--disable-gpu", "--allow-file-access-from-files",
         "--virtual-time-budget=3000", "--window-size=%d,1500" % (int(WIDTH) + 10), "--dump-dom",
         wrapper.as_uri()],
        capture_output=True, text=True,
    ).stdout
    m = re.search(r"<title>([^<]*)</title>", out)
    title = m.group(1) if m else "NO MEASUREMENT"
    broken = re.search(r"BROKEN=(.*)$", title)
    chips = re.search(r"CHIPS=(\d+)", title)
    total += int(chips.group(1)) if chips else 0
    if not broken or broken.group(1):
        print("BROKEN   %-34s %s" % (page, title))
        bad.append(page)

print()
if bad:
    print("%d page(s) have a chip broken inside a table at %spx: %s"
          % (len(bad), WIDTH, ", ".join(bad)))
    sys.exit(1)
print("all %d table chips stay on one line at %spx" % (total, WIDTH))
