"""Word, sentence and character tokenization for Arabic."""
import re
from dataclasses import dataclass, asdict
from .normalization import normalize_text

WORD_RE = re.compile(r"[\u0621-\u064A\u066E-\u06D3]+|[A-Za-z]+|\d+(?:[.,]\d+)?")
SENT_RE = re.compile(r"[^.!؟?\n]+(?:[.!؟?]+|$)")

@dataclass(frozen=True)
class Token:
    text: str
    start: int
    end: int
    kind: str = "word"
    def to_dict(self):
        return asdict(self)

def _kind(tok):
    if tok.isdigit():
        return "number"
    if all("\u0600" <= c <= "\u06ff" for c in tok):
        return "arabic"
    return "latin"

def tokenize_with_offsets(text):
    return [Token(m.group(0), m.start(), m.end(), _kind(m.group(0)))
            for m in WORD_RE.finditer(text or "")]

def tokenize_words(text, normalize=False):
    src = normalize_text(text) if normalize else (text or "")
    return WORD_RE.findall(src)

def tokenize_sentences(text):
    return [s.strip() for s in SENT_RE.findall(text or "") if s.strip()]

def tokenize_chars(text, include_space=False):
    return [c for c in (text or "") if include_space or not c.isspace()]

def ngrams(tokens, n=2):
    if n <= 0:
        raise ValueError("n must be positive")
    toks = list(tokens)
    return [tuple(toks[i:i+n]) for i in range(max(0, len(toks)-n+1))]

def char_ngrams(text, n=3, pad=False):
    src = (" " * (n-1) + text + " " * (n-1)) if pad and text else (text or "")
    return [src[i:i+n] for i in range(max(0, len(src)-n+1))]

def split_clitics(word):
    """Split a leading conjunction waw / fa when the remainder is long enough."""
    w = word or ""
    if len(w) > 3 and w[0] in "وف":
        return [w[0], w[1:]]
    return [w] if w else []

def tokenize_clitics(text):
    out = []
    for tok in tokenize_words(text):
        out.extend(split_clitics(tok))
    return out
