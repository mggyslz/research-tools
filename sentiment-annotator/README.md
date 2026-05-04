# TAGCOL Sentiment Annotator

A Flask-based **pre-annotation** system for the Tagcol dataset workflow.  
Integrates directly with `tagcol_density_v5` — accepts the same JSON
structure and only modifies `sentiment` and `labeled`.

---

## Architecture

```
Upload .json → Validate schema → 5-Layer Pipeline → Download annotated .json
                                        │
              ┌─────────────────────────┼─────────────────────────┐
         Layer 1                   Layer 2                   Layer 3
        LEXICON               RULE-BASED                    EMOJI
   Tagalog + English        Negation scope             Unicode emoji map
   word lists (pos/neg)     Intensifier mult           aggregate signal
   Bigram phrases           Repeated chars
                            Sarcasm dampening
                                        │
                                   Layer 4
                                  ML MODEL
                          XLM-RoBERTa multilingual
                          (twitter domain, top_k=3)
                                        │
                                   Layer 5
                                  ENSEMBLE
                          Weighted avg (L1:30%, L2:20%,
                          L3:10%, L4:40%) → confidence gate
                                        │
                              Hard-case detection
                          very_short | mixed | low_confidence
                          → labeled = False, sentiment = neutral
```

### Layer Weights (default)

| Layer | Weight | Notes |
|-------|--------|-------|
| Lexicon | 30% | Always active |
| Rule-based | 20% | Always active |
| Emoji | 10% | Dropped if no emojis present |
| ML Model | 40% | Dropped if model fails to load; remaining weight redistributed |

### Hard-case Triggers

Entries are flagged `labeled = false` when:
- Text has fewer than 3 meaningful tokens (`very_short_text`)
- Both positive and negative scores > 0.3 with margin < 0.15 (`mixed_sentiment`)
- Top ensemble score < 0.45 (`low_confidence`)
- 2+ ambiguity markers present (`ambiguous_markers`)
- No lexicon matches and ML unavailable (`no_lexicon_match_no_ml`)

---

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

For CPU-only PyTorch (smaller install):
```bash
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
```

### 2. Run

```bash
python app.py
```

Open: http://localhost:5000

### 3. Environment variables

| Variable | Default | Description |
|----------|---------|-------------|
| `PORT` | `5000` | Flask port |
| `FLASK_DEBUG` | `false` | Enable debug mode |

---

## JSON Contract

**Input** — standard Tagcol format:
```json
[
  {
    "id": 1,
    "text": "ang ganda mo",
    "source": "reddit",
    "language_type": "tagalog",
    "code_switch_density": "",
    "density_range": "",
    "emoji_count": 0,
    "has_emoji": false,
    "sentiment": "positive",
    "labeled": true
  }
]
```

**Output** — identical structure, only `sentiment` and `labeled` changed:
```json
[
  {
    "id": 1,
    "text": "ang ganda mo",
    "source": "reddit",
    "language_type": "tagalog",
    "code_switch_density": "",
    "density_range": "",
    "emoji_count": 0,
    "has_emoji": false,
    "sentiment": "positive",   ← only this
    "labeled": true            ← and this
  }
]
```

---

## API

### `POST /annotate`

| Field | Type | Description |
|-------|------|-------------|
| `file` | file | `.json` dataset (multipart) |
| `reannotate` | string | `"true"` to re-annotate already-labeled entries |

Returns annotated `.json` as a download.  
Stats are available in the `X-Annotation-Stats` response header.

### `GET /status`
Returns ML model load status and active layers.

### `GET /health`
Liveness check.

---

## File Structure

```
tagcol_sentiment/
├── app.py                    # Flask app + routes
├── requirements.txt
├── README.md
├── templates/
│   └── index.html            # UI (matches Tagcol dark aesthetic)
└── annotator/
    ├── __init__.py
    ├── lexicons.py           # All word lists + emoji map (ported from tagcol_density_v5)
    ├── preprocessor.py       # Tokenisation, elongation, emoji extraction
    ├── ml_model.py           # Transformer pipeline (XLM-RoBERTa)
    ├── engine.py             # 5-layer ensemble + hard-case logic
    └── validator.py          # JSON schema validation
```

---

## Tagcol Integration Notes

- Lexicons ported directly from `tagcol_density_v5` (`KNOWN_TAGALOG`, `KNOWN_ENGLISH`, elongation normalisation, emoji pattern)
- Language detection is **not** re-run — existing `language_type` from density annotator is trusted
- The `code_switch_density` and `density_range` fields are **never touched**
- Run density annotator first (`tagcol_density_v5`), then sentiment annotator, then manually review in TAGCOL

## Recommended Workflow

```
Raw data → TAGCOL collect
         → tagcol_density_v5.ipynb  (density + language_type)
         → tagcol_sentiment/app.py  (sentiment pre-annotation)
         → TAGCOL review mode       (manual correction)
         → Export _finetune.jsonl
```
