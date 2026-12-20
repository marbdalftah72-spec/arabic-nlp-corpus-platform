"""Document similarity (TF cosine) and greedy threshold clustering."""
import math
from collections import Counter
from .normalization import normalize_text
from .stopwords import remove_stopwords
from .tokenization import tokenize_words

def term_vector(text):
    return Counter(remove_stopwords(tokenize_words(normalize_text(text))))

def cosine_similarity(text_a, text_b):
    a, b = term_vector(text_a), term_vector(text_b)
    if not a or not b:
        return 0.0
    dot = sum(a[t] * b.get(t, 0) for t in a)
    norm = math.sqrt(sum(v*v for v in a.values())) * math.sqrt(sum(v*v for v in b.values()))
    return round(dot / norm, 4) if norm else 0.0

def similarity_matrix(documents):
    docs = list(documents)
    return {d.id: {o.id: cosine_similarity(d.text, o.text) for o in docs} for d in docs}

def nearest_neighbors(corpus, doc_id, top=5):
    target = corpus.get(doc_id)
    scored = [{"id": d.id, "title": d.title,
               "similarity": cosine_similarity(target.text, d.text)}
              for d in corpus if d.id != doc_id]
    return sorted(scored, key=lambda r: -r["similarity"])[:top]

def cluster_documents(corpus, threshold=0.3):
    """Greedy clustering: each document joins the first cluster whose seed
    document is similar enough, otherwise it seeds a new cluster."""
    clusters = []   # list of (seed_doc, [doc_ids])
    for doc in corpus:
        placed = False
        for seed, members in clusters:
            if cosine_similarity(seed.text, doc.text) >= threshold:
                members.append(doc.id); placed = True; break
        if not placed:
            clusters.append((doc, [doc.id]))
    return [{"seed": seed.id, "documents": members, "size": len(members)}
            for seed, members in clusters]
