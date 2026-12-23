#!/usr/bin/env python3
"""Fails if any built page is wider than a phone screen.

Renders each page inside a 390px-wide iframe (Chrome headless will not open a
window narrower than 500px) and compares the document's scrollWidth with the
iframe's innerWidth. Also lists any element wider than the viewport.

Usage: python3 tools/check-mobile.py [width]     (default 390)
Needs google-chrome on PATH. Exit code 1 means a page overflows.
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
<style>html,body{{margin:0;padding:0}}iframe{{width:{w}px;height:1200px;border:0;display:block}}</style>
</head><body><iframe id="f" src="{url}"></iframe>
<script>
var f = document.getElementById('f');
f.addEventListener('load', function () {{
  var d = f.contentDocument, w = d.defaultView, wide = [];
  d.querySelectorAll('main *').forEach(function (e) {{
    var r = e.getBoundingClientRect();
    if (r.width > w.innerWidth + 1) {{ wide.push(e.tagName + '=' + Math.round(r.width)); }}
  }});
  document.title = 'SW=' + d.documentElement.scrollWidth + ' VW=' + w.innerWidth
    + ' WIDE=' + wide.slice(0, 3).join(',');
}});
</script></body></html>"""

bad = []
_require_input(PAGES, 'check-mobile')
for page in PAGES:
    path = ROOT / page
    if not path.exists():
        continue
    wrapper = pathlib.Path("/tmp/mobile-check.html")
    wrapper.write_text(WRAPPER.format(w=WIDTH, url=path.as_uri()), encoding="utf-8")
    out = subprocess.run(
        ["google-chrome", "--headless=new", "--disable-gpu", "--allow-file-access-from-files",
         "--virtual-time-budget=3000", "--window-size=%d,1300" % (int(WIDTH) + 10), "--dump-dom",
         wrapper.as_uri()],
        capture_output=True, text=True,
    ).stdout
    m = re.search(r"<title>([^<]*)</title>", out)
    title = m.group(1) if m else "NO MEASUREMENT"
    sw = re.search(r"SW=(\d+)", title)
    vw = re.search(r"VW=(\d+)", title)
    overflow = not sw or not vw or int(sw.group(1)) > int(vw.group(1)) + 1
    print(("OVERFLOW " if overflow else "ok       ") + "%-32s %s" % (page, title))
    if overflow:
        bad.append(page)

print()
if bad:
    print("%d page(s) wider than %spx: %s" % (len(bad), WIDTH, ", ".join(bad)))
    sys.exit(1)
print("all %d pages fit %spx" % (len([p for p in PAGES if (ROOT / p).exists()]), WIDTH))
