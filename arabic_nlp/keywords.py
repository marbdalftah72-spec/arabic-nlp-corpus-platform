"""Keyword and keyphrase extraction (frequency + RAKE-style phrases)."""
import re
from collections import Counter
from .normalization import normalize_text
from .stopwords import ALL_STOPWORDS, remove_stopwords
from .tokenization import tokenize_words

def extract_keywords(text, top=10):
    """Rank content words by frequency, earlier occurrence breaking ties."""
    toks = remove_stopwords(tokenize_words(normalize_text(text)))
    freq = Counter(toks)
    first_seen = {}
    for i, tok in enumerate(toks):
        first_seen.setdefault(tok, i)
    ranked = sorted(freq.items(), key=lambda kv: (-kv[1], first_seen[kv[0]]))
    return [{"keyword": w, "count": c,
             "score": round(c / max(1, len(toks)), 4)} for w, c in ranked[:top]]

def extract_keyphrases(text, top=10):
    """RAKE-style: candidate phrases split on stopwords/punctuation, scored
    by word degree (co-occurrence) over frequency."""
    normalized = normalize_text(text)
    chunks = re.split(r"[^\u0621-\u064A\u066E-\u06D3\s]+", normalized)
    candidates = []
    for chunk in chunks:
        phrase = []
        for tok in tokenize_words(chunk):
            if tok in ALL_STOPWORDS:
                if phrase:
                    candidates.append(phrase); phrase = []
            else:
                phrase.append(tok)
        if phrase:
            candidates.append(phrase)
    freq, degree = Counter(), Counter()
    for phrase in candidates:
        for tok in phrase:
            freq[tok] += 1
            degree[tok] += len(phrase) - 1
    scored = {}
    for phrase in candidates:
        label = " ".join(phrase)
        scored[label] = round(sum((degree[t]+1)/freq[t] for t in phrase), 4)
    ranked = sorted(scored.items(), key=lambda kv: -kv[1])[:top]
    return [{"phrase": p, "score": s} for p, s in ranked]
