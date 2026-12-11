# Spec Review — Required Changes

1. **Pin the endpoint contract.** D3 hardcodes "GLM-5.3 TP2 lane at :8888" with no verification step. Require: confirm the endpoint is live before writing D3, record the exact model ID, quantization (EXL3 bit-width), context length, and a named fallback (e.g., serve via vLLM/llama.cpp locally) if :8888 is down. Otherwise D3 is unrunnable on day one.

2. **Resolve the offline contradiction.** Gate says "opens offline" but permits a Google Fonts link — that is not offline. Either require local font embedding or mandate a declared font-family fallback stack and test render with network blocked.

3. **Define the scraped corpus.** The citation gate says sources come from "the scraped corpus" but the spec never names it. Require a manifest: file paths, source IDs, scrape dates. An [n] citation must resolve to a manifest entry, not memory.

4. **Require a Q→deliverable traceability matrix.** "Each question answered in at least one document" is unverifiable as written. Require an explicit table mapping Q1–Q15 to specific sections/cards before drafting starts.

5. **Ban invented expected outputs in D3.** "Real commands, expected outputs" invites fabrication. Require every command in D3 to be actually executed, output captured verbatim with a date, and pasted. No output that wasn't observed.

6. **Add benchmark methodology.** The "measure" chapter specifies no warmup, iteration count, concurrency levels, batch sizes, seeds, or hardware-state controls. Without these the numbers are irreproducible and Q2/Q12 answers are anecdote.

7. **Make failures demonstrated, not described.** "Failure handling" must require actually triggering each failure (kill server, OOM the KV cache, exceed context) and recording observed behavior — not writing hypothetical remediation text.

8. **Scope the quantization experiment to reality.** The lane model is already EXL3-quantized; Q6 as written can't be answered by experiment on this box. Specify which models/bit-widths actually fit 2x DGX Spark memory and which of Q6's claims are literature-only.

9. **Pin eval tooling and versions.** Q9/D3 "evaluate" names no harness, task list, or versions. Require named benchmarks (e.g., lm-eval-harness task IDs) and the exact command lines, or the eval numbers mean nothing.

10. **Add an as-of date and staleness rule.** Pricing, model lineups, and SOTA claims (Q5, Q11, Q12, Q14) rot in months. Require an "as of" date per document and a rule that time-sensitive claims carry their source date inline.

11. **Define "settled vs unsettled" for Q14.** As written it's vibes. Require a criterion (e.g., no replicated result / actively contradicted in cited sources) so the section is checkable against the corpus.

12. **Make verification gates runnable.** "SVG geometry + overflow checks," "no missing anchors," "no external deps" name no tool, command, or threshold. Require the actual check commands (e.g., headless Chrome script path, what counts as pass) in the spec.

13. **Resolve D3's audience contradiction.** "Reader executes against their own hardware" vs "this box: 2x DGX Spark" — pick one. If machine-specific, say the reader needs equivalent hardware; if portable, mark every box-specific constant as a parameter.

14. **Resolve undefined jargon.** "Antislop card anatomy," "twodo tokens," "House style" reference skills/artifacts not present in the spec. Require explicit pointers (skill names / file paths) so the format is checkable, or define them inline.

15. **Set measurable density/size limits.** "~28-34 cards," "dense, not airy" are unfalsifiable. Set hard bounds: card count range, D2 section minimums, per-doc word or byte budget — or drop the claim.

16. **Require a feasibility pass before D3.** Confirm on the actual hardware: which models fit, TP2 behavior, KV cache sizes at stated context lengths. Spec currently assumes results it hasn't measured.

17. **Q15 is curriculum, not research.** Week/month/quarter plan should be required to cite back to Q1–Q14 answers (traceability, per item 4) rather than stand alone as opinion.

18. **Assign ownership of tradeoff claims.** Truth #6 ("only worth making where...") and Q3's "what does each cost you" demand quantified tradeoffs, not adjectives. Require any latency/quality/cost tradeoff claim to carry a number and a citation or an experiment.
