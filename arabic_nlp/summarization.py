"""Extractive summarization by sentence scoring."""
from collections import Counter
from .normalization import normalize_text
from .stopwords import remove_stopwords
from .tokenization import tokenize_sentences, tokenize_words

def sentence_scores(text):
    sentences = tokenize_sentences(text)
    freq = Counter(remove_stopwords(tokenize_words(normalize_text(text))))
    scores = []
    for idx, sentence in enumerate(sentences):
        toks = remove_stopwords(tokenize_words(normalize_text(sentence)))
        base = sum(freq[t] for t in toks) / max(1, len(toks))
        position_bonus = 1.0 + (0.2 if idx == 0 else 0.0)
        length_factor = 1.0 if 4 <= len(toks) <= 30 else 0.7
        scores.append({"sentence": sentence, "index": idx,
                       "score": round(base * position_bonus * length_factor, 4)})
    return scores

def extractive_summary(text, sentences=2):
    scored = sentence_scores(text)
    if not scored:
        return ""
    chosen = sorted(scored, key=lambda s: -s["score"])[:max(1, sentences)]
    chosen.sort(key=lambda s: s["index"])   # restore reading order
    return " ".join(s["sentence"] for s in chosen)

def summarize_corpus(corpus, sentences_per_doc=1):
    return [{"id": d.id, "title": d.title,
             "summary": extractive_summary(d.text, sentences_per_doc)}
            for d in corpus]
