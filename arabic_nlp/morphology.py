"""Light stemming and shallow morphological analysis.

This is a transparent rule-based light stemmer: it strips the definite
article, common proclitics and pronominal / inflectional suffixes. It does
not claim full root extraction, which needs a lexicon.
"""
from .normalization import normalize_text

PREFIXES = ["وال","فال","بال","كال","لال","ال","و","ف","ب","ك","ل","س"]
SUFFIXES = ["كما","هما","كم","هم","هن","ها","نا","ني","ون","ين","ان","ات","ة","ه","ي","ك","ت"]

def strip_prefixes(word):
    w = word or ""
    for p in PREFIXES:
        if not w.startswith(p) or len(w) - len(p) < 3:
            continue
        if len(p) == 1 and p in "بكلس":
            # Preposition proclitics are ambiguous with root letters
            # (كتاب starts with ك), so only strip before the article.
            if not w[1:].startswith("ال"):
                continue
        if len(p) == 1 and p in "وف" and len(w) < 5:
            continue
        return w[len(p):]
    return w

def strip_suffixes(word):
    w = word or ""
    for s in SUFFIXES:
        if w.endswith(s) and len(w) - len(s) >= 3:
            return w[:-len(s)]
    return w

def stem(word):
    w = normalize_text(word, teh_marbuta=False)
    if len(w) <= 3:
        return w
    w = strip_prefixes(w)
    w = strip_suffixes(w)
    # a second suffix pass catches e.g. كتاباتهم -> كتاب
    w = strip_suffixes(w)
    return w

class LightStemmer:
    def stem(self, word):
        return stem(word)
    def stem_tokens(self, tokens):
        return [stem(t) for t in tokens]

def stem_tokens(tokens):
    return [stem(t) for t in tokens]

def analyze(word):
    """Return a shallow analysis dict for one word."""
    normalized = normalize_text(word)
    return {
        "word": word,
        "normalized": normalized,
        "stem": stem(word),
        "has_article": normalized.startswith("ال"),
        "length": len(normalized),
        "prefix_stripped": strip_prefixes(normalized),
    }

def guess_gender(word):
    w = normalize_text(word)
    if w.endswith(("ة","ات")):
        return "feminine"
    return "masculine_or_unknown"

def guess_number(word):
    w = normalize_text(word)
    if w.endswith(("ون","ين")):
        return "plural_or_dual"
    if w.endswith("ان") and len(w) > 4:
        return "dual_or_plural"
    if w.endswith("ات"):
        return "feminine_plural"
    return "singular_or_unknown"
