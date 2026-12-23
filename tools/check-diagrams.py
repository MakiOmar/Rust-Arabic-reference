#!/usr/bin/env python3
"""Fails when a label inside a diagram does not fit the box that holds it.

SVG text does not wrap and does not clip itself: a label wider than its cell
simply runs past the divider, so «address» reads as «addr» and the drawing
quietly states something false. A font-size rule cannot see this, because the
size is fine; the box is what is too small.

For every <text> inside a diagram it finds the smallest <rect> whose area holds
the text's centre, and requires the text's rendered width to fit inside that
rect with a little room. Text that sits outside every rect (a column heading) is
measured against the SVG viewBox instead.

Exit code 1 means at least one label is clipped.
"""
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from site_pages import pages as site_pages  # noqa: E402
PAGES = site_pages(ROOT)

WRAPPER = """<!doctype html><html><head><meta charset="utf-8">
<style>html,body{{margin:0}}iframe{{width:900px;height:1400px;border:0}}</style></head><body>
<iframe id="f" src="{url}"></iframe>
<script>
var f = document.getElementById('f');
f.addEventListener('load', function () {{
  var d = f.contentDocument, bad = [], texts = 0;
  d.querySelectorAll('figure.diagram svg').forEach(function (svg) {{
    var rects = Array.prototype.slice.call(svg.querySelectorAll('rect')).map(function (r) {{
      return {{x: +r.getAttribute('x'), y: +r.getAttribute('y'),
               w: +r.getAttribute('width'), h: +r.getAttribute('height')}};
    }});
    var vb = svg.getAttribute('viewBox').split(/\\s+/).map(Number);
    var vw = vb[2];
    svg.querySelectorAll('text').forEach(function (t) {{
      texts++;
      var b = t.getBBox(), cx = b.x + b.width / 2, cy = b.y + b.height / 2;
      var holder = null;
      rects.forEach(function (r) {{
        if (cx >= r.x && cx <= r.x + r.w && cy >= r.y && cy <= r.y + r.h) {{
          if (!holder || r.w * r.h < holder.w * holder.h) {{ holder = r; }}
        }}
      }});
      var limit = holder ? holder.w : vw;
      if (b.width > limit - 4) {{
        bad.push((t.textContent || '').trim() + ' ' + Math.round(b.width) + '/' + Math.round(limit));
      }}
    }});
  }});
  document.title = 'TEXTS=' + texts + ' BAD=' + bad.slice(0, 5).join(' ;; ');
}});
</script></body></html>"""

bad = []
total = 0
for page in PAGES:
    path = ROOT / page
    if not path.exists():
        continue
    wrapper = pathlib.Path("/tmp/diagram-check.html")
    wrapper.write_text(WRAPPER.format(url=path.as_uri()), encoding="utf-8")
    out = subprocess.run(
        ["google-chrome", "--headless=new", "--disable-gpu", "--allow-file-access-from-files",
         "--virtual-time-budget=3000", "--window-size=920,1500", "--dump-dom", wrapper.as_uri()],
        capture_output=True, text=True,
    ).stdout
    m = re.search(r"<title>([^<]*)</title>", out)
    title = m.group(1) if m else "NO MEASUREMENT"
    texts = re.search(r"TEXTS=(\d+)", title)
    total += int(texts.group(1)) if texts else 0
    badfield = re.search(r"BAD=(.*)$", title)
    if not badfield or badfield.group(1).strip():
        print("CLIPPED  %-34s %s" % (page, title))
        bad.append(page)

print()
if bad:
    print("%d page(s) have a clipped diagram label: %s" % (len(bad), ", ".join(bad)))
    print("«text width/holder width»: widen the box or shorten the label.")
    sys.exit(1)
print("check-diagrams: %d labels in diagrams, all fit their boxes." % total)
