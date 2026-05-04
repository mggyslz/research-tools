import re
import json
import time
import unicodedata
import tempfile
import requests
from flask import Flask, request, jsonify, send_file, render_template
from flask_cors import CORS
from lingua import Language, LanguageDetectorBuilder
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

app = Flask(__name__)
CORS(app)


detector = LanguageDetectorBuilder.from_languages(
    Language.TAGALOG, Language.ENGLISH
).with_minimum_relative_distance(0.1).build()


TAGALOG_PARTICLES = {
    'ang','ng','sa','ay','mga','ko','mo','siya','kami','kayo','sila',
    'namin','natin','nila','niya','niyo','ako','ikaw','ito','iyon',
    'kaya','pero','para','kung','dahil','kapag','nang','naman','muna',
    'ulit','pala','eh','kasi','daw','kahit','nga','po','opo','ho',
    'hindi','wala','meron','ano','sino','saan','paano','bakit','tapos',
    'yun','yung','nung','pang','diba','di','wag','huwag','sige','lang',
    'din','rin','noh','raw','ba','grabe','sobra','talaga','siguro',
    'syempre','siyempre','tol','beh','bes','kuya','ate','lodi','char',
    'charot','gets','nako','naku','sus','uy','hoy','hay','baka','lagi',
    'ngayon','kahapon','bukas','mamaya','kanina','dati','lahat','puro',
    'sarili','parang','gusto','ayaw','kailangan','dapat','pwede','puwede',
    'salamat','pasensya','ingat','nalang','medyo','konti','marami','super',
    'ewan','hala','naman','talaga','dito','doon','diyan','tayo','atin',
    'ganon','ganito','ganyan','sana','luh','leh','weh','tayo','natin',
    'pilipinas','pilipino','filipino','filipina','pinoy','pinay',
}

URL_RE = re.compile(r'https?://\S+|www\.\S+')



def build_driver() -> webdriver.Chrome:
    opts = Options()
    opts.add_argument('--headless')
    opts.add_argument('--no-sandbox')
    opts.add_argument('--disable-dev-shm-usage')
    opts.add_argument('--disable-gpu')
    opts.add_argument('--disable-blink-features=AutomationControlled')
    opts.add_experimental_option('excludeSwitches', ['enable-automation'])
    opts.add_experimental_option('useAutomationExtension', False)
    opts.add_argument(
        '--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
        'AppleWebKit/537.36 (KHTML, like Gecko) '
        'Chrome/120.0.0.0 Safari/537.36'
    )
    opts.add_argument('--log-level=3')
    driver = webdriver.Chrome(options=opts)
    driver.execute_script(
        "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
    )
    return driver




def parse_facebook_urls(raw: str) -> tuple[list[str], list[str]]:
    """
    Accepts newline/comma-separated Facebook URLs.
    Returns (valid_urls, invalid_lines).
    """
    lines = re.split(r'[\n,]+', raw.strip())
    valid, invalid = [], []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if re.search(r'facebook\.com/', line, re.IGNORECASE):
            valid.append(line)
        else:
            invalid.append(line)
    return valid, invalid




MAX_LOAD_MORE  = 8
SCROLL_ROUNDS  = 5
SCROLL_PAUSE   = 2.0
LOAD_MORE_PAUSE = 2.0


def _click_load_more(driver, xpath: str, rounds: int):
    for _ in range(rounds):
        try:
            btns = driver.find_elements(By.XPATH, xpath)
            if not btns:
                break
            for btn in btns:
                try:
                    driver.execute_script('arguments[0].click();', btn)
                    time.sleep(LOAD_MORE_PAUSE)
                except Exception:
                    pass
        except Exception:
            break


def scrape_single_url(driver, url: str, seen: set, limit: int) -> list[str]:
    results = []

    driver.get(url)
    time.sleep(5)

    
    _click_load_more(driver, "//span[contains(text(),'View more comments')]", MAX_LOAD_MORE)
    
    _click_load_more(driver, "//span[contains(text(),'View more replies')]", MAX_LOAD_MORE)
    
    for _ in range(SCROLL_ROUNDS):
        driver.execute_script('window.scrollTo(0, document.body.scrollHeight);')
        time.sleep(SCROLL_PAUSE)

    elements = driver.find_elements(By.CSS_SELECTOR, "div[dir='auto']")
    for el in elements:
        if limit and len(results) >= limit:
            break
        raw = el.text.strip()
        if not raw:
            continue
        cleaned = clean_comment(raw)
        if cleaned:
            key = cleaned.lower()
            if key not in seen:
                seen.add(key)
                results.append(cleaned)

    return results


def scrape_facebook(urls: list[str], limit: int) -> tuple[list[str], int]:
    driver = build_driver()
    results = []
    seen    = set()
    total_raw = 0

    try:
        for url in urls:
            page_results = scrape_single_url(driver, url, seen, limit)
            results.extend(page_results)
            total_raw += len(page_results)
            if limit and len(results) >= limit:
                results = results[:limit]
                break
            time.sleep(1)
    finally:
        driver.quit()

    return results, total_raw




def clean_comment(text: str) -> str:
    
    text = URL_RE.sub('', text)
    
    text = re.sub(r'\r\n|\r|\n', ' ', text)
    
    text = re.sub(r'\s{2,}', ' ', text)
    text = text.strip()
    
    text = ''.join(
        c for c in text
        if unicodedata.category(c)[0] != 'C' or c == '\t'
    )
    
    if not re.search(r'[a-zA-Z\u0100-\uFFFF]', text):
        return ''
    
    skip_patterns = [
        r'^(like|reply|share|follow|comment|reactions?|view|load)$',
        r'^\d+[hmd]$',          
        r'^see (more|less)$',
    ]
    lower = text.lower().strip()
    for pat in skip_patterns:
        if re.match(pat, lower):
            return ''
    return text.strip()




def has_tagalog_markers(text: str) -> bool:
    tokens = re.findall(r'\b\w+\b', text.lower())
    return sum(1 for t in tokens if t in TAGALOG_PARTICLES) >= 1


def is_taglish(text: str) -> bool:
    tokens = re.findall(r'\b\w+\b', text)
    if len(tokens) < 3:
        return False
    lower_tokens = [t.lower() for t in tokens]
    tagalog_hits = sum(1 for t in lower_tokens if t in TAGALOG_PARTICLES)
    if tagalog_hits == 0:
        return False
    detected = detector.detect_language_of(text)
    if detected == Language.ENGLISH and tagalog_hits >= 1:
        return True
    if detected == Language.TAGALOG:
        english_hits = sum(
            1 for t in lower_tokens
            if t not in TAGALOG_PARTICLES
            and re.match(r'^[a-z]+$', t)
            and len(t) > 2
        )
        if english_hits >= 1:
            return True
    return False


def classify_comment(text: str) -> str | None:
    if not text or len(text.strip()) < 3:
        return None
    stripped = re.sub(r'[\d\s\W]+', '', text)
    if len(stripped) < 2:
        return None
    if is_taglish(text):
        return 'taglish'
    if has_tagalog_markers(text):
        return 'tagalog'
    detected = detector.detect_language_of(text)
    if detected == Language.ENGLISH:
        return 'english'
    if detected == Language.TAGALOG:
        return 'tagalog'
    return None




@app.route('/')
def index():
    return render_template('fb_index.html')


@app.route('/api/scrape', methods=['POST'])
def scrape():
    data  = request.get_json(force=True)
    raw   = (data.get('urls') or '').strip()
    limit = int(data.get('limit') or 0)

    if not raw:
        return jsonify({'error': 'No URL(s) provided.'}), 400

    valid_urls, invalid = parse_facebook_urls(raw)

    if not valid_urls:
        return jsonify({
            'error': 'No valid Facebook URLs found. '
                     'Each URL must contain facebook.com/'
        }), 400

    try:
        raw_comments, total_scraped = scrape_facebook(valid_urls, limit)

        classified = []
        for text in raw_comments:
            lang = classify_comment(text)
            if lang:
                classified.append({'text': text, 'lang': lang})

        counts = {'taglish': 0, 'tagalog': 0, 'english': 0}
        for c in classified:
            counts[c['lang']] = counts.get(c['lang'], 0) + 1

        return jsonify({
            'comments':      classified,
            'total_scraped': total_scraped,
            'total_kept':    len(classified),
            'counts':        counts,
            'source_type':   'facebook',
            'source':        f'{len(valid_urls)} URL(s) scraped',
            'urls_scraped':  valid_urls,
            'urls_skipped':  invalid,
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/download', methods=['POST'])
def download():
    data     = request.get_json(force=True)
    comments = data.get('comments', [])
    if not comments:
        return jsonify({'error': 'No comments to download.'}), 400

    lines   = [c.get('text', '').strip() for c in comments if c.get('text', '').strip()]
    content = '\n'.join(lines)

    tmp = tempfile.NamedTemporaryFile(
        mode='w', suffix='.txt', delete=False, encoding='utf-8'
    )
    tmp.write(content)
    tmp.close()

    return send_file(
        tmp.name,
        as_attachment=True,
        download_name='tagcol_facebook.txt',
        mimetype='text/plain; charset=utf-8'
    )


if __name__ == '__main__':
    app.run(debug=True, port=5002)
