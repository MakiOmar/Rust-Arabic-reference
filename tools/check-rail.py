#!/usr/bin/env python3
"""Measures every contents rail: does any entry overflow the rail?

For each page, at desktop and phone width, the rail's own width is compared with
the widest entry inside it. The rail is opened first when it is a <details>, so
the phone layout is measured with the entries visible.

Usage: python3 tools/check-rail.py
Needs google-chrome on PATH. Exit code 1 means an entry sticks out of the rail.
"""
import pathlib
import re
import subprocess
import sys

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
  var d = f.contentDocument;
  var rail = d.querySelector('.rail');
  if (!rail) {{ document.title = 'NO-RAIL'; return; }}
  var det = rail.closest('details') || rail.querySelector('details');
  if (det) {{ det.open = true; }}
  var rr = rail.getBoundingClientRect();
  var widest = 0, label = '', over = 0;
  rail.querySelectorAll('a').forEach(function (a) {{
    var r = a.getBoundingClientRect();
    var w = Math.max(r.width, a.scrollWidth);
    if (w > widest) {{ widest = w; label = (a.textContent || '').trim().slice(0, 34); }}
    if (r.right > rr.right + 1 || r.left < rr.left - 1) {{ over += 1; }}
  }});
  document.title = 'rail=' + Math.round(rr.width) + ' widest=' + Math.round(widest)
    + ' over=' + over + ' [' + label + ']';
}});
</script></body></html>"""

bad = []
for width in (1280, 390):
    print("== %dpx" % width)
    _require_input(PAGES, 'check-rail')
    for page in PAGES:
        path = ROOT / page
        if not path.exists():
            continue
        wrapper = pathlib.Path("/tmp/rail-check.html")
        wrapper.write_text(WRAPPER.format(w=width, url=path.as_uri()), encoding="utf-8")
        out = subprocess.run(
            ["google-chrome", "--headless=new", "--disable-gpu", "--allow-file-access-from-files",
             "--virtual-time-budget=2500", "--window-size=%d,1500" % (width + 20), "--dump-dom",
             wrapper.as_uri()],
            capture_output=True, text=True,
        ).stdout
        m = re.search(r"<title>([^<]*)</title>", out)
        title = m.group(1) if m else "NO MEASUREMENT"
        if title == "NO-RAIL":
            continue
        rail = re.search(r"rail=(\d+)", title)
        widest = re.search(r"widest=(\d+)", title)
        over = re.search(r"over=(\d+)", title)
        overflow = not (rail and widest and over) or int(over.group(1)) > 0 \
            or int(widest.group(1)) > int(rail.group(1)) + 1
        print(("OVERFLOW " if overflow else "ok       ") + "%-30s %s" % (page, title))
        if overflow:
            bad.append("%d %s" % (width, page))

print()
if bad:
    print("rail overflow: %d case(s)" % len(bad))
    sys.exit(1)
print("every rail entry fits its rail at 1280 and 390")
