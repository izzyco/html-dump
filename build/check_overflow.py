#!/usr/bin/env python3
"""Check every SVG <text> for horizontal overflow beyond its viewBox.

SVG text does not wrap, so a long label silently runs past the canvas edge.
Estimates advance width from the class font size (mono ~0.60em, serif ~0.52em).

Usage: check_overflow.py <html-path>
"""
import re, sys

HTML = sys.argv[1] if len(sys.argv) > 1 else "index.html"
html = open(HTML, errors="replace").read()

CH = {"h": (14.0, 0.52), "s": (11.0, 0.60), "n": (12.0, 0.60)}
over = []

for si, s in enumerate(re.findall(r'<svg class="dg".*?</svg>', html, re.S), 1):
    m = re.search(r'viewBox="0 0 (\d+) (\d+)"', s)
    vw = int(m.group(1)) if m else 0
    label = re.search(r'aria-label="([^"]*)"', s)
    lab = label.group(1)[:40] if label else "?"
    for t in re.finditer(r'<text x="(-?\d+(?:\.\d+)?)"([^>]*)>(.*?)</text>', s, re.S):
        x = float(t.group(1))
        attrs, content = t.group(2), t.group(3)
        txt = re.sub(r"<[^>]+>", "", content)
        txt = txt.replace("&gt;", ">").replace("&lt;", "<").replace("&amp;", "&")
        txt = re.sub(r"\s+", " ", txt).strip()
        if not txt:
            continue
        cls = "s"
        cm = re.search(r'class="([a-z]+)"', attrs)
        if cm and cm.group(1) in CH:
            cls = cm.group(1)
        size, adv = CH[cls]
        width = len(txt) * size * adv
        anchor = "end" if 'text-anchor="end"' in attrs else (
            "middle" if 'text-anchor="middle"' in attrs else "start")
        x0 = x - width / 2 if anchor == "middle" else (x - width if anchor == "end" else x)
        x1 = x0 + width
        if x1 > vw - 2 or x0 < -2:
            over.append((si, lab, round(x0), round(x1), txt[:52]))

if over:
    print(f"OVERFLOW: {len(over)} label(s) exceed canvas\n")
    for si, lab, x0, x1, txt in over:
        print(f"  fig{si} [{x0:>4}..{x1:>4}]  {lab:<40} | {txt}")
    sys.exit(1)

print("PASS  no SVG text overflows the canvas")
sys.exit(0)
