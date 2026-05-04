
"""
convert_to_jsonl.py
===================
Converts a cleaned reddit_finals*.json dataset into a fine-tuning-ready .jsonl file.

Schema follows tagcol_density_v9 pipeline (Cell 6):
  { text, label, density, density_band, token_count, low_confidence_density }

Label map:
  negative -> 0
  neutral  -> 1
  positive -> 2

Density bands:
  band1_0_20   : density <= 20%
  band2_21_40  : 20% < density <= 40%
  band3_41_60  : 40% < density <= 60%
  band4_61_80  : 60% < density <= 80%
  band5_81_100 : density > 80%

Usage:
  python convert_to_jsonl.py <input.json> [output.jsonl]

  If output is omitted, the script writes to <input_stem>_finetune.jsonl

Requirements:
  Python 3.8+, no external dependencies.
"""

import json
import os
import sys
import re
import argparse
import collections






LABEL_MAP: dict[str, int] = {
    "negative": 0,
    "neutral":  1,
    "positive": 2,
}

REQUIRED_FIELDS = ("text", "sentiment", "code_switch_density")






def get_density_band(density: float) -> str:
    """Map a [0, 1] density float to a named curriculum band.

    Thresholds follow tagcol_density_v9 Cell 6 exactly:
      p <= 20  -> band1_0_20
      p <= 40  -> band2_21_40
      p <= 60  -> band3_41_60
      p <= 80  -> band4_61_80
      else     -> band5_81_100
    """
    p = density * 100
    if   p <= 20: return "band1_0_20"
    elif p <= 40: return "band2_21_40"
    elif p <= 60: return "band3_41_60"
    elif p <= 80: return "band4_61_80"
    else:         return "band5_81_100"


def compute_token_count(text: str) -> int:
    """Approximate meaningful token count (mirrors tagcol_density_v9 approach).

    Excludes:
      - URLs
      - emoji codepoints
      - pure-digit tokens
      - tokens shorter than 2 characters
    """
    
    text = re.sub(r"https?://\S+", "", text)
    
    text = re.sub(
        r"[\U0001F000-\U0001FAFF\U00002300-\U000026FF]", "", text
    )
    tokens = [t for t in text.split() if len(t) >= 2 and not t.isdigit()]
    return len(tokens)


def load_dataset(path: str) -> list[dict]:
    """Load a .json or .jsonl dataset file."""
    if path.endswith(".jsonl"):
        with open(path, "r", encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]
    else:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)


def validate_entry(entry: dict, idx: int) -> list[str]:
    """Return a list of validation warnings for a single entry (empty = OK)."""
    warnings = []
    for field in REQUIRED_FIELDS:
        if entry.get(field) is None:
            warnings.append(f"  [entry {idx}] Missing required field: '{field}'")
    if entry.get("sentiment") not in LABEL_MAP and entry.get("sentiment") is not None:
        warnings.append(
            f"  [entry {idx}] Unknown sentiment value: '{entry['sentiment']}'"
        )
    density = entry.get("code_switch_density")
    if density is not None and not (0.0 <= density <= 1.0):
        warnings.append(
            f"  [entry {idx}] code_switch_density out of range [0,1]: {density}"
        )
    return warnings






def convert(input_path: str, output_path: str, verbose: bool = True) -> None:
    """Full conversion pipeline: load → validate → transform → write JSONL."""

    
    dataset = load_dataset(input_path)
    if verbose:
        print(f"[1/4] Loaded   : {len(dataset)} entries from '{input_path}'")

    
    all_warnings: list[str] = []
    for idx, entry in enumerate(dataset):
        all_warnings.extend(validate_entry(entry, idx))
    if all_warnings:
        print(f"[2/4] Warnings : {len(all_warnings)} validation issues found:")
        for w in all_warnings[:20]:
            print(w)
        if len(all_warnings) > 20:
            print(f"  ... and {len(all_warnings) - 20} more.")
    elif verbose:
        print(f"[2/4] Validate : OK — no issues found")

    
    labeled = [
        e for e in dataset
        if e.get("sentiment") in LABEL_MAP and e.get("labeled", True)
    ]
    excluded = len(dataset) - len(labeled)
    if verbose and excluded > 0:
        print(f"         Note  : {excluded} unlabeled/unknown-sentiment entries excluded")

    
    skipped = 0
    written = 0
    label_counts: collections.Counter = collections.Counter()
    band_counts: collections.Counter  = collections.Counter()

    with open(output_path, "w", encoding="utf-8") as f:
        for entry in labeled:
            sentiment = entry.get("sentiment")
            label_int = LABEL_MAP.get(sentiment)
            if label_int is None:           
                skipped += 1
                continue

            density  = float(entry.get("code_switch_density", 0.0))
            tc       = entry.get("token_count")
            if tc is None:
                tc = compute_token_count(entry["text"])
            low_conf = entry.get("low_confidence_density", tc < 8)

            band = get_density_band(density)
            label_counts[sentiment] += 1
            band_counts[band]       += 1

            record = {
                "text":                   entry["text"],
                "label":                  label_int,
                "density":                density,
                "density_band":           band,
                "token_count":            tc,
                "low_confidence_density": low_conf,
            }
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
            written += 1

    if verbose:
        print(f"[3/4] Wrote    : {written} records -> '{output_path}'")
        if skipped:
            print(f"         Skipped: {skipped} entries (unexpected sentiment value)")

        print(f"\n[4/4] Distribution summary")
        print(f"  {'Sentiment':<12} {'Label':>6}  {'Count':>6}  {'%':>6}")
        print(f"  {'-'*36}")
        for s, i in LABEL_MAP.items():
            count = label_counts[s]
            pct   = 100 * count / max(written, 1)
            bar   = "█" * (count * 25 // max(written, 1))
            print(f"  {s:<12} {i:>6}  {count:>6}  {pct:>5.1f}%  {bar}")

        print(f"\n  {'Density Band':<20} {'Count':>6}  {'%':>6}")
        print(f"  {'-'*36}")
        for band in sorted(band_counts.keys()):
            count = band_counts[band]
            pct   = 100 * count / max(written, 1)
            print(f"  {band:<20} {count:>6}  {pct:>5.1f}%")

        low_conf_total = sum(
            1 for e in labeled if e.get("low_confidence_density",
                                         (e.get("token_count") or
                                          compute_token_count(e["text"])) < 8)
        )
        print(f"\n  Low-confidence entries (< 8 tokens): {low_conf_total}")
        print(
            "  These have noisier density scores — consider excluding from\n"
            "  density-band curriculum ordering, or reviewing manually."
        )

    print(f"\nDone. JSONL file: '{output_path}'")






def main() -> None:
    parser = argparse.ArgumentParser(
        description="Convert a cleaned reddit_finals JSON → fine-tuning JSONL "
                    "(tagcol_density_v9 compatible)."
    )
    parser.add_argument(
        "input",
        help="Path to input .json or .jsonl dataset file",
    )
    parser.add_argument(
        "output",
        nargs="?",
        help="Path to output .jsonl file (default: <input_stem>_finetune.jsonl)",
    )
    parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="Suppress progress output",
    )
    args = parser.parse_args()

    if not os.path.isfile(args.input):
        print(f"Error: input file not found: '{args.input}'", file=sys.stderr)
        sys.exit(1)

    output_path = args.output
    if output_path is None:
        stem = os.path.splitext(args.input)[0]
        output_path = f"{stem}_finetune.jsonl"

    convert(args.input, output_path, verbose=not args.quiet)


if __name__ == "__main__":
    main()
