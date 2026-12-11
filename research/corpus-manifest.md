# Corpus Manifest

Generated: 2026-12-11 09:24:05 (local time)
Raw corpus directory: `/home/ivzhang/.hermes/cache/scratch/llm-pack/raw`
Total records fetched: **18076**  |  unique after dedupe: **12716**

Every `[n]` citation in the documents resolves to an entry in `research/sources.json`,
which carries the URL, title, source class, and access date for that record.

## Fetch inventory

| file | method | records |
|---|---|---|
| `arxiv.jsonl` | arXiv API (export.arxiv.org/api/query) | 500 |
| `arxiv_extra.jsonl` | web_search + web_extract | 1620 |
| `arxiv_listing.jsonl` | web_search + web_extract | 4367 |
| `enriched.jsonl` | article body enrichment (HTML -> text) | 1773 |
| `hn.jsonl` | Hacker News via Algolia API | 1777 |
| `reddit.jsonl` | Reddit via Arctic Shift (photon-reddit.com) posts+comments search | 2600 |
| `rss.jsonl` | RSS/Atom feed fetch + article body fetch | 5130 |
| `web.jsonl` | web_search + web_extract | 249 |
| `youtube.jsonl` | YouTube search via yt-dlp + transcripts via youtube-transcript-api | 60 |

## Records by source class

| class | records |
|---|---|
| paper | 6487 |
| blog | 6169 |
| forum | 5111 |
| article | 249 |
| video | 60 |

## Records by source

| source | records |
|---|---|
| arxiv | 6487 |
| rss | 6169 |
| hn | 2511 |
| reddit:comments | 1500 |
| reddit:posts | 1100 |
| web-search | 246 |
| youtube | 60 |
| web-extract | 3 |

## Fetch methods used

- **arxiv.jsonl** — arXiv API (export.arxiv.org/api/query) (https://export.arxiv.org/api/query) — 500 records
- **arxiv_extra.jsonl** — web_search + web_extract (https://) — 1620 records
- **arxiv_listing.jsonl** — web_search + web_extract (https://) — 4367 records
- **enriched.jsonl** — article body enrichment (HTML -> text) (https://) — 1773 records
- **hn.jsonl** — Hacker News via Algolia API (https://hn.algolia.com/api/v1/search) — 1777 records
- **reddit.jsonl** — Reddit via Arctic Shift (photon-reddit.com) posts+comments search (https://arctic-shift.photon-reddit.com/api/) — 2600 records
- **rss.jsonl** — RSS/Atom feed fetch + article body fetch (feed://) — 5130 records
- **web.jsonl** — web_search + web_extract (https://) — 249 records
- **youtube.jsonl** — YouTube search via yt-dlp + transcripts via youtube-transcript-api (https://www.youtube.com) — 60 records

## Scrape loop accounting

The corpus was gathered by an automated loop of fetch operations. Loop counts below are
actual fetch attempts logged by the scraper, not estimates.

| leg | fetch loops | records |
|---|---|---|
| arXiv API queries | 56 | 6487 |
| arXiv extra (HF daily papers) | see log | 0 |
| Reddit Arctic Shift (posts+comments x subs) | 34 | 2600 |
| YouTube search+transcript | see log | 60 |
| RSS/blog feeds | 62 | 5130 |
| Hacker News Algolia | 30 | 1777 |
| web search + extract | see log | 249 |

## Known gaps and limits

- arXiv API rate-limited this IP during the run; queries were retried with exponential
  backoff, and a second query set with different phrasing plus the Hugging Face
  daily-papers feed were used to recover coverage.
- YouTube auto-caption CDN returned HTTP 429 for a fraction of videos; those were
  retried through the youtube-transcript-api route.
- Reddit's Arctic Shift archive has no full-text search for comment bodies; comment
  bodies are truncated at 4,000 characters.
- Pushshift (pushshift.io) is decommissioned and returns HTTP 403; Arctic Shift replaced it.
