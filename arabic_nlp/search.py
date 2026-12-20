"""Inverted index with BM25 ranking and boolean queries."""
import math
from collections import Counter, defaultdict
from .normalization import normalize_text
from .tokenization import tokenize_words

class InvertedIndex:
    def __init__(self, k1=1.5, b=0.75):
        self.k1, self.b = k1, b
        self.postings = defaultdict(dict)   # term -> {doc_id: tf}
        self.doc_len = {}
        self.titles = {}
    def __len__(self):
        return len(self.doc_len)
    def add(self, doc_id, text, title=""):
        toks = tokenize_words(normalize_text(text))
        self.doc_len[doc_id] = len(toks)
        self.titles[doc_id] = title
        for term, count in Counter(toks).items():
            self.postings[term][doc_id] = count
        return doc_id
    def add_corpus(self, corpus):
        for doc in corpus:
            self.add(doc.id, doc.text, doc.title)
        return self
    def remove(self, doc_id):
        self.doc_len.pop(doc_id, None)
        self.titles.pop(doc_id, None)
        for term in list(self.postings):
            self.postings[term].pop(doc_id, None)
            if not self.postings[term]:
                del self.postings[term]
    @property
    def avg_doc_len(self):
        return sum(self.doc_len.values())/len(self.doc_len) if self.doc_len else 0.0
    def idf(self, term):
        n = len(self.doc_len)
        df = len(self.postings.get(term, {}))
        return math.log(1 + (n - df + 0.5)/(df + 0.5)) if n else 0.0
    def search(self, query, top=10):
        terms = tokenize_words(normalize_text(query))
        scores = Counter()
        avg = self.avg_doc_len or 1.0
        for term in terms:
            idf = self.idf(term)
            for doc_id, tf in self.postings.get(term, {}).items():
                dl = self.doc_len.get(doc_id, 0)
                denom = tf + self.k1*(1 - self.b + self.b*dl/avg)
                scores[doc_id] += idf * tf*(self.k1+1)/denom
        ranked = scores.most_common(top)
        return [{"id": d, "title": self.titles.get(d,""), "score": round(s,4)}
                for d, s in ranked if s > 0]
    def boolean_search(self, query, mode="AND"):
        terms = tokenize_words(normalize_text(query))
        if not terms:
            return []
        sets = [set(self.postings.get(t, {})) for t in terms]
        result = set.intersection(*sets) if mode.upper() == "AND" else set.union(*sets)
        return sorted(result)
    def vocabulary_size(self):
        return len(self.postings)
