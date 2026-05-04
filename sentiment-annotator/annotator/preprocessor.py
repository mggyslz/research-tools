"""
==========================
Text normalisation, emoji extraction, and Tagalog morphological root stripping.

Changes vs previous version
-----------------------------
  - strip_tagalog_affixes() extended:
      • Added -um- and -in- INFIX detection (insert after first consonant)
      • Extended reduplication handling (CV-reduplication, full-syllable)
      • Added iterative stripping: try stripping prefix → then suffix → then
        try stripping suffix first → then prefix (catches nag+root+an forms)
      • Guard against over-stripping to < 3 chars
  - detect_negation_scope() improved:
      • Scope now RESETS at clause-boundary tokens (pero, at, kundi, dahil,
        kapag, kung, habang, saka, tapos, hanggang) — avoids over-negation
        across clause boundaries
      • Scope also resets at sentence punctuation (.,!?;)
  - tokenize_for_sentiment() improved:
      • Preserves hyphenated words as single tokens (nag-enjoy, na-promote)
      • Handles apostrophe contractions properly
  - expand_tokens() now deduplicated using an insertion-ordered set
"""

import re
from annotator.lexicons import (
    EMOJI_PATTERN, ELONGATION_RE, EMOJI_SENTIMENT,
    TAGALOG_PREFIXES, TAGALOG_SUFFIXES,
    TAGALOG_POSITIVE, TAGALOG_NEGATIVE, NEUTRAL_FUNCTION_WORDS,
)

# ── CLAUSE BOUNDARY TOKENS ────────────────────────────────────────────────────
# Negation scope resets when one of these is encountered.
_CLAUSE_BOUNDARIES = {
    'pero', 'at', 'kundi', 'dahil', 'kasi', 'kapag', 'kung', 'habang',
    'saka', 'tapos', 'hanggang', 'kahit', 'bagama\'t', 'bagkus',
    'however', 'but', 'because', 'although', 'though', 'while', 'since',
    'yet', 'still', 'nevertheless', 'nonetheless',
}

# ── EMOJI UTILITIES ───────────────────────────────────────────────────────────

def extract_emojis(text: str) -> list[str]:
    return EMOJI_PATTERN.findall(text)


def emoji_sentiment_signal(text: str) -> tuple[float, int]:
    found = extract_emojis(text)
    count = len(found)
    if count == 0:
        return 0.0, 0

    total = 0.0
    scored = 0
    for ch in found:
        if ch in EMOJI_SENTIMENT:
            total += EMOJI_SENTIMENT[ch]
            scored += 1
        else:
            for cp in ch:
                if cp in EMOJI_SENTIMENT:
                    total += EMOJI_SENTIMENT[cp]
                    scored += 1
                    break

    score = (total / scored) if scored > 0 else 0.0
    return round(score, 4), count


# ── ELONGATION ────────────────────────────────────────────────────────────────

def normalize_elongation(token: str) -> str:
    if not ELONGATION_RE.search(token):
        return token
    return ELONGATION_RE.sub(r'\1\1', token)


# ── TAGALOG MORPHOLOGICAL STRIPPER ────────────────────────────────────────────

_VOWELS = set('aeiouAEIOU')
_CONSONANTS = set('bcdfghjklmnpqrstvwxyzBCDFGHJKLMNPQRSTVWXYZ')


def _strip_infix(token: str) -> str:
    """
    Handle Tagalog infixes -um- and -in-.

    Filipino infixes are inserted after the first consonant of the root:
      sulat  → s-um-ulat  → sumulat
      bilhin → b-in-ilhin → (already conjugated, root: bili)

    Strategy: if the token starts with a consonant followed by 'um' or 'in'
    (and the remainder is ≥ 3 chars), return consonant + remainder[2:].

    Example: 'tumawa' → first char 't', next two 'um', root = 'tawa' ✓
             'sumulat' → 's' + 'um' + 'ulat' → 'sulat' ✓
             'bumibili' → 'b' + 'um' + 'ibili' → 'ibili' → further strip → 'bili' ✓
    """
    if len(token) < 4:
        return token

    first = token[0]
    if first not in _CONSONANTS:
        return token  # vowel-initial roots don't use infixation this way

    rest = token[1:]
    for infix in ('um', 'in'):
        if rest.startswith(infix) and len(rest) - len(infix) >= 2:
            candidate = first + rest[len(infix):]
            # ONLY return the infix result if it's a known sentiment root.
            # Returning a non-lexicon infix candidate causes false strips on
            # words like 'hindi' (h + in + di → 'hdi') which are not roots.
            if candidate in TAGALOG_POSITIVE or candidate in TAGALOG_NEGATIVE:
                return candidate

    return token


def strip_tagalog_affixes(token: str) -> str:
    """
    Attempt to surface the sentiment root of a Tagalog affixed form.

    Strategy (in order):
      0. Infix detection (-um-, -in-)
      1. Prefix stripping (longest-first from TAGALOG_PREFIXES)
      2. Reduplication stripping (CV-reduplication and 2-char syllable repeat)
      3. Suffix stripping (from TAGALOG_SUFFIXES)
      4. If still no lexicon hit, try suffix-first then prefix (catches nag+root+an)
      5. Return shortest candidate ≥ 3 chars that is in a lexicon,
         or the shortest candidate overall if none match.

    Only called when the original token is NOT already in a lexicon.
    """
    if len(token) < 4:
        return token

    # ── Step 0: infix detection ──────────────────────────────────────────────
    infix_result = _strip_infix(token)
    if infix_result != token:
        # If the infix-stripped form is in a lexicon, return immediately
        if infix_result in TAGALOG_POSITIVE or infix_result in TAGALOG_NEGATIVE:
            return infix_result
        # Otherwise keep it as an intermediate and continue stripping
        token_for_prefix = infix_result
    else:
        token_for_prefix = token

    # ── Step 1: strip prefix ─────────────────────────────────────────────────
    after_prefix = token_for_prefix
    for prefix in TAGALOG_PREFIXES:
        if token_for_prefix.startswith(prefix) and len(token_for_prefix) - len(prefix) >= 3:
            after_prefix = token_for_prefix[len(prefix):]
            break

    # ── Step 2: reduplication stripping ──────────────────────────────────────
    # Form A: first 2 chars repeated immediately (e.g. nakakainis → ka+kainis → inis)
    candidate = after_prefix
    if len(candidate) >= 4 and candidate[:2] == candidate[2:4]:
        candidate = candidate[2:]

    # Form B: CV-reduplication — first consonant + vowel repeated
    # e.g. magandang → ga+ga+ndang — after prefix strip 'mag' → 'andang'
    # this is less common after prefix strip; handle the 'ka' case specifically
    if candidate.startswith('ka') and len(candidate) > 4:
        inner = candidate[2:]
        if inner in TAGALOG_POSITIVE or inner in TAGALOG_NEGATIVE:
            return inner
        candidate = inner  # continue with inner for suffix stripping

    # ── Step 3: strip suffix ─────────────────────────────────────────────────
    after_suffix = candidate
    for suffix in TAGALOG_SUFFIXES:
        if candidate.endswith(suffix) and len(candidate) - len(suffix) >= 3:
            after_suffix = candidate[:-len(suffix)]
            break

    # ── Collect candidates and pick best ────────────────────────────────────
    candidates = []
    for c in (after_prefix, candidate, after_suffix):
        if len(c) >= 3:
            candidates.append(c)

    # Prefer a lexicon hit
    for c in candidates:
        if c in TAGALOG_POSITIVE or c in TAGALOG_NEGATIVE:
            return c

    # ── Step 4: suffix-first then prefix (for nag+root+an forms) ─────────────
    after_suf_first = token
    for suffix in TAGALOG_SUFFIXES:
        if token.endswith(suffix) and len(token) - len(suffix) >= 3:
            after_suf_first = token[:-len(suffix)]
            break
    if after_suf_first != token:
        for prefix in TAGALOG_PREFIXES:
            if after_suf_first.startswith(prefix) and len(after_suf_first) - len(prefix) >= 3:
                root = after_suf_first[len(prefix):]
                if root in TAGALOG_POSITIVE or root in TAGALOG_NEGATIVE:
                    return root
                if len(root) >= 3:
                    candidates.append(root)
                break

    # Return shortest candidate (most stripped) that is still ≥ 3 chars
    if candidates:
        return min(candidates, key=len)

    return token


# ── TEXT CLEANING ─────────────────────────────────────────────────────────────

def clean_text(text: str) -> str:
    text = re.sub(r'https?://\S+|www\.\S+', ' ', text)
    text = re.sub(r'[@#]', '', text)
    # Remove anonymisation placeholders ('[PERSON]', '[ORG]', etc.) so they
    # don't form accidental bigrams with adjacent sentiment words or inflate
    # token counts.
    text = re.sub(r'\[[A-Z][A-Z0-9_]*\]', ' ', text)
    return text


def tokenize_for_sentiment(text: str) -> list[str]:
    """
    Produce a cleaned, lowercased list of word tokens suitable for
    lexicon look-up.

    Changes vs original:
      - Hyphenated words (nag-enjoy, na-promote, glow-up) are kept intact
        as single tokens so they match lexicon bigrams and hyphenated entries.
      - Apostrophe contractions preserved (don't → don't, not don t).
      - Emoji stripped before splitting.
      - Clause-boundary tokens (pero, at, kundi, etc.) are preserved in
        the token list even though they are neutral function words, so that
        detect_negation_scope() can reset scope at clause boundaries.
        They do not score in the lexicon because they're not in any sentiment
        dict, but their presence is needed for correct negation handling.
    """
    working = clean_text(text)
    working = EMOJI_PATTERN.sub(' ', working)

    tokens = []
    for raw in working.split():
        tok = re.sub(r"[^\w'\-]", '', raw).strip().lower()
        tok = tok.strip('-')
        tok = normalize_elongation(tok)
        if not tok:
            continue
        # Keep clause-boundary tokens even if they're function words
        # so that negation scope can reset correctly at clause edges.
        if tok in _CLAUSE_BOUNDARIES:
            tokens.append(tok)
        elif tok not in NEUTRAL_FUNCTION_WORDS and len(tok) >= 1:
            tokens.append(tok)
    return tokens


def expand_tokens(tokens: list[str]) -> list[str]:
    """
    Return an expanded token list that includes, for each token NOT already
    in a lexicon, its morphologically stripped root.

    Both the original and the root are included so that:
      - Direct lexicon hits still work.
      - Conjugated/affixed forms also surface via their root.

    Uses an insertion-ordered set to prevent any duplicates.
    """
    seen: set[str] = set()
    expanded: list[str] = []

    def _add(tok: str) -> None:
        if tok not in seen:
            seen.add(tok)
            expanded.append(tok)

    for tok in tokens:
        _add(tok)
        # Only try stripping if tok isn't directly in any lexicon
        if (tok not in TAGALOG_POSITIVE
                and tok not in TAGALOG_NEGATIVE
                and len(tok) >= 4):
            root = strip_tagalog_affixes(tok)
            if root != tok:
                _add(root)

    return expanded


# ── MISC HELPERS ──────────────────────────────────────────────────────────────

def detect_repeated_chars(text: str) -> bool:
    return bool(ELONGATION_RE.search(text))


def is_very_short(text: str) -> bool:
    tokens = tokenize_for_sentiment(text)
    return len(tokens) < 3


def detect_negation_scope(tokens: list[str], negations: set) -> list[bool]:
    """
    Returns a boolean mask. True at position i means token i is inside a
    negation scope (within 4 tokens after a negation word).

    Improvements vs original:
      - Scope RESETS at clause-boundary tokens (pero, but, kundi, dahil,
        kapag, etc.) — prevents negation bleeding across clause boundaries.
      - Scope also resets at punctuation-only tokens (.,!?;).
    """
    mask = [False] * len(tokens)
    scope = 0

    for i, tok in enumerate(tokens):
        # Check for clause boundary — reset negation scope
        if tok in _CLAUSE_BOUNDARIES:
            scope = 0
            # Don't mark the boundary itself as negated
            continue

        # Check for punctuation-only token
        if all(c in '.,!?;:' for c in tok):
            scope = 0
            continue

        bigram = f"{tokens[i-1]} {tok}" if i > 0 else ""
        if tok in negations or bigram in negations:
            scope = 4  # window: 4 tokens after the negation word

        if scope > 0:
            mask[i] = True
            scope -= 1

    return mask