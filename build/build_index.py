#!/usr/bin/env python3
"""Build index.html — the pack index / site landing page."""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import house

ROOT = "/home/ivzhang/llm-expert-pack"
OUT = os.path.join(ROOT, "index.html")

DOCS = [
    ("handbook.html", "The LLM Engineer's Handbook",
     "Thirty-two self-contained concept cards across sixteen buckets. Each card states the "
     "mechanism, gives a plain-language version, says why it matters in practice, and ends "
     "with an action you can take this week. One mechanical SVG diagram per card.",
     "19 pages PDF"),
    ("first-principles.html", "The LLM Serving Stack From First Principles",
     "How a prompt becomes tokens on a GPU: tokenization, the forward pass, KV cache, "
     "batching, and the arithmetic that decides your latency and your bill. Every load-bearing "
     "claim carries a citation into a numbered sources list.",
     "22 pages PDF"),
    ("intensive.html", "Intensive: Serve, Measure, Cache, Evaluate, Agentise, Harden",
     "Ten runnable chapters against a live endpoint: verify the contract, benchmark with a "
     "pinned method, detect cache hits, build retrieval, pick a behaviour-change rung, ship a "
     "deterministic eval, add a bounded agent loop, instrument cost, and trigger each failure "
     "on purpose. Every code block was executed, not written from memory.",
     "41 pages PDF"),
]

MEASURED = [
    (1, "4.6491 s", "5.0054 s", "6.6114 s", "51.099"),
    (2, "7.0956 s", "7.5426 s", "8.6934 s", "65.691"),
    (4, "10.4328 s", "11.0705 s", "12.5394 s", "84.511"),
    (8, "28.7907 s", "18.8294 s", "126.3349 s", "53.061"),
    (16, "25.6027 s", "23.4616 s", "39.0211 s", "106.763"),
]


def main():
    cards = json.load(open(os.path.join(ROOT, "research", "cards.json")))
    buckets = sorted({c["bucket_title"] for c in cards})

    parts = ["""
<p class="lead">A three-document learning system for LLM engineering and MLOps, built from a
scraped corpus of 11,835 unique records across arXiv, Hugging Face papers, Reddit, YouTube,
vendor engineering blogs and Hacker News. Every load-bearing claim resolves to a numbered
source. Every number was measured on a real 2x DGX Spark box, not recalled.</p>

<div class="grid2">
<div>
<div class="lab mono" style="font-size:11px;color:var(--ink-faint);letter-spacing:.08em;text-transform:uppercase">Corpus</div>
<p style="font-size:14.5px">11,835 unique records scraped, 12,128 citable sources, 4,947 of them
papers. Distilled into 739 reusable concepts, then curated down to 32 cards. The method,
per-file counts and known gaps are in
<a class="src" href="research/corpus-manifest.md">research/corpus-manifest.md</a>.</p>
</div>
<div>
<div class="lab mono" style="font-size:11px;color:var(--ink-faint);letter-spacing:.08em;text-transform:uppercase">Verification</div>
<p style="font-size:14.5px">All three documents pass an automated gate: self-contained HTML, no
external dependencies beyond one font link, every SVG figure checked for geometry and text
overflow, every citation id resolving, and every code block in the intensive guide executed
against the live endpoint (24 of 24 passing).</p>
</div>
</div>"""]

    # document cards
    parts.append('<h2 id="docs"><span class="num">01</span>The three documents</h2>')
    parts.append('<div class="cardgrid">')
    for href, title, desc, meta in DOCS:
        parts.append(f"""
<article class="card">
  <span class="pill">document</span>
  <h3><a class="src" href="{href}">{title}</a></h3>
  <p class="what">{desc}</p>
  <div class="lab">Also available</div>
  <p class="use">{meta}, linked from the document header.</p>
</article>""")
    parts.append("</div>")

    # measured
    parts.append("""
<h2 id="measured"><span class="num">02</span>Measured, not asserted</h2>
<p class="lead">Concurrency sweep on the endpoint under test: model
<code>GLM-5.3-Flash-EXL3</code>, <code>context_length=1048576</code>, host
<code>spark-44e7</code> with one NVIDIA GB10, driver 580.173.02. Method: warmup 3, 10 measured
rounds, 20 distinct prompts, temperature 0, <code>max_tokens=256</code>, single host.
The raw output is in <code>research/raw/measure.json</code>.</p>
<table>
<thead><tr><th>concurrency</th><th class="num">latency mean</th><th class="num">p50</th><th class="num">max</th><th class="num">tok/s</th></tr></thead>
<tbody>""")
    for c, mean, p50, mx, tps in MEASURED:
        hl = ' style="background:rgba(193,99,60,.07)"' if c == 8 else ""
        parts.append(f'<tr{hl}><td>{c}</td><td class="num">{mean}</td><td class="num">{p50}</td>'
                     f'<td class="num">{mx}</td><td class="num">{tps}</td></tr>')
    parts.append("</tbody></table>")
    parts.append("""
<p>The concurrency 8 row is the interesting one: aggregate throughput falls below the
concurrency 4 row and a single request stalls at 126.3349 seconds. That is queueing, not
arithmetic. Other measured facts: streaming time to first token 0.1494 s mean with 57.754 ms
between later tokens; <code>usage.cached_tokens</code> stayed at 0 across cold, identical-prefix
and changed-prefix requests, so this engine performs no prefix reuse; the deterministic eval
scored 8 of 8; an oversized context returns
<code>context_length_exceeded</code> naming the 1048576 window; and an unknown model id
returns HTTP 200 while silently serving the default model.</p>""")

    # buckets
    parts.append(f'<h2 id="buckets"><span class="num">03</span>Handbook coverage</h2>'
                 f'<p class="lead">{len(cards)} cards across {len(buckets)} buckets: '
                 + ", ".join(buckets) + ".</p>")

    # artefacts
    parts.append("""
<h2 id="artefacts"><span class="num">04</span>Artefacts</h2>
<table>
<thead><tr><th style="width:34%">File</th><th>What it is</th></tr></thead>
<tbody>
<tr><td><a class="src" href="research/corpus-manifest.md">research/corpus-manifest.md</a></td><td>Scrape method per file, record counts, loop accounting, and the known gaps in coverage.</td></tr>
<tr><td><a class="src" href="research/spec.md">research/spec.md</a></td><td>The specification the documents were built against, including the question-to-section traceability matrix and the definition of a load-bearing claim.</td></tr>
<tr><td><a class="src" href="research/spec-review.md">research/spec-review.md</a></td><td>The adversarial spec critique. All 20 findings were accepted and applied.</td></tr>
<tr><td><a class="src" href="research/cards.json">research/cards.json</a></td><td>The 32 selected cards with their bucket, mechanism, plain-language version, practical action, facts and sources.</td></tr>
<tr><td><a class="src" href="research/raw/measure.json">research/raw/</a></td><td>Raw harness output behind every number quoted above: concurrency sweep, streaming timings, cache probe, deterministic eval and the triggered failures.</td></tr>
<tr><td><a class="src" href="build/bench.py">build/</a></td><td>The benchmark harness and the three checkers, so the numbers can be reproduced rather than believed.</td></tr>
</tbody></table>""")

    body = "\n".join(parts)
    toc = ('<a href="#docs">The documents</a><a href="#measured">Measured data</a>'
           '<a href="#buckets">Handbook coverage</a><a href="#artefacts">Artefacts</a>')
    out = house.shell(
        "LLM / MLOps Expert Pack",
        "Three documents that take you from calling an API to reasoning about the whole "
        "serving, training and evaluation stack. Grounded in a scraped corpus, measured on "
        "real hardware, and verified end to end.",
        [("Documents", 3), ("Sources", "12,128"), ("Cards", len(cards)),
         ("Code blocks", "24/24 executed"), ("As of", "2026-12-11")],
        toc, body)
    open(OUT, "w", encoding="utf-8").write(out)
    print(f"wrote {OUT} ({len(out)} bytes)")


if __name__ == "__main__":
    main()
