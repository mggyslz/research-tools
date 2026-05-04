import re


INPUT_FILE  = "youtube.txt"          
OUTPUT_FILE = "youtube_cleaned.txt"  

def clean_text(text):
        
    text = re.sub(r'^\d{1,2}:\d{2}(?::\d{2})?\s*[-–]?\s*', '', text)
    text = re.sub(r'\b\d{1,2}:\d{2}(?::\d{2})?\b', '', text)
    text = re.sub(r'\*(?!\w)', '', text)   
    text = re.sub(r'(?<!\w)\*', '', text)  
    text = re.sub(r'\*{2,}', '', text)
    text = re.sub(r'https?://\S+', '', text)
    text = re.sub(r'www\.\S+', '', text)
    text = text.replace('&gt;', '').replace('&lt;', '').replace('&amp;', '&').replace('&nbsp;', ' ')
    text = re.sub(r'[ \t]+', ' ', text)
    text = text.strip()
    return text

def is_valid(text):
    
    if 'I am a bot' in text:
        return False
    
    if re.match(r'^[^\w\u00C0-\u024F\u4e00-\u9fff\uAC00-\uD7AF\U0001F000-\U0001FFFF]+$', text):
        return False
    
    if len(text) < 10:
        return False
    return True

def main():
    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        raw_lines = f.readlines()

    cleaned = []
    skipped = 0

    for line in raw_lines:
        text = line.strip()
        if not text:
            continue
        text = clean_text(text)
        if not is_valid(text):
            skipped += 1
            continue
        cleaned.append(text)

    
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write('\n\n'.join(cleaned))

    print(f"Input lines (non-empty) : {sum(1 for l in raw_lines if l.strip())}")
    print(f"Cleaned entries saved   : {len(cleaned)}")
    print(f"Skipped (too short/invalid): {skipped}")
    print(f"Output file             : {OUTPUT_FILE}")
    print()
    print("=== Preview (first 5 entries) ===")
    for entry in cleaned[:5]:
        print(entry)
        print()

if __name__ == "__main__":
    main()
