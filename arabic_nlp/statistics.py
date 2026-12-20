"""Corpus statistics: frequencies, TF-IDF, collocations, diversity."""
import math
from collections import Counter
from .normalization import normalize_text
from .stopwords import remove_stopwords
from .tokenization import tokenize_sentences, tokenize_words

def _tokens(text, stopwords=False):
    toks = tokenize_words(normalize_text(text))
    return remove_stopwords(toks) if stopwords else toks

def word_frequencies(texts, stopwords=False, top=None):
    counter = Counter()
    for text in texts:
        counter.update(_tokens(text, stopwords))
    return counter.most_common(top) if top else counter

def document_frequencies(texts):
    df = Counter()
    for text in texts:
        df.update(set(_tokens(text)))
    return df

def tfidf(texts, top=10):
    """Return per-document top TF-IDF terms: list of [(term, score), ...]."""
    docs = [_tokens(t, stopwords=True) for t in texts]
    n = len(docs)
    if n == 0:
        return []
    df = Counter()
    for toks in docs:
        df.update(set(toks))
    out = []
    for toks in docs:
        tf = Counter(toks)
        scores = []
        for term, count in tf.items():
            idf = math.log((1+n)/(1+df[term])) + 1.0
            scores.append((term, round((count/max(1,len(toks))) * idf, 6)))
        out.append(sorted(scores, key=lambda x: -x[1])[:top])
    return out

def collocations(texts, top=10, min_count=2):
    """Bigram collocations ranked by pointwise mutual information."""
    unigrams, bigrams = Counter(), Counter()
    for text in texts:
        toks = _tokens(text, stopwords=True)
        unigrams.update(toks)
        bigrams.update(zip(toks, toks[1:]))
    total_uni = sum(unigrams.values()) or 1
    total_bi = sum(bigrams.values()) or 1
    scored = []
    for (a, b), count in bigrams.items():
        if count < min_count:
            continue
        pmi = math.log2((count/total_bi) / ((unigrams[a]/total_uni)*(unigrams[b]/total_uni)))
        scored.append(((a, b), count, round(pmi, 4)))
    return sorted(scored, key=lambda x: -x[2])[:top]

def type_token_ratio(tokens):
    toks = list(tokens)
    return round(len(set(toks))/len(toks), 4) if toks else 0.0

def hapax_legomena(texts):
    freq = word_frequencies(texts)
    if isinstance(freq, list):
        freq = Counter(dict(freq))
    return sorted([w for w, c in freq.items() if c == 1])

def avg_sentence_length(text):
    sents = tokenize_sentences(text)
    if not sents:
        return 0.0
    return round(sum(len(tokenize_words(s)) for s in sents)/len(sents), 2)

def avg_word_length(text):
    toks = tokenize_words(text)
    return round(sum(len(t) for t in toks)/len(toks), 2) if toks else 0.0

def readability(text):
    """Heuristic 0..100 readability: shorter sentences/words score higher."""
    asl, awl = avg_sentence_length(text), avg_word_length(text)
    if asl == 0:
        return 0.0
    score = 100 - max(0, asl-12)*2 - max(0, awl-4.5)*8
    return round(max(0.0, min(100.0, score)), 2)

def lexical_diversity(text):
    toks = _tokens(text)
    return {"tokens": len(toks), "types": len(set(toks)),
            "ttr": type_token_ratio(toks),
            "hapax": sum(1 for _w, c in Counter(toks).items() if c == 1)}

def corpus_statistics(corpus):
    texts = [d.text for d in corpus]
    freq = word_frequencies(texts, stopwords=True, top=20)
    return {"documents": len(texts), "top_terms": freq,
            "vocabulary": len(word_frequencies(texts)),
            "tfidf_sample": tfidf(texts, top=5)[:3],
            "collocations": collocations(texts, top=10)}
