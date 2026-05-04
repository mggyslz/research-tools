import re

INPUT_FILE  = "reddit.txt"          
OUTPUT_FILE = "reddit_cleaned.txt"  

def clean_text(text):    
    text = re.sub(r'\*{1,3}', '', text)
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
    text = re.sub(r'https?://\S+', '', text)
    text = re.sub(r'www\.\S+', '', text)    
    text = text.replace('&gt;', '').replace('&lt;', '').replace('&amp;', '&').replace('&nbsp;', ' ')
    text = re.sub(r'\bu/\w+', '', text)
    text = re.sub(r'\br/\w+', '', text)
    text = re.sub(r'\\([^\w\s])', r'\1', text)
    text = re.sub(r' _([^_]+)_ ', r' \1 ', text)
    text = re.sub(r'[ \t]+', ' ', text)
    text = text.strip()
    return text
def is_valid(text):
    
    if 'I am a bot' in text:
        return False
    if 'moderators of this subreddit' in text:
        return False
    if 'message/compose' in text:
        return False
    if 'Reddit Content Policy' in text:
        return False
    if 'appeal a ban' in text:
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
    print(f"Skipped (bot/invalid)   : {skipped}")
    print(f"Output file             : {OUTPUT_FILE}")
    print()
    print("=== Preview (first 3 entries) ===")
    for entry in cleaned[:3]:
        print(entry)
        print()
if __name__ == "__main__":
    main()
