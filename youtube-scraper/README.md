# TAGCOL Scraper

YouTube comment scraper for Tagalog / English / Taglish research pipelines.
Outputs clean `.txt` files ready for direct import into TAGCOL annotation tool.

---

## Stack

| Component       | Library                        |
|-----------------|--------------------------------|
| Scraping        | `youtube-comment-downloader`   |
| Language detect | `lingua-language-detector`     |
| Backend         | Flask                          |

---

## Setup

### 1. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

> `lingua-language-detector` is ~20 MB — it downloads language model data on first install.

### 3. Run the server

```bash
python app.py
```

Open your browser at: **http://localhost:5000**

---

## Usage

1. Paste any YouTube video URL into the input field
2. (Optional) Set a comment limit — `0` = scrape all available comments
3. Click **Scrape Comments**
4. Use the language filter chips to narrow to Taglish / Tagalog / English only
5. Click **Download .txt** to export

---

## Output Format

Strict one-comment-per-line format:

```
comment 1
comment 2
comment 3
```

- No usernames, timestamps, or metadata
- No numbering or labels
- No empty lines
- No extra whitespace
- UTF-8 encoded

Ready for direct paste / import into TAGCOL annotation tool.

---

## Language Detection Logic

Detection priority:

1. **Taglish** — checked first. If the text contains Tagalog particles AND
   Lingua detects English (or vice versa), classified as Taglish.
2. **Tagalog** — heuristic word list hit + Lingua confirms Tagalog.
3. **English** — Lingua detects English with no Tagalog markers.
4. **Other** — filtered out entirely.

---

## Notes

- `youtube-comment-downloader` requires no API key and handles pagination natively.
- Duplicate comments are removed before language filtering.
- Emojis and formatting are preserved unless they break readability.
- Flask runs on port **5000** by default.
