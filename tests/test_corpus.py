import os
import tempfile
import unittest
from arabic_nlp.corpus import Corpus, Document, ingest_csv, ingest_lines
from arabic_nlp.errors import DuplicateError, NotFoundError, ValidationError
from arabic_nlp.annotation import AnnotationSet, cohen_kappa, percent_agreement, span_agreement, Span
from arabic_nlp.deduplication import shingles, jaccard, fingerprint, find_duplicates, deduplicate
from arabic_nlp.search import InvertedIndex

TEXT1 = "القاهرة مدينة كبيرة وتاريخية وهي عاصمة مصر"
TEXT2 = "تعلم اللغة العربية ممتع ومفيد جدا للقراءة"

class TestCorpus(unittest.TestCase):
    def test_document_properties(self):
        doc = Document(text=TEXT1, title="القاهرة")
        self.assertGreater(doc.word_count, 3)
        self.assertEqual(doc.arabic_ratio, 1.0)
        self.assertIn("dialect", doc.to_dict())
    def test_empty_document_rejected(self):
        with self.assertRaises(ValidationError):
            Document(text="   ")
    def test_add_get_remove(self):
        corpus = Corpus()
        doc = corpus.add_text(TEXT1, doc_id="d1")
        self.assertIn("d1", corpus)
        self.assertEqual(corpus.get("d1").id, "d1")
        corpus.remove("d1")
        self.assertEqual(len(corpus), 0)
        with self.assertRaises(NotFoundError):
            corpus.get("d1")
    def test_duplicate_rejected(self):
        corpus = Corpus(); corpus.add_text(TEXT1, doc_id="d1")
        with self.assertRaises(DuplicateError):
            corpus.add_text(TEXT2, doc_id="d1")
    def test_stats_and_filters(self):
        corpus = Corpus()
        corpus.add_text(TEXT1, source="news")
        corpus.add_text("أنا عايز أروح دلوقتي علشان الجو حلو قوي", source="social")
        stats = corpus.stats()
        self.assertEqual(stats["documents"], 2)
        self.assertEqual(len(corpus.filter_by_source("news")), 1)
        self.assertEqual(len(corpus.filter_by_dialect("egyptian")), 1)
    def test_jsonl_roundtrip(self):
        corpus = Corpus(); corpus.add_text(TEXT1, title="أ", doc_id="d1")
        restored = Corpus.from_jsonl(corpus.to_jsonl())
        self.assertEqual(restored.get("d1").text, TEXT1)
    def test_jsonl_file_roundtrip(self):
        corpus = Corpus(); corpus.add_text(TEXT2, doc_id="x")
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "c.jsonl")
            corpus.save_jsonl(path)
            self.assertEqual(len(Corpus.load_jsonl(path)), 1)
    def test_ingest_csv_and_lines(self):
        corpus = ingest_csv("title,text\nأ," + TEXT1 + "\n")
        self.assertEqual(len(corpus), 1)
        with self.assertRaises(ValidationError):
            ingest_csv("a,b\n1,2\n")
        self.assertEqual(len(ingest_lines(TEXT1 + "\n" + TEXT2)), 2)
    def test_from_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "a.txt"), "w", encoding="utf-8") as fh:
                fh.write(TEXT1)
            with open(os.path.join(tmp, "b.txt"), "w", encoding="utf-8") as fh:
                fh.write(TEXT2)
            self.assertEqual(len(Corpus.from_directory(tmp)), 2)

class TestAnnotation(unittest.TestCase):
    def test_span_validation(self):
        ann = AnnotationSet("d1", TEXT1)
        span = ann.add(0, 7, "LOCATION", "ann1")
        self.assertEqual(span.text_of(TEXT1), "القاهرة")
        with self.assertRaises(ValidationError):
            ann.add(0, 9999, "X")
        with self.assertRaises(ValidationError):
            ann.add(5, 5, "X")
    def test_label_distribution_and_overlap(self):
        ann = AnnotationSet("d1", TEXT1)
        ann.add(0, 7, "LOCATION"); ann.add(0, 7, "PLACE")
        self.assertEqual(ann.label_distribution(), {"LOCATION":1, "PLACE":1})
        self.assertEqual(len(ann.overlapping_pairs()), 1)
    def test_kappa_perfect_and_partial(self):
        self.assertEqual(cohen_kappa(["a","b","a"], ["a","b","a"]), 1.0)
        self.assertLess(cohen_kappa(["a","b","a","b"], ["a","a","b","b"]), 1.0)
        self.assertEqual(percent_agreement(["a","b"], ["a","c"]), 0.5)
        with self.assertRaises(ValidationError):
            cohen_kappa(["a"], ["a","b"])
    def test_span_agreement(self):
        a = [Span(0,7,"LOCATION"), Span(10,15,"DATE")]
        b = [Span(0,7,"LOCATION")]
        result = span_agreement(a, b)
        self.assertEqual(result["precision"], 1.0)
        self.assertEqual(result["recall"], 0.5)

class TestSearchDedup(unittest.TestCase):
    def _index(self):
        idx = InvertedIndex()
        idx.add("d1", TEXT1, "القاهرة"); idx.add("d2", TEXT2, "تعلم")
        return idx
    def test_bm25_search(self):
        results = self._index().search("القاهرة")
        self.assertEqual(results[0]["id"], "d1")
        self.assertGreater(results[0]["score"], 0)
    def test_search_normalizes_query(self):
        self.assertEqual(self._index().search("ٱلقاهرة")[0]["id"], "d1")
    def test_boolean_search(self):
        idx = self._index()
        self.assertEqual(idx.boolean_search("القاهرة مصر", "AND"), ["d1"])
        self.assertEqual(set(idx.boolean_search("القاهرة العربية", "OR")), {"d1","d2"})
    def test_remove_from_index(self):
        idx = self._index(); idx.remove("d1")
        self.assertEqual(idx.search("القاهرة"), [])
    def test_shingles_jaccard_fingerprint(self):
        self.assertTrue(shingles(TEXT1))
        self.assertEqual(jaccard({1,2}, {1,2}), 1.0)
        self.assertEqual(jaccard({1}, {2}), 0.0)
        self.assertEqual(fingerprint(TEXT1), fingerprint(TEXT1))
        self.assertNotEqual(fingerprint(TEXT1), fingerprint(TEXT2))
    def test_find_and_remove_duplicates(self):
        docs = [("a", TEXT1), ("b", TEXT1), ("c", TEXT2)]
        pairs = find_duplicates(docs, threshold=0.8)
        self.assertEqual(len(pairs), 1); self.assertTrue(pairs[0]["exact"])
        kept, removed = deduplicate(docs, threshold=0.8)
        self.assertEqual(removed, ["b"]); self.assertEqual(len(kept), 2)

if __name__ == "__main__":
    unittest.main()
