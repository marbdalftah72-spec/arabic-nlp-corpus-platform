"""Arabic text normalization utilities.

All functions are pure, deterministic and standard-library only.
"""
import re
import unicodedata

DIACRITICS = re.compile(r"[\u064b-\u0652\u0670\u0640]")
TATWEEL = "\u0640"
ALEF_VARIANTS = str.maketrans({"إ":"ا","أ":"ا","آ":"ا","ٱ":"ا"})
YEH_VARIANTS = str.maketrans({"ى":"ي","ئ":"ي"})
HAMZA_VARIANTS = str.maketrans({"ؤ":"و","ئ":"ي"})
ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
PUNCT_RE = re.compile(r"[^\w\s\u0600-\u06FF]", re.UNICODE)

def strip_diacritics(text):
    """Remove harakat and tatweel."""
    return DIACRITICS.sub("", text or "")

def strip_tatweel(text):
    return (text or "").replace(TATWEEL, "")

def normalize_alef(text):
    return (text or "").translate(ALEF_VARIANTS)

def normalize_yeh(text):
    return (text or "").translate(YEH_VARIANTS)

def normalize_teh_marbuta(text):
    return (text or "").replace("ة", "ه")

def normalize_hamza(text):
    return (text or "").translate(HAMZA_VARIANTS)

def normalize_digits(text):
    return (text or "").translate(ARABIC_DIGITS)

def remove_punctuation(text):
    return PUNCT_RE.sub(" ", text or "")

def collapse_whitespace(text):
    return re.sub(r"\s+", " ", text or "").strip()

def normalize_text(text, diacritics=True, alef=True, yeh=True, teh_marbuta=False,
                   digits=True, punctuation=False, lower=True):
    """Normalize Arabic text with configurable steps."""
    out = unicodedata.normalize("NFC", text or "")
    if diacritics:
        out = strip_diacritics(out)
    out = strip_tatweel(out)
    if alef:
        out = normalize_alef(out)
    if yeh:
        out = normalize_yeh(out)
    if teh_marbuta:
        out = normalize_teh_marbuta(out)
    if digits:
        out = normalize_digits(out)
    if punctuation:
        out = remove_punctuation(out)
    if lower:
        out = out.lower()
    return collapse_whitespace(out)

def is_arabic_char(ch):
    return bool(ch) and "\u0600" <= ch <= "\u06ff"

def arabic_ratio(text):
    """Fraction of alphabetic characters that are Arabic (0..1)."""
    alpha = [c for c in (text or "") if c.isalpha()]
    if not alpha:
        return 0.0
    return sum(1 for c in alpha if is_arabic_char(c)) / len(alpha)

def contains_arabic(text):
    return any(is_arabic_char(c) for c in (text or ""))

def detect_script(text):
    ratio = arabic_ratio(text)
    if ratio >= 0.7:
        return "arabic"
    if ratio <= 0.1 and any(c.isalpha() for c in (text or "")):
        return "latin"
    if ratio == 0:
        return "none"
    return "mixed"
