# TAGCOL Sentiment Analyzer — Web App Build Plan
**Thesis:** Multilingual Transformers for Low-Resource Taglish Sentiment Analysis: Effects of Code-Switch Density  
**Team:** Beldad, Burac, Cea, Guevara — Partido State University, BSCS 2026  
**Type:** Local Prototype (Flask + HTML) for Thesis Defense Demo  

---

## Overview

Build a locally-hosted web application that demonstrates the fine-tuned transformer models from the thesis. A user inputs a Taglish/Tagalog/English social media post, selects a model, and the app returns the predicted sentiment, confidence scores per class, code-switch density score, density band, and emoji detection. The app also supports batch analysis, model comparison, analysis history, and a research about page — all backed by a Flask backend.

---

## Folder Structure

```
tagcol-app/
│
├── app.py                  ← Main Flask app, all routes
├── predict.py              ← Model loading + inference logic
├── utils.py                ← Density calculator, emoji detector, tokenizer
├── logger.py               ← SQLite history logging
├── history.db              ← Auto-created SQLite database
├── requirements.txt        ← Python dependencies
│
├── models/                 ← Put your fine-tuned model folders here
│   ├── mbert/
│   ├── xlm-roberta/
│   └── tlunified-roberta/
│
├── static/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── main.js
│   └── img/
│       └── logo.png
│
└── templates/
    ├── base.html           ← Shared layout (navbar, footer)
    ├── index.html          ← Home: single input analysis
    ├── batch.html          ← Batch analysis (multiple posts)
    ├── compare.html        ← Model comparison side-by-side
    ├── history.html        ← Past analyses from SQLite
    └── about.html          ← Research info, team, objectives
```

---

## Pages & Features

### 1. Home (`/`) — Single Input Analysis
- Large textarea for user to paste a Taglish/Tagalog/English post
- Dropdown to select model: mBERT / XLM-RoBERTa / TLUnified-RoBERTa
- "Analyze" button
- Results card showing:
  - Sentiment label (Positive / Negative / Neutral) with color badge
  - Confidence score bar chart (3 bars: Positive, Negative, Neutral) using Chart.js
  - Code-switch density score (e.g., 43.2%)
  - Density band (e.g., Band 3: 41–60%)
  - Emoji detected: Yes/No + count
- Result is automatically saved to history

### 2. Batch Analysis (`/batch`)
- Textarea where user pastes multiple posts (one per line) OR uploads a .txt file
- Select model
- Results table showing each post with its predicted sentiment, confidence, and density
- Downloadable as CSV
- Bar chart showing sentiment distribution across the batch

### 3. Model Comparison (`/compare`)
- Single text input
- App runs all 3 models simultaneously
- Side-by-side results card for each model
- Bar chart comparing confidence scores across models
- Highlights which model is most confident

### 4. History (`/history`)
- Table of all past analyses pulled from SQLite
- Columns: timestamp, input text (truncated), model used, sentiment, confidence, density band
- Filter by model or sentiment
- Clear history button

### 5. About (`/about`)
- Study title, researchers, adviser, university
- Research objectives (5 objectives from Chapter 1)
- Model descriptions (mBERT, XLM-RoBERTa, TLUnified-RoBERTa)
- What is code-switch density (with the formula)
- Architecture diagram image

---

## Backend Routes (app.py)

| Route | Method | Description |
|---|---|---|
| `/` | GET | Render home page |
| `/analyze` | POST | Run single analysis, return JSON result |
| `/batch` | GET | Render batch page |
| `/batch/run` | POST | Run batch analysis, return JSON results |
| `/compare` | GET | Render compare page |
| `/compare/run` | POST | Run all 3 models, return JSON |
| `/history` | GET | Render history page with DB records |
| `/history/clear` | POST | Clear all history records |
| `/history/export` | GET | Export history as CSV |
| `/about` | GET | Render about page |

---

## Core Logic Files

### predict.py
```python
# What this file does:
# 1. Loads the fine-tuned model + tokenizer from /models/{model_name}/
# 2. Runs tokenization on input text (max_length=256)
# 3. Runs inference with torch.no_grad()
# 4. Returns softmax probabilities for [negative, neutral, positive]
# 5. Returns predicted label + confidence per class

# Key function signature:
def predict(text: str, model_name: str) -> dict:
    # Returns:
    # {
    #   "label": "Positive",
    #   "label_id": 2,
    #   "confidence": {
    #     "negative": 0.05,
    #     "neutral": 0.12,
    #     "positive": 0.83
    #   }
    # }
```

### utils.py
```python
# What this file does:
# 1. compute_density(text) — token-level English/Tagalog detection using langdetect
#    - Tokenize text by whitespace
#    - For each token, detect language
#    - density = english_tokens / total_tokens
#    - Returns float (0.0 to 1.0) and band string

# 2. get_density_band(density) — returns band label
#    - 0.00–0.20 → "Band 1 (0–20%): Tagalog-dominant"
#    - 0.21–0.40 → "Band 2 (21–40%): Mostly Tagalog"
#    - 0.41–0.60 → "Band 3 (41–60%): Balanced Taglish"
#    - 0.61–0.80 → "Band 4 (61–80%): Mostly English"
#    - 0.81–1.00 → "Band 5 (81–100%): English-dominant"

# 3. detect_emoji(text) — returns has_emoji bool + count
#    - Uses emoji library: emoji.emoji_count(text)
```

### logger.py
```python
# What this file does:
# 1. init_db() — creates history.db and analysis_log table if not exists
# 2. log_result(text, model, label, confidence, density, band, emoji_count)
#    — inserts one row into history table
# 3. get_history() — returns all rows ordered by timestamp DESC
# 4. clear_history() — deletes all rows

# Table schema:
# id | timestamp | text | model | label | confidence | density | band | emoji_count
```

---

## Python Dependencies (requirements.txt)

```
flask==3.0.0
torch==2.2.0
transformers==4.41.0
peft==0.10.0
bitsandbytes==0.45.5
langdetect==1.0.9
emoji==2.10.1
scikit-learn==1.4.2
```

---

## Charts (Chart.js — loaded via CDN)

### Chart 1: Confidence Bar Chart (Home + Compare)
- Type: Horizontal bar chart
- X-axis: Confidence (0–100%)
- Y-axis: Negative, Neutral, Positive
- Color: Red for negative, Gray for neutral, Green for positive
- Highlight the predicted class

### Chart 2: Batch Sentiment Distribution (Batch page)
- Type: Doughnut chart
- Shows count of Positive / Negative / Neutral across all batch posts

### Chart 3: Model Comparison Confidence (Compare page)
- Type: Grouped bar chart
- X-axis: 3 sentiment classes
- Groups: mBERT, XLM-RoBERTa, TLUnified-RoBERTa
- Each model is a different color

---

## How to Run the App

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Put your trained model folders inside /models/
#    Each folder should contain: config.json, tokenizer files, adapter_model.bin (QLoRA)

# 3. Run the Flask app
python app.py

# 4. Open browser at:
http://localhost:5000
```

---

## Step-by-Step Build Order

Follow this order — don't skip steps:

1. **Set up folder structure** — create all folders and empty files listed above
2. **Write `utils.py`** — density calculator + emoji detector (no model needed, testable immediately)
3. **Write `logger.py`** — SQLite init + log + fetch + clear (no model needed)
4. **Write `predict.py` shell** — load model stub that returns dummy data for now
5. **Write `app.py`** — all routes, connecting utils + logger + predictor
6. **Write `base.html`** — shared navbar and layout
7. **Write `index.html`** — home page with textarea, dropdown, results card
8. **Write `style.css`** — styling for all pages
9. **Write `main.js`** — fetch calls to Flask routes + Chart.js rendering
10. **Write `batch.html`** + **`compare.html`** + **`history.html`** + **`about.html`**
11. **Plug in real models** — replace dummy predict.py with actual model loading after April 13
12. **Test end-to-end** — run full pipeline with real Taglish inputs
13. **Polish UI** — fix layout issues, improve charts, add loading spinner

---

## Things to Prepare Before Building

- [ ] Decide on a name for the app (suggestion: **TAGCOL Analyzer** or **TaGSense**)
- [ ] Have at least 5 sample Taglish posts ready to test with
- [ ] Know where your trained model files will be saved after Colab training (Google Drive path)
- [ ] Have Python 3.10+ and pip installed on the demo laptop
- [ ] Test that `pip install flask torch transformers peft` works on the demo laptop

---

## Notes for AI Assistants Reading This Plan

- Build one file at a time in the order listed in "Step-by-Step Build Order"
- Do NOT use any external APIs — everything runs locally
- Models are loaded from the `/models/` folder using HuggingFace `transformers` + `peft` (QLoRA adapters)
- The app uses **no database ORM** — raw SQLite via Python's built-in `sqlite3` module
- Chart.js is loaded via CDN — no npm, no build tools
- Flask templates use **Jinja2** (built into Flask)
- Keep the UI clean and dark-themed to match the research aesthetic
- The density calculation does NOT use the TAGCOL pipeline — it uses a simplified token-level langdetect approach for the web app
- All inference runs on CPU for the demo (no GPU required on demo laptop since it uses Colab for training)
