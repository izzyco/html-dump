#!/usr/bin/env python3
"""Inline SVG diagram generators. Never hand-write SVG in body markup.

Each function returns (svg_string, caption). Colour by role:
  bx = sage structure, bp = peach costly/failing path, bg = gold desirable path,
  ln = sage good line, lp = dashed peach bad line, lg = gold line,
  h  = serif label, s = mono label, n = gold number, dim = muted mono.
Text width budget: mono ~0.60em, serif ~0.52em. Never exceed the viewBox.
"""
import re

W, H = 900, 300

# Explicit presentation attributes, not just CSS classes: weasyprint does not resolve
# CSS custom properties inside SVG, so every shape and label also carries its own
# fill/stroke. Browsers still apply the class rules, and both paths agree on colour.
FILL = {
    "bx": ("rgba(92,110,78,.10)", "#5C6E4E"),
    "bp": ("rgba(193,99,60,.11)", "#C1633C"),
    "bg": ("rgba(184,132,42,.14)", "#B8842A"),
}
TEXT_FILL = {"h": "#211D18", "s": "#57524A", "n": "#7F590F", "dim": "#6E685A"}


def _esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;"))


def _t(x, y, txt, cls="s", anchor="start"):
    fill = TEXT_FILL.get(cls, "#57524A")
    return (f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{anchor}" fill="{fill}">'
            f'{_esc(txt)}</text>')


def _box(x, y, w, h, label, kind="bx", sub=None, fs=12):
    fill, stroke = FILL.get(kind, FILL["bx"])
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" class="{kind}" '
           f'fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>']
    nlines = label.split("\n")
    ty = y + (h / 2 - (len(nlines) - 1) * 8 + 4) if not sub else y + h / 2 - 4
    for i, ln in enumerate(nlines):
        out.append(_t(x + w / 2, ty + i * 16, ln, "h", "middle"))
    if sub:
        out.append(_t(x + w / 2, ty + len(nlines) * 16 + 2, sub, "s", "middle"))
    return "".join(out)


ARROW_HEX = {"ln": "#5C6E4E", "lp": "#C1633C", "lg": "#B8842A"}


def _arrow(x1, y1, x2, y2, cls="ln", head=True):
    # literal hex, not var(): weasyprint cannot resolve CSS custom properties
    # inside SVG presentation attributes, so arrowheads would lose their colour.
    col = ARROW_HEX.get(cls, "#5C6E4E")
    out = [f'<path d="M{x1} {y1} L{x2} {y2}" class="{cls}"/>']
    if head:
        # simple triangle arrowhead
        if abs(x2 - x1) >= abs(y2 - y1):
            s = 1 if x2 > x1 else -1
            out.append(f'<path d="M{x2} {y2} l{-7*s} -3.5 v7 Z" fill="{col}"/>')
        else:
            s = 1 if y2 > y1 else -1
            out.append(f'<path d="M{x2} {y2} l-3.5 {-7*s} h7 Z" fill="{col}"/>')
    return "".join(out)


LINE_HEX = {"ln": "#5C6E4E", "lp": "#C1633C", "lg": "#B8842A"}


def _paint(body):
    """Give every shape explicit fill/stroke so non-browser renderers keep the colour."""
    def fix(m):
        tag = m.group(0)
        cm = re.search(r'class="([a-z]+)"', tag)
        if not cm:
            return tag
        kind = cm.group(1)
        if "fill=" in tag:
            return tag
        if kind in FILL:
            fill, stroke = FILL[kind]
            return tag.replace(f'class="{kind}"',
                               f'class="{kind}" fill="{fill}" stroke="{stroke}" stroke-width="1.2"')
        if kind in LINE_HEX:
            dash = ' stroke-dasharray="4 3"' if kind == "lp" else ""
            return tag.replace(f'class="{kind}"',
                               f'class="{kind}" fill="none" stroke="{LINE_HEX[kind]}" '
                               f'stroke-width="1.4"{dash}')
        return tag

    return re.sub(r"<(rect|circle|path)\b[^>]*?/>", fix, body)


def _svg(body, label, w=W, h=H):
    body = _paint(body)
    return (f'<svg class="dg" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" '
            f'aria-label="{_esc(label)}" role="img">{body}</svg>')


def fig(body, label, caption, w=W, h=H):
    return (f'<figure class="dgfig">{_svg(body, label, w, h)}'
            f'<figcaption>{_esc(caption)}</figcaption></figure>')


# ---------------------------------------------------------------- figures
def fig_pipeline():
    """Request path: client -> server -> scheduler -> GPU -> tokens."""
    b = []
    b.append(_t(0, 22, "REQUEST PATH", "dim"))
    xs = 10
    labels = [("client", "sends\nprompt"), ("server", "validates\nrequest"),
              ("scheduler", "batches\n+ queues"), ("GPU", "prefill\nthen decode"),
              ("client", "receives\ntokens")]
    bw, gap = 150, 28
    for i, (name, sub) in enumerate(labels):
        kind = "bg" if name == "GPU" else "bx"
        b.append(_box(xs + i * (bw + gap), 60, bw, 78, name, kind, sub))
        if i < len(labels) - 1:
            b.append(_arrow(xs + i * (bw + gap) + bw, 99, xs + (i + 1) * (bw + gap) - 6, 99))
    b.append(_t(10, 178, "TTFT = time to first token  |  ITL = time between later tokens", "s"))
    b.append(_t(10, 200, "Prefill is compute-bound (batch matmuls). Decode is memory-bandwidth-bound.", "s"))
    b.append(_arrow(10, 232, 890, 232, "lg"))
    b.append(_t(10, 252, "more batched work per step  ->  higher throughput, same per-token latency", "s"))
    return fig("".join(b), "Request path pipeline", "Figure: from HTTP request to streamed tokens")


def fig_prefill_decode():
    b = []
    b.append(_t(0, 22, "PREFILL vs DECODE", "dim"))
    b.append(_box(10, 45, 420, 95, "Prefill", "bg", "process the whole prompt at once"))
    b.append(_box(470, 45, 420, 95, "Decode", "bp", "one token at a time, repeats"))
    b.append(_t(30, 82, "compute-bound: large GEMMs fill the GPU", "s"))
    b.append(_t(490, 82, "memory-bound: weights stream in every step", "s"))
    b.append(_t(30, 106, "cost scales with prompt length", "s"))
    b.append(_t(490, 106, "cost scales with tokens generated", "s"))
    b.append(_arrow(430, 92, 466, 92))
    b.append(_t(10, 172, "same model, same weights - the difference is the shape of the work", "s"))
    rows = [("Arithmetic intensity", "high", "low"),
            ("GPU utilisation", "saturates", "bandwidth-limited"),
            ("Scales with", "prompt tokens", "output tokens")]
    b.append(_t(10, 200, "PROPERTY", "dim"))
    b.append(_t(320, 200, "PREFILL", "dim"))
    b.append(_t(620, 200, "DECODE", "dim"))
    for i, (a, c, d) in enumerate(rows):
        y = 224 + i * 24
        b.append(_t(10, y, a, "s"))
        b.append(_t(320, y, c, "n"))
        b.append(_t(620, y, d, "n"))
        b.append(f'<line x1="10" y1="{y+8}" x2="890" y2="{y+8}" stroke="rgba(33,29,24,.07)" stroke-width="1"/>')
    return fig("".join(b), "Prefill versus decode", "Figure: prefill and decode have opposite bottlenecks")


def fig_kv_cache():
    b = []
    b.append(_t(0, 22, "KV CACHE MEMORY", "dim"))
    b.append(_t(10, 50, "KV bytes = 2 x layers x heads x head_dim x ctx x dtype_bytes", "n"))
    b.append(_t(10, 72, "for GQA: heads means KV heads (query heads / group size), not query heads", "s"))
    bars = [("1K ctx", 1), ("8K ctx", 8), ("64K ctx", 64)]
    maxv = 64
    for i, (lab, v) in enumerate(bars):
        y = 100 + i * 46
        bw = 620 * v / maxv
        b.append(_t(10, y + 20, lab, "s"))
        b.append(f'<rect x="110" y="{y}" width="{max(6,bw):.1f}" height="26" rx="3" class="{"bg" if i==2 else "bx"}"/>')
        b.append(_t(120 + max(6, bw), y + 19, f"{v}x", "n"))
    b.append(_t(10, 250, "context grows 8x  ->  KV cache grows 8x  ->  memory, not FLOPs, is the wall", "s"))
    b.append(_arrow(110, 268, 830, 268, "lg"))
    return fig("".join(b), "KV cache memory scaling",
               "Figure: KV cache grows linearly with context length, relative to a 1K context")


def fig_paged_attention():
    b = []
    b.append(_t(0, 22, "CONTIGUOUS vs PAGED KV", "dim"))
    b.append(_t(10, 48, "CONTIGUOUS (one block per sequence)", "s"))
    for i in range(4):
        x = 10 + i * 220
        b.append(f'<rect x="{x}" y="60" width="200" height="56" rx="3" class="bx"/>')
        b.append(_t(x + 8, 82, f"seq {i+1}", "s"))
        b.append(_t(x + 8, 102, "tokens used: 14 / 32", "dim"))
        b.append(f'<rect x="{x+8}" y="92" width="60" height="0" class="bx"/>')
        b.append(f'<rect x="{x+8}" y="88" width="62" height="16" rx="2" class="bg"/>')
        b.append(f'<rect x="{x+76}" y="88" width="118" height="16" rx="2" class="bp" opacity="0.35"/>')
        b.append(_t(x + 150, 100, "waste", "dim"))
    b.append(_t(10, 148, "PAGED (non-contiguous blocks, shared pool)", "s"))
    pool = ["b0", "b1", "b2", "b3", "b4", "b5", "b6", "b7", "b8", "b9", "b10", "b11"]
    for i, p in enumerate(pool):
        x = 10 + (i % 6) * 148
        y = 160 + (i // 6) * 30
        b.append(f'<rect x="{x}" y="{y}" width="136" height="24" rx="3" class="bg"/>')
        b.append(_t(x + 8, y + 16, f"{p}  seq{(i%4)+1}", "dim"))
    b.append(_t(10, 232, "blocks are 16-128 tokens; allocation is exact, so no fragmentation waste", "s"))
    b.append(_t(10, 254, "the same KV bytes now serve more concurrent sequences", "n"))
    b.append(_arrow(10, 270, 890, 270, "lg"))
    return fig("".join(b), "Paged attention layout", "Figure: paged KV removes per-sequence fragmentation")


def fig_batching():
    b = []
    b.append(_t(0, 22, "BATCHING: THE TRADEOFF", "dim"))
    b.append(_t(10, 48, "no batching: step time = time for 1 token", "s"))
    b.append(_t(10, 88, "batched: step time = time for N tokens (each is cheaper)", "s"))
    for i in range(6):
        y = 62 + i * 0
    # idle vs busy timeline
    b.append(_t(10, 110, "seq A", "dim"))
    b.append(_t(10, 132, "seq B", "dim"))
    b.append(_t(10, 154, "seq C", "dim"))
    seqs = [("A", [0, 1, 2, 3, 4, 5], 10), ("B", [1, 3, 5], 10), ("C", [2, 4], 10)]
    for si, (name, slots, x0) in enumerate(seqs):
        y = 100 + si * 22
        for t in slots:
            x = 110 + t * 110
            b.append(f'<rect x="{x}" y="{y}" width="96" height="16" rx="2" class="{"bg" if t in (1,3,5) else "bx"}"/>')
            b.append(_t(x + 48, y + 12, f"t{t}", "dim", "middle"))
    b.append(_t(110, 186, "step 0", "dim"))
    b.append(_t(220, 186, "step 1", "dim"))
    b.append(_t(330, 186, "step 2", "dim"))
    b.append(_t(440, 186, "step 3", "dim"))
    b.append(_t(550, 186, "step 4", "dim"))
    b.append(_t(660, 186, "step 5", "dim"))
    b.append(_t(10, 214, "one GPU step serves whichever sequences still have work", "s"))
    b.append(_t(10, 236, "batch bigger  ->  throughput up, per-request latency unchanged or worse", "n"))
    b.append(_arrow(10, 252, 890, 252, "lg"))
    b.append(_t(10, 272, "queueing delay grows when one long request blocks a short one (head-of-line blocking)", "s"))
    return fig("".join(b), "Continuous batching timeline", "Figure: one step serves all live sequences")


def fig_speculative():
    b = []
    b.append(_t(0, 22, "SPECULATIVE DECODING", "dim"))
    b.append(_box(10, 50, 190, 70, "draft model", "bp", "small, fast, guesses k tokens"))
    b.append(_box(250, 50, 190, 70, "target model", "bg", "verifies all k in ONE step"))
    b.append(_box(490, 50, 190, 70, "accept prefix", "bg", "keep what verified"))
    b.append(_box(730, 50, 160, 70, "reject", "bp", "fall back to 1 token"))
    b.append(_arrow(200, 85, 246, 85))
    b.append(_arrow(440, 85, 486, 85))
    b.append(_arrow(680, 85, 726, 85))
    b.append(_t(10, 152, "output is identical to the target model alone (distribution preserved)", "s"))
    b.append(_t(10, 176, "gain = acceptance rate x (k - 1) tokens saved per step", "n"))
    b.append(_t(10, 200, "cost: draft model memory + wasted target compute on rejected tokens", "s"))
    b.append(_t(10, 224, "wins when target decode is memory-bound and acceptance is high", "s"))
    b.append(_arrow(10, 244, 890, 244, "lg"))
    return fig("".join(b), "Speculative decoding flow", "Figure: draft, verify, accept or reject")


def fig_quant():
    b = []
    b.append(_t(0, 22, "QUANTIZATION: BITS vs MEMORY", "dim"))
    rows = [("fp16 / bf16", "16", 16, "baseline"),
            ("int8", "8", 8, "near-lossless"),
            ("int4 (gptq/awq)", "4", 4, "small quality drop"),
            ("int3 / int2", "2-3", 3, "research mostly")]
    for i, (name, bits, w, note) in enumerate(rows):
        y = 50 + i * 46
        b.append(_t(10, y + 20, name, "s"))
        b.append(f'<rect x="190" y="{y}" width="{w*38}" height="26" rx="3" class="{"bg" if w<=4 else "bx"}"/>')
        b.append(_t(210 + w * 38, y + 19, bits, "n"))
        b.append(_t(640, y + 19, note, "dim"))
    b.append(_t(10, 250, "weights shrink linearly with bits, so a 4-bit model fits ~4x more KV cache room", "s"))
    b.append(_t(10, 272, "accuracy cost is workload-specific: always re-eval your own task", "n"))
    return fig("".join(b), "Quantization bit widths", "Figure: weight memory scales with bit width")


def fig_moe():
    b = []
    b.append(_t(0, 22, "MIXTURE OF EXPERTS", "dim"))
    b.append(_box(10, 60, 150, 60, "token", "bx"))
    b.append(_box(210, 60, 150, 60, "router", "bg", "picks top-k experts"))
    for i, e in enumerate(["expert 1", "expert 2", "expert 3", "expert 4"]):
        y = 35 + i * 58
        b.append(_box(430, y, 170, 44, e, "bx"))
    b.append(_box(660, 60, 150, 60, "weighted\nsum", "bg"))
    b.append(_arrow(160, 90, 206, 90))
    b.append(_arrow(360, 90, 426, 90))
    b.append(_arrow(600, 57, 656, 80))
    b.append(_arrow(600, 113, 656, 100))
    b.append(_arrow(600, 169, 656, 100))
    b.append(_arrow(600, 227, 656, 100))
    b.append(_t(10, 262, "only k of E experts run per token: FLOPs stay low, but ALL expert weights must fit in memory", "s"))
    b.append(_t(10, 282, "serving difficulty: uneven expert popularity breaks naive batching", "n"))
    return fig("".join(b), "MoE routing", "Figure: MoE trades dense compute for sparse memory")


def fig_rag():
    b = []
    b.append(_t(0, 22, "RAG PIPELINE", "dim"))
    steps = [("query", "user text"), ("embed", "vector"), ("retrieve", "top-k chunks"),
             ("rerank", "score"), ("prompt", "context+query"), ("model", "answer")]
    xs = 8
    bw, gap = 132, 15
    for i, (n, sub) in enumerate(steps):
        kind = "bg" if n in ("retrieve", "rerank") else "bx"
        b.append(_box(xs + i * (bw + gap), 70, bw, 66, n, kind, sub))
        if i < len(steps) - 1:
            b.append(_arrow(xs + i * (bw + gap) + bw, 103, xs + (i + 1) * (bw + gap) - 4, 103))
    b.append(_t(8, 170, "retrieval quality is the ceiling: a perfect generator cannot fix a missing chunk", "s"))
    b.append(_t(8, 194, "chunking, embedding model and top-k are the knobs; re-ranking is the usual fix", "s"))
    b.append(_t(8, 218, "costs: one embedding call + one vector search + longer prompt (more prefill)", "n"))
    b.append(_arrow(8, 238, 890, 238, "lg"))
    b.append(_t(8, 260, "RAG changes facts without changing weights; fine-tune changes behaviour without adding facts", "s"))
    return fig("".join(b), "RAG pipeline", "Figure: RAG pipeline and where quality is lost")


def fig_finetune_spectrum():
    b = []
    b.append(_t(0, 22, "BEHAVIOUR CHANGE SPECTRUM", "dim"))
    items = [("prompt", "no weights", "cheapest", "no facts"),
             ("RAG", "no weights", "+retrieval", "adds facts"),
             ("LoRA", "adapter", "train small", "adds style/skill"),
             ("full FT", "all weights", "expensive", "adds skill"),
             ("post-train", "all weights", "RL/DPO", "adds preference")]
    bw, gap = 166, 14
    for i, (n, w, cost, eff) in enumerate(items):
        x = 8 + i * (bw + gap)
        kind = "bg" if i in (0, 1) else "bx"
        b.append(_box(x, 60, bw, 74, n, kind, w))
        b.append(_t(x + bw / 2, 152, cost, "dim", "middle"))
        b.append(_t(x + bw / 2, 172, eff, "dim", "middle"))
        if i < len(items) - 1:
            b.append(_arrow(x + bw, 97, x + bw + gap - 4, 97))
    b.append(_t(8, 208, "cost of change", "dim"))
    b.append(_arrow(8, 224, 890, 224, "lp"))
    b.append(_t(8, 246, "you now own: dataset, training runs, eval harness, versioned weights, rollback", "s"))
    b.append(_t(8, 268, "pick the cheapest rung that fixes the observed failure", "n"))
    return fig("".join(b), "Behaviour change spectrum", "Figure: prompt to post-training spectrum")


def fig_eval_loop():
    b = []
    b.append(_t(0, 22, "EVAL LOOP", "dim"))
    nodes = [("dataset", "bx", "curated cases"),
             ("harness", "bg", "fixed prompts + scorer"),
             ("run", "bx", "model + params"),
             ("score", "bx", "pass/fail + metrics"),
             ("decide", "bg", "ship / fix / rollback")]
    xs = 8
    bw, gap = 158, 22
    for i, (n, kind, sub) in enumerate(nodes):
        x = xs + i * (bw + gap)
        b.append(_box(x, 70, bw, 70, n, kind, sub))
        if i < len(nodes) - 1:
            b.append(_arrow(x + bw, 105, x + bw + gap - 5, 105))
    b.append(_arrow(8 + 4 * (bw + gap) + bw / 2, 148, 8 + bw / 2, 148, "lp"))
    b.append(_arrow(8 + bw / 2, 148, 8 + bw / 2, 148, "ln"))
    b.append(_t(300, 168, "feedback", "dim"))
    b.append(_t(8, 200, "an eval you do not run on every change is a comment, not a safety net", "s"))
    b.append(_t(8, 224, "score the PRODUCTION distribution, not the leaderboard distribution", "n"))
    return fig("".join(b), "Eval loop", "Figure: the eval loop that gates every change")


def fig_mlops_stack():
    b = []
    b.append(_t(0, 22, "LLMOPS STACK", "dim"))
    layers = [("data", "versioned datasets, filters, dedupe"),
              ("train", "SFT / DPO / RLVR runs, checkpoints"),
              ("registry", "model + prompt + eval versions"),
              ("serve", "scheduler, cache, autoscaling, routing"),
              ("observe", "latency, cost, quality, drift, errors"),
              ("feedback", "eval + human review -> next data cut")]
    for i, (n, sub) in enumerate(layers):
        y = 38 + i * 42
        kind = "bg" if n in ("registry", "observe", "feedback") else "bx"
        b.append(_box(10, y, 220, 34, n, kind))
        b.append(_t(250, y + 22, sub, "s"))
    b.append(_t(560, 60, "most teams have", "dim"))
    b.append(_t(560, 80, "train + serve", "n"))
    b.append(_t(560, 108, "few teams have", "dim"))
    b.append(_t(560, 128, "registry + observe + feedback", "n"))
    b.append(_t(560, 156, "the gaps are where incidents live", "s"))
    return fig("".join(b), "LLMOps stack", "Figure: the LLMOps stack and where teams under-build")


def fig_agent_loop():
    b = []
    b.append(_t(0, 22, "AGENT LOOP", "dim"))
    b.append(_box(10, 70, 150, 70, "plan", "bx", "decide next action"))
    b.append(_box(210, 70, 150, 70, "act", "bg", "call a tool"))
    b.append(_box(410, 70, 150, 70, "observe", "bx", "read the result"))
    b.append(_box(610, 70, 150, 70, "verify", "bg", "did it work?"))
    b.append(_box(790, 70, 100, 70, "stop", "bx"))
    for i, x in enumerate([10, 210, 410, 610, 790]):
        if i < 4:
            b.append(_arrow(x + 150, 105, x + 196, 105))
    b.append(_arrow(840, 70, 85, 70, "lp"))
    b.append(_t(10, 172, "each turn costs: one model call + tool latency + growing context", "s"))
    b.append(_t(10, 196, "context grows every turn, so prefill cost grows too", "n"))
    b.append(_t(10, 220, "failure compounds: a bad plan costs many tool calls before you notice", "s"))
    b.append(_t(10, 244, "cap turns, cap tokens, verify before acting on irreversible tools", "n"))
    return fig("".join(b), "Agent loop", "Figure: the agent loop and its compounding costs")


def fig_economics():
    b = []
    b.append(_t(0, 22, "COST MODEL", "dim"))
    b.append(_t(10, 50, "cost per request = (prompt_tokens x price_in + output_tokens x price_out)", "n"))
    rows = [("cut prompt", "cache prefix, retrieve less", "prefill down"),
            ("cut output", "shorter answers, stop early", "decode down"),
            ("hit cache", "reuse a shared prefix", "prefill near-free"),
            ("batch", "group requests", "decode amortised"),
            ("quantize", "smaller weights", "both fit better")]
    for i, (a, how, eff) in enumerate(rows):
        y = 72 + i * 42
        b.append(f'<rect x="8" y="{y}" width="160" height="30" rx="3" class="bg"/>')
        b.append(_t(18, y + 20, a, "h"))
        b.append(_t(182, y + 20, how, "s"))
        b.append(f'<rect x="546" y="{y}" width="250" height="30" rx="3" class="bx"/>')
        b.append(_t(558, y + 20, eff, "n"))
        b.append(_arrow(168, y + 15, 178, y + 15))
    b.append(_t(10, 292, "quality cost of each lever must be measured, not assumed", "s"))
    return fig("".join(b), "Cost model", "Figure: levers that move cost per request")


def fig_scaling():
    b = []
    b.append(_t(0, 22, "SCALING: WHAT ACTUALLY MOVES QUALITY", "dim"))
    axes = [("data", "more high-quality tokens", 0.55, 0.45),
            ("params", "more weights", 0.4, 0.62),
            ("compute", "more training FLOPs", 0.6, 0.6),
            ("post-train", "better preferences", 0.35, 0.78),
            ("context", "longer window", 0.45, 0.35),
            ("tools", "retrieval + code", 0.62, 0.5)]
    for i, (n, sub, x, y) in enumerate(axes):
        gx = 60 + x * 700
        gy = 250 - y * 200
        kind = "bg" if y >= 0.6 else "bx"
        b.append(f'<circle cx="{gx:.0f}" cy="{gy:.0f}" r="7" class="{kind}"/>')
        b.append(_t(gx, gy - 13, n, "h", "middle"))
    b.append(_arrow(60, 250, 780, 250, "ln"))
    b.append(_arrow(60, 250, 60, 40, "ln"))
    b.append(_t(420, 274, "cost (data + compute + time)  ->", "dim", "middle"))
    b.append(_t(20, 150, "capability", "dim"))
    b.append(_t(560, 292, "no free lunch: every point right is paid for", "dim"))
    return fig("".join(b), "Scaling levers", "Figure: quality against cost for common levers")


def fig_security():
    b = []
    b.append(_t(0, 22, "PRODUCTION ATTACK SURFACE", "dim"))
    rows = [("prompt injection", "untrusted text steers the model", "separate data from instructions"),
            ("tool misuse", "agent calls a destructive tool", "allowlist + confirm + scope"),
            ("data exfiltration", "secrets in context or logs", "redact + least privilege"),
            ("weight supply chain", "malicious or unlicensed checkpoint", "verify provenance + hash"),
            ("PII in logs", "prompts persisted in plaintext", "redact + retention policy"),
            ("silent degradation", "model updated under you", "pin versions + regression eval")]
    for i, (a, mech, fix) in enumerate(rows):
        y = 36 + i * 42
        b.append(f'<rect x="8" y="{y}" width="200" height="30" rx="3" class="bp"/>')
        b.append(_t(18, y + 20, a, "h"))
        b.append(f'<rect x="222" y="{y}" width="330" height="30" rx="3" class="bx"/>')
        b.append(_t(234, y + 20, mech, "s"))
        b.append(f'<rect x="566" y="{y}" width="330" height="30" rx="3" class="bg"/>')
        b.append(_t(578, y + 20, fix, "n"))
        b.append(_arrow(208, y + 15, 218, y + 15))
        b.append(_arrow(552, y + 15, 562, y + 15))
    b.append(_t(10, 296, "assume every input is hostile and every tool call needs a blast radius", "s"))
    return fig("".join(b), "Production attack surface", "Figure: failure modes and their mitigations")


def fig_long_context():
    b = []
    b.append(_t(0, 22, "LONG CONTEXT: WHY BIGGER WINDOWS COST MORE", "dim"))
    b.append(_t(10, 48, "attention FLOPs grow with the SQUARE of context length", "n"))
    xs = 40
    for i, (lab, h) in enumerate([("4K", 26), ("16K", 60), ("64K", 200), ("256K", 300)]):
        x = 60 + i * 200
        b.append(f'<rect x="{x}" y="{270-h}" width="120" height="{h}" rx="3" class="{"bg" if i>=2 else "bx"}"/>')
        b.append(_t(x + 60, 288, lab, "s", "middle"))
        b.append(_t(x + 60, 264 - h, f"{h*h//4}", "n", "middle"))
    b.append(_t(10, 100, "relative attention cost (quadratic)", "dim"))
    b.append(_t(10, 200, "attention is only part of the bill - KV cache memory is linear and never shrinks", "s"))
    b.append(_t(10, 222, "a 256K window is 64x the KV memory of 4K, whether you use it or not", "n"))
    b.append(_t(10, 246, "retrieve less, retrieve better: RAG usually beats paying for the whole window", "s"))
    return fig("".join(b), "Long context cost", "Figure: quadratic attention cost, linear memory cost")


def fig_arch_families():
    b = []
    b.append(_t(0, 22, "ARCHITECTURE FAMILIES", "dim"))
    fams = [("dense decoder", "all params active", "simple to serve"),
            ("MoE", "sparse experts", "memory heavy"),
            ("SSM / hybrid", "recurrent state", "long ctx cheap"),
            ("multimodal", "vision encoder", "extra prefill"),
            ("SLM / edge", "small", "cheap, weaker")]
    bw, gap = 168, 14
    for i, (n, how, cost) in enumerate(fams):
        x = 8 + i * (bw + gap)
        b.append(_box(x, 60, bw, 78, n, "bg" if i == 0 else "bx", how))
        b.append(_t(x + bw / 2, 156, cost, "dim", "middle"))
    b.append(_t(8, 194, "no family wins on every axis: dense wins on serving simplicity", "s"))
    b.append(_t(8, 216, "MoE wins on quality-per-FLOP but needs every expert resident in memory", "n"))
    b.append(_t(8, 240, "SSM/hybrid wins on very long context, but the ecosystem is thinner", "s"))
    return fig("".join(b), "Architecture families", "Figure: architecture families and their costs")


def fig_scaling_laws():
    b = []
    b.append(_t(0, 22, "COMPUTE-OPTIMAL SCALING", "dim"))
    b.append(_box(10, 60, 200, 70, "fixed compute", "bg", "loss"))
    b.append(_box(280, 60, 200, 70, "split it", "bx"))
    b.append(_box(550, 60, 150, 70, "params", "n", "model size"))
    b.append(_box(740, 60, 150, 70, "data", "n", "tokens"))
    b.append(_arrow(210, 95, 276, 95))
    b.append(_arrow(480, 95, 546, 95))
    b.append(_arrow(700, 95, 736, 95))
    b.append(_t(10, 168, "for a fixed compute budget there is an optimal balance - and it moves over time", "s"))
    b.append(_t(10, 192, "early era: parameters grew faster than data. later era: data grew faster", "s"))
    b.append(_t(10, 216, "if you are data-constrained, more parameters will not help", "n"))
    b.append(_t(10, 240, "always check the data budget before buying a bigger model", "s"))
    b.append(_arrow(10, 260, 890, 260, "lg"))
    return fig("".join(b), "Compute-optimal scaling", "Figure: compute-optimal split between params and data")


def fig_open_questions():
    b = []
    b.append(_t(0, 22, "WHAT IS ACTUALLY SETTLED", "dim"))
    b.append(_t(10, 48, "SETTLED (replicated across independent sources)", "dim"))
    b.append(f'<rect x="8" y="58" width="884" height="44" rx="3" class="bg"/>')
    b.append(_t(20, 78, "decode is memory-bound  |  KV cache is linear in context  |  batching raises throughput", "s"))
    b.append(_t(20, 94, "at least two independent sources agree, and the mechanism is arithmetic", "dim"))
    b.append(_t(10, 130, "UNSETTLED (single-source or contradicted)", "dim"))
    b.append(f'<rect x="8" y="140" width="884" height="44" rx="3" class="bx"/>')
    b.append(_t(20, 160, "how far data quality scales  |  agent reliability ceilings  |  long-context economics", "s"))
    b.append(_t(20, 176, "one credible source, or two that disagree - replicate before you bet", "dim"))
    b.append(_t(10, 212, "OPEN (actively debated)", "dim"))
    b.append(f'<rect x="8" y="222" width="884" height="44" rx="3" class="bp"/>')
    b.append(_t(20, 242, "test-time compute vs train-time compute at equal cost  |  post-training data efficiency", "s"))
    b.append(_t(20, 258, "credible experts disagree - the honest answer is that it depends", "dim"))
    b.append(_t(10, 214, "the practical test: replicate it yourself on YOUR workload before you bet on it", "n"))
    b.append(_arrow(10, 236, 890, 236, "lg"))
    return fig("".join(b), "Settled versus unsettled", "Figure: how to triage claims before you trust them")


FIGURES = {
    "pipeline": fig_pipeline,
    "prefill_decode": fig_prefill_decode,
    "kv_cache": fig_kv_cache,
    "paged": fig_paged_attention,
    "batching": fig_batching,
    "speculative": fig_speculative,
    "quant": fig_quant,
    "moe": fig_moe,
    "rag": fig_rag,
    "spectrum": fig_finetune_spectrum,
    "eval": fig_eval_loop,
    "mlops": fig_mlops_stack,
    "agent": fig_agent_loop,
    "economics": fig_economics,
    "scaling": fig_scaling,
    "security": fig_security,
    "long_context": fig_long_context,
    "arch": fig_arch_families,
    "scaling_laws": fig_scaling_laws,
    "open_q": fig_open_questions,
}


def inject(body):
    """Replace <!--Dname--> anchors with generated SVG."""
    used = []

    def sub(m):
        key = m.group(1)
        if key not in FIGURES:
            raise KeyError(f"unknown diagram anchor: {key}")
        used.append(key)
        return FIGURES[key]()

    out = re.sub(r"<!--D([a-z_]+)-->", sub, body)
    missing = [k for k in FIGURES if k not in used] if used else []
    return out, used, missing


if __name__ == "__main__":
    import sys
    body = "".join(f"<!--D{k}-->" for k in FIGURES)
    out, used, missing = inject(body)
    print(f"generated {len(used)} diagrams; unused: {missing}")
    print(f"bytes: {len(out)}")
