"""API-like facade: a platform object plus a tiny route dispatcher.

The dispatcher mirrors a REST surface (method, path, payload) without any
network dependency, so it can be mounted behind any WSGI/ASGI adapter or
exercised directly in tests and scripts.
"""
from .config import PlatformConfig
from .corpus import Corpus, Document
from .deduplication import find_duplicates
from .errors import CorpusError, NotFoundError, ValidationError
from .exporters import export_corpus, markdown_report
from .persistence import SQLiteStore
from .pipeline import Pipeline
from .quality import corpus_quality_report
from .language_model import NGramLanguageModel
from .search import InvertedIndex
from .similarity import cluster_documents, nearest_neighbors
from .summarization import summarize_corpus
from .statistics import corpus_statistics

class CorpusPlatform:
    def __init__(self, name="arabic-corpus", config=None, db_path=None):
        self.corpus = Corpus(name)
        self.config = (config or PlatformConfig()).validate()
        self.pipeline = Pipeline(self.config)
        self.index = InvertedIndex()
        self.store = SQLiteStore(db_path) if db_path else None
        if self.store:
            for doc in self.store.list_documents(limit=1000000):
                self.corpus.add(doc)
                self.index.add(doc.id, doc.text, doc.title)
    def health(self):
        return {"status": "ok", "documents": len(self.corpus),
                "vocabulary": self.index.vocabulary_size()}
    def add_document(self, text, title="", source="", metadata=None, doc_id=None):
        doc = self.corpus.add_text(text, title=title, source=source,
                                   metadata=metadata, doc_id=doc_id)
        self.index.add(doc.id, doc.text, doc.title)
        if self.store:
            self.store.save_document(doc)
        return doc.to_dict()
    def get_document(self, doc_id):
        return self.corpus.get(doc_id).to_dict()
    def delete_document(self, doc_id):
        doc = self.corpus.remove(doc_id)
        self.index.remove(doc_id)
        if self.store:
            self.store.delete_document(doc_id)
        return {"deleted": doc.id}
    def list_documents(self, dialect=None, source=None):
        docs = self.corpus.documents()
        if dialect:
            docs = [d for d in docs if d.dialect == dialect]
        if source:
            docs = [d for d in docs if d.source == source]
        return [d.to_dict() for d in docs]
    def analyze(self, text):
        if not text or not str(text).strip():
            raise ValidationError("text is required")
        return self.pipeline.process_text(text)
    def search(self, query, top=None):
        return self.index.search(query, top=top or self.config.search_top_k)
    def stats(self):
        base = self.corpus.stats()
        base["detail"] = corpus_statistics(self.corpus)
        return base
    def quality(self):
        return corpus_quality_report(self.corpus)
    def duplicates(self, threshold=None):
        return find_duplicates(self.corpus.documents(),
                               threshold=threshold or self.config.duplicate_threshold)
    def export(self, fmt="jsonl"):
        return export_corpus(self.corpus, fmt)
    def similar(self, doc_id, top=5):
        return nearest_neighbors(self.corpus, doc_id, top=top)
    def clusters(self, threshold=0.3):
        return cluster_documents(self.corpus, threshold=threshold)
    def summaries(self, sentences=1):
        return summarize_corpus(self.corpus, sentences)
    def train_language_model(self, n=2):
        model = NGramLanguageModel(n=n).train([d.text for d in self.corpus])
        return {"n": n, "vocabulary": len(model.vocabulary),
                "contexts": len(model.counts)}
    def report(self):
        return markdown_report(self.corpus)

    # --- REST-like dispatcher -------------------------------------------
    def handle(self, method, path, payload=None):
        payload = payload or {}
        method = (method or "").upper()
        parts = [p for p in (path or "").split("/") if p]
        try:
            if method == "GET" and parts == ["health"]:
                return 200, self.health()
            if method == "POST" and parts == ["documents"]:
                return 201, self.add_document(payload.get("text",""), payload.get("title",""),
                                              payload.get("source",""), payload.get("metadata"),
                                              payload.get("id"))
            if method == "GET" and parts == ["documents"]:
                return 200, {"documents": self.list_documents(payload.get("dialect"),
                                                              payload.get("source"))}
            if method == "GET" and len(parts) == 2 and parts[0] == "documents":
                return 200, self.get_document(parts[1])
            if method == "DELETE" and len(parts) == 2 and parts[0] == "documents":
                return 200, self.delete_document(parts[1])
            if method == "POST" and parts == ["analyze"]:
                return 200, self.analyze(payload.get("text",""))
            if method == "GET" and parts == ["search"]:
                return 200, {"results": self.search(payload.get("q",""), payload.get("top"))}
            if method == "GET" and parts == ["stats"]:
                return 200, self.stats()
            if method == "GET" and parts == ["quality"]:
                return 200, self.quality()
            if method == "GET" and parts == ["duplicates"]:
                return 200, {"duplicates": self.duplicates(payload.get("threshold"))}
            if method == "GET" and len(parts) == 3 and parts[0] == "documents" and parts[2] == "similar":
                return 200, {"similar": self.similar(parts[1], payload.get("top", 5))}
            if method == "GET" and parts == ["clusters"]:
                return 200, {"clusters": self.clusters(payload.get("threshold", 0.3))}
            if method == "GET" and parts == ["summaries"]:
                return 200, {"summaries": self.summaries(payload.get("sentences", 1))}
            if method == "GET" and parts == ["report"]:
                return 200, {"report": self.report()}
            if method == "GET" and parts == ["export"]:
                return 200, {"format": payload.get("format","jsonl"),
                             "content": self.export(payload.get("format","jsonl"))}
            return 404, {"error": "route not found", "method": method, "path": path}
        except NotFoundError as exc:
            return 404, {"error": str(exc)}
        except (ValidationError, CorpusError, ValueError) as exc:
            return 400, {"error": str(exc)}

def create_platform(name="arabic-corpus", config=None, db_path=None):
    return CorpusPlatform(name=name, config=config, db_path=db_path)
