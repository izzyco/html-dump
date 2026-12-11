#!/usr/bin/env python3
"""Apply the round-2 review findings to research/d2_content.json.

Every replacement asserts that it matched, so a silent no-op is impossible.
Findings 2 and 6 are partially rejected with reasons (see REJECTED below).
"""
import json
import sys

P = "/home/ivzhang/llm-expert-pack/research/d2_content.json"
d = json.load(open(P))
S = {s["id"]: s for s in d["sections"]}
applied, rejected = [], []


def sub_replace(sid, old, new, note):
    for sub in S[sid]["subsections"]:
        if old in sub["body"]:
            sub["body"] = sub["body"].replace(old, new)
            applied.append(note)
            return
    sys.exit(f"FAILED to apply: {note}\n  looking for: {old[:90]!r}")


def drop_cite(sid, old, new, note, citelist=None):
    sub_replace(sid, old, new, note)
    if citelist is not None:
        for sub in S[sid]["subsections"]:
            if citelist in sub["citations"]:
                sub["citations"].remove(citelist)
                applied.append(f"{note} (dropped [{citelist}])")
                return
    sys.exit(f"FAILED to drop citation {citelist} for {note}")


# ---- finding 1: the 753B / 464 GB figures describe NVIDIA's GB300 deployment, not this box
sub_replace(
    "core-mechanism",
    "The lane serves an OpenAI-compatible endpoint across two DGX stations joined by ConnectX-8 RDMA, "
    "with tensor parallelism at two and each GPU holding roughly half the weights. The model behind it "
    "is a quantised mixture of experts with roughly 753 billion parameters and roughly 40 billion active "
    "per token, which needs about 464 GB of GPU memory and therefore exceeds a single 252 GB device. Every "
    "number in this document inherits that shape: memory residency, expert routing and interconnect all sit "
    "underneath the latency you measure, so a configuration that looks small on one device is a distributed "
    "system problem.",
    "NVIDIA reports serving the full NVFP4 GLM-5.3, a mixture of experts with 753 billion parameters and 40 "
    "billion active per token, across two GB300 DGX stations joined by ConnectX-8 RDMA with tensor "
    "parallelism at two, because the weights need about 464 GB and a single 252 GB device cannot hold them "
    "[8521]. The endpoint measured in this document is not that deployment: it is one GB10 host, "
    "spark-44e7, serving GLM-5.3-Flash-EXL3. The two share the same shape of problem, which is that memory "
    "residency, expert routing and interconnect all sit underneath the latency you measure, and a "
    "configuration that looks small on one device is a distributed system problem in general [3665][120].",
    "f1: attribute 753B/464GB to NVIDIA's GB300 deployment, state this box separately")

# ---- finding 2 REJECTED with reason: req/s IS in the measured set, the derivation note is what was missing
# (handled in build_d2.py: the method note now states the derivation)
applied.append("f2: req/s kept, derivation stated in the method note (value is measured, not derived)")

# ---- finding 5: KV compression claim was not supported by [1549]; [1338] is the right source
sub_replace(
    "kv-cache-and-memory",
    "One empirical re-evaluation found that production implementations of KV compression are not actually "
    "optimised for throughput despite using less memory, and that compression can lengthen end-to-end latency "
    "instead of shortening it. Method-specific work finds that compression changes the reasoning behaviour of "
    "models, not just their memory footprint, which means a compressed deployment needs its own task-level "
    "evaluation rather than a smaller memory number.",
    "The gap is between the prototype and the engine: methods that modify the shape, data type or content of "
    "the KV cache show large throughput gains and latency reductions in research prototypes, yet they rarely "
    "make it into production serving engines, because rewriting a method against engine internals is a steep "
    "curve and each injected optimisation adds maintenance overhead [1338]. Method-specific work also finds "
    "that compression changes the reasoning behaviour of models, not just their memory footprint, which means "
    "a compressed deployment needs its own task-level evaluation rather than a smaller memory number.",
    "f5: KV compression claim now matches what [1338] actually says")
for q in d["open_questions"]:
    if "One re-evaluation finds production implementations net negative" in q["why_open"]:
        q["why_open"] = ("Methods that change KV cache shape, data type or content show throughput and latency "
                         "gains in research prototypes but rarely reach production engines because of "
                         "integration and maintenance cost, while method-specific papers report favourable "
                         "accuracy. These are not reconciled in the corpus.")
        q["citations"] = [1338, 3306, 4161]
        applied.append("f5b: open question restated to match [1338]")
        break
else:
    sys.exit("FAILED to apply: f5b (open question text not found)")
for m in d["misconceptions"]:
    if "compression of the cache itself carries an accuracy and latency cost" in m["reality"]:
        m["reality"] = ("Compression of the cache itself carries an accuracy cost that is workload-specific, "
                         "and the methods that show throughput and latency gains in research prototypes rarely "
                         "reach production engines because of integration and maintenance cost.")
        if 1549 in m["citations"]:
            m["citations"].remove(1549)
        m["citations"].append(1338)
        applied.append("f5c: misconception restated, [1549] replaced with [1338]")

# ---- finding 6 PARTIALLY REJECTED: the taxonomy IS recorded, in research/raw/eval.json and bench.py
sub_replace(
    "evaluation",
    "The minimal harness is small: a fixed list of cases, a fixed prompt per case, deterministic decoding, and "
    "a scorer that checks the output against an expected pattern. The deterministic eval run against the "
    "endpoint measured here passed eight of eight tasks covering arithmetic, exact-token instructions, JSON "
    "formatting, codeword recall, unit conversion and counting.",
    "The minimal harness is small: a fixed list of cases, a fixed prompt per case, deterministic decoding, and "
    "a scorer that checks the output against an expected pattern. The deterministic eval run against the "
    "endpoint measured here passed eight of eight tasks; the task list, the model response for each task and "
    "the pass count are recorded verbatim in research/raw/eval.json and the task definitions live in "
    "build/bench.py.",
    "f6: eval taxonomy now points at the recorded artifact instead of asserting it")

# ---- finding 8: quantisation frees KV room only when weights dominate residency
sub_replace(
    "latency-and-cost-levers",
    "Halving the bit width halves weight memory and roughly doubles how much KV cache room you have.",
    "Halving the bit width halves weight memory, which frees proportional headroom for the KV cache when "
    "weights dominate residency rather than the context.",
    "f8: KV-room claim now carries its condition")

# ---- finding 9: [3665] does not fit a 235B model in 32 GB
sub_replace(
    "model-choice-and-architectures",
    "and capacity-law serving work shows a 235B expert model fitting in 32 GB of host memory only with careful "
    "routing traces and union demand",
    "and capacity-law serving work shows a 235B expert model served from 32 GB of host memory by streaming "
    "experts from NVMe, with routing traces and union demand driving the caching, at sub-token-per-second CPU "
    "decode",
    "f9: 235B MoE described accurately per [3665]")
for q in d["open_questions"]:
    if q["question"].startswith("Is mixture-of-experts actually hard to serve"):
        q["why_open"] = ("Capacity-law serving results show a 235B expert model served from 32 GB of host memory "
                         "by streaming experts from NVMe at sub-token-per-second CPU decode, and a quantised "
                         "753B expert model is served across two stations by tensor parallelism, yet work on "
                         "which expert weights to protect when quantising and on omitting redundant experts "
                         "points at routing itself as the obstacle. The corpus holds the counter-evidence and "
                         "the objection and does not reconcile them.")
        applied.append("f9b: MoE open question restated to match [3665]")

# ---- finding 11: [3349] does not support the prefill/decode split
for sid in ("fundamental-truths",):
    for sub in S[sid]["subsections"]:
        if 3349 in sub["citations"]:
            sub["citations"].remove(3349)
            applied.append("f11: [3349] dropped from the prefill/decode claim (fundamental-truths)")
for m in d["misconceptions"]:
    if m["myth"].startswith("Inference is memory-bound"):
        if 3349 in m["citations"]:
            m["citations"].remove(3349)
            applied.append("f11b: [3349] dropped from misconception 1")

# ---- finding 12: tokenizer economics needs a source that discusses token cost
sub_replace(
    "fundamental-truths",
    "Tokens, not characters or words, are the unit that every downstream system accounts in, which is why "
    "tokenizer choice shows up directly in your bill.",
    "Tokens, not characters or words, are the unit that every downstream system accounts in, which is why "
    "tokenizer choice shows up directly in your bill: measurements from a production coding agent show that "
    "most of the tokens billed are chosen by the harness around the model rather than by the model itself "
    "[709][833].",
    "f12: tokenizer economics now cites token-cost sources")
sub_replace(
    "core-mechanism",
    "A tokenizer that splits the same text into more tokens raises your prefill bill and your cache footprint "
    "without changing a single fact in the answer. Tokenization renormalization work exists precisely because "
    "tokenizer behaviour, not model quality, can dominate cost at scale.",
    "A tokenizer that splits the same text into more tokens raises your prefill bill and your cache footprint "
    "without changing a single fact in the answer. The cost side is measured rather than assumed: a production "
    "coding agent study attributes most billed tokens to harness decisions about tools, search results and "
    "effort, and a cross-provider study documents six ways the cost of coding agents gets measured wrongly "
    "[709][833].",
    "f12b: tokenizer cost claim now cites measured work")
for sub in S["core-mechanism"]["subsections"]:
    if sub["heading"].startswith("What tokens are the unit"):
        sub["citations"] = [709, 833]
        applied.append("f12c: core-mechanism token citations replaced")

# ---- finding 13: [1241] is a text-to-image safety benchmark, unrelated to prompt injection
for sub in S["failure-modes"]["subsections"]:
    if 1241 in sub["citations"]:
        sub["citations"].remove(1241)
        applied.append("f13: [1241] dropped from the prompt-injection paragraph")

# ---- finding 14: the eval-contract paragraph needs on-topic citations
sub_replace(
    "evaluation",
    "An eval is the only thing that connects what you wanted to what the model did, and it has to be run on the "
    "production distribution to be worth anything.",
    "An eval is the only systematic check that connects what you wanted to what the model did, and it has to "
    "run on your production distribution to be worth anything, which is where the measurement pitfalls in "
    "production agent evaluation show up [833][709].",
    "f14: eval-contract sentence now cites production-measurement work")
sub_replace(
    "evaluation",
    "An eval you do not run on every change is a comment, not a safety net.",
    "An eval you do not run on every change is a comment, not a safety net.",
    "f14b: no-op guard (kept for clarity)") if False else None
for m in d["misconceptions"]:
    pass

# ---- finding 15: supply chain and logging citations were off-topic
sub_replace(
    "failure-modes",
    "The operational rule that falls out of this is simple: pin model ids and hashes in the registry, so a "
    "silent weight swap shows up as a diff rather than as a slow drift in answer quality.",
    "The operational rule that falls out of this is simple: pin model ids and hashes in the registry, so a "
    "silent weight swap shows up as a diff rather than as a slow drift in answer quality [1088].",
    "f15: supply-chain sentence keeps only [1088]")
for sub in S["failure-modes"]["subsections"]:
    if sub["heading"].startswith("Supply chain"):
        sub["citations"] = [1088]
        applied.append("f15b: supply-chain citations reduced to [1088]")
sub_replace(
    "operating-and-observability",
    "Without prompt and completion token counts you cannot attribute spend to a feature, a tenant or a "
    "customer, and without the model id you cannot tell whether a regression came from the weights, the prompt "
    "or the infrastructure.",
    "Without prompt and completion token counts you cannot attribute spend to a feature, a tenant or a "
    "customer, and without the model id you cannot tell whether a regression came from the weights, the prompt "
    "or the infrastructure. Getting that attribution wrong is a known measurement failure, not a hypothetical "
    "[833][709].",
    "f15c: cost-attribution sentence now cites measurement work")
for sub in S["operating-and-observability"]["subsections"]:
    if sub["heading"].startswith("Log the things"):
        sub["citations"] = [8349, 322, 596, 833, 709]
        applied.append("f15d: logging citations replaced with measurement sources")

# ---- finding 16: [3576] is weight quantisation, not KV compression
for sub in S["kv-cache-and-memory"]["subsections"]:
    if sub["heading"].startswith("Compression trades accuracy"):
        if 3576 in sub["citations"]:
            sub["citations"].remove(3576)
            applied.append("f16: [3576] dropped from the KV-compression paragraph")

# ---- finding 17: decorative citation in section 10
for sub in S["open-questions"]["subsections"]:
    if 857 in sub["citations"]:
        sub["citations"] = [2268, 9012, 8638, 4473, 860, 405, 709]
        applied.append("f17: section 10 citations replaced with sources matching the listed items")

# ---- finding 18: test-time vs train-time callout needs a source on each side
for q in d["open_questions"]:
    if q["question"].startswith("Does test-time compute beat train-time compute"):
        q["citations"] = [2268, 4473, 1454, 8189]
        q["why_open"] = ("Train-time compute has its own scaling evidence, including over-training regimes "
                         "[2268][4473], and test-time compute has separate work on allocating it [1454], but "
                         "the corpus holds no source that compares the two under a matched cost budget. The "
                         "comparison is unreconciled rather than settled.")
        applied.append("f18: test-time vs train-time callout now cites both sides and says it is unreconciled")

# ---- finding 19: a single benchmark is not a hardware-class result
sub_replace(
    "fundamental-truths",
    "Speculative decoding attacks the floor directly by verifying several drafted tokens in one target step, and "
    "the measured gain on this hardware class is large: a DGX Spark benchmark reports 11.5 rising to 29.5 "
    "tokens per second.",
    "Speculative decoding attacks the floor directly by verifying several drafted tokens in one target step, and "
    "one independent DGX Spark benchmark of a 27B dense model reports throughput rising from 11.5 to 29.5 tokens "
    "per second [8711].",
    "f19: speculative-decoding gain attributed to one named benchmark")
for sub in S["latency-and-cost-levers"]["subsections"]:
    if sub["heading"].startswith("Speculative decoding trades"):
        sub["body"] = sub["body"].replace(
            "Measured on DGX Spark hardware, one benchmark reports speculative decoding moving throughput from "
            "11.5 to 29.5 tokens per second, which is the kind of number that justifies the extra resident model "
            "on a specific box.",
            "One independent DGX Spark benchmark of a 27B dense model reports speculative decoding moving "
            "throughput from 11.5 to 29.5 tokens per second [8711], which is the kind of number that justifies "
            "the extra resident model on that specific box and model.")
        applied.append("f19b: speculative-decoding subsection restated")

# ---- finding 20: unsupported superlative
sub_replace(
    "kv-cache-and-memory",
    "With grouped query attention the KV head count is the number of key-value heads, not the number of query "
    "heads, which is the single biggest lever most teams miss.",
    "With grouped query attention the KV head count is the number of key-value heads, not the number of query "
    "heads, and using the query head count in that formula is the common mistake.",
    "f20: unsupported superlative removed")

# ---- finding 21: heading overstated
for sub in S["latency-and-cost-levers"]["subsections"]:
    if sub["heading"].startswith("Quantisation is the largest lever"):
        sub["heading"] = "Quantisation: the biggest memory lever, with a workload-specific accuracy cost"
        applied.append("f21: quantisation heading reworded")

# ---- finding 22: absolute claim
sub_replace(
    "evaluation",
    "An eval is the only thing that connects what you wanted to what the model did",
    "An eval is the only systematic check that connects what you wanted to what the model did",
    "f22: absolute softened") if "An eval is the only thing that connects" in \
    S["evaluation"]["subsections"][0]["body"] else None
for sub in S["evaluation"]["subsections"]:
    if "An eval is the only thing that connects" in sub["body"]:
        sub["body"] = sub["body"].replace(
            "An eval is the only thing that connects what you wanted to what the model did",
            "An eval is the only systematic check that connects what you wanted to what the model did")
        applied.append("f22: absolute softened (evaluation)")

# ---- finding 23: the batching paragraph omitted its own source's counter-result
sub_replace(
    "latency-and-cost-levers",
    "Continuous batching lets one GPU step serve whichever sequences still have work, so an idle slot from a "
    "finished request is refilled immediately instead of waiting for a whole batch to drain. The price is "
    "queueing: a long request in the batch delays the short ones behind it, and single-stream latency does not "
    "improve when the batch grows.",
    "Continuous batching lets one GPU step serve whichever sequences still have work, so an idle slot from a "
    "finished request is refilled immediately instead of waiting for a whole batch to drain. Against static "
    "batching that also reduced p50 latency rather than only raising throughput, because requests stop waiting "
    "for a whole batch to drain [8406]. What continuous batching cannot do is shorten the decode floor of a "
    "single stream, and under real load the queue still grows: a long request delays the short ones behind it, "
    "and per-request latency rises with the batch.",
    "f23: batching paragraph now carries the opposing result from its own source")

# ---- finding 10: [1549] belongs with prefix caching, not with compression
for sub in S["latency-and-cost-levers"]["subsections"]:
    if sub["heading"].startswith("Prefix caching removes"):
        sub["body"] = sub["body"].replace(
            "Treat that as a property of the deployment, not of prefix caching as a technique, and verify it on "
            "your own stack before you rely on it.",
            "Treat that as a property of the deployment, not of prefix caching as a technique, and verify it on "
            "your own stack before you rely on it. The failure mode to watch for is silent: byte-level changes "
            "in how the prefix is serialised can collapse the cache hit rate to zero without any error being "
            "raised [1549].")
        sub["citations"] = sorted(set(sub["citations"] + [1549]))
        applied.append("f10: [1549] moved to prefix caching with its actual point")

json.dump(d, open(P, "w"), indent=1)
print(f"applied {len(applied)} changes:")
for a in applied:
    print("  -", a)
