import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from arabic_nlp import CorpusPlatform, analyze_text
from arabic_nlp.cli import main as cli_main, build_demo_platform
from arabic_nlp.config import PlatformConfig
from arabic_nlp.corpus import Corpus
from arabic_nlp.errors import ValidationError
from arabic_nlp.exporters import export_corpus, to_conll, to_csv, markdown_report, html_report
from arabic_nlp.persistence import SQLiteStore
from arabic_nlp.pipeline import Pipeline

TEXT1 = "القاهرة مدينة كبيرة وتاريخية وهي عاصمة مصر منذ قرون"
TEXT2 = "تعلم اللغة العربية ممتع ومفيد جدا والقراءة تبني مفردات قوية"

def make_platform():
    p = CorpusPlatform("test")
    p.add_document(TEXT1, title="القاهرة", source="news", doc_id="d1")
    p.add_document(TEXT2, title="تعلم", source="blog", doc_id="d2")
    return p

class TestPipelineConfig(unittest.TestCase):
    def test_analyze_text_keys(self):
        r = analyze_text("أنا عايز أروح القاهرة دلوقتي علشان الجو جميل جدا")
        for key in ("tokens","stems","dialect","sentiment","entities","quality_score"):
            self.assertIn(key, r)
        self.assertEqual(r["dialect"], "egyptian")
    def test_pipeline_corpus(self):
        corpus = Corpus(); corpus.add_text(TEXT1); corpus.add_text(TEXT2)
        self.assertEqual(len(Pipeline().process_corpus(corpus)), 2)
    def test_config_validation(self):
        self.assertEqual(PlatformConfig.from_dict({"min_words": 5}).min_words, 5)
        with self.assertRaises(ValidationError):
            PlatformConfig.from_dict({"unknown_key": 1})
        with self.assertRaises(ValidationError):
            PlatformConfig(min_arabic_ratio=2).validate()

class TestExporters(unittest.TestCase):
    def setUp(self):
        self.corpus = Corpus()
        self.corpus.add_text(TEXT1, title="القاهرة", doc_id="d1")
        self.corpus.add_text(TEXT2, title="<b>تعلم</b>", doc_id="d2")
    def test_csv(self):
        out = to_csv(self.corpus)
        self.assertTrue(out.startswith("id,title,source"))
        self.assertIn("القاهرة", out)
    def test_jsonl_and_json(self):
        self.assertIn('"d1"', export_corpus(self.corpus, "jsonl"))
        self.assertIn('"d2"', export_corpus(self.corpus, "json"))
    def test_conll(self):
        out = to_conll("سافر الى القاهرة")
        self.assertIn("B-LOCATION", out)
    def test_markdown_and_html(self):
        self.assertIn("# Corpus Report", markdown_report(self.corpus))
        html_out = html_report(self.corpus)
        self.assertIn("&lt;b&gt;", html_out)
        self.assertNotIn("<b>تعلم</b>", html_out)
    def test_bad_format(self):
        with self.assertRaises(ValueError):
            export_corpus(self.corpus, "yaml")

class TestPersistence(unittest.TestCase):
    def test_sqlite_crud(self):
        corpus = Corpus(); doc = corpus.add_text(TEXT1, title="القاهرة", source="news", doc_id="d1")
        with SQLiteStore(":memory:") as store:
            store.save_document(doc)
            self.assertEqual(store.count(), 1)
            self.assertEqual(store.get_document("d1").title, "القاهرة")
            self.assertEqual(len(store.list_documents(source="news")), 1)
            self.assertEqual(len(store.search_title("قاهر")), 1)
            self.assertTrue(store.delete_document("d1"))
            self.assertEqual(store.count(), 0)
    def test_sqlite_file_and_load_corpus(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "c.db")
            corpus = Corpus(); corpus.add_text(TEXT1, doc_id="d1"); corpus.add_text(TEXT2, doc_id="d2")
            with SQLiteStore(path) as store:
                self.assertEqual(store.save_corpus(corpus), 2)
            with SQLiteStore(path) as store:
                self.assertEqual(len(store.load_corpus()), 2)

class TestAPI(unittest.TestCase):
    def test_platform_flow(self):
        p = make_platform()
        self.assertEqual(p.health()["documents"], 2)
        self.assertEqual(p.search("القاهرة")[0]["id"], "d1")
        self.assertEqual(p.stats()["documents"], 2)
        self.assertIn("avg_score", p.quality())
        self.assertIn("Corpus Report", p.report())
        p.delete_document("d2")
        self.assertEqual(p.health()["documents"], 1)
    def test_duplicates_via_platform(self):
        p = make_platform()
        p.add_document(TEXT1, title="نسخة", doc_id="d3")
        self.assertTrue(p.duplicates())
    def test_handle_routes(self):
        p = CorpusPlatform("api")
        status, body = p.handle("GET", "/health")
        self.assertEqual(status, 200); self.assertEqual(body["status"], "ok")
        status, body = p.handle("POST", "/documents", {"text": TEXT1, "title": "أ", "id": "d1"})
        self.assertEqual(status, 201)
        status, body = p.handle("GET", "/documents/d1")
        self.assertEqual(status, 200); self.assertEqual(body["id"], "d1")
        status, body = p.handle("GET", "/search", {"q": "القاهرة"})
        self.assertEqual(status, 200); self.assertTrue(body["results"])
        status, _b = p.handle("POST", "/analyze", {"text": TEXT2})
        self.assertEqual(status, 200)
        status, _b = p.handle("DELETE", "/documents/d1")
        self.assertEqual(status, 200)
    def test_handle_errors(self):
        p = make_platform()
        self.assertEqual(p.handle("GET", "/documents/missing")[0], 404)
        self.assertEqual(p.handle("POST", "/documents", {"text": ""})[0], 400)
        self.assertEqual(p.handle("GET", "/nope")[0], 404)
        self.assertEqual(p.handle("POST", "/analyze", {"text": ""})[0], 400)
    def test_platform_with_db(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "p.db")
            p = CorpusPlatform("db", db_path=path)
            p.add_document(TEXT1, doc_id="d1")
            reopened = CorpusPlatform("db", db_path=path)
            self.assertEqual(reopened.health()["documents"], 1)

class TestCLI(unittest.TestCase):
    def run_cli(self, argv):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = cli_main(argv)
        return code, buf.getvalue()
    def test_analyze_command(self):
        code, out = self.run_cli(["analyze", TEXT1])
        self.assertEqual(code, 0); self.assertIn("tokens", out)
    def test_normalize_and_tokenize(self):
        self.assertIn("الي", self.run_cli(["normalize", "إلى"])[1])
        self.assertIn("كتاب", self.run_cli(["tokenize", "كتاب جميل"])[1])
    def test_sentiment_dialect_health(self):
        self.assertIn("positive", self.run_cli(["sentiment", "كتاب رائع جميل"])[1])
        self.assertIn("egyptian", self.run_cli(["dialect", "أنا عايز أروح دلوقتي"])[1])
        self.assertIn("ok", self.run_cli(["health"])[1])
    def test_demo(self):
        code, out = self.run_cli(["demo"])
        self.assertEqual(code, 0); self.assertIn("Corpus Report", out)
        self.assertEqual(build_demo_platform().health()["documents"], 4)
    def test_stats_search_export_files(self):
        corpus = Corpus(); corpus.add_text(TEXT1, doc_id="d1")
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "c.jsonl"); corpus.save_jsonl(path)
            self.assertIn("documents", self.run_cli(["stats", path])[1])
            self.assertIn("d1", self.run_cli(["search", path, "القاهرة"])[1])
            self.assertIn("Corpus Report", self.run_cli(["export", path])[1])

if __name__ == "__main__":
    unittest.main()
