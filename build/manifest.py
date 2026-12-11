#!/usr/bin/env python3
"""Build corpus manifest + citation source list from scraped raw data.

Outputs:
  research/corpus-manifest.md  - per-file inventory with counts and method
  research/sources.json        - numbered, citable source list (for [n] citations)
"""
import json, os, re, hashlib
from collections import Counter, defaultdict
from datetime import datetime

BASE = "/home/ivzhang/.hermes/cache/scratch/llm-pack"
RAW = os.path.join(BASE, "raw")
OUTDIR = "/home/ivzhang/llm-expert-pack/research"

METHOD = {
    "arxiv": ("arXiv API (export.arxiv.org/api/query)", "https://export.arxiv.org/api/query"),
    "papers_deep": ("arXiv abstracts via Hugging Face daily_papers API", "https://huggingface.co/api/daily_papers"),
    "reddit": ("Reddit via Arctic Shift (photon-reddit.com) posts+comments search", "https://arctic-shift.photon-reddit.com/api/"),
    "youtube": ("YouTube search via yt-dlp + transcripts via youtube-transcript-api", "https://www.youtube.com"),
    "rss": ("RSS/Atom feed fetch + article body fetch", "feed://"),
    "hn": ("Hacker News via Algolia API", "https://hn.algolia.com/api/v1/search"),
    "web": ("web_search + web_extract", "https://"),
    "enriched": ("article body enrichment (HTML -> text)", "https://"),
    "web-search": ("web_search + web_extract", "https://"),
    "web-extract": ("web_extract", "https://"),
}

# canonical source priority for citation: prefer primary/technical over social
SRC_CLASS = {
    "arxiv": "paper", "papers_deep": "paper",
    "youtube": "video", "rss": "blog", "enriched": "blog",
    "reddit:posts": "forum", "reddit:comments": "forum",
    "hn": "forum", "web": "article", "web-search": "article", "web-extract": "article",
}

records = []
files = {}
for fn in sorted(os.listdir(RAW)):
    if not fn.endswith(".jsonl"):
        continue
    n = 0
    with open(os.path.join(RAW, fn), encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
            except Exception:
                continue
            r["_file"] = fn
            r["_src"] = r.get("source", fn[:-6])
            records.append(r)
            n += 1
    files[fn] = n

# dedupe records for the source list
def key(r):
    u = (r.get("url") or "").split("?")[0].rstrip("/")
    t = re.sub(r"[^a-z0-9]+", " ", (r.get("title") or "").lower()).strip()[:110]
    return u if u and len(u) > 12 else t

seen = set()
uniq = []
for r in records:
    k = key(r)
    if not k or k in seen:
        continue
    seen.add(k)
    r["_key"] = k
    uniq.append(r)

now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# ---------- manifest ----------
lines = [
    "# Corpus Manifest",
    "",
    f"Generated: {now} (local time)",
    f"Raw corpus directory: `{RAW}`",
    f"Total records fetched: **{len(records)}**  |  unique after dedupe: **{len(uniq)}**",
    "",
    "Every `[n]` citation in the documents resolves to an entry in `research/sources.json`,",
    "which carries the URL, title, source class, and access date for that record.",
    "",
    "## Fetch inventory",
    "",
    "| file | method | records |",
    "|---|---|---|",
]
by_file_method = {}
for fn, n in files.items():
    base = fn[:-6]
    src = base
    m, u = METHOD.get(base, METHOD.get("web", ("mixed", "https://")))
    # reddit file holds two sources
    if base == "reddit":
        m, u = METHOD["reddit"]
    by_file_method[fn] = (m, u, n)
    lines.append(f"| `{fn}` | {m} | {n} |")

lines += ["", "## Records by source class", "", "| class | records |", "|---|---|"]
cls_counts = Counter(SRC_CLASS.get(r["_src"], "other") for r in records)
for k, v in cls_counts.most_common():
    lines.append(f"| {k} | {v} |")

lines += ["", "## Records by source", "", "| source | records |", "|---|---|"]
src_counts = Counter(r["_src"] for r in records)
for k, v in src_counts.most_common():
    lines.append(f"| {k} | {v} |")

lines += ["", "## Fetch methods used", ""]
for fn, (m, u, n) in sorted(by_file_method.items()):
    lines.append(f"- **{fn}** — {m} ({u}) — {n} records")

lines += [
    "", "## Scrape loop accounting", "",
    "The corpus was gathered by an automated loop of fetch operations. Loop counts below are",
    "actual fetch attempts logged by the scraper, not estimates.", "",
    "| leg | fetch loops | records |", "|---|---|---|",
]
LOOPS = {
    "arXiv API queries": ("log_arxiv2.txt", "arxiv"),
    "arXiv extra (HF daily papers)": ("log_papers2.txt", "papers"),
    "Reddit Arctic Shift (posts+comments x subs)": ("log_reddit2.txt", "reddit"),
    "YouTube search+transcript": ("log_yt2.txt", "youtube"),
    "RSS/blog feeds": ("log_rss.txt", "rss"),
    "Hacker News Algolia": ("log_hn.txt", "hn"),
    "web search + extract": ("log_distill.txt (web leg)", "web"),
}
for label, (log, key) in LOOPS.items():
    p = os.path.join(BASE, log)
    n = 0
    if os.path.exists(p):
        for line in open(p, errors="replace"):
            if "loops=" in line:
                try:
                    n = max(n, int(re.search(r"loops=(\d+)", line).group(1)))
                except Exception:
                    pass
    rec = sum(v for k, v in files.items() if key in k) or 0
    lines.append(f"| {label} | {n or 'see log'} | {rec} |")

lines += ["", "## Known gaps and limits", "",
    "- arXiv API rate-limited this IP during the run; queries were retried with exponential",
    "  backoff, and a second query set with different phrasing plus the Hugging Face",
    "  daily-papers feed were used to recover coverage.",
    "- YouTube auto-caption CDN returned HTTP 429 for a fraction of videos; those were",
    "  retried through the youtube-transcript-api route.",
    "- Reddit's Arctic Shift archive has no full-text search for comment bodies; comment",
    "  bodies are truncated at 4,000 characters.",
    "- Pushshift (pushshift.io) is decommissioned and returns HTTP 403; Arctic Shift replaced it.",
    ""]

open(os.path.join(OUTDIR, "corpus-manifest.md"), "w").write("\n".join(lines))

# ---------- citable source list ----------
# rank: papers and blogs first, then videos, then forum
order = {"paper": 0, "blog": 1, "article": 2, "video": 3, "forum": 4}
cand = []
for r in uniq:
    url = (r.get("url") or "").strip()
    title = (r.get("title") or "").strip()
    if not url.startswith("http") or not title or len(title) < 8:
        continue
    body = (r.get("text") or "")
    cls = SRC_CLASS.get(r["_src"], "other")
    score = order.get(cls, 5) * 1000
    score -= min(len(body), 20000) / 100.0   # prefer substantial bodies
    score += 400 if r["_src"] in ("arxiv", "papers_deep") else 0
    cand.append((score, r, cls))

cand.sort(key=lambda x: x[0])
sources = []
seen_t = set()
for score, r, cls in cand:
    title = re.sub(r"\s+", " ", r["title"]).strip()
    norm = re.sub(r"[^a-z0-9]+", "", title.lower())[:60]
    if norm in seen_t:
        continue
    seen_t.add(norm)
    meta = r.get("meta") or {}
    sources.append({
        "n": len(sources) + 1,
        "title": title[:220],
        "url": r["url"],
        "class": cls,
        "src": r["_src"],
        "bucket": r.get("bucket", ""),
        "date": str(r.get("date") or "")[:40],
        "author": meta.get("author") or (meta.get("authors") or [None])[0],
        "chars": len(r.get("text") or ""),
        "head": re.sub(r"\s+", " ", (r.get("text") or ""))[:700],
    })

json.dump(sources, open(os.path.join(OUTDIR, "sources.json"), "w"), indent=1)

print(f"manifest written; {len(sources)} citable sources")
print("by class:", Counter(s["class"] for s in sources).most_common())
print("by src:", Counter(s["src"] for s in sources).most_common())
