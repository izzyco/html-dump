#!/usr/bin/env python3
"""Verify all diagrams rendered as real SVG with sane geometry.

Usage: check_diagrams.py <html-path>
"""
import re, sys

HTML = sys.argv[1] if len(sys.argv) > 1 else "index.html"
html = open(HTML, errors="replace").read()

svgs = re.findall(r'<svg class="dg".*?</svg>', html, re.S)
print(f"diagrams found: {len(svgs)}")
fails = []

for i, s in enumerate(svgs, 1):
    m = re.search(r'viewBox="0 0 (\d+) (\d+)"', s)
    vb = (int(m.group(1)), int(m.group(2))) if m else (0, 0)
    texts = len(re.findall(r"<text", s))
    shapes = len(re.findall(r"<(rect|path|line|polyline|polygon)\b", s))
    label = re.search(r'aria-label="([^"]*)"', s)
    name = label.group(1)[:44] if label else "?"
    ok = vb[0] > 0 and vb[1] > 0 and texts >= 3 and shapes >= 3
    if not ok:
        fails.append((i, name, vb, texts, shapes))
    print(f"{'PASS' if ok else 'FAIL'}  {i:>2}. {name:<46} viewBox={vb[0]}x{vb[1]} text={texts:>2} shapes={shapes:>2}")

left = re.findall(r"<!--D\d+-->", html)
if left:
    fails.append(("anchors", f"{len(left)} unconsumed", None, None, None))
    print(f"FAIL  unconsumed anchors: {left}")
else:
    print("PASS  all diagram anchors consumed")

bad = re.findall(r"(?:NaN|None|undefined)", html)
print(f"{'FAIL' if bad else 'PASS'}  no NaN/None/undefined in output ({len(bad)})")
if bad:
    fails.append(("nan", bad[:5], None, None, None))

for cls in ("svg.dg rect.bx", "svg.dg .n", "@media print"):
    ok = cls in html
    print(f"{'PASS' if ok else 'FAIL'}  css: {cls}")
    if not ok:
        fails.append(("css", cls, None, None, None))

sys.exit(1 if fails else 0)
