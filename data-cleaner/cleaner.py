import tkinter as tk
from tkinter import filedialog
import re


MIN_WORDS = 7   
OUTPUT_FILE = "fixed.txt"


def clean_text(text):
    text = re.sub(r"http\S+|www\S+|https\S+", "", text)
    text = re.sub(r"@\w+|#\w+", "", text)
    text = re.sub(r"\s+", " ", text).strip()

    return text

def is_valid(text):
    
    word_count = len(text.split())

    
    if word_count < MIN_WORDS:
        return False

    
    if len(set(text)) < 3:
        return False

    return True


root = tk.Tk()
root.withdraw()


file_paths = filedialog.askopenfilenames(
    title="Select TXT files",
    filetypes=[("Text Files", "*.txt")]
)

all_lines = []


for file_path in file_paths:
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            line = clean_text(line)

            if line and is_valid(line):
                all_lines.append(line)


seen = set()
unique_lines = []
for line in all_lines:
    if line not in seen:
        seen.add(line)
        unique_lines.append(line)


formatted_text = "\n \n".join(unique_lines)


with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    f.write(formatted_text)

print(f"✅ Done. File saved as: {OUTPUT_FILE}")
print(f"📊 Final dataset size: {len(unique_lines)} samples")