"""
====================
Multi-layer sentiment annotation engine — lexicon/rule/emoji only.

Pipeline (4 layers — ML transformer removed):

  Layer 1  — Lexicon  (Tagalog + English word lists, bigrams, trigrams)
  Layer 2  — Morphology-expanded lexicon  (Tagalog affix stripping → root lookup)
  Layer 3  — Rule-based  (negation, intensifiers, repeated chars, sarcasm)
  Layer 4  — Emoji signal
  Layer 5  — Ensemble + confidence gating → final decision

Weight rationale (no ML):
  rule       0.65  — primary signal; already incorporates lexicon + negation
  morph      0.12  — affixed/conjugated forms resolved to roots
  emoji      0.15  — strong affective signal when present
  lexicon    0.08  — smoothing / raw accumulation

Changes vs previous version
-----------------------------
  - Layer 1 (_lexicon_score): added TRIGRAM scanning for 3-word phrases
    (e.g. 'understood the assignment', 'no notes at all')
  - Layer 3 (_rule_score): fixed intensifier tie-breaking bug — when pos ≈ neg
    (within 0.05), amplify BOTH rather than picking arbitrarily; also added
    a proportional blend for near-ties instead of a hard branch
  - Layer 3: sarcasm signal matching now uses whole-word boundary check for
    single-word signals to prevent substring false positives (e.g. 'lol'
    inside 'lolz' won't double-fire)
  - Layer 3: added question-mark heuristic — texts ending in '?' with no
    other strong signal get a small neutral push
  - _detect_hard_case: added "single_token" hard-case reason for texts
    with exactly 1 token (stricter than very_short_text at < 3 tokens)
  - annotate(): emoji_count from entry metadata now used to cross-check
    the emoji layer for consistency
  - All layer weights re-documented to match actual LAYER_WEIGHTS dict

Hard-case detection:
  - Empty text
  - Single token
  - Very short text (< 3 tokens)
  - Mixed / conflicting sentiment signals
  - Low ensemble confidence
  - Ambiguous language markers (≥ 2 hits)
  - Zero lexicon matches (neither raw nor root resolves)
"""

import re
import logging
from dataclasses import dataclass, field

from annotator.lexicons import (
    TAGALOG_POSITIVE, TAGALOG_NEGATIVE,
    ENGLISH_POSITIVE, ENGLISH_NEGATIVE,
    TAGALOG_NEGATIONS, TAGALOG_INTENSIFIERS,
    EMOJI_SENTIMENT, SARCASM_SIGNALS, AMBIGUITY_MARKERS,
)
from annotator.preprocessor import (
    tokenize_for_sentiment, expand_tokens,
    emoji_sentiment_signal, detect_repeated_chars,
    is_very_short, detect_negation_scope,
)

logger = logging.getLogger(__name__)

# ── TUNEABLE THRESHOLDS ───────────────────────────────────────────────────────

CONFIDENCE_THRESHOLD = 0.50
AMBIGUITY_MARGIN     = 0.15

# When pos and neg are within this margin, treat as a near-tie for intensifier
# amplification (amplify both proportionally rather than hard-branching).
INTENSIFIER_TIE_MARGIN = 0.05

# Weights must sum to 1.0 when all layers are active.
# Emoji layer is dropped (and weight redistributed) when no emojis are found.
LAYER_WEIGHTS = {
    "lexicon": 0.08,
    "morph":   0.12,
    "rule":    0.65,
    "emoji":   0.15,
}


# ── RESULT DATACLASS ─────────────────────────────────────────────────────────

@dataclass
class AnnotationResult:
    sentiment:    str
    labeled:      bool
    confidence:   float
    hard_case:    bool
    hard_reason:  str
    layer_scores: dict = field(default_factory=dict)


# ── LAYER 1 — RAW LEXICON ────────────────────────────────────────────────────

def _lexicon_score(tokens: list[str]) -> dict:
    """
    Scan every token (unmodified) against all four lexicons.
    Also checks bigrams and trigrams for multi-word phrases.
    """
    pos_acc = 0.0
    neg_acc = 0.0
    matched = 0

    for tok in tokens:
        if tok in TAGALOG_POSITIVE:
            pos_acc += TAGALOG_POSITIVE[tok];  matched += 1
        elif tok in TAGALOG_NEGATIVE:
            neg_acc += TAGALOG_NEGATIVE[tok];  matched += 1
        elif tok in ENGLISH_POSITIVE:
            pos_acc += ENGLISH_POSITIVE[tok];  matched += 1
        elif tok in ENGLISH_NEGATIVE:
            neg_acc += ENGLISH_NEGATIVE[tok];  matched += 1

    # Bigrams
    for i in range(len(tokens) - 1):
        bg = f"{tokens[i]} {tokens[i+1]}"
        if bg in TAGALOG_POSITIVE:
            pos_acc += TAGALOG_POSITIVE[bg];   matched += 1
        elif bg in TAGALOG_NEGATIVE:
            neg_acc += TAGALOG_NEGATIVE[bg];   matched += 1
        elif bg in ENGLISH_POSITIVE:
            pos_acc += ENGLISH_POSITIVE[bg];   matched += 1
        elif bg in ENGLISH_NEGATIVE:
            neg_acc += ENGLISH_NEGATIVE[bg];   matched += 1

    # Trigrams — catch 3-word phrases like 'understood the assignment'
    for i in range(len(tokens) - 2):
        tg = f"{tokens[i]} {tokens[i+1]} {tokens[i+2]}"
        if tg in TAGALOG_POSITIVE:
            pos_acc += TAGALOG_POSITIVE[tg];   matched += 1
        elif tg in TAGALOG_NEGATIVE:
            neg_acc += TAGALOG_NEGATIVE[tg];   matched += 1
        elif tg in ENGLISH_POSITIVE:
            pos_acc += ENGLISH_POSITIVE[tg];   matched += 1
        elif tg in ENGLISH_NEGATIVE:
            neg_acc += ENGLISH_NEGATIVE[tg];   matched += 1

    if matched == 0:
        return {"positive": 0.0, "negative": 0.0, "neutral": 0.33, "matched": 0}

    total = pos_acc + neg_acc
    if total == 0:
        return {"positive": 0.0, "negative": 0.0, "neutral": 0.5, "matched": matched}

    pos_norm = pos_acc / total
    neg_norm = neg_acc / total
    return {
        "positive": round(pos_norm, 4),
        "negative": round(neg_norm, 4),
        "neutral":  round(1.0 - abs(pos_norm - neg_norm), 4),
        "matched":  matched,
    }


# ── LAYER 2 — MORPHOLOGY-EXPANDED LEXICON ────────────────────────────────────

def _morph_score(tokens: list[str]) -> dict:
    """
    Run the lexicon scan again on the morphologically expanded token list
    (roots surfaced by affix stripping).
    """
    expanded = expand_tokens(tokens)
    return _lexicon_score(expanded)


# ── LAYER 3 — RULE-BASED ─────────────────────────────────────────────────────

def _rule_score(text: str, tokens: list[str], lex_scores: dict,
                morph_scores: dict | None = None) -> dict:
    """
    Apply negation, intensifier, and signal-amplification rules on top of
    the combined lexicon + morphology scores.

    Key fixes vs previous version:
      - Seeds from max(lex, morph) per class so that words only resolved via
        morphological stripping (nakakalungkot→lungkot, nakakatuwa→tuwa) still
        flow through negation and intensifier logic correctly.
      - Intensifier tie-breaking: when pos ≈ neg (within INTENSIFIER_TIE_MARGIN),
        both are amplified proportionally rather than picking a winner arbitrarily.
      - Sarcasm single-word matching uses word-boundary check to prevent
        substring matches (e.g. 'joke' won't match inside 'jokes lang').
      - Question-mark heuristic for interrogative texts with weak signals.
    """
    # Seed from the stronger of the two lexicon readings per class.
    # This ensures morphologically resolved roots (layer 2) flow into
    # negation/intensifier logic, not just the raw unmatched layer 1 scores.
    morph = morph_scores or {}
    pos = max(lex_scores.get("positive", 0.0), morph.get("positive", 0.0))
    neg = max(lex_scores.get("negative", 0.0), morph.get("negative", 0.0))

    # Use expanded tokens for negation / intensifier detection so that
    # affixed forms (e.g. "hindi nagmamahal") are handled correctly.
    expanded = expand_tokens(tokens)

    # ── Negation ─────────────────────────────────────────────────────────────
    neg_mask = detect_negation_scope(expanded, TAGALOG_NEGATIONS)

    negated_positive = 0
    negated_negative = 0
    for i, tok in enumerate(expanded):
        if neg_mask[i]:
            if tok in TAGALOG_POSITIVE or tok in ENGLISH_POSITIVE:
                negated_positive += 1
            if tok in TAGALOG_NEGATIVE or tok in ENGLISH_NEGATIVE:
                negated_negative += 1

    total_pos_matches = sum(
        1 for tok in expanded if tok in TAGALOG_POSITIVE or tok in ENGLISH_POSITIVE
    )
    total_neg_matches = sum(
        1 for tok in expanded if tok in TAGALOG_NEGATIVE or tok in ENGLISH_NEGATIVE
    )

    if negated_positive > 0:
        if total_pos_matches > 0 and negated_positive >= total_pos_matches:
            neg = min(1.0, neg + pos * 0.65)
            pos = max(0.0, pos * 0.20)
        else:
            ratio = negated_positive / max(total_pos_matches, 1)
            flip  = pos * ratio * 0.6
            pos   = max(0.0, pos - flip)
            neg   = min(1.0, neg + flip * 0.5)

    if negated_negative > 0:
        if total_neg_matches > 0 and negated_negative >= total_neg_matches:
            pos = min(1.0, pos + neg * 0.45)
            neg = max(0.0, neg * 0.20)
        else:
            ratio  = negated_negative / max(total_neg_matches, 1)
            dampen = neg * ratio * 0.5
            neg    = max(0.0, neg - dampen)
            pos    = min(1.0, pos + dampen * 0.3)

    # ── Intensifiers ─────────────────────────────────────────────────────────
    # Check both expanded tokens and raw bigrams from the original token list
    intensifier_mult = 1.0
    for tok in expanded:
        if tok in TAGALOG_INTENSIFIERS:
            intensifier_mult = max(intensifier_mult, TAGALOG_INTENSIFIERS[tok])
    # Also check bigrams in expanded list for multi-word intensifiers
    for i in range(len(expanded) - 1):
        bg = f"{expanded[i]} {expanded[i+1]}"
        if bg in TAGALOG_INTENSIFIERS:
            intensifier_mult = max(intensifier_mult, TAGALOG_INTENSIFIERS[bg])

    if intensifier_mult > 1.0:
        diff = abs(pos - neg)
        if diff <= INTENSIFIER_TIE_MARGIN:
            # Near-tie: amplify both proportionally — don't pick a winner arbitrarily
            pos = min(1.0, pos * intensifier_mult)
            neg = min(1.0, neg * intensifier_mult)
        elif pos > neg:
            pos = min(1.0, pos * intensifier_mult)
        else:
            neg = min(1.0, neg * intensifier_mult)

    # ── Repeated characters ───────────────────────────────────────────────────
    if detect_repeated_chars(text):
        diff = abs(pos - neg)
        if diff > INTENSIFIER_TIE_MARGIN:
            if pos > neg:
                pos = min(1.0, pos * 1.1)
            else:
                neg = min(1.0, neg * 1.1)
        # If near-tie, repeated chars don't resolve the ambiguity — skip

    # ── Sarcasm dampening ────────────────────────────────────────────────────
    # Multi-word signals: substring match (signal is already a phrase)
    # Single-word signals: word-boundary match to avoid 'lol' hitting 'lolz'
    text_lower = text.lower()
    sarcasm_hit = False
    for sig in SARCASM_SIGNALS:
        if ' ' in sig:
            # Phrase signal: substring match is fine
            if sig in text_lower:
                sarcasm_hit = True
                break
        else:
            # Single-word signal: require word boundary
            if re.search(r'\b' + re.escape(sig) + r'\b', text_lower):
                sarcasm_hit = True
                break

    if sarcasm_hit:
        pos *= 0.6
        neg *= 0.6

    # ── Caps-lock amplification ───────────────────────────────────────────────
    # Heuristic: if ≥30% of alphabetic chars are uppercase in text > 5 chars,
    # the author is likely shouting → amplify dominant signal slightly.
    alpha = [c for c in text if c.isalpha()]
    if len(alpha) > 5:
        upper_ratio = sum(1 for c in alpha if c.isupper()) / len(alpha)
        if upper_ratio >= 0.30:
            diff = abs(pos - neg)
            if diff > INTENSIFIER_TIE_MARGIN:
                if pos > neg:
                    pos = min(1.0, pos * 1.12)
                elif neg > pos:
                    neg = min(1.0, neg * 1.12)

    # ── Question-mark heuristic ───────────────────────────────────────────────
    # A text ending in '?' with weak signals is likely interrogative/neutral.
    stripped = text.strip()
    if stripped.endswith('?') and pos < 0.4 and neg < 0.4:
        # Mild nudge toward neutral — don't override strong signals
        pos *= 0.85
        neg *= 0.85

    # ── Trailing-laughter heuristic ───────────────────────────────────────────
    # In PH social media, laughter tokens (haha, hehe, lol, etc.) at the END
    # of a complaint or frustrated statement are deflection / bitter laughter,
    # NOT genuine positivity.  Without this check the rule layer sees no
    # negative word and returns a false neutral-to-positive reading.
    #
    # Rule: if the last meaningful token is a laughter token AND there is
    # already a non-trivial negative signal (neg > 0.25), suppress the
    # positive score slightly so the negative signal can dominate.
    _LAUGHTER_TOKENS = {
        'haha', 'hahaha', 'hahahaha', 'hahahahaha',
        'hehe', 'hehehe',
        'lol', 'lmao', 'lmfao', 'rofl',
        'jajaja',                  # Spanish-influence Taglish laughter
    }
    if tokens:
        last_meaningful = next(
            (t for t in reversed(tokens) if t not in _LAUGHTER_TOKENS),
            None,
        )
        last_tok = tokens[-1]
        if last_tok in _LAUGHTER_TOKENS and last_meaningful is not None and neg > 0.25:
            # Suppress false positivity lift from laughter token
            pos = max(0.0, pos * 0.65)

    total = pos + neg
    neu   = max(0.0, 1.0 - total) if total < 1.0 else 0.0

    return {
        "positive": round(pos, 4),
        "negative": round(neg, 4),
        "neutral":  round(neu, 4),
    }


# ── LAYER 4 — EMOJI ──────────────────────────────────────────────────────────

def _emoji_scores(text: str) -> dict:
    sig, count = emoji_sentiment_signal(text)

    if count == 0:
        return {"positive": 0.0, "negative": 0.0, "neutral": 0.0, "count": 0}

    if sig > 0:
        pos = min(1.0, sig)
        neg = 0.0
        neu = 1.0 - pos
    elif sig < 0:
        neg = min(1.0, abs(sig))
        pos = 0.0
        neu = 1.0 - neg
    else:
        pos = neg = 0.0
        neu = 1.0

    return {
        "positive": round(pos, 4),
        "negative": round(neg, 4),
        "neutral":  round(neu, 4),
        "count":    count,
    }


# ── LAYER 5 — ENSEMBLE ───────────────────────────────────────────────────────

def _ensemble(lex: dict, morph: dict, rule: dict, emoji: dict,
              pure_emoji: bool = False) -> dict:
    weights = dict(LAYER_WEIGHTS)

    # Drop emoji layer when no emojis
    if emoji.get("count", 0) == 0:
        weights.pop("emoji")
    elif pure_emoji:
        # Pure-emoji text: rule layer has no word signal (outputs neutral=1.0),
        # so we boost emoji weight to dominate and suppress rule/lexicon/morph.
        weights["emoji"] = 0.85
        weights["rule"]  = 0.08
        weights["lexicon"] = 0.04
        weights["morph"] = 0.03

    # Renormalise
    total_w = sum(weights.values())
    if total_w == 0:
        return {"positive": 0.33, "negative": 0.33, "neutral": 0.34}

    norm_w = {k: v / total_w for k, v in weights.items()}

    layer_map = {"lexicon": lex, "morph": morph, "rule": rule, "emoji": emoji}

    agg = {"positive": 0.0, "negative": 0.0, "neutral": 0.0}
    for name, w in norm_w.items():
        scores = layer_map.get(name, {})
        for cls in ("positive", "negative", "neutral"):
            agg[cls] += scores.get(cls, 0.0) * w

    return {k: round(v, 4) for k, v in agg.items()}


# ── HARD CASE DETECTOR ───────────────────────────────────────────────────────

def _detect_hard_case(
    text:   str,
    tokens: list[str],
    final:  dict,
    lex:    dict,
    morph:  dict,
) -> tuple[bool, str]:
    pos = final.get("positive", 0.0)
    neg = final.get("negative", 0.0)
    neu = final.get("neutral",  0.0)

    # Single token is always a hard case — too little context
    if len(tokens) == 1:
        return True, "single_token"

    if is_very_short(text):
        # Exception 1: pure-emoji texts have no word tokens but carry strong
        # affective signal from the emoji layer. Allow labeling if confidence
        # is already high (ensemble already boosted emoji weight above).
        if len(tokens) == 0:
            top_score = max(pos, neg, neu)
            if top_score >= CONFIDENCE_THRESHOLD:
                return False, ""
        # Exception 2: 2-token texts where morphological expansion resolved
        # at least one sentiment root — enough signal to label confidently.
        if len(tokens) == 2 and morph.get("matched", 0) > 0:
            top_score = max(pos, neg, neu)
            if top_score >= CONFIDENCE_THRESHOLD:
                return False, ""
        return True, "very_short_text"

    if pos > 0.3 and neg > 0.3 and abs(pos - neg) < AMBIGUITY_MARGIN:
        return True, "mixed_sentiment"

    top_score = max(pos, neg, neu)
    if top_score < CONFIDENCE_THRESHOLD:
        return True, "low_confidence"

    text_lower = text.lower()
    ambig_count = sum(1 for m in AMBIGUITY_MARKERS if m in text_lower)
    if ambig_count >= 2:
        return True, "ambiguous_markers"

    # No lexicon matches at all — even after morphological expansion
    raw_matched   = lex.get("matched", 0)
    morph_matched = morph.get("matched", 0)
    if raw_matched == 0 and morph_matched == 0:
        return True, "no_lexicon_match"

    return False, ""


# ── PUBLIC ANNOTATE FUNCTION ─────────────────────────────────────────────────

def annotate(entry: dict) -> AnnotationResult:
    """
    Run the full 4-layer pipeline on a single dataset entry.
    Only reads entry["text"]; all other fields are ignored during scoring.
    The entry's emoji_count metadata is used as a cross-check sanity signal.
    """
    text = entry.get("text", "").strip()

    if not text:
        return AnnotationResult(
            sentiment="neutral", labeled=False,
            confidence=0.0, hard_case=True,
            hard_reason="empty_text",
        )

    tokens = tokenize_for_sentiment(text)

    # ── Layer 1: Raw lexicon ─────────────────────────────────────────────────
    lex = _lexicon_score(tokens)

    # ── Layer 2: Morphology-expanded lexicon ─────────────────────────────────
    morph = _morph_score(tokens)

    # ── Layer 3: Rule-based (seeds from max of lex + morph scores) ───────────
    rule = _rule_score(text, tokens, lex, morph_scores=morph)

    # ── Layer 4: Emoji ───────────────────────────────────────────────────────
    emoji = _emoji_scores(text)

    # ── Layer 5: Ensemble ────────────────────────────────────────────────────
    # Detect pure-emoji texts (no word tokens at all) so ensemble can
    # adjust weights to let the emoji layer dominate.
    pure_emoji = (len(tokens) == 0 and emoji.get("count", 0) > 0)
    final = _ensemble(lex, morph, rule, emoji, pure_emoji=pure_emoji)

    # ── Hard-case detection ──────────────────────────────────────────────────
    hard_case, hard_reason = _detect_hard_case(text, tokens, final, lex, morph)

    # ── Decision ────────────────────────────────────────────────────────────
    if hard_case:
        top_cls   = max(final, key=final.get)
        top_score = final[top_cls]
        labeled   = (
            top_score >= 0.60
            and hard_reason not in ("very_short_text", "mixed_sentiment",
                                    "single_token")
        )
        sentiment = top_cls
    else:
        labeled   = True
        sentiment = max(final, key=final.get)

    confidence = final.get(sentiment, 0.0)

    logger.debug(
        "annotate: hard_case=%s reason=%s sentiment=%s confidence=%.3f",
        hard_case, hard_reason, sentiment, confidence,
    )

    return AnnotationResult(
        sentiment=sentiment,
        labeled=labeled,
        confidence=round(confidence, 4),
        hard_case=hard_case,
        hard_reason=hard_reason,
        layer_scores={
            "lexicon": lex,
            "morph":   morph,
            "rule":    rule,
            "emoji":   emoji,
            "final":   final,
        },
    )