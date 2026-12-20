"""Heuristic Arabic dialect identification from lexical markers."""
from .normalization import normalize_text
from .tokenization import tokenize_words

DIALECT_MARKERS = {
    "egyptian": {"مش","كده","كدا","علشان","عشان","ازاي","ليه","دلوقتي","قوي","اوي","عايز","عاوز","كمان","بس","خالص","أهلا"},
    "levantine": {"شو","ليش","هيك","هلق","بدي","بدك","منيح","كتير","هون","وين","لسا","عم"},
    "gulf": {"وايد","واجد","شنو","شلون","ابغى","أبغى","الحين","زين","عيل","چذي"},
    "maghrebi": {"بزاف","برشا","شنوة","كيفاش","علاش","بغيت","دابا","مزيان","واخا"},
    "msa": {"إن","أن","لقد","سوف","لدى","نحو","حيث","إذ","لذا","فضلاً","وفقا"},
}
# normalize marker sets once so lookup matches normalized tokens
DIALECT_MARKERS = {k: {normalize_text(m) for m in v} for k, v in DIALECT_MARKERS.items()}

def dialect_scores(text):
    toks = tokenize_words(normalize_text(text))
    scores = {label: 0 for label in DIALECT_MARKERS}
    for tok in toks:
        for label, markers in DIALECT_MARKERS.items():
            if tok in markers:
                scores[label] += 1
    return scores

def detect_dialect(text):
    """Return (label, scores, confidence). Defaults to msa with no markers."""
    scores = dialect_scores(text)
    best = max(scores, key=lambda k: scores[k])
    total = sum(scores.values())
    if total == 0 or scores[best] == 0:
        return ("msa", scores, 0.0)
    return (best, scores, round(scores[best] / total, 4))

def is_dialectal(text):
    label, _scores, conf = detect_dialect(text)
    return label != "msa" and conf > 0
