"""SQLite persistence for documents (standard library sqlite3)."""
import json
import sqlite3
from .corpus import Corpus, Document
from .errors import NotFoundError

SCHEMA = """
CREATE TABLE IF NOT EXISTS documents (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    source TEXT NOT NULL DEFAULT '',
    text TEXT NOT NULL,
    metadata TEXT NOT NULL DEFAULT '{}'
);
CREATE INDEX IF NOT EXISTS idx_documents_source ON documents(source);
"""

class SQLiteStore:
    def __init__(self, path=":memory:"):
        self.path = path
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(SCHEMA)
        self.conn.commit()
    def close(self):
        self.conn.close()
    def __enter__(self):
        return self
    def __exit__(self, *exc):
        self.close()
    def save_document(self, doc, replace=True):
        verb = "INSERT OR REPLACE" if replace else "INSERT"
        self.conn.execute(verb + " INTO documents(id,title,source,text,metadata) VALUES(?,?,?,?,?)",
                          (doc.id, doc.title, doc.source, doc.text,
                           json.dumps(doc.metadata, ensure_ascii=False)))
        self.conn.commit()
        return doc.id
    def save_corpus(self, corpus):
        for doc in corpus:
            self.save_document(doc)
        return len(corpus)
    def _row_to_doc(self, row):
        return Document(text=row["text"], title=row["title"], source=row["source"],
                        id=row["id"], metadata=json.loads(row["metadata"] or "{}"))
    def get_document(self, doc_id):
        row = self.conn.execute("SELECT * FROM documents WHERE id=?", (doc_id,)).fetchone()
        if row is None:
            raise NotFoundError("no document: " + str(doc_id))
        return self._row_to_doc(row)
    def list_documents(self, source=None, limit=100, offset=0):
        if source:
            rows = self.conn.execute(
                "SELECT * FROM documents WHERE source=? ORDER BY id LIMIT ? OFFSET ?",
                (source, limit, offset)).fetchall()
        else:
            rows = self.conn.execute(
                "SELECT * FROM documents ORDER BY id LIMIT ? OFFSET ?",
                (limit, offset)).fetchall()
        return [self._row_to_doc(r) for r in rows]
    def delete_document(self, doc_id):
        cur = self.conn.execute("DELETE FROM documents WHERE id=?", (doc_id,))
        self.conn.commit()
        return cur.rowcount > 0
    def count(self):
        return self.conn.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
    def search_title(self, fragment):
        rows = self.conn.execute("SELECT * FROM documents WHERE title LIKE ? ORDER BY id",
                                 ("%" + fragment + "%",)).fetchall()
        return [self._row_to_doc(r) for r in rows]
    def load_corpus(self, name="corpus"):
        corpus = Corpus(name)
        for doc in self.list_documents(limit=1000000):
            corpus.add(doc)
        return corpus
