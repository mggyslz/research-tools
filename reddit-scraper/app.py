import re
import json
import time
import unicodedata
import tempfile
import requests
from flask import Flask, request, jsonify, send_file, render_template
from flask_cors import CORS
from lingua import Language, LanguageDetectorBuilder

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

URL_RE    = re.compile(r'https?://\S+|www\.\S+')
HEADERS   = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                  'AppleWebKit/537.36 (KHTML, like Gecko) '
                  'Chrome/120.0.0.0 Safari/537.36'
}



def parse_reddit_url(url: str) -> dict:
    """
    Returns {'type': 'post', 'url': ...} or {'type': 'subreddit', 'sub': ...}
    or {'type': 'invalid'}
    """
    url = url.strip().rstrip('/')

    
    post_match = re.search(
        r'reddit\.com/r/[\w]+/comments/[\w]+', url, re.IGNORECASE
    )
    if post_match:
        base = 'https://www.' + post_match.group(0).replace('https://www.','').replace('http://www.','').replace('https://','').replace('http://','')
        if not base.startswith('https://'):
            base = 'https://' + base.lstrip('/')
        return {'type': 'post', 'url': base}

    
    sub_match = re.search(r'r/([\w]+)', url, re.IGNORECASE)
    if sub_match:
        return {'type': 'subreddit', 'sub': sub_match.group(1)}

    return {'type': 'invalid'}




def fetch_json(url: str) -> dict | list | None:
    try:
        r = requests.get(url, headers=HEADERS, timeout=15)
        r.raise_for_status()
        return r.json()
    except Exception:
        return None


def extract_comments_from_listing(data, results: list, seen: set, limit: int):
    """Recursively walk Reddit JSON listing and extract comment bodies."""
    if limit and len(results) >= limit:
        return

    if isinstance(data, list):
        for item in data:
            extract_comments_from_listing(item, results, seen, limit)
            if limit and len(results) >= limit:
                return

    elif isinstance(data, dict):
        kind = data.get('kind')
        d    = data.get('data', {})

        if kind == 'Listing':
            for child in d.get('children', []):
                extract_comments_from_listing(child, results, seen, limit)
                if limit and len(results) >= limit:
                    return

        elif kind == 't1':  
            body = d.get('body', '').strip()
            if body and body != '[deleted]' and body != '[removed]':
                cleaned = clean_comment(body)
                if cleaned:
                    key = cleaned.lower()
                    if key not in seen:
                        seen.add(key)
                        results.append(cleaned)

            
            replies = d.get('replies')
            if replies and isinstance(replies, dict):
                extract_comments_from_listing(replies, results, seen, limit)

        elif kind == 'more':
            pass  


def scrape_post(url: str, limit: int) -> tuple[list, int]:
    json_url = url.rstrip('/') + '.json?limit=500'
    data = fetch_json(json_url)
    if not data:
        raise ValueError('Could not fetch post. It may be private or deleted.')

    results = []
    seen    = set()
    
    if isinstance(data, list) and len(data) >= 2:
        extract_comments_from_listing(data[1], results, seen, limit)
    return results, len(results)


def scrape_subreddit(sub: str, limit: int) -> tuple[list, int]:
    results   = []
    seen      = set()
    after     = None
    total_raw = 0

    while True:
        url = f'https://www.reddit.com/r/{sub}/top.json?limit=100&t=all'
        if after:
            url += f'&after={after}'

        data = fetch_json(url)
        if not data or not isinstance(data, dict):
            break

        posts = data.get('data', {}).get('children', [])
        if not posts:
            break

        for post in posts:
            pd = post.get('data', {})
            
            title = pd.get('title', '').strip()
            self_text = pd.get('selftext', '').strip()
            for txt in [title, self_text]:
                if txt and txt not in ('[deleted]', '[removed]'):
                    cleaned = clean_comment(txt)
                    if cleaned:
                        key = cleaned.lower()
                        if key not in seen:
                            seen.add(key)
                            results.append(cleaned)
                            total_raw += 1

            
            post_url = f"https://www.reddit.com{pd.get('permalink', '')}"
            if post_url and post_url != 'https://www.reddit.com':
                try:
                    post_comments, _ = scrape_post(post_url, 0)
                    for c in post_comments:
                        key = c.lower()
                        if key not in seen:
                            seen.add(key)
                            results.append(c)
                            total_raw += 1
                    time.sleep(0.5)  
                except Exception:
                    pass

            if limit and len(results) >= limit:
                return results[:limit], total_raw

        after = data.get('data', {}).get('after')
        if not after:
            break
        time.sleep(0.5)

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
    return text.strip()




def has_tagalog_markers(text: str) -> bool:
    tokens = re.findall(r"\b\w+\b", text.lower())
    return sum(1 for t in tokens if t in TAGALOG_PARTICLES) >= 1


def is_taglish(text: str) -> bool:
    tokens = re.findall(r"\b\w+\b", text)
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
        detected = detector.detect_language_of(text)
        return 'tagalog' if detected == Language.TAGALOG else 'tagalog'
    detected = detector.detect_language_of(text)
    if detected == Language.ENGLISH:
        return 'english'
    if detected == Language.TAGALOG:
        return 'tagalog'
    return None




@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/scrape', methods=['POST'])
def scrape():
    data  = request.get_json(force=True)
    url   = (data.get('url') or '').strip()
    limit = int(data.get('limit') or 0)

    if not url:
        return jsonify({'error': 'No URL provided.'}), 400

    parsed = parse_reddit_url(url)
    if parsed['type'] == 'invalid':
        return jsonify({'error': 'Invalid Reddit URL. Use a post URL or subreddit URL (e.g. reddit.com/r/Philippines).'}), 400

    try:
        if parsed['type'] == 'post':
            raw_comments, total_scraped = scrape_post(parsed['url'], limit)
        else:
            raw_comments, total_scraped = scrape_subreddit(parsed['sub'], limit)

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
            'source_type':   parsed['type'],
            'source':        parsed.get('url') or f"r/{parsed.get('sub')}",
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
        download_name='tagcol_reddit.txt',
        mimetype='text/plain; charset=utf-8'
    )


if __name__ == '__main__':
    app.run(debug=True, port=5001)
