#!/usr/bin/env python3
"""Fails when an inline code chip breaks, or cannot fit, on a phone.

A chip is a token, not prose. When one wraps it reads as a typo in the name
itself: «Strin» over «g», or «64-» at the end of a line and «bit» at the start.
Overflow is visible; a broken chip is not, so it needs its own measurement.

Renders each page in a 390px iframe and checks three things about every inline
chip (code outside <pre>, which scrolls on its own):
  1. it occupies one client rect, so it is not split across lines;
  2. it is not wider than the viewport by itself - a chip that cannot fit is a
     content problem to fix in the text, never to solve by breaking the chip;
  3. the page itself does not overflow because of it.

Usage: python3 tools/check-chips.py [width]     (default 390)
Needs google-chrome on PATH. Exit code 1 means at least one chip is wrong.
"""
import pathlib
import re
import subprocess
import sys

WIDTH = sys.argv[1] if len(sys.argv) > 1 else "390"
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from site_pages import pages as site_pages  # noqa: E402


# A check that finds nothing to check has not passed.
def _require_input(items, label):
    items = list(items)
    if not items:
        print("%s: found no input to check; refusing to report clean" % label)
        raise SystemExit(2)
    return items
PAGES = site_pages(ROOT)

WRAPPER = """<!doctype html><html><head><meta charset="utf-8">
<style>html,body{{margin:0;padding:0}}iframe{{width:{w}px;height:1400px;border:0;display:block}}</style>
</head><body><iframe id="f" src="{url}"></iframe>
<script>
var f = document.getElementById('f');
f.addEventListener('load', function () {{
  var d = f.contentDocument, w = d.defaultView;
  var broken = [], huge = [], chips = 0;
  d.querySelectorAll('main :not(pre) > code').forEach(function (e) {{
    chips++;
    var r = e.getBoundingClientRect();
    if (e.getClientRects().length > 1) {{ broken.push((e.textContent || '').trim()); }}
    if (r.width > w.innerWidth - 8) {{ huge.push((e.textContent || '').trim()); }}
  }});
  document.title = 'CHIPS=' + chips + ' SW=' + d.documentElement.scrollWidth
    + ' VW=' + w.innerWidth
    + ' BROKEN=' + broken.slice(0, 4).join('|')
    + ' HUGE=' + huge.slice(0, 4).join('|');
}});
</script></body></html>"""

bad = []
total = 0
_require_input(PAGES, 'check-chips')
for page in PAGES:
    path = ROOT / page
    if not path.exists():
        continue
    wrapper = pathlib.Path("/tmp/chips-check.html")
    wrapper.write_text(WRAPPER.format(w=WIDTH, url=path.as_uri()), encoding="utf-8")
    out = subprocess.run(
        ["google-chrome", "--headless=new", "--disable-gpu", "--allow-file-access-from-files",
         "--virtual-time-budget=3000", "--window-size=%d,1500" % (int(WIDTH) + 10), "--dump-dom",
         wrapper.as_uri()],
        capture_output=True, text=True,
    ).stdout
    m = re.search(r"<title>([^<]*)</title>", out)
    title = m.group(1) if m else "NO MEASUREMENT"
    chips = re.search(r"CHIPS=(\d+)", title)
    broken = re.search(r"BROKEN=([^ ]*)", title)
    huge = re.search(r"HUGE=([^ ]*)", title)
    sw = re.search(r"SW=(\d+)", title)
    vw = re.search(r"VW=(\d+)", title)
    total += int(chips.group(1)) if chips else 0
    overflow = not sw or not vw or int(sw.group(1)) > int(vw.group(1)) + 1
    if not broken or broken.group(1) or (huge and huge.group(1)) or overflow:
        print("CHIP     %-34s %s" % (page, title))
        bad.append(page)

print()
if bad:
    print("%d page(s) have a chip problem at %spx: %s" % (len(bad), WIDTH, ", ".join(bad)))
    print("BROKEN names chips split across lines; HUGE names chips wider than the viewport,")
    print("which are a content problem: shorten the chip or move the code into a pre block.")
    sys.exit(1)
print("all %d inline chips stay whole, none wider than the viewport, no page overflow at %spx"
      % (total, WIDTH))
