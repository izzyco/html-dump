#!/usr/bin/env python3
"""Build D1: handbook.html — interactive concept cards.

Native <details> for expand/collapse (no JS needed for that), a keyword filter,
and an expandable-summary card layout. `--print` emits the open variant used to
render the PDF, because a closed <details> renders as a title only.

Usage: build_handbook.py [--print]
"""
import html
import json
import re
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import house
import diagrams

ROOT = "/home/ivzhang/llm-expert-pack"
RES = os.path.join(ROOT, "research")
OUT = os.path.join(ROOT, "handbook.html")
PRINT_OUT = os.path.join(ROOT, "out", "handbook_print.html")

EXTRA_CSS = open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "handbook_extra.css"), encoding="utf-8").read()

# bucket -> diagram key (each card's SVG must SHOW its concept, not decorate it)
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

# Accurate one-line description per bucket. Never reuse a card's ELI5 here:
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

SCRIPT = """
document.addEventListener('DOMContentLoaded',function(){
  var q=document.getElementById('q');
  var cards=Array.prototype.slice.call(document.querySelectorAll('details.card'));
  var tog=document.getElementById('toggle');
  var cnt=document.getElementById('count');
  if(!q||!cards.length){return;}
  function apply(){
    var s=(q.value||'').trim().toLowerCase();
    var n=0;
    cards.forEach(function(c){
      var hit=!s||(c.dataset.search||'').indexOf(s)>-1;
      c.style.display=hit?'':'none';
      if(hit)n++;
    });
    cnt.textContent=n+' of '+cards.length+' cards';
  }
  q.addEventListener('input',apply);
  tog.addEventListener('click',function(){
    var open=!cards.every(function(c){return c.open;});
    cards.forEach(function(c){c.open=open;});
    tog.textContent=open?'Collapse all':'Expand all';
  });
  window.addEventListener('beforeprint',function(){
    cards.forEach(function(c){c.open=true;});
  });
  apply();
});
"""


def esc(s):
    return html.escape(s or "", quote=False)


def card_html(c, open_all=False):
    srcs = c.get("sources") or []
    srcl = ""
    if srcs:
        bits = []
        for s in srcs[:2]:
            if s.get("url"):
                t = esc((s.get("title") or "")[:60]).rstrip(". ")
                bits.append(f'<a class="src" href="{html.escape(s["url"], quote=True)}" '
                            f'target="_blank" rel="noopener">{t}</a>')
        if bits:
            srcl = '<div class="srcs">' + " &middot; ".join(bits) + "</div>"
    facts = ""
    if c.get("facts"):
        facts = ('<ul class="facts">' +
                 "".join(f"<li>{esc(f)}</li>" for f in c["facts"][:3]) + "</ul>")
    tools = ""
    if c.get("tools"):
        tools = ('<ul class="tools">' +
                 "".join(f"<li>{esc(t)}</li>" for t in c["tools"][:5]) + "</ul>")
    fig = diagrams.FIGURES[DIAG.get(c["bucket"], "pipeline")]()
    # index the text plus a singularised copy, so "cache" matches "caches" and vice versa
    base = " ".join([c["concept"], c["bucket_title"], c["eli5"], c.get("what", "")]).lower()
    search = base + " " + re.sub(r"s\b", "", base)
    op = " open" if open_all else ""
    return f"""
<details class="card" id="card-{c['id']}" data-search="{html.escape(search, quote=True)}"{op}>
  <summary>
    <span class="pill">{esc(c['bucket_title'])}</span>
    <h3>{esc(c['concept'])}</h3>
    <p class="eli5">{esc(c['eli5'])}</p>
    <span class="peek">expand for mechanism, diagram and how to use it</span>
  </summary>
  <div class="cbody">
    {fig}
    <span class="lab">What it is</span>
    <p class="what">{esc(c['what'])}</p>
    <span class="lab">Why it matters</span>
    <p class="why">{esc(c['why'])}</p>
    <span class="lab">Use it today</span>
    <p class="use">{esc(c['use_today'])}</p>
    {facts}{tools}{srcl}
  </div>
</details>"""


def main():
    print_mode = "--print" in sys.argv
    cards = json.load(open(os.path.join(RES, "cards.json")))
    order = []
    for c in cards:
        if c["bucket"] not in order:
            order.append(c["bucket"])

    parts = []
    parts.append("""
<p class="lead">Thirty-two ideas that make up the working vocabulary of LLM engineering and
MLOps. Every card is self-contained: it states the mechanism, gives a plain-language version,
says why it matters in practice, and ends with something you can do about it this week.
Each card opens with the plain-language version and expands to the full mechanism with a
diagram, the facts, and the source it came from.</p>

<div class="callout">
  <span class="lab">How to use this handbook</span>
  <p class="howto">Do not read it front to back. Use the buckets as an index: find the bucket
  that matches the problem in front of you, expand the cards that look relevant, then go to
  <a class="src" href="first-principles.html">first-principles.html</a> for the mechanism and
  <a class="src" href="intensive.html">intensive.html</a> for the runnable version. The three
  documents are meant to be used together, in that order of depth.</p>
</div>

<div class="filterbar">
  <input id="q" type="search" placeholder="Filter cards by keyword, e.g. cache, quantization, agent"
         aria-label="Filter cards by keyword" autocomplete="off">
  <button id="toggle" type="button">Expand all</button>
  <span class="count" id="count"></span>
  <span class="hint">click a card to expand it</span>
</div>""")

    nav = "".join(f'<a href="#b-{b}">{esc([c for c in cards if c["bucket"] == b][0]["bucket_title"])}</a>'
                  for b in order)
    parts.append(f'<div class="bucketnav">{nav}</div>')

    parts.append('<h2 id="map"><span class="num">01</span>The map: sixteen buckets</h2>')
    parts.append('<div class="grid2">')
    for b in order:
        cs = [c for c in cards if c["bucket"] == b]
        bt = cs[0]["bucket_title"]
        parts.append(
            f'<div style="border-top:1px solid var(--border-soft);padding:9px 0">'
            f'<div class="mono" style="font-size:11px;color:var(--sage-text);letter-spacing:.06em;'
            f'text-transform:uppercase">{esc(bt)}</div>'
            f'<div style="font-size:15px;margin-top:3px">{esc(BUCKET_SUMMARY.get(b, ""))}</div>'
            f'<div class="mono" style="font-size:11px;color:var(--ink-faint);margin-top:3px">'
            f'{len(cs)} card{"s" if len(cs)!=1 else ""} &middot; {esc(b)}</div></div>')
    parts.append("</div>")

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
            parts.append(card_html(c, open_all=print_mode))
        parts.append("</div>")

    parts.append("""
<h2 id="next"><span class="num">03</span>What to do with this</h2>
<div class="grid2">
<div>
<div class="lab mono" style="font-size:11px;color:var(--ink-faint);letter-spacing:.08em;text-transform:uppercase">Week 1</div>
<p class="howto">Read the serving stack cards, then run Chapter 2 and Chapter 3 of
<a class="src" href="intensive.html">intensive.html</a> against your own endpoint. Measure one
thing you assumed. Most of what "AI infrastructure" means is one number you had not looked at.</p>
<div class="lab mono" style="font-size:11px;color:var(--ink-faint);letter-spacing:.08em;text-transform:uppercase;margin-top:14px">Month 1</div>
<p class="howto">Read the evaluation and observability cards, then build the eval loop from
Chapter 8. Ship a model change only if your eval moves. Add a registry entry for the model, the
prompt, and the eval version together, or you cannot roll back.</p>
</div>
<div>
<div class="lab mono" style="font-size:11px;color:var(--ink-faint);letter-spacing:.08em;text-transform:uppercase">Quarter 1</div>
<p class="howto">Read the architecture, quantisation, and post-training cards. Pick one
production failure you have actually had and trace it through
<a class="src" href="first-principles.html">first-principles.html</a> to the arithmetic that
caused it. Then write down what you would measure to catch it next time.</p>
<div class="callout warn" style="margin-top:16px">
<span class="lab">The failure mode to avoid</span>
<p class="howto">Collecting frameworks without a problem. Every technique in this handbook is a
response to a specific bottleneck. If you cannot name the bottleneck, the technique is cargo
cult and will cost you money and complexity.</p>
</div>
</div>
</div>""")

    body = "\n".join(parts)
    body, used, missing = diagrams.inject(body)
    if missing:
        print(f"WARNING unused diagrams: {missing}", file=sys.stderr)

    toc = ('<a href="#map">The map</a><a href="#cards">The cards</a>'
           '<a href="#next">What to do with this</a>')
    out = house.shell(
        "The LLM Engineer&rsquo;s Handbook",
        "Thirty-two self-contained concepts that make up the working vocabulary of LLM engineering "
        "and MLOps. Click any card to expand the mechanism, the diagram and how to use it.",
        [("Cards", len(cards)), ("Buckets", len(order)), ("As of", "2026-12-11"),
         ("Format", "antislop card anatomy"), ("Style", "twodo house style")],
        toc, body,
        extra_head=f"<style>{EXTRA_CSS}</style>\n<script>{SCRIPT}</script>")

    if print_mode:
        os.makedirs(os.path.dirname(PRINT_OUT), exist_ok=True)
        open(PRINT_OUT, "w", encoding="utf-8").write(out)
        print(f"wrote {PRINT_OUT} ({len(out)} bytes, {n} cards open)")
    else:
        open(OUT, "w", encoding="utf-8").write(out)
        print(f"wrote {OUT} ({len(out)} bytes, {n} cards, {len(used)} diagrams)")


if __name__ == "__main__":
    main()
