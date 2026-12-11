#!/usr/bin/env python3
"""House style CSS + shared layout for the LLM/MLOps expert pack.

Tokens from skill `design/twodo-house-style`. Dense, hairlines not boxes,
numbers in gold, print-safe. One Google Fonts link is the only external ref.
"""

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,300;9..144,400;9..144,600;9..144,700&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">')

CSS = """
:root{
  --bg:#F6F2E9; --surface:rgba(33,29,24,.04); --ink:#211D18; --ink-soft:#57524A;
  --ink-faint:#6E685A; --border:rgba(33,29,24,.12); --border-soft:rgba(33,29,24,.07);
  --sage:#5C6E4E; --sage-text:#4E6042; --peach:#C1633C; --peach-text:#98552C;
  --gold:#B8842A; --gold-text:#7F590F; --gold-soft:#E8BE6C;
  --maxw:1120px;
}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{
  margin:0; background:var(--bg); color:var(--ink);
  font-family:'Fraunces',Georgia,serif; font-weight:380;
  font-size:16px; line-height:1.62; font-variant-numeric:tabular-nums;
}
.mono{font-family:'IBM Plex Mono',ui-monospace,monospace}
.wrap{max-width:var(--maxw); margin:0 auto; padding:0 28px}
header.doc{
  border-bottom:1px solid var(--border); padding:34px 0 22px; margin-bottom:26px;
}
header.doc h1{font-size:clamp(28px,4.2vw,46px); line-height:1.08; margin:0 0 10px;
  font-weight:600; letter-spacing:-.018em}
header.doc .sub{font-size:17px; color:var(--ink-soft); max-width:74ch; margin:0}
.meta-row{display:flex; flex-wrap:wrap; gap:8px 20px; margin-top:16px;
  font-family:'IBM Plex Mono',monospace; font-size:11.5px; letter-spacing:.05em;
  text-transform:uppercase; color:var(--ink-faint)}
.meta-row b{color:var(--sage-text); font-weight:500}
nav.toc{
  border-top:1px solid var(--border-soft); border-bottom:1px solid var(--border-soft);
  padding:11px 0; margin:0 0 30px; font-family:'IBM Plex Mono',monospace;
  font-size:12px; display:flex; flex-wrap:wrap; gap:6px 16px;
}
nav.toc a{color:var(--sage-text); text-decoration:none; border-bottom:1px solid transparent}
nav.toc a:hover{border-bottom-color:var(--sage)}
h2{font-size:26px; font-weight:600; letter-spacing:-.012em; margin:44px 0 6px;
  padding-bottom:7px; border-bottom:1px solid var(--border)}
h2 .num{color:var(--gold-text); font-family:'IBM Plex Mono',monospace; font-size:.62em;
  vertical-align:.28em; margin-right:.5em; font-weight:500}
h3{font-size:19px; font-weight:600; margin:26px 0 4px}
h4{font-size:15.5px; font-weight:600; margin:18px 0 2px; color:var(--ink)}
p{margin:9px 0}
p.lead{font-size:17.5px; color:var(--ink-soft); max-width:78ch}
ul,ol{max-width:78ch; padding-left:1.25em; margin:10px 0}
li{margin:5px 0}
code{font-family:'IBM Plex Mono',monospace; font-size:.86em; background:var(--surface);
  padding:1px 5px; border-radius:3px; border:1px solid var(--border-soft)}
pre{background:var(--surface); border:1px solid var(--border); border-left:2px solid var(--sage);
  padding:13px 15px; overflow-x:auto; font-family:'IBM Plex Mono',monospace;
  font-size:12.5px; line-height:1.58; border-radius:4px; margin:12px 0; color:var(--ink);
  white-space:pre-wrap; overflow-wrap:anywhere; word-break:break-word}
pre code{background:none; border:none; padding:0; font-size:inherit}
.callout{border-left:2px solid var(--sage); background:var(--surface);
  padding:12px 16px; margin:16px 0; border-radius:0 4px 4px 0; max-width:80ch}
.callout.warn{border-left-color:var(--peach)}
.callout.num{border-left-color:var(--gold)}
.callout .lab{font-family:'IBM Plex Mono',monospace; font-size:10.5px;
  letter-spacing:.09em; text-transform:uppercase; color:var(--ink-faint);
  display:block; margin-bottom:4px}
.callout.num .lab{color:var(--gold-text)}
.callout.warn .lab{color:var(--peach-text)}
table{border-collapse:collapse; width:100%; margin:16px 0; font-size:14.5px}
th{background:var(--sage); color:#F6F2E9; text-align:left; font-weight:500;
  padding:8px 11px; font-size:13px; letter-spacing:.02em}
td{padding:8px 11px; border-bottom:1px solid var(--border-soft); vertical-align:top}
tbody tr:nth-child(even){background:var(--surface)}
td.num,th.num{font-family:'IBM Plex Mono',monospace; color:var(--gold-text);
  font-size:13.5px; white-space:nowrap}
.src{font-family:'IBM Plex Mono',monospace; font-size:11.5px; color:var(--sage-text);
  text-decoration:none; white-space:nowrap}
a{color:var(--sage-text)}
sup.c{font-family:'IBM Plex Mono',monospace; font-size:10.5px; color:var(--gold-text);
  font-weight:500; text-decoration:none; padding-left:1px}
figure.dgfig{margin:16px 0 20px; padding:0}
figure.dgfig figcaption{font-family:'IBM Plex Mono',monospace; font-size:11px;
  color:var(--ink-faint); margin-top:6px; letter-spacing:.03em}
svg.dg{width:100%; height:auto; display:block; max-width:100%}
svg.dg rect.bx,svg.dg circle.bx,svg.dg path.bx,svg.dg polygon.bx{fill:rgba(92,110,78,.10); stroke:var(--sage); stroke-width:1.2}
svg.dg rect.bp,svg.dg circle.bp,svg.dg path.bp{fill:rgba(193,99,60,.11); stroke:var(--peach); stroke-width:1.2}
svg.dg rect.bg,svg.dg circle.bg,svg.dg path.bg{fill:rgba(184,132,42,.14); stroke:var(--gold); stroke-width:1.2}
svg.dg .ln{stroke:var(--sage); stroke-width:1.4; fill:none}
svg.dg .lp{stroke:var(--peach); stroke-width:1.4; fill:none; stroke-dasharray:4 3}
svg.dg .lg{stroke:var(--gold); stroke-width:1.4; fill:none}
svg.dg .h{font-family:'Fraunces',Georgia,serif; font-size:14px; fill:var(--ink)}
svg.dg .s{font-family:'IBM Plex Mono',monospace; font-size:11px; fill:var(--ink-soft)}
svg.dg .n{font-family:'IBM Plex Mono',monospace; font-size:12px; fill:var(--gold-text)}
svg.dg .dim{font-family:'IBM Plex Mono',monospace; font-size:10.5px; fill:var(--ink-faint)}
/* ---- cards (handbook) ---- */
.cardgrid{display:grid; grid-template-columns:repeat(auto-fill,minmax(430px,1fr));
  gap:18px; margin:20px 0 34px}
.card{background:var(--surface); border:1px solid var(--border); border-radius:12px;
  padding:17px 18px 16px; break-inside:avoid; page-break-inside:avoid}
.card .pill{display:inline-block; font-family:'IBM Plex Mono',monospace; font-size:10px;
  letter-spacing:.09em; text-transform:uppercase; color:var(--sage-text);
  border:1px solid var(--border); border-radius:20px; padding:2px 9px; margin-bottom:8px}
.card h3{margin:0 0 8px; font-size:17.5px; line-height:1.24; font-weight:600}
.card .what{font-size:14.2px; line-height:1.5; color:var(--ink); margin:0 0 9px}
.card .lab{font-family:'IBM Plex Mono',monospace; font-size:10px; letter-spacing:.09em;
  text-transform:uppercase; color:var(--ink-faint); display:block; margin:9px 0 3px}
.card .eli5,.card .why,.card .use{font-size:13.4px; line-height:1.48; margin:0; color:var(--ink-soft)}
.card .use{color:var(--ink)}
.card .facts{margin:9px 0 0; padding:0; list-style:none; font-size:12.4px;
  font-family:'IBM Plex Mono',monospace; color:var(--gold-text); line-height:1.42}
.card .facts li{padding-left:11px; position:relative; margin:2px 0}
.card .facts li:before{content:"·"; position:absolute; left:2px; color:var(--gold)}
.card .tools{margin:7px 0 0; padding:0; list-style:none; font-size:11.6px;
  font-family:'IBM Plex Mono',monospace; color:var(--ink-faint)}
.card .tools li{display:inline-block; margin:0 6px 3px 0; border:1px solid var(--border-soft);
  border-radius:3px; padding:1px 6px}
.card svg.dg{margin:6px 0 2px}
.grid2{display:grid; grid-template-columns:1fr 1fr; gap:22px; align-items:start}
.kv{display:grid; grid-template-columns:auto 1fr; gap:4px 14px; font-size:14px; margin:10px 0}
.kv dt{font-family:'IBM Plex Mono',monospace; font-size:11px; text-transform:uppercase;
  letter-spacing:.05em; color:var(--ink-faint); padding-top:3px}
.kv dd{margin:0}
.srclist{font-size:13.4px; counter-reset:s}
.srclist li{margin:6px 0}
.srclist .n{font-family:'IBM Plex Mono',monospace; color:var(--gold-text); margin-right:6px}
footer.doc{margin-top:56px; padding-top:18px; border-top:1px solid var(--border);
  font-family:'IBM Plex Mono',monospace; font-size:11.5px; color:var(--ink-faint)}
@media (max-width:820px){.grid2{grid-template-columns:1fr}.cardgrid{grid-template-columns:1fr}}
@media print{
  :root{--bg:#fff;--surface:rgba(0,0,0,.02);--ink:#111;--ink-soft:#333;--ink-faint:#666;
    --border:rgba(0,0,0,.28);--border-soft:rgba(0,0,0,.14)}
  body{background:#fff;color:#111;font-size:10.5pt}
  header.doc{padding-top:0}
  nav.toc{display:none}
  a{text-decoration:none}
  /* weasyprint paginates floats reliably and CSS grids poorly: switch to floats in print */
  .grid2{display:block}
  .cardgrid{display:block}
  .card{background:#fff;border:1px solid #bbb;width:48%;float:left;
    margin:0 1.5% 6px 0;padding:9px 11px}
  .card h3{font-size:11.5pt;margin-bottom:4px}
  .card .what,.card .eli5,.card .why,.card .use{font-size:8pt;line-height:1.36;margin-bottom:3px}
  .card .lab{font-size:7.5pt;margin:4px 0 1px}
  .card .facts{font-size:7.5pt}
  .card .tools{font-size:7pt}
  .card svg.dg{margin:3px 0 1px;max-height:96px}
  .cardgrid:after{content:"";display:block;clear:both}
  svg.dg .h{fill:#111}.callout{background:#fafafa}
  pre{background:#f6f6f6}
  .codecap{break-after:avoid;page-break-after:avoid;break-inside:avoid}
  .avoid{break-inside:avoid;page-break-inside:avoid}
  h2{break-after:avoid;page-break-after:avoid}
  h3,h4{break-after:avoid;page-break-after:avoid}
}
"""


def shell(title, subtitle, meta_pairs, toc_html, body, extra_head=""):
    meta = "".join(f"<span>{k} <b>{v}</b></span>" for k, v in meta_pairs)
    toc = ""
    if toc_html:
        toc = f'<nav class="toc">{toc_html}</nav>'
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
{FONTS}
<style>{CSS}</style>
{extra_head}
</head>
<body>
<div class="wrap">
<header class="doc">
  <h1>{title}</h1>
  <p class="sub">{subtitle}</p>
  <div class="meta-row">{meta}</div>
</header>
{toc}
{body}
<footer class="doc">
  <span>LLM / MLOps Expert Pack</span> &middot; <span>as of 2026-12-11</span> &middot;
  <span>every [n] resolves to the numbered Sources list below</span> &middot;
  <a class="src" href="index.html">index</a>
</footer>
</div>
</body>
</html>
"""
