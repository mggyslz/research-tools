# TAGCOL Reddit Scraper

Reddit comment scraper for Tagalog / English / Taglish research pipelines.
No API key required — uses Reddit's public `.json` endpoint.

---

## Stack

| Component       | Library                      |
|-----------------|------------------------------|
| Scraping        | Reddit public `.json` + requests |
| Language detect | `lingua-language-detector`   |
| Backend         | Flask                        |

---

## Setup

```bash
pip install -r requirements.txt
python app.py
```

Open: **http://localhost:5001**

> Note: runs on port **5001** to avoid conflict with the YouTube scraper (5000).

---

## Accepted URLs

| Type       | Example                                              |
|------------|------------------------------------------------------|
| Subreddit  | `reddit.com/r/Philippines`                           |
| Post/thread | `reddit.com/r/Philippines/comments/abc123/title/`   |

---

## Features

- **Subreddit mode** — scrapes top posts + all their comments
- **Post mode** — scrapes all comments (including nested replies) from a single thread
- **Language filter** — Taglish / Tagalog / English chips
- **Delete comments** — hover any comment → click `✕ del` to permanently remove from session
- **Delete Visible** — removes all currently filtered/searched comments at once
- **Undo** — 5-second undo toast after any deletion
- **Search** — filter by keyword across all comments
- **Download .txt** — exports currently selected language filter only

---

## Output Format

```
comment 1
comment 2
comment 3
```

One comment per line, no metadata, UTF-8 encoded.
Ready for direct import into TAGCOL annotation tool.

---

## Notes

- Reddit rate-limits requests; the scraper adds a 0.5s delay between post fetches
- `[deleted]` and `[removed]` comments are automatically excluded
- Subreddit mode fetches top posts (all-time) and their comments
- A comment limit of `0` means scrape everything available
