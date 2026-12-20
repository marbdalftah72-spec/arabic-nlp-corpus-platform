"""Corpus quality validation and scoring."""
import re
from .normalization import arabic_ratio
from .tokenization import tokenize_words

def detect_language(text):
    ratio = arabic_ratio(text)
    if ratio >= 0.6:
        return "ar"
    if ratio <= 0.1 and any(c.isalpha() for c in (text or "")):
        return "other"
    if ratio == 0:
        return "none"
    return "mixed"

def validate_document(doc, min_words=3, min_arabic_ratio=0.3):
    issues = []
    text = doc.text if hasattr(doc, "text") else str(doc)
    words = tokenize_words(text)
    if len(words) < min_words:
        issues.append("too_short")
    if arabic_ratio(text) < min_arabic_ratio:
        issues.append("low_arabic_ratio")
    if "\ufffd" in text:
        issues.append("replacement_char")
    if re.search(r"(.)\1{9,}", text):
        issues.append("repeated_characters")
    if len(set(words)) <= 2 and len(words) > 10:
        issues.append("low_vocabulary")
    if text.strip() != text:
        issues.append("surrounding_whitespace")
    return issues

def quality_score(doc):
    """0..100 heuristic quality score."""
    text = doc.text if hasattr(doc, "text") else str(doc)
    words = tokenize_words(text)
    if not words:
        return 0.0
    score = 100.0
    score -= len(validate_document(doc)) * 12
    score -= max(0.0, 0.8 - arabic_ratio(text)) * 40
    if len(words) < 20:
        score -= (20 - len(words)) * 0.5
    return round(max(0.0, min(100.0, score)), 2)

def corpus_quality_report(corpus):
    rows = []
    for doc in corpus:
        rows.append({"id": doc.id, "title": doc.title,
                     "issues": validate_document(doc), "score": quality_score(doc),
                     "language": detect_language(doc.text)})
    scores = [r["score"] for r in rows]
    return {"documents": len(rows),
            "avg_score": round(sum(scores)/len(scores),2) if scores else 0.0,
            "clean": sum(1 for r in rows if not r["issues"]),
            "with_issues": sum(1 for r in rows if r["issues"]),
            "rows": rows}
