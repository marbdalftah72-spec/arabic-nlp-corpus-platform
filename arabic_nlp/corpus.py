"""Document and Corpus containers plus ingestion helpers."""
import csv
import io
import json
import os
import uuid
from dataclasses import dataclass, field, asdict
from .errors import DuplicateError, NotFoundError, ValidationError
from .normalization import arabic_ratio, normalize_text
from .tokenization import tokenize_sentences, tokenize_words
from .dialect import detect_dialect

@dataclass
class Document:
    text: str
    title: str = ""
    source: str = ""
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    metadata: dict = field(default_factory=dict)
    def __post_init__(self):
        if not isinstance(self.text, str) or not self.text.strip():
            raise ValidationError("document text must be a non-empty string")
        if not self.title:
            self.title = self.text.strip().splitlines()[0][:80]
    @property
    def word_count(self):
        return len(tokenize_words(self.text))
    @property
    def sentence_count(self):
        return len(tokenize_sentences(self.text))
    @property
    def char_count(self):
        return len(self.text)
    @property
    def arabic_ratio(self):
        return round(arabic_ratio(self.text), 4)
    @property
    def dialect(self):
        return detect_dialect(self.text)[0]
    @property
    def normalized(self):
        return normalize_text(self.text)
    def tokens(self, normalize=True):
        return tokenize_words(normalize_text(self.text) if normalize else self.text)
    def to_dict(self):
        d = asdict(self)
        d.update({"word_count": self.word_count, "sentence_count": self.sentence_count,
                  "arabic_ratio": self.arabic_ratio, "dialect": self.dialect})
        return d
    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict) or "text" not in data:
            raise ValidationError("document dict requires a text field")
        return cls(text=data["text"], title=data.get("title",""), source=data.get("source",""),
                   id=data.get("id") or uuid.uuid4().hex[:12],
                   metadata=data.get("metadata") or {})

class Corpus:
    """An ordered, id-indexed collection of documents."""
    def __init__(self, name="corpus"):
        self.name = name
        self._docs = {}
    def __len__(self):
        return len(self._docs)
    def __iter__(self):
        return iter(self._docs.values())
    def __contains__(self, doc_id):
        return doc_id in self._docs
    def add(self, doc, replace=False):
        if doc.id in self._docs and not replace:
            raise DuplicateError("duplicate document id: " + doc.id)
        self._docs[doc.id] = doc
        return doc
    def add_text(self, text, title="", source="", metadata=None, doc_id=None):
        doc = Document(text=text, title=title, source=source,
                       metadata=metadata or {}, **({"id": doc_id} if doc_id else {}))
        return self.add(doc)
    def get(self, doc_id):
        if doc_id not in self._docs:
            raise NotFoundError("no document: " + str(doc_id))
        return self._docs[doc_id]
    def remove(self, doc_id):
        doc = self.get(doc_id)
        del self._docs[doc_id]
        return doc
    def ids(self):
        return list(self._docs)
    def documents(self):
        return list(self._docs.values())
    def filter_by_dialect(self, dialect):
        return [d for d in self if d.dialect == dialect]
    def filter_by_source(self, source):
        return [d for d in self if d.source == source]
    def total_words(self):
        return sum(d.word_count for d in self)
    def stats(self):
        dialects = {}
        for d in self:
            dialects[d.dialect] = dialects.get(d.dialect, 0) + 1
        n = len(self)
        return {"name": self.name, "documents": n, "total_words": self.total_words(),
                "total_sentences": sum(d.sentence_count for d in self),
                "avg_words_per_doc": round(self.total_words()/n, 2) if n else 0.0,
                "dialects": dialects,
                "avg_arabic_ratio": round(sum(d.arabic_ratio for d in self)/n, 4) if n else 0.0}
    def to_jsonl(self):
        return "\n".join(json.dumps(d.to_dict(), ensure_ascii=False) for d in self)
    @classmethod
    def from_jsonl(cls, payload, name="corpus"):
        corpus = cls(name)
        for line in (payload or "").splitlines():
            if line.strip():
                corpus.add(Document.from_dict(json.loads(line)))
        return corpus
    def save_jsonl(self, path):
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(self.to_jsonl() + ("\n" if len(self) else ""))
        return path
    @classmethod
    def load_jsonl(cls, path, name="corpus"):
        with open(path, encoding="utf-8") as fh:
            return cls.from_jsonl(fh.read(), name=name)
    @classmethod
    def from_directory(cls, path, name="corpus"):
        corpus = cls(name)
        for fname in sorted(os.listdir(path)):
            if fname.lower().endswith((".txt", ".md")):
                with open(os.path.join(path, fname), encoding="utf-8") as fh:
                    text = fh.read().strip()
                if text:
                    corpus.add_text(text, title=fname, source=fname)
        return corpus

def ingest_csv(payload, text_field="text", title_field="title", source="csv"):
    corpus = Corpus()
    reader = csv.DictReader(io.StringIO(payload or ""))
    if reader.fieldnames is None or text_field not in reader.fieldnames:
        raise ValidationError("csv requires a " + text_field + " column")
    for row in reader:
        if row.get(text_field, "").strip():
            corpus.add_text(row[text_field], title=row.get(title_field,"") or "", source=source)
    return corpus

def ingest_lines(payload, source="lines"):
    corpus = Corpus()
    for line in (payload or "").splitlines():
        if line.strip():
            corpus.add_text(line.strip(), source=source)
    return corpus
