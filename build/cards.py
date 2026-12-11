#!/usr/bin/env python3
"""Select + merge distilled concepts into the D1 handbook card set.

Input:  distilled*.jsonl (all passes)
Output: research/cards.json  — ordered, deduped, self-contained card definitions
         research/buckets.md  — the high-level concept taxonomy

Selection rules:
  - one concept per card (dedupe on concept name + near-duplicate text)
  - bucket balance: cap per bucket so no bucket dominates
  - require all antislop fields non-empty and reasonably specific
"""
import json, os, re, glob, collections

DIST = "/home/ivzhang/.hermes/cache/scratch/llm-pack"
OUT = "/home/ivzhang/llm-expert-pack/research"

BUCKET_TITLE = {
    "inference_serving": "Serving the model",
    "kv_cache_memory": "KV cache and memory",
    "quantization": "Quantization and small models",
    "architectures": "Architecture families",
    "tokenization": "Tokenization and tooling",
    "training_scaling": "Training and scaling",
    "post_training_rlhf": "Post-training",
    "data_pipeline": "Data pipeline",
    "retrieval_rag": "Retrieval and RAG",
    "agents_tools": "Agents and tools",
    "evaluation": "Evaluation",
    "observability_mlops": "Observability and MLOps",
    "security_safety": "Security and safety",
    "economics_cost": "Economics and cost",
    "hardware_infra": "Hardware and infrastructure",
    "open_questions": "Open questions",
}

BUCKET_ORDER = [
    "inference_serving", "kv_cache_memory", "quantization", "moe", "long_context",
    "architectures", "tokenization", "training_scaling", "post_training_rlhf",
    "data_pipeline", "retrieval_rag", "agents_tools", "evaluation", "efficiency_slm",
    "multimodal", "observability_mlops", "security_safety", "economics_cost",
    "hardware_infra", "ecosystem_tools", "open_questions",
]

# Merge the 21 raw buckets into 14 display buckets so every card group has 2-3 cards.
MERGE = {
    "inference_serving": "inference_serving",
    "kv_cache_memory": "kv_cache_memory",
    "long_context": "kv_cache_memory",
    "quantization": "quantization",
    "efficiency_slm": "quantization",
    "moe": "architectures",
    "architectures": "architectures",
    "multimodal": "architectures",
    "tokenization": "tokenization",
    "ecosystem_tools": "tokenization",
    "training_scaling": "training_scaling",
    "post_training_rlhf": "post_training_rlhf",
    "data_pipeline": "data_pipeline",
    "retrieval_rag": "retrieval_rag",
    "agents_tools": "agents_tools",
    "evaluation": "evaluation",
    "observability_mlops": "observability_mlops",
    "security_safety": "security_safety",
    "economics_cost": "economics_cost",
    "hardware_infra": "hardware_infra",
    "open_questions": "open_questions",
}

DISPLAY_ORDER = [
    "inference_serving", "kv_cache_memory", "quantization", "architectures",
    "tokenization", "training_scaling", "post_training_rlhf", "data_pipeline",
    "retrieval_rag", "agents_tools", "evaluation", "observability_mlops",
    "security_safety", "economics_cost", "hardware_infra", "open_questions",
]

REQUIRED = ("concept", "what", "why", "eli5", "use_today")


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def key(r):
    return norm(r.get("concept"))[:70]


def load():
    rows = []
    for p in glob.glob(os.path.join(DIST, "distilled*.jsonl")):
        for line in open(p, encoding="utf-8", errors="replace"):
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
            except Exception:
                continue
            rows.append(r)
    return rows


MECHANISM = re.compile(r"\b(algorithm|mechanism|schedul|cache|memory|attention|quantiz|architect|"
                       r"throughput|latency|prefill|decode|token|kernel|parallel|batch|optimiz|"
                       r"gradient|fine-tun|reinforcement|retriev|embed|inference|training|dataset|"
                       r"benchmark|evaluation|metric|trade-?off|bottleneck|complexity|matrix|"
                       r"tensor|router|expert|sampling|distill|quantiz|fp4|int4|int8|kv)\b", re.I)

ANNOUNCE = re.compile(r"\b(announc|introduc|launch|partnership|announc|available now|new release|"
                      r"announces|unveil|is proud to|powered by|in partnership|sign up|webinar|"
                      r"try it|demo day|funding|raises|series [abc]|hires|joins the team)\b", re.I)

PRODUCTISH = re.compile(r"\b(voice ai|3d generation|image generation|video generation|meme|"
                        r"marketing|ecommerce|e-commerce|advertis|game|roleplay|companion)\b", re.I)


def quality(r):
    """Score how good a card this concept would make."""
    s = 0
    for f in REQUIRED:
        v = (r.get(f) or "").strip()
        if not v:
            return -1
        s += 1
    w = r.get("what") or ""
    # specificity: longer "what" with concrete nouns scores better
    s += min(len(w) // 40, 4)
    if re.search(r"\d", w):
        s += 1
    if r.get("tools"):
        s += 1
    if r.get("facts"):
        s += 1
    # mechanism over announcement
    nmech = len(set(m.group(0).lower() for m in MECHANISM.finditer(w + " " + (r.get("eli5") or ""))))
    nann = len(set(m.group(0).lower() for m in ANNOUNCE.finditer(w + " " + (r.get("eli5") or ""))))
    s += min(nmech, 4)
    s -= 3 * min(nann, 2)
    if PRODUCTISH.search(w):
        s -= 2
    srcs = r.get("sources") or []
    if srcs:
        s += 1
        # prefer primary sources (paper/blog) over forum
        cls = srcs[0].get("src", "")
        if cls in ("arxiv", "papers_deep", "arxiv_listing", "arxiv_extra"):
            s += 4
        elif cls in ("rss", "enriched"):
            s += 1
    return s


def main():
    rows = load()
    print(f"loaded {len(rows)} concepts")

    # dedupe by concept key, keeping the highest-quality version
    best = {}
    for r in rows:
        if not all((r.get(f) or "").strip() for f in REQUIRED):
            continue
        k = key(r)
        if not k:
            continue
        q = quality(r)
        if q < 0:
            continue
        if k not in best or q > best[k][0]:
            best[k] = (q, r)
    print(f"unique usable: {len(best)}")

    by_bucket = collections.defaultdict(list)
    for k, (q, r) in best.items():
        raw = r.get("bucket", "open_questions")
        merged = MERGE.get(raw, raw)
        r["_raw_bucket"] = raw
        r["bucket"] = merged
        by_bucket[merged].append((q, r))

    # proportional allocation over the 16 display buckets: min 2, max 3, total 32
    TOTAL_TARGET = 32
    elig = [b for b in DISPLAY_ORDER if len(by_bucket.get(b, [])) >= 1]
    avail = {b: len(by_bucket.get(b, [])) for b in DISPLAY_ORDER}
    quota = {b: 0 for b in DISPLAY_ORDER}
    for b in elig:
        quota[b] = 1
    # distribute the remainder by availability, never exceeding max or availability
    # floor of 2 per bucket where possible, then distribute the rest by availability
    for b in elig:
        if avail[b] >= 2 and quota[b] < 2:
            quota[b] = 2
    left = TOTAL_TARGET - sum(quota.values())
    while left > 0:
        cands = [b for b in elig if quota[b] < min(3, avail[b])]
        if not cands:
            break
        # pick the bucket with the most unused capacity relative to its size
        b = max(cands, key=lambda x: (avail[x] - quota[x], avail[x]))
        quota[b] += 1
        left -= 1
    selected = []
    for b in DISPLAY_ORDER:
        items = sorted(by_bucket.get(b, []), key=lambda x: -x[0])
        selected.extend((b, q, r) for q, r in items[:quota[b]])

    cards = []
    for i, (b, q, r) in enumerate(selected, 1):
        srcs = r.get("sources") or []
        cards.append({
            "id": i,
            "bucket": b,
            "bucket_title": BUCKET_TITLE.get(b, b.replace("_", " ")),
            "raw_bucket": r.get("_raw_bucket", b),
            "concept": (r.get("concept") or "").strip(),
            "what": (r.get("what") or "").strip(),
            "why": (r.get("why") or "").strip(),
            "eli5": (r.get("eli5") or "").strip(),
            "use_today": (r.get("use_today") or "").strip(),
            "facts": [f for f in (r.get("facts") or []) if f][:4],
            "tools": [t for t in (r.get("tools") or []) if t][:6],
            "sources": [{"url": s.get("url"), "title": s.get("title"), "src": s.get("src"),
                         "date": s.get("date")} for s in srcs[:2]],
        })

    # order by bucket order then quality
    cards.sort(key=lambda c: (DISPLAY_ORDER.index(c["bucket"]) if c["bucket"] in DISPLAY_ORDER else 99,
                               -len(c["what"])))
    for i, c in enumerate(cards, 1):
        c["id"] = i

    json.dump(cards, open(os.path.join(OUT, "cards.json"), "w"), indent=1)

    counts = collections.Counter(c["bucket"] for c in cards)
    md = ["# Concept buckets", "", f"{len(cards)} cards across {len(counts)} buckets.", "",
          "| bucket | title | cards |", "|---|---|---|"]
    for b in DISPLAY_ORDER:
        if counts.get(b):
            md.append(f"| `{b}` | {BUCKET_TITLE.get(b, b)} | {counts[b]} |")
    md += ["", "## Card titles by bucket", ""]
    for b in DISPLAY_ORDER:
        items = [c for c in cards if c["bucket"] == b]
        if not items:
            continue
        md.append(f"### {BUCKET_TITLE.get(b, b)}")
        md.append("")
        for c in items:
            md.append(f"- **{c['concept']}** — {c['eli5'][:110]}")
        md.append("")
    open(os.path.join(OUT, "buckets.md"), "w").write("\n".join(md))

    print(f"wrote {len(cards)} cards -> cards.json")
    for b, n in counts.most_common():
        print(f"  {b}: {n}")


if __name__ == "__main__":
    main()
