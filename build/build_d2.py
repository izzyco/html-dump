#!/usr/bin/env python3
"""Build D2: first-principles.html — dense, cited, with inline SVG figures."""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import house
import diagrams
import citeblocks as cb

ROOT = "/home/ivzhang/llm-expert-pack"
RES = os.path.join(ROOT, "research")
OUT = os.path.join(ROOT, "first-principles.html")

CONTENT = os.path.join(RES, "d2_content.json")


def main():
    c = json.load(open(CONTENT))
    secs = c["sections"]
    parts = []

    # ---------- TL;DR ----------
    parts.append('<h2 id="tldr"><span class="num">00</span>TL;DR</h2><ul>')
    for b in c["tl_dr"]:
        parts.append(f"<li>{cb.inline_md(b)}</li>")
    parts.append("</ul>")

    # ---------- observed on this box ----------
    parts.append("""
<div class="callout num">
<span class="lab">Measured on this box, 2026-12-11</span>
<p>Every number below is observed, not asserted. Endpoint: OpenAI-compatible HTTP API at
<code>http://127.0.0.1:8888</code>, model <code>GLM-5.3-Flash-EXL3</code>,
<code>context_length=1048576</code>, host <code>spark-44e7</code>, one NVIDIA GB10, driver 580.173.02.</p>
<table>
<thead><tr><th>concurrency</th><th class="num">lat mean</th><th class="num">lat p50</th><th class="num">lat max</th><th class="num">tok/s</th><th class="num">req/s</th></tr></thead>
<tbody>
<tr><td>1</td><td class="num">4.6491 s</td><td class="num">5.0054 s</td><td class="num">6.6114 s</td><td class="num">51.099</td><td class="num">0.215</td></tr>
<tr><td>2</td><td class="num">7.0956 s</td><td class="num">7.5426 s</td><td class="num">8.6934 s</td><td class="num">65.691</td><td class="num">0.266</td></tr>
<tr><td>4</td><td class="num">10.4328 s</td><td class="num">11.0705 s</td><td class="num">12.5394 s</td><td class="num">84.511</td><td class="num">0.342</td></tr>
<tr><td>8</td><td class="num">28.7907 s</td><td class="num">18.8294 s</td><td class="num">126.3349 s</td><td class="num">53.061</td><td class="num">0.215</td></tr>
<tr><td>16</td><td class="num">25.6027 s</td><td class="num">23.4616 s</td><td class="num">39.0211 s</td><td class="num">106.763</td><td class="num">0.433</td></tr>
</tbody></table>
<p class="mono" style="font-size:11.5px;color:var(--ink-faint)">Method: warmup 3, 10 rounds, 20 distinct
prompts, temperature 0, max_tokens 256, single host, python urllib + ThreadPoolExecutor. The conc=8
row is the interesting one: aggregate throughput falls below the conc=4 row and one request stalls at
126.3349 s, which is queueing, not compute.</p>
<p class="mono" style="font-size:11.5px;color:var(--ink-faint)">Streaming: TTFT mean 0.1494 s, p50
0.1316 s, inter-token latency mean 57.754 ms, 17.714 streamed tok/s. Prompt cache probe:
<code>usage.cached_tokens</code> stayed at <b>0</b> across cold, repeated-identical-prefix, and
changed-prefix requests, so this engine reports no prefix-cache hits.</p>
</div>""")

    # ---------- sections ----------
    for s in secs:
        num = s.get("number", 0)
        parts.append(f'<h2 id="{s["id"]}"><span class="num">{num:02d}</span>'
                     f'{cb.esc(s["title"])}</h2>')
        if s.get("diagram"):
            key = s["diagram"]
            if key in diagrams.FIGURES:
                parts.append(diagrams.FIGURES[key]())
            else:
                print(f"  WARN unknown diagram {key}", file=sys.stderr)
        for sub in s.get("subsections", []):
            parts.append(f'<h3>{cb.esc(sub.get("heading",""))}</h3>')
            body = cb.inline_md(sub.get("body", ""))
            cites = sub.get("citations") or []
            if cites:
                body += " " + cb.cite_html_uniq(body, cites)
            parts.append(f"<p>{body}</p>")

    # ---------- misconceptions ----------
    if c.get("misconceptions"):
        parts.append('<h2 id="misconceptions"><span class="num">90</span>Misconceptions</h2>')
        parts.append('<table><thead><tr><th style="width:32%">The common belief</th>'
                     '<th style="width:48%">What is actually true</th><th style="width:20%">Source</th></tr></thead><tbody>')
        for m in c["misconceptions"]:
            cites = m.get("citations") or []
            src = cb.cite_html(cites) if cites else ""
            parts.append(f'<tr><td>{cb.inline_md(m["myth"])}</td>'
                         f'<td>{cb.inline_md(m["reality"])}</td><td>{src}</td></tr>')
        parts.append("</tbody></table>")

    # ---------- open questions ----------
    if c.get("open_questions"):
        parts.append('<h2 id="open-questions"><span class="num">91</span>Open questions</h2>')
        parts.append('<p class="lead">A question is listed here when the corpus shows it is '
                     'single-sourced, actively contradicted, or openly debated. That is the '
                     'criterion, not vibes: if two independent sources agree and the mechanism is '
                     'arithmetic, it belongs in the settled sections instead.</p>')
        for q in c["open_questions"]:
            cites = q.get("citations") or []
            src = cb.cite_html(cites) if cites else ""
            parts.append(f'<div class="callout"><span class="lab">Open</span>'
                         f'<p><strong>{cb.inline_md(q["question"])}</strong></p>'
                         f'<p>{cb.inline_md(q.get("why_open",""))} {src}</p></div>')

    # ---------- plan ----------
    plan = c.get("plan") or {}
    if plan:
        parts.append('<h2 id="plan"><span class="num">92</span>The 30/60/90 plan</h2>')
        parts.append('<div class="grid2">')
        for label, key in (("Week 1", "week1"), ("Month 1", "month1"), ("Quarter 1", "quarter1")):
            items = plan.get(key) or []
            if not items:
                continue
            li = "".join(f"<li>{cb.inline_md(x)}</li>" for x in items)
            parts.append(f'<div><div class="mono" style="font-size:11px;color:var(--ink-faint);'
                         f'letter-spacing:.08em;text-transform:uppercase">{label}</div>'
                         f'<ul>{li}</ul></div>')
        parts.append("</div>")

    body = "\n".join(parts)

    # citations + sources
    ids = cb.all_cited_ids(c)
    body += cb.sources_block(ids)
    used, unused = cb.check_citations_used(body, ids)
    if unused:
        print(f"  WARN {len(unused)} cited ids never rendered: {unused[:12]}", file=sys.stderr)

    body, dg_used, dg_missing = diagrams.inject(body)
    if dg_missing:
        print(f"  WARN unused diagrams: {dg_missing}", file=sys.stderr)

    toc = "".join(f'<a href="#{s["id"]}">{cb.esc(s["title"][:38])}</a>' for s in secs)
    out = house.shell(
        "The LLM Serving Stack From First Principles",
        "How a prompt becomes tokens on a GPU: tokenization, the forward pass, KV cache, batching, "
        "and the arithmetic that decides your latency and your bill.",
        [("Sections", len(secs)), ("Sources", len(ids)), ("Figures", len(dg_used)),
         ("As of", "2026-12-11"), ("Measured on", "spark-44e7 / GB10")],
        toc, body)
    open(OUT, "w", encoding="utf-8").write(out)
    print(f"wrote {OUT} ({len(out)} bytes, {len(secs)} sections, {len(ids)} sources, "
          f"{len(dg_used)} figures)")


if __name__ == "__main__":
    main()
