# SPEC v2 — LLM/MLOps Expert Pack (3 deliverables)

> v2 applies all 18 changes from `research/spec-review.md` (MiniMax round-1 critique). Rejected: none.

## Definition
An "LLM/MLOps expert pack" is a three-document learning system that takes a practitioner who can call an LLM API and run Python, and moves them to someone who can reason about the full serving/training/evaluation stack from mechanism up: how a transformer becomes a served endpoint, why latency and cost look the way they do, how to change behavior (prompting, retrieval, fine-tuning, post-training), how to measure it, and how to operate it reliably.
- **D1 `handbook.html`** — the high-level map: self-contained concept cards, antislop card anatomy (see §Jargon).
- **D2 `first-principles.html`** — the serving stack rebuilt from mechanism up.
- **D3 `intensive.html`** — an intensive, runnable, step-by-step process.

## Fundamental truths (corrected per review #1-3)
1. **A language model is an autoregressive next-token predictor.** Every system property (quality, latency, cost) traces to the chain: tokenization → forward pass → sampling → detokenization. The tokenizer is the root of all cost and latency accounting, because tokens, not characters or words, are the unit of everything downstream.
2. **Prefill and decode have opposite bottlenecks.** Prefill is compute-bound (large batched matmuls); decode is memory-bandwidth-bound (one token at a time, weights streamed per step). "Inference is memory-bound" is a half-truth that would teach a false universal.
3. **Behavior change is a spectrum, but not a ladder of synonyms.** SFT *is* fine-tuning; post-training *includes* SFT, preference optimization (DPO/RLHF), and RL with verifiable rewards (GRPO). The real ladder is: prompt → retrieval → adapter (LoRA) → full fine-tune → preference/RL post-training. Each rung moves spend from inference to training and from "no weights changed" to "weights changed, so you now own a model".
4. **Serving is a scheduling problem.** Throughput, latency, and cost trade against each other; no framework flag optimizes all three. Continuous batching, chunked prefill, prefix caching, and disaggregation each buy one by spending another.
5. **You cannot improve what you do not measure.** Evals are the contract between intent and behavior; leaderboards and production evals measure different things.
6. **Every abstraction trades latency for consistency.** Justified only where the failure mode it removes costs more than the latency it adds — and that comparison needs a number, not an adjective (review #18).

## Research questions (Q1–Q15; every one answered in ≥1 document)
Q1. Request → scheduler → prefill → decode → sampling → streaming: what actually happens?
Q2. Why is decode memory-bound, and how do batch size, KV cache, and paged attention change the numbers?
Q3. Concrete latency/cost knobs, and what each costs in quality (quantified).
Q4. Prompt vs retrieval vs fine-tuning: when is each required, what breaks in each?
Q5. How to pick a base model; what the open-weights ecosystem gives you.
Q6. Quantization: how, and what accuracy is lost at each bit-width/technique (this box: lane model is already EXL3-quantized → **literature-only claims flagged as such**, review #8).
Q7. MoE at train and serve time; why it is hard to serve.
Q8. Post-training (SFT, preference optimization, RLVR): mechanisms and evidence.
Q9. Evaluating LLMs and agents so the number means something; known evaluation pathologies.
Q10. What an MLOps/LLMOps pipeline must own (data, registry, observability, drift, cost, rollback); which parts get skipped.
Q11. Architecture families (dense decoder, MoE, state-space/hybrid, multimodal, SLM/edge) and tradeoffs.
Q12. Real economics (cost per token, cache hit rate, batching, hardware); levers beyond model choice.
Q13. Production failure modes (prompt injection, hallucination, drift, overload, silent degradation) + supply-chain/weight-provenance risk + PII in logs + mitigations.
Q14. What is genuinely unsettled — criterion: **not replicated across ≥2 independent cited sources, or actively contradicted in a cited source**.
Q15. Week 1 / month 1 / quarter 1 plan, each item citing back to a specific Q1–Q14 answer (review #17).

## Corpus (review #3)
Manifest at `research/corpus-manifest.md`: source ID, type, URL, title, date accessed, scrape method, local file path, record count.
Corpus lives in `/home/ivzhang/.hermes/cache/scratch/llm-pack/raw/*.jsonl` (arXiv API, arXiv via HF daily papers, Reddit via Arctic Shift, YouTube via yt-dlp + youtube-transcript-api, RSS/blogs, Hacker News via Algolia, web search + extract, enriched article bodies).
**Every [n] citation in D2/D3 resolves to a manifest entry or a numbered source with URL.** No citation from memory.

## Q → deliverable traceability matrix (review #4)
| Q | D1 cards | D2 section | D3 chapter |
|---|---|---|---|
| Q1 | Serving stack | §3 Core mechanism | Ch2 Serve, Ch3 Measure |
| Q2 | KV cache, Paged attention | §3 KV cache & memory | Ch3 Measure |
| Q3 | Batching, Prefix caching | §4 Latency/cost levers | Ch3 Measure, Ch6 Cost |
| Q4 | Prompting, RAG, LoRA | §5 Changing behavior | Ch4 Retrieval, Ch7 Adapt |
| Q5 | Model selection, Open weights | §6 Choosing a model | Ch1 Baseline |
| Q6 | Quantization | §6 Quantization | Ch5 Quantize (literature-only note) |
| Q7 | MoE | §6 Architectures | — (literature) |
| Q8 | SFT/RLHF/DPO/GRPO | §5 Post-training | Ch7 Adapt |
| Q9 | Evals, LLM-as-judge | §7 Evaluation | Ch8 Evaluate |
| Q10 | MLOps/LLMOps | §8 Operating it | Ch9 Observe, Ch10 Harden |
| Q11 | Architectures | §6 Architectures | Ch1 Baseline |
| Q12 | Cost per token | §4 Economics | Ch6 Cost |
| Q13 | Security, Failure modes | §9 Failure modes | Ch10 Harden |
| Q14 | Open questions | §10 Open questions | — |
| Q15 | — | §11 30/60/90-day plan | — |

## D3 execution contract (review #5, #6, #7, #9, #13, #16)
- **No invented output.** Every command in D3 is executed on this box, output captured verbatim (with date), and pasted. Anything not observed is marked as "expected, not observed".
- **Benchmark methodology pinned:** warmup N=3, measured iterations N=10, concurrency levels {1,2,4,8}, fixed prompt set, fixed seed for sampling (temperature=0), hardware state recorded (`nvidia-smi` snapshot), timestamp, model ID, endpoint URL.
- **Failures demonstrated:** each failure chapter records an actually-triggered failure (context overflow, malformed request, server down) and the observed response/error — not hypothetical remediation.
- **Eval tooling pinned:** named harness + task IDs + version, or a self-contained deterministic eval script with the exact command line.
- **Audience:** portable by default; every box-specific constant (model ID, ports, GPU count) is a stated parameter with this box's value as the default.
- **Endpoint contract:** D3 verifies the endpoint is live as its first step, records model ID / quantization / context length, and names a fallback (llama.cpp or vLLM) if the lane is down.
- **Feasibility pass first:** before D3 is written, measure on this box which model/quant/context combinations fit 2x DGX Spark memory.

## Load-bearing claim, defined (review #19)
A claim is load-bearing, and therefore requires an `[n]` citation or an executed
measurement, if it is any of:
1. **Any number** presented as a fact (latency, throughput, token counts, memory, cost,
   accuracy, parameter counts, bit-widths, dates, versions).
2. **Any causal or comparative claim** ("X causes Y", "X is faster than Y", "X trades A
   for B") — including claims about what a technique does or does not improve.
3. **Any performance figure**, especially one attributed to a paper, a vendor or a
   leaderboard.
4. **Any statement about what a tool, engine or format does**, including negative claims
   ("does not perform prefix caching", "cannot resolve custom properties").
Claims that are definitional, structural or navigational do not need citations.

## Verification gates (runnable — review #12)
```
python3 build/check_diagrams.py <html>   # exit 0; every <svg class="dg"> has viewBox>0, >=3 text, >=3 shapes; 0 unconsumed <!--Dn--> anchors
python3 build/check_overflow.py  <html>   # exit 0; no SVG text crosses viewBox edges
python3 build/check_html.py      <html>   # exit 0; self-contained: 0 external <script src>/<link href> except fonts; all [n] citations resolve to Sources; no TODO/TBD
chromium --headless=new --dump-dom file://<html> >/dev/null   # renders without network
```
Fonts: declared fallback stack `Fraunces, Georgia, serif` / `IBM Plex Mono, monospace`; Google Fonts link is the single permitted external ref and the page is explicitly labeled as requiring network for Fraunces (review #2).

## Density limits (review #15)
- D1: 28–34 cards, each with ≥1 mechanical SVG, ≥1 ELI5 line, ≥1 "use it today" line.
- D2: ≥10 sections, ≥8 inline SVG figures, ≥40 numbered sources.
- D3: ≥9 chapters, ≥25 executed commands, ≥8 verbatim captured outputs.
- All three: ≤2 font families, dense layout, print-ready.

## Jargon pointers (review #14)
- **Antislop card anatomy** = skill `media/antislop-card-deck` + `references/card-format.md`: card fields (what it is / ELI5+analogy / use it today), mechanical SVG rules.
- **Twodo tokens** = skill `design/twodo-house-style`: `--bg:#F6F2E9; --surface:rgba(33,29,24,.04); --ink:#211D18; --ink-soft:#57524A; --ink-faint:#6E685A; --border:rgba(33,29,24,.12); --sage:#5C6E4E; --peach:#C1633C; --gold:#B8842A` + Fraunces/IBM Plex Mono.
- **Dense, not airy** = fill the page; no sparse layouts.

## As-of date and staleness (review #10)
Every document header carries **As of: 2026-12-11**. Time-sensitive claims (pricing, model lineups, SOTA) carry the source's date inline and are listed in a "Time-sensitive claims" table with their as-of dates.
