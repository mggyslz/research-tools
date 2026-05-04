import spacy
import tkinter as tk
from tkinter import filedialog
import os


nlp = spacy.load("en_core_web_sm")

def anonymize_names(text):
    doc = nlp(text)
    replacements = []
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            replacements.append((ent.start_char, ent.end_char, ent.text))
    
    for start, end, name in sorted(replacements, key=lambda x: x[0], reverse=True):
        text = text[:start] + "[PERSON]" + text[end:]
    
    return text

def pick_file():
    root = tk.Tk()
    root.withdraw()  
    file_path = filedialog.askopenfilename(
        title="Select your text file",
        filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
    )
    return file_path

def process_file(input_path):
    
    base, ext = os.path.splitext(input_path)
    output_path = f"{base}_anonymized{ext}"

    with open(input_path, "r", encoding="utf-8") as f:
        content = f.read()

    blocks = content.split("\n\n")

    anonymized_blocks = []
    total = len(blocks)
    for i, block in enumerate(blocks):
        anonymized_blocks.append(anonymize_names(block))
        print(f"Processing... {i+1}/{total} blocks", end="\r")

    output = "\n\n".join(anonymized_blocks)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(output)

    print(f"\nDone! Anonymized file saved to:\n{output_path}")


print("Opening file picker...")
input_path = pick_file()

if input_path:
    print(f"Selected: {input_path}")
    process_file(input_path)
else:
    print("No file selected. Exiting.")