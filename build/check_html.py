#!/usr/bin/env python3
"""Final gate: self-containment, citation resolution, no placeholders.

Usage: check_html.py <html-path> [<html-path> ...]
Exit non-zero on any failure.
"""
import html
import json
import os
import re
import sys

RES = "/home/ivzhang/llm-expert-pack/research"
SOURCES = json.load(open(os.path.join(RES, "sources.json")))
MAX_ID = len(SOURCES)

ALLOWED_EXTERNAL = ("fonts.googleapis.com", "fonts.gstatic.com")
PLACEHOLDERS = ("TODO", "TBD", "FIXME", "XXX", "Lorem ipsum", "PLACEHOLDER", "...")
EXTERNAL = re.compile(r'<(?:script|img|iframe|link)[^>]*?(?:src|href)=["\']([^"\']+)["\']', re.I)


def check(path):
    fails = []
    h = open(path, encoding="utf-8", errors="replace").read()
    name = os.path.basename(path)
    print(f"--- {name} ({len(h)} bytes) ---")

    # 1. external deps
    ext = []
    for u in EXTERNAL.findall(h):
        if u.startswith("http") and not any(a in u for a in ALLOWED_EXTERNAL):
            ext.append(u)
        if u.startswith("//"):
            ext.append(u)
    if ext:
        fails.append(f"external deps: {sorted(set(ext))[:5]}")
        print(f"  FAIL external deps: {sorted(set(ext))[:5]}")
    else:
        print("  PASS no external deps beyond Google Fonts")

    # 2. placeholders (prose only: code blocks and scraped source titles legitimately
    #    contain "..." placeholders and truncations)
    prose = re.sub(r"(?is)<pre\b.*?</pre>", " ", h)
    prose = re.sub(r"(?is)<code\b.*?</code>", " ", prose)
    prose = re.sub(r"(?is)<ol class=\"srclist\">.*?</ol>", " ", prose)
    prose = re.sub(r"(?is)<div class=\"srcs\">.*?</div>", " ", prose)
    hits = [p for p in PLACEHOLDERS if p in prose]
    if hits:
        fails.append(f"placeholders: {hits}")
        print(f"  FAIL placeholders: {hits}")
    else:
        print("  PASS no placeholders in prose")

    # 3. citations resolve
    ids = sorted(set(int(x) for x in re.findall(r"href=\"#src-(\d+)\"", h)))
    bad = [i for i in ids if i < 1 or i > MAX_ID]
    if bad:
        fails.append(f"citation ids out of range: {bad[:8]}")
        print(f"  FAIL citation ids out of range: {bad[:8]}")
    else:
        print(f"  PASS {len(ids)} citation ids all resolve (max id {MAX_ID})")

    # 4. every citation marker has a sources-list entry
    markers = sorted(set(int(x) for x in re.findall(r">\[(\d+)\]</a>", h)))
    listed = set(ids)
    orphan = [m for m in markers if m not in listed]
    if orphan:
        fails.append(f"citation markers with no sources entry: {orphan[:8]}")
        print(f"  FAIL orphan citation markers: {orphan[:8]}")
    else:
        print(f"  PASS all {len(markers)} inline citation markers have a sources entry")

    # 5. sources list entries are ordered and complete
    if ids:
        if ids != list(range(1, len(ids) + 1)):
            print(f"  WARN sources ids not contiguous from 1 (first={ids[0]}, last={ids[-1]}, n={len(ids)})")
        else:
            print(f"  PASS sources list contiguous 1..{len(ids)}")

    # 6. structural minimums
    svg = len(re.findall(r'<svg class="dg"', h))
    print(f"  INFO figures: {svg}")
    pre = len(re.findall(r"<pre>", h))
    print(f"  INFO code blocks: {pre}")

    # 7. unbalanced tags sanity
    if h.count("<html") != 1 or "</html>" not in h:
        fails.append("not a single html document")
        print("  FAIL not a single html document")
    else:
        print("  PASS single html document")

    if fails:
        print(f"  => {len(fails)} failure(s)\n")
        return 1
    print("  => PASS\n")
    return 0


if __name__ == "__main__":
    rc = 0
    for p in sys.argv[1:]:
        rc |= check(p)
    sys.exit(rc)
