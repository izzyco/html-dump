#!/usr/bin/env python3
"""Citation lookup over research/sources.json.

Usage:
  cite.py search "<query>" [limit]   # ranked sources with url + snippet
  cite.py show <n> [n2 ...]          # full source records
  cite.py grep "<exact phrase>"      # sources whose body contains the phrase
  cite.py stats                      # corpus inventory
"""
import json, os, re, sys
from collections import Counter

SRC = "/home/ivzhang/llm-expert-pack/research/sources.json"
S = json.load(open(SRC))


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


IDX = [(norm(s["title"]), s) for s in S]


def search(q, limit=8):
    terms = norm(q).split()
    scored = []
    for t, s in IDX:
        blob = f"{t} {norm(s.get('head',''))} {norm(s.get('bucket',''))}"
        hit = sum(1 for x in terms if x in blob)
        if not hit:
            continue
        # reward title matches + class
        score = hit * 2 + (3 if all(x in t for x in terms) else 0)
        if s["class"] == "paper":
            score += 2
        scored.append((score, s))
    scored.sort(key=lambda x: (-x[0], -x[1].get("chars", 0)))
    out = []
    for _, s in scored[:limit]:
        out.append(s)
    for s in out:
        print(f"[{s['n']}] {s['title']}")
        print(f"    class={s['class']} src={s['src']} bucket={s.get('bucket','')} chars={s['chars']}")
        print(f"    {s['url']}")
        h = re.sub(r"\s+", " ", s.get("head", ""))[:260]
        print(f"    > {h}")
    if not out:
        print("(no match)")
    return out


def show(nums):
    for n in nums:
        s = S[n - 1]
        print(f"===== [{n}] =====")
        print(f"title : {s['title']}")
        print(f"url   : {s['url']}")
        print(f"class : {s['class']}  src: {s['src']}  bucket: {s.get('bucket','')}")
        print(f"date  : {s.get('date','')}")
        print(f"chars : {s['chars']}")
        print(f"body  : {re.sub(chr(10),' ',s.get('head',''))[:1200]}")


def grep(phrase, limit=10):
    p = norm(phrase)
    n = 0
    for s in S:
        if p in norm(s.get("head", "")):
            n += 1
            print(f"[{s['n']}] {s['title']}")
            print(f"    {s['url']}")
            idx = norm(s.get("head", "")).find(p)
            print(f"    > ...{s.get('head','')[max(0,idx-120):idx+260]}...")
            if n >= limit:
                break
    if not n:
        print("(no match)")


def stats():
    print("total sources:", len(S))
    for k, v in Counter(s["class"] for s in S).most_common():
        print(f"  {k}: {v}")
    print("by source:")
    for k, v in Counter(s["src"] for s in S).most_common():
        print(f"  {k}: {v}")
    print("top buckets:")
    for k, v in Counter(s.get("bucket", "") for s in S).most_common(25):
        print(f"  {k}: {v}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "stats"
    if cmd == "search":
        search(" ".join(sys.argv[2:]), int(sys.argv[-1]) if sys.argv[-1].isdigit() and len(sys.argv) > 3 else 8)
    elif cmd == "show":
        show([int(x) for x in sys.argv[2:]])
    elif cmd == "grep":
        grep(" ".join(sys.argv[2:]))
    else:
        stats()
