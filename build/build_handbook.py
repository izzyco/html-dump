#!/usr/bin/env python3
"""Build D1: handbook.html — self-contained concept cards, antislop anatomy.

Reads research/cards.json, renders one card per concept with a mechanical SVG,
and prints the bucket taxonomy.
"""
import json, os, re, sys, html

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import house
import diagrams

ROOT = "/home/ivzhang/llm-expert-pack"
RES = os.path.join(ROOT, "research")
OUT = os.path.join(ROOT, "handbook.html")

# bucket -> diagram key (each card's SVG must SHOW its concept, not decorate it)
# Accurate one-line description per display bucket. Never reuse a card's ELI5 here:
# the teaser must describe the bucket, not the first card that happens to land in it.
BUCKET_SUMMARY = {
    "inference_serving": "How a request becomes tokens: schedulers, batching, speculative decoding, "
                         "and the serving engines that package all of it.",
    "kv_cache_memory": "Why memory, not arithmetic, is usually the wall: the KV cache, paged "
                       "attention, and what a long context really costs.",
    "quantization": "Shrinking weights to fit hardware: bit-widths, calibration, accuracy cost, "
                    "and when a small model beats a big one.",
    "architectures": "Dense decoders, mixture of experts, state-space hybrids, multimodal encoders, "
                      "and the serving consequences of each.",
    "tokenization": "The step that decides your bill: byte-level tokenizers, vocabulary design, and "
                    "the tooling ecosystem built around them.",
    "training_scaling": "Scaling laws, compute-optimal allocation between parameters and data, and "
                        "what data quality actually buys.",
    "post_training_rlhf": "Making a base model behave: supervised fine-tuning, preference "
                          "optimisation, and RL with verifiable rewards.",
    "data_pipeline": "Getting training data right: filtering, deduplication, synthetic generation, "
                     "and curation at scale.",
    "retrieval_rag": "Adding facts without touching weights: chunking, embeddings, reranking, and "
                     "the retrieval ceiling.",
    "agents_tools": "Models that act: tool calling, planning loops, memory, and the verification "
                    "step that keeps loops from compounding errors.",
    "evaluation": "Making a number mean something: harnesses, judge models, contamination, and what "
                  "production evaluation catches that leaderboards miss.",
    "observability_mlops": "Running the system: registries, tracing, cost attribution, drift, and "
                           "the rollback path.",
    "security_safety": "Treating every input as hostile: prompt injection, tool blast radius, weight "
                       "provenance, and PII in logs.",
    "economics_cost": "What you actually pay: cost per token, the levers that move it, and the "
                      "quality you trade away for each.",
    "hardware_infra": "The metal: GPU memory bandwidth, tensor parallelism, interconnect, and the "
                      "arithmetic that decides throughput.",
    "open_questions": "What the corpus shows as unsettled, single-sourced, or actively debated.",
}

DIAG = {
    "inference_serving": "pipeline",
    "kv_cache_memory": "kv_cache",
    "quantization": "quant",
    "architectures": "arch",
    "tokenization": "pipeline",
    "training_scaling": "scaling_laws",
    "post_training_rlhf": "spectrum",
    "data_pipeline": "mlops",
    "retrieval_rag": "rag",
    "agents_tools": "agent",
    "evaluation": "eval",
    "observability_mlops": "mlops",
    "security_safety": "security",
    "economics_cost": "economics",
    "hardware_infra": "batching",
    "open_questions": "open_q",
}


def esc(s):
    return html.escape(s or "", quote=False)


def card_html(c, idx):
    srcs = c.get("sources") or []
    srcl = ""
    if srcs:
        bits = []
        for s in srcs[:2]:
            if s.get("url"):
                bits.append(f'<a class="src" href="{html.escape(s["url"], quote=True)}">'
                            f'{esc((s.get("title") or "")[:44])}</a>')
        if bits:
            srcl = '<div style="margin-top:9px">' + " &middot; ".join(bits) + "</div>"
    facts = ""
    if c.get("facts"):
        facts = ('<ul class="facts">' +
                 "".join(f"<li>{esc(f)}</li>" for f in c["facts"][:3]) + "</ul>")
    tools = ""
    if c.get("tools"):
        tools = ('<ul class="tools">' +
                 "".join(f"<li>{esc(t)}</li>" for t in c["tools"][:4]) + "</ul>")
    fig = diagrams.FIGURES[DIAG.get(c["bucket"], "pipeline")]()
    return f"""
<article class="card" id="card-{c['id']}">
  <span class="pill">{esc(c['bucket_title'])}</span>
  <h3>{esc(c['concept'])}</h3>
  {fig}
  <div class="lab">What it is</div>
  <p class="what">{esc(c['what'])}</p>
  <div class="lab">ELI5</div>
  <p class="eli5">{esc(c['eli5'])}</p>
  <div class="lab">Why it matters</div>
  <p class="why">{esc(c['why'])}</p>
  <div class="lab">Use it today</div>
  <p class="use">{esc(c['use_today'])}</p>
  {facts}{tools}{srcl}
</article>"""


def main():
    cards = json.load(open(os.path.join(RES, "cards.json")))
    # group by bucket in taxonomy order
    order = []
    for c in cards:
        if c["bucket"] not in order:
            order.append(c["bucket"])
    buckets = json.load(open(os.path.join(RES, "buckets.json"))) if os.path.exists(
        os.path.join(RES, "buckets.json")) else {}

    parts = []
    parts.append("""
<p class="lead">Thirty-two ideas that make up the working vocabulary of LLM engineering and MLOps.
Every card is self-contained: it states the mechanism, gives a plain-language version, says why it
matters in practice, and ends with something you can do about it this week. Read a card, close the
page, and you should be able to explain the idea to a colleague and say what it changes.</p>

<div class="callout">
  <span class="lab">How to use this handbook</span>
  <p>Do not read it front to back. Use the buckets below as an index: find the bucket that matches the
  problem in front of you, read the two or three cards in it, then go to
  <code>first-principles.html</code> for the mechanism and <code>intensive.html</code> for the
  runnable version. The three documents are meant to be used together, in that order of depth.</p>
</div>

<h2 id="map"><span class="num">01</span>The map: twenty-one buckets</h2>
<div class="grid2">""")

    # bucket index
    idx_html = []
    for b in order:
        cs = [c for c in cards if c["bucket"] == b]
        bt = cs[0]["bucket_title"]
        idx_html.append(
            f'<div style="border-top:1px solid var(--border-soft);padding:9px 0">'
            f'<div class="mono" style="font-size:11px;color:var(--sage-text);letter-spacing:.06em;'
            f'text-transform:uppercase">{esc(bt)}</div>'
            f'<div style="font-size:14.5px;margin-top:3px">{esc(BUCKET_SUMMARY.get(b, ""))}</div>'
            f'<div class="mono" style="font-size:11px;color:var(--ink-faint);margin-top:3px">'
            f'{len(cs)} card{"s" if len(cs)!=1 else ""} &middot; {esc(b)}</div></div>')
    parts.append("".join(idx_html))
    parts.append("</div>")

    # cards grouped by bucket
    parts.append('<h2 id="cards"><span class="num">02</span>The cards</h2>')
    n = 0
    for b in order:
        cs = [c for c in cards if c["bucket"] == b]
        if not cs:
            continue
        parts.append(f'<h3 id="b-{b}">{esc(cs[0]["bucket_title"])} '
                     f'<span class="mono" style="font-size:12px;color:var(--ink-faint)">'
                     f'&middot; {len(cs)}</span></h3>')
        parts.append('<div class="cardgrid">')
        for c in cs:
            n += 1
            parts.append(card_html(c, n))
        parts.append("</div>")

    parts.append("""
<h2 id="next"><span class="num">03</span>What to do with this</h2>
<div class="grid2">
<div>
<div class="lab mono" style="font-size:11px;color:var(--ink-faint);letter-spacing:.08em;text-transform:uppercase">Week 1</div>
<p style="font-size:14.5px">Read the serving stack cards, then run Chapter 2 and Chapter 3 of
<code>intensive.html</code> against your own endpoint. Measure one thing you assumed. Most of what
"AI infrastructure" means is one number you had not looked at.</p>
<div class="lab mono" style="font-size:11px;color:var(--ink-faint);letter-spacing:.08em;text-transform:uppercase;margin-top:14px">Month 1</div>
<p style="font-size:14.5px">Read the evaluation and observability cards, then build the eval loop from
Chapter 8. Ship a model change only if your eval moves. Add a registry entry for the model, the
prompt, and the eval version together, or you cannot roll back.</p>
</div>
<div>
<div class="lab mono" style="font-size:11px;color:var(--ink-faint);letter-spacing:.08em;text-transform:uppercase">Quarter 1</div>
<p style="font-size:14.5px">Read the architecture, quantisation, and post-training cards. Pick one
production failure you have actually had and trace it through
<code>first-principles.html</code> to the arithmetic that caused it. Then write down what you would
measure to catch it next time.</p>
<div class="callout warn" style="margin-top:16px">
<span class="lab">The failure mode to avoid</span>
<p>Collecting frameworks without a problem. Every technique in this handbook is a response to a
specific bottleneck. If you cannot name the bottleneck, the technique is cargo cult and will cost
you money and complexity.</p>
</div>
</div>
</div>""")

    body = "\n".join(parts)
    body, used, missing = diagrams.inject(body)
    if missing:
        print(f"WARNING unused diagrams: {missing}", file=sys.stderr)

    toc = ('<a href="#map">The map</a><a href="#cards">The cards</a>'
           '<a href="#next">What to do with this</a>')
    html_out = house.shell(
        "The LLM Engineer&rsquo;s Handbook",
        "Thirty-two self-contained concepts that make up the working vocabulary of LLM engineering "
        "and MLOps. Mechanism first, then plain language, then what you do about it.",
        [("Cards", len(cards)), ("Buckets", len(order)), ("As of", "2026-12-11"),
         ("Format", "antislop card anatomy"), ("Style", "twodo house style")],
        toc, body)
    open(OUT, "w", encoding="utf-8").write(html_out)
    print(f"wrote {OUT} ({len(html_out)} bytes, {n} cards, {len(used)} diagrams)")


if __name__ == "__main__":
    main()
