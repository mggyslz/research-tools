import re
import os
import json
import unicodedata
import tkinter as tk
from tkinter import filedialog


OUTPUT_FILE = "fixed.txt"
MIN_WORDS   = 4



def pick_files():
    root = tk.Tk()
    root.withdraw()
    root.attributes('-topmost', True)
    files = filedialog.askopenfilenames(
        title="Select comment files",
        filetypes=[
            ("Supported files", "*.txt *.json"),
            ("Text files", "*.txt"),
            ("JSON files", "*.json"),
            ("All files", "*.*")
        ]
    )
    root.destroy()
    return list(files)


def is_emoji(char):
    cp = ord(char)
    ranges = [
        (0x1F600, 0x1F64F), (0x1F300, 0x1F5FF), (0x1F680, 0x1F6FF),
        (0x1F700, 0x1F77F), (0x1F780, 0x1F7FF), (0x1F800, 0x1F8FF),
        (0x1F900, 0x1F9FF), (0x1FA00, 0x1FA6F), (0x1FA70, 0x1FAFF),
        (0x2600,  0x26FF),  (0x2700,  0x27BF),  (0xFE00,  0xFE0F),
        (0x1F1E0, 0x1F1FF), (0x200D,  0x200D),  (0x20E3,  0x20E3),
    ]
    return any(lo <= cp <= hi for lo, hi in ranges)


def keep_char(ch):
    if is_emoji(ch):
        return True
    cat = unicodedata.category(ch)
    return cat.startswith(('L', 'N', 'P', 'Z')) or ch in (' ', '\n', '\t')


def clean_text(text):
    cleaned = ''.join(ch for ch in text if keep_char(ch))
    cleaned = re.sub(r'\n{3,}', '\n\n', cleaned)
    cleaned = re.sub(r'[ \t]+', ' ', cleaned)
    return cleaned.strip()


def normalise(text):
    return re.sub(r'\s+', ' ', text.lower().strip())


def smart_split(raw):
    by_double = [b.strip() for b in re.split(r'\n{3,}', raw) if b.strip()]
    by_single = [b.strip() for b in re.split(r'\n{2,}', raw) if b.strip()]
    by_line   = [b.strip() for b in raw.splitlines() if b.strip()]
    return max(by_double, by_single, by_line, key=len)



def load_json(path):
    comments = []
    with open(path, encoding='utf-8') as f:
        data = json.load(f)

    if isinstance(data, list):
        for item in data:
            if isinstance(item, dict) and "text" in item:
                comments.append(item["text"])
    return comments


def load_comments(paths):
    all_blocks = []

    for path in paths:
        ext = os.path.splitext(path)[1].lower()

        if ext == ".json":
            blocks = load_json(path)
        else:
            with open(path, encoding='utf-8') as f:
                raw = f.read()
            blocks = smart_split(raw)

        print(f"    → {os.path.basename(path)}: {len(blocks)} comments detected")
        all_blocks.extend(blocks)

    return all_blocks


def process(comments):
    seen = set()
    kept = []
    removed_dup = 0
    removed_short = 0

    for comment in comments:
        text = clean_text(comment)
        if not text:
            continue

        word_count = len(text.split())
        if word_count < MIN_WORDS:
            removed_short += 1
            continue

        key = normalise(text)
        if key in seen:
            removed_dup += 1
            continue

        seen.add(key)
        kept.append(text)

    return kept, removed_dup, removed_short


def save(comments, path):
    with open(path, 'w', encoding='utf-8') as f:
        f.write('\n\n'.join(comments))
    print(f"  Saved → {path}")



if __name__ == '__main__':
    print(f"\n{'─'*50}")
    print("  Select your .txt or .json comment files...")
    print(f"{'─'*50}")

    input_files = pick_files()

    if not input_files:
        print("  No files selected. Exiting.")
        exit()

    print(f"\n  Files selected ({len(input_files)}):")
    for f in input_files:
        print(f"    • {os.path.basename(f)}")

    print(f"\n  Output : {OUTPUT_FILE}")
    print(f"  Min words required : {MIN_WORDS}")
    print(f"{'─'*50}")

    raw_comments = load_comments(input_files)
    print(f"\n  Loaded   : {len(raw_comments)} comments total")

    kept, n_dup, n_short = process(raw_comments)

    print(f"  Removed (duplicates) : {n_dup}")
    print(f"  Removed (too short)  : {n_short}")
    print(f"  Kept                 : {len(kept)} comments")
    print(f"{'─'*50}")

    save(kept, OUTPUT_FILE)
    print(f"{'─'*50}\n  Done!\n")
    input("  Press Enter to close...")