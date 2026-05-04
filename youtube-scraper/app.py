import os
import re
import json
import unicodedata
from flask import Flask, request, jsonify, send_file, render_template
from flask_cors import CORS
from youtube_comment_downloader import YoutubeCommentDownloader, SORT_BY_POPULAR as SORT_BY_TOP
from lingua import Language, LanguageDetectorBuilder
import tempfile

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
}

EMOJI_RE = re.compile(
    '[\U0001F600-\U0001F64F'
    '\U0001F300-\U0001F5FF'
    '\U0001F680-\U0001F9FF'
    '\U0001FA00-\U0001FA6F'
    '\U0001FA70-\U0001FAFF'
    '\U00002702-\U000027B0'
    '\U000024C2-\U0001F251'
    '\u200d\ufe0f]+',
    flags=re.UNICODE
)

URL_RE    = re.compile(r'https?://\S+|www\.\S+')
REPEAT_RE = re.compile(r'(.)\1{4,}')  



def extract_video_id(url: str) -> str | None:
    patterns = [
        r'(?:v=|youtu\.be/|embed/|shorts/)([A-Za-z0-9_-]{11})',
    ]
    for p in patterns:
        m = re.search(p, url)
        if m:
            return m.group(1)
    return None


def clean_comment(text: str) -> str:
    """Clean comment while preserving original Taglish text."""
    
    text = URL_RE.sub('', text)
    
    text = re.sub(r'\r\n|\r|\n', ' ', text)
    text = re.sub(r'\s{2,}', ' ', text)
    
    text = text.strip()
    
    text = ''.join(c for c in text if unicodedata.category(c)[0] != 'C' or c in ('\t',))
    text = text.strip()
    return text


def has_tagalog_markers(text: str) -> bool:
    """Fast heuristic: does this text contain Tagalog particles?"""
    tokens = re.findall(r"\b\w+\b", text.lower())
    tagalog_hits = sum(1 for t in tokens if t in TAGALOG_PARTICLES)
    return tagalog_hits >= 1


def is_taglish(text: str) -> bool:
    """
    Taglish = mix of Tagalog + English.
    Strategy: split into ~3 word chunks; if both Tagalog and English
    are detected across chunks, it's Taglish.
    """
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
            if t not in TAGALOG_PARTICLES and re.match(r'^[a-z]+$', t) and len(t) > 2
        )
        if english_hits >= 1:
            return True
    return False


def classify_comment(text: str) -> str | None:
    """
    Returns 'tagalog', 'english', 'taglish', or None (filter out).
    Priority: Taglish check first, then Lingua for pure lang.
    """
    if not text or len(text.strip()) < 3:
        return None

    
    stripped = EMOJI_RE.sub('', text).strip()
    stripped = re.sub(r'[\d\s\W]+', '', stripped)
    if len(stripped) < 2:
        return None

    
    if is_taglish(text):
        return 'taglish'

    
    if has_tagalog_markers(text):
        detected = detector.detect_language_of(text)
        if detected == Language.TAGALOG:
            return 'tagalog'
        
        return 'tagalog'

    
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
    data    = request.get_json(force=True)
    url     = (data.get('url') or '').strip()
    limit   = int(data.get('limit') or 0)  

    if not url:
        return jsonify({'error': 'No URL provided.'}), 400

    video_id = extract_video_id(url)
    if not video_id:
        return jsonify({'error': 'Invalid YouTube URL. Could not extract video ID.'}), 400

    try:
        downloader = YoutubeCommentDownloader()
        gen = downloader.get_comments_from_url(
            f'https://www.youtube.com/watch?v={video_id}',
            sort_by=SORT_BY_TOP
        )

        comments_raw  = []
        seen          = set()
        total_scraped = 0
        total_kept    = 0

        for comment in gen:
            total_scraped += 1
            text = comment.get('text', '')
            if not text:
                continue

            cleaned = clean_comment(text)
            if not cleaned:
                continue

            
            key = cleaned.lower()
            if key in seen:
                continue
            seen.add(key)

            lang = classify_comment(cleaned)
            if lang is None:
                continue

            comments_raw.append({'text': cleaned, 'lang': lang})
            total_kept += 1

            if limit and total_kept >= limit:
                break

        return jsonify({
            'comments':      comments_raw,
            'total_scraped': total_scraped,
            'total_kept':    total_kept,
        })

    except Exception as e:
        return jsonify({'error': f'Scraping failed: {str(e)}'}), 500


@app.route('/api/download', methods=['POST'])
def download():
    data     = request.get_json(force=True)
    comments = data.get('comments', [])

    if not comments:
        return jsonify({'error': 'No comments to download.'}), 400

    
    lines = []
    for c in comments:
        text = c.get('text', '').strip()
        if text:
            lines.append(text)

    content = '\n'.join(lines)

    tmp = tempfile.NamedTemporaryFile(
        mode='w', suffix='.txt', delete=False, encoding='utf-8'
    )
    tmp.write(content)
    tmp.close()

    return send_file(
        tmp.name,
        as_attachment=True,
        download_name='tagcol_comments.txt',
        mimetype='text/plain; charset=utf-8'
    )


if __name__ == '__main__':
    app.run(debug=True, port=5000)