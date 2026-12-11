#!/usr/bin/env python3
"""Shared helpers for D2/D3 builders: citation resolution, code blocks, sources list."""
import html
import json
import os
import re

RES = "/home/ivzhang/llm-expert-pack/research"
SOURCES = json.load(open(os.path.join(RES, "sources.json")))


def esc(s):
    return html.escape(s or "", quote=False)


def cite_html(ids):
    """Render [n] markers as superscript links into the sources list."""
    out = []
    for n in ids or []:
        try:
            s = SOURCES[int(n) - 1]
        except (IndexError, ValueError, TypeError):
            continue
        out.append(f'<sup class="c"><a class="src" href="#src-{int(n)}">[{int(n)}]</a></sup>')
    return "".join(out)


def cite_html_uniq(body_html, ids):
    """Render citation markers for ids not already cited in the body.

    Source content sometimes carries [n] inline already; appending the array again
    would duplicate every marker.
    """
    already = set()
    for grp in re.findall(r"\[([^\]]*)\]", body_html):
        for num in re.findall(r"\d+", grp):
            already.add(int(num))
    seen = set()
    keep = []
    for n in (ids or []):
        i = int(n)
        if i in already or i in seen:
            continue
        seen.add(i)
        keep.append(n)
    return cite_html(keep)


def all_cited_ids(*objs):
    """Collect every citation id used anywhere in the given content objects."""
    ids = set()

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k == "citations" and isinstance(v, list):
                    for x in v:
                        try:
                            ids.add(int(x))
                        except (TypeError, ValueError):
                            pass
                else:
                    walk(v)
        elif isinstance(o, list):
            for x in o:
                walk(x)

    for o in objs:
        walk(o)
    return sorted(ids)


def sources_block(ids, heading="Sources", note=""):
    """Numbered source list for the ids actually cited."""
    rows = []
    for n in ids:
        try:
            s = SOURCES[n - 1]
        except (IndexError, ValueError):
            continue
        cls = {"paper": "paper", "blog": "blog", "article": "article", "forum": "forum"}.get(
            s.get("class"), s.get("class"))
        date = (s.get("date") or "")[:10]
        meta = f'{cls} &middot; {s.get("src", "")}'
        if date and date != "None":
            meta += f' &middot; {date}'
        rows.append(
            f'<li id="src-{n}"><span class="n">[{n}]</span>'
            f'<a class="src" href="{html.escape(s["url"], quote=True)}" target="_blank" rel="noopener">'
            f'{esc(s["title"][:150])}</a><br>'
            f'<span class="mono" style="font-size:11px;color:var(--ink-faint)">{meta}</span></li>')
    if note:
        rows.append(f'<li style="border-top:1px solid var(--border-soft);margin-top:10px;'
                    f'padding-top:10px">{note}</li>')
    return (f'<h2 id="sources"><span class="num">99</span>{heading}</h2>'
            f'<p class="mono" style="font-size:12px;color:var(--ink-faint)">'
            f'{len(ids)} sources cited. Every id resolves to a record in '
            f'<code>research/sources.json</code>, harvested from arXiv, Hugging Face, vendor '
            f'engineering blogs, Hacker News and Reddit.</p>'
            f'<ol class="srclist">{"".join(rows)}</ol>')


def code_block(code, lang="bash", caption=""):
    if not code:
        return ""
    cap = f'<div class="mono codecap" style="font-size:10.5px;color:var(--ink-faint);letter-spacing:.06em;'
    cap += f'text-transform:uppercase;margin:14px 0 -6px">{esc(caption)}</div>' if caption else ""
    return f'{cap}<pre><code class="lang-{lang}">{esc(code)}</code></pre>'


def inline_md(text):
    """Minimal inline markdown: **bold**, `code`, [n] citation markers."""
    if not text:
        return ""
    out = esc(text)
    out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    # [n] is a citation only when it is not array indexing like rows[0] or d["k"]
    out = re.sub(r"(?<![\w\"'\]])\[(\d+)\](?![\w\"'])",
                 r'<sup class="c"><a class="src" href="#src-\1">[\1]</a></sup>', out)
    return out


def check_citations_used(html_text, ids):
    """Return the set of citation ids that appear as [#] markers in the body."""
    used = set(int(x) for x in re.findall(r"\[(\d+)\]", html_text))
    return used, sorted(set(ids) - used)
