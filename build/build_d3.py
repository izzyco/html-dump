#!/usr/bin/env python3
"""Build D3: intensive.html — step-by-step runnable process with real commands."""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import house
import citeblocks as cb

ROOT = "/home/ivzhang/llm-expert-pack"
RES = os.path.join(ROOT, "research")
OUT = os.path.join(ROOT, "intensive.html")
CONTENT = os.path.join(RES, "d3_content.json")


def main():
    c = json.load(open(CONTENT))
    chapters = c["chapters"]
    parts = []

    parts.append("""
<p class="lead">Ten chapters that take an OpenAI-compatible endpoint from "it answers" to "I can
prove it is correct, I know what it costs, and it will not take down the service". Every command
below was executed against the live endpoint on this box. Outputs are pasted verbatim, and the
failure chapters record failures that were actually triggered, not hypothetical ones.</p>

<div class="callout num">
<span class="lab">The whole environment in one block</span>
<pre><code>API      http://127.0.0.1:8888/v1
MODEL    GLM-5.3-Flash-EXL3
CTX      1048576
HOST     spark-44e7 (NVIDIA GB10, driver 580.173.02)
HARNESS  build/bench.py  {feasibility,measure,streaming,cache,failures,eval}
RAW      research/raw/{feasibility.txt,measure.json,streaming.json,cache.json,eval.json,failures.json}</code></pre>
<p>Substitute your own values for <code>API</code> and <code>MODEL</code> if you are not on this
box. Every other command works unchanged against any OpenAI-compatible server.</p>
</div>""")

    for ch in chapters:
        num = ch.get("number", 0)
        parts.append(f'<h2 id="ch-{ch.get("id","")}"><span class="num">{num:02d}</span>'
                     f'{cb.esc(ch.get("title",""))}</h2>')
        if ch.get("goal"):
            parts.append(f'<p class="lead">{cb.inline_md(ch["goal"])}</p>')
        for sec in ch.get("sections", []):
            parts.append(f'<h3>{cb.esc(sec.get("heading",""))}</h3>')
            body = cb.inline_md(sec.get("body", ""))
            cites = sec.get("citations") or []
            if cites:
                body += " " + cb.cite_html_uniq(body, cites)
            if body:
                parts.append(f"<p>{body}</p>")
            if sec.get("code"):
                parts.append(cb.code_block(sec["code"], sec.get("lang", "bash"),
                                           sec.get("heading", "")))
            if sec.get("expected"):
                parts.append(f'<div class="callout"><span class="lab">Observed</span>'
                             f'<p>{cb.inline_md(sec["expected"])}</p></div>')
            if sec.get("checkpoint"):
                parts.append(f'<div class="callout num"><span class="lab">Checkpoint</span>'
                             f'<p>{cb.inline_md(sec["checkpoint"])}</p></div>')

    # failure table
    ft = c.get("failure_table") or []
    if ft:
        parts.append('<h2 id="failures"><span class="num">88</span>Failure lookup</h2>')
        parts.append('<table><thead><tr><th style="width:24%">Symptom</th>'
                     '<th style="width:30%">Root cause</th><th style="width:36%">Fix</th>'
                     '<th style="width:10%">Source</th></tr></thead><tbody>')
        for f in ft:
            cites = f.get("citations") or []
            src = cb.cite_html(cites) if cites else ""
            parts.append(f'<tr><td>{cb.inline_md(f.get("symptom",""))}</td>'
                         f'<td>{cb.inline_md(f.get("cause",""))}</td>'
                         f'<td>{cb.inline_md(f.get("fix",""))}</td><td>{src}</td></tr>')
        parts.append("</tbody></table>")

    # ---------- verbatim observed outputs (execution contract) ----------
    raw = os.path.join(RES, "raw")
    observed = []
    for fn, label in (("measure.json", "measure"), ("streaming.json", "streaming"),
                      ("cache.json", "cache"), ("eval.json", "eval"),
                      ("failures.json", "failures")):
        p = os.path.join(raw, fn)
        if not os.path.exists(p):
            continue
        try:
            d = json.load(open(p))
        except Exception:
            continue
        observed.append((label, d))

    if observed:
        parts.append('<h2 id="observed"><span class="num">89</span>Observed outputs, verbatim</h2>')
        parts.append('<p class="lead">Raw results from the harness on this box, unmodified. These '
                     'are the numbers the chapters above refer to. Nothing here is illustrative.</p>')
        for label, d in observed:
            blob = json.dumps(d, indent=2)
            if len(blob) > 5200:
                blob = blob[:5200] + "\n... (truncated; full file at research/raw/" + label + ".json)"
            parts.append(f'<h3>{label}</h3>')
            parts.append(cb.code_block(blob, "json", f"research/raw/{label}.json"))

    body = "\n".join(parts)
    ids = cb.all_cited_ids(c)
    body += cb.sources_block(ids)
    used, unused = cb.check_citations_used(body, ids)
    if unused:
        print(f"  WARN {len(unused)} cited ids never rendered: {unused[:12]}", file=sys.stderr)

    toc = "".join(f'<a href="#ch-{ch.get("id","")}">{cb.esc(ch.get("title","")[:34])}</a>'
                  for ch in chapters)
    out = house.shell(
        "Intensive: Serve, Measure, Cache, Evaluate, Agentise, Harden",
        "A runnable path from a live endpoint to a production LLM system. Every command was "
        "executed on this box, every failure was actually triggered, every number is observed.",
        [("Chapters", len(chapters)), ("Sources", len(ids)), ("As of", "2026-12-11"),
         ("Runs against", "127.0.0.1:8888")],
        toc, body)
    open(OUT, "w", encoding="utf-8").write(out)
    ncode = sum(1 for ch in chapters for s in ch.get("sections", []) if s.get("code"))
    print(f"wrote {OUT} ({len(out)} bytes, {len(chapters)} chapters, {ncode} code blocks, "
          f"{len(ids)} sources)")


if __name__ == "__main__":
    main()
