"""Near-duplicate detection via word shingles and Jaccard similarity."""
import hashlib
from .normalization import normalize_text
from .tokenization import tokenize_words

def shingles(text, size=3):
    toks = tokenize_words(normalize_text(text))
    if len(toks) < size:
        return {tuple(toks)} if toks else set()
    return {tuple(toks[i:i+size]) for i in range(len(toks)-size+1)}

def jaccard(a, b):
    a, b = set(a), set(b)
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    return round(len(a & b)/len(a | b), 4)

def fingerprint(text):
    normalized = " ".join(tokenize_words(normalize_text(text)))
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()

def find_duplicates(documents, threshold=0.8, shingle_size=3):
    """documents: iterable of objects with .id/.text or (id, text) pairs."""
    items = []
    for doc in documents:
        if isinstance(doc, tuple):
            items.append((doc[0], doc[1]))
        else:
            items.append((doc.id, doc.text))
    prints = {doc_id: fingerprint(text) for doc_id, text in items}
    shingle_map = {doc_id: shingles(text, shingle_size) for doc_id, text in items}
    pairs = []
    ids = [doc_id for doc_id, _ in items]
    for i, a in enumerate(ids):
        for b in ids[i+1:]:
            sim = 1.0 if prints[a] == prints[b] else jaccard(shingle_map[a], shingle_map[b])
            if sim >= threshold:
                pairs.append({"a": a, "b": b, "similarity": sim,
                              "exact": prints[a] == prints[b]})
    return pairs

def deduplicate(documents, threshold=0.9):
    """Return (kept, removed_ids) keeping the first of each duplicate group."""
    docs = list(documents)
    dup_pairs = find_duplicates(docs, threshold=threshold)
    removed = set()
    for pair in dup_pairs:
        if pair["a"] not in removed:
            removed.add(pair["b"])
    kept = [d for d in docs if (d[0] if isinstance(d, tuple) else d.id) not in removed]
    return kept, sorted(removed)
