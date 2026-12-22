"""The one list of pages the site publishes.

The build writes the sitemap from it and every checker reads it, so a page that
is built is a page that is checked and listed, and none of the three can drift
from the others.
"""
import pathlib


def pages(root):
    root = pathlib.Path(root)
    out = ["index.html", "about.html", "glossary.html", "exercises.html", "errors/index.html"]
    out += [str(p.relative_to(root)) for p in sorted((root / "chapters").glob("*.html"))]
    out += [str(p.relative_to(root)) for p in sorted((root / "errors").glob("*.html"))]
    return [p for p in out if (root / p).exists()]
