# html-dump

Standalone HTML documents published via GitHub Pages: <https://izzyco.github.io/html-dump/>

## LLM / MLOps Expert Pack (2026-12-11)

| Document | PDF | What it is |
|---|---|---|
| [handbook.html](handbook.html) | [pdf](handbook.pdf) | 32 self-contained concept cards across 16 buckets: mechanism, plain-language version, why it matters, an action to take this week, one mechanical SVG diagram per card. |
| [first-principles.html](first-principles.html) | [pdf](first-principles.pdf) | The LLM serving stack rebuilt from mechanism up. Every load-bearing claim carries a citation into a numbered sources list. |
| [intensive.html](intensive.html) | [pdf](intensive.pdf) | Ten runnable chapters against a live endpoint. Every code block was executed, not written from memory (24 of 24 passing). |

Built from a scraped corpus of 11,835 unique records (12,128 citable sources, 4,947 of them
papers) across arXiv, Hugging Face papers, Reddit, YouTube, vendor engineering blogs and
Hacker News. Every number quoted was measured on a 2x DGX Spark box.

### Where the provenance lives

- [`research/corpus-manifest.md`](research/corpus-manifest.md) — scrape method per file, record counts, loop accounting, known coverage gaps.
- [`research/spec.md`](research/spec.md) — the spec the documents were built against, with the question-to-section traceability matrix.
- [`research/spec-review.md`](research/spec-review.md) — the adversarial spec critique; all 20 findings were accepted and applied.
- [`research/cards.json`](research/cards.json) — the 32 selected cards with sources.
- [`research/raw/`](research/raw/) — raw harness output behind every number: concurrency sweep, streaming timings, cache probe, deterministic eval, triggered failures.
- [`build/`](build/) — the benchmark harness and the three checkers, so the numbers can be reproduced rather than believed.

The full 9.7 MB scraped citation database is intentionally not published; each document's
numbered Sources list carries the title, URL and date for every citation inline.

### Verification

```
python3 build/check_diagrams.py <html>   # SVG geometry, anchors consumed
python3 build/check_overflow.py  <html>   # no SVG text past the viewBox
python3 build/check_html.py      <html>   # self-contained, citations resolve
python3 build/verify_d3.py                # every code block executed
```

The HTML files are self-contained: the only external reference is one Google Fonts link.
