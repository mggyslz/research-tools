from selenium import webdriver
from selenium.webdriver.common.by import By
import time, json, re


URLS = [
    "https://www.facebook.com/gmanews/posts/pfbid02wt1fEmPPgGNbNi82KqHBPuPSG17RyQMS3VG4cejFZZBLykBv8P4akkMFyhVbCRyfl",
]

MAX_LOAD_MORE = 15
SCROLL_ROUNDS = 10



def clean_text(text):
    text = re.sub(r"http\S+", "", text)
    text = re.sub(r"[^\w\s.,!?]", "", text)
    text = text.strip().lower()
    return text

def is_valid(text):
    if len(text.split()) < 3:
        return False
    if text.isdigit():
        return False
    if "reply" in text.lower():
        return False
    return True


options = webdriver.ChromeOptions()
options.add_argument("--log-level=3")
driver = webdriver.Chrome(options=options)

all_comments = set()

for url in URLS:
    print(f"Scraping: {url}")
    driver.get(url)
    time.sleep(5)

    
    for _ in range(MAX_LOAD_MORE):
        try:
            buttons = driver.find_elements(By.XPATH, "//span[contains(text(),'View more comments')]")
            for btn in buttons:
                driver.execute_script("arguments[0].click();", btn)
                time.sleep(2)
        except:
            break

    
    for _ in range(MAX_LOAD_MORE):
        try:
            replies = driver.find_elements(By.XPATH, "//span[contains(text(),'View more replies')]")
            for r in replies:
                driver.execute_script("arguments[0].click();", r)
                time.sleep(2)
        except:
            break

    
    for _ in range(SCROLL_ROUNDS):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)

    
    elements = driver.find_elements(By.CSS_SELECTOR, "div[dir='auto']")

    for el in elements:
        raw = el.text.strip()
        text = clean_text(raw)

        if is_valid(text):
            all_comments.add(text)

driver.quit()


dataset = [{"text": c} for c in all_comments]

with open("fb_dataset.json", "w", encoding="utf-8") as f:
    json.dump(dataset, f, ensure_ascii=False, indent=2)

print(f"\nTotal unique comments collected: {len(dataset)}")