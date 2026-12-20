import io
import unittest
from contextlib import redirect_stdout
from arabic_nlp import CorpusPlatform, analyze_text
from arabic_nlp.cli import main as cli_main
from arabic_nlp.corpus import Corpus
from arabic_nlp.keywords import extract_keywords, extract_keyphrases
from arabic_nlp.language_model import NGramLanguageModel
from arabic_nlp.similarity import (cosine_similarity, similarity_matrix,
                                   nearest_neighbors, cluster_documents)
from arabic_nlp.summarization import extractive_summary, sentence_scores, summarize_corpus
from arabic_nlp.transliteration import (arabic_to_latin, latin_to_arabic,
                                        buckwalter_encode, buckwalter_decode)

LONG = ("القاهرة مدينة تاريخية كبيرة تضم متاحف عظيمة. "
        "يزور السياح القاهرة كل عام لمشاهدة الأهرامات والمتاحف. "
        "الطقس في القاهرة مشمس غالبا خلال فصل الشتاء.")

class TestTransliteration(unittest.TestCase):
    def test_arabic_to_latin(self):
        self.assertEqual(arabic_to_latin("كتاب"), "ktab")
        self.assertEqual(arabic_to_latin("شمس"), "shms")
    def test_latin_to_arabic_digraphs(self):
        self.assertEqual(latin_to_arabic("shms"), "شمس")
        self.assertEqual(latin_to_arabic("ktab"), "كتاب")
    def test_buckwalter_roundtrip(self):
        text = "القاهرة مدينة"
        self.assertEqual(buckwalter_decode(buckwalter_encode(text)), text)
        self.assertEqual(buckwalter_encode("ش"), "$")

class TestKeywordsSummary(unittest.TestCase):
    def test_keywords_rank_frequency(self):
        kws = extract_keywords("كتاب كتاب كتاب قلم بحر")
        self.assertEqual(kws[0]["keyword"], "كتاب")
        self.assertEqual(kws[0]["count"], 3)
    def test_keyphrases(self):
        phrases = extract_keyphrases("تعلم اللغة العربية في المدرسة الكبيرة")
        self.assertTrue(phrases)
        self.assertTrue(all("phrase" in p and "score" in p for p in phrases))
    def test_summary_picks_sentences_in_order(self):
        summary = extractive_summary(LONG, sentences=1)
        self.assertIn("القاهرة", summary)
        self.assertEqual(len(sentence_scores(LONG)), 3)
    def test_summarize_corpus(self):
        corpus = Corpus(); corpus.add_text(LONG, title="أ", doc_id="d1")
        result = summarize_corpus(corpus)
        self.assertEqual(result[0]["id"], "d1"); self.assertTrue(result[0]["summary"])
    def test_empty_summary(self):
        self.assertEqual(extractive_summary(""), "")

class TestSimilarityLM(unittest.TestCase):
    def _corpus(self):
        corpus = Corpus()
        corpus.add_text("القاهرة مدينة تاريخية كبيرة عاصمة مصر", doc_id="d1")
        corpus.add_text("القاهرة عاصمة مصر ومدينة كبيرة", doc_id="d2")
        corpus.add_text("تعلم البرمجة والرياضيات والفيزياء", doc_id="d3")
        return corpus
    def test_cosine(self):
        self.assertEqual(cosine_similarity("كتاب قلم", "كتاب قلم"), 1.0)
        self.assertEqual(cosine_similarity("كتاب", "بحر"), 0.0)
        self.assertGreater(cosine_similarity("القاهرة مصر", "القاهرة مدينة"), 0)
    def test_matrix_and_neighbors(self):
        corpus = self._corpus()
        matrix = similarity_matrix(corpus.documents())
        self.assertEqual(matrix["d1"]["d1"], 1.0)
        self.assertEqual(nearest_neighbors(corpus, "d1")[0]["id"], "d2")
    def test_clustering(self):
        clusters = cluster_documents(self._corpus(), threshold=0.3)
        sizes = sorted(c["size"] for c in clusters)
        self.assertEqual(sum(sizes), 3)
        self.assertIn(2, sizes)
    def test_language_model(self):
        model = NGramLanguageModel(n=2).train([LONG, "القاهرة مدينة جميلة"])
        self.assertGreater(len(model.vocabulary), 5)
        self.assertGreater(model.probability(("<s>",), "القاهرة"), 0)
        self.assertGreater(model.perplexity("القاهرة مدينة"), 0)
        self.assertTrue(model.generate(length=5, seed=1))
    def test_lm_unseen_text_higher_perplexity(self):
        model = NGramLanguageModel(n=2).train([LONG] * 3)
        self.assertLess(model.perplexity("القاهرة مدينة تاريخية"),
                        model.perplexity("برمجة حاسوب شبكات خوارزميات"))

class TestAdvancedIntegration(unittest.TestCase):
    def test_pipeline_includes_new_fields(self):
        result = analyze_text(LONG)
        for key in ("keywords", "keyphrases", "summary", "transliteration"):
            self.assertIn(key, result)
    def test_api_advanced_routes(self):
        p = CorpusPlatform("adv")
        p.add_document(LONG, title="القاهرة", doc_id="d1")
        p.add_document("القاهرة عاصمة مصر ومدينة تاريخية", title="عاصمة", doc_id="d2")
        self.assertEqual(p.handle("GET", "/documents/d1/similar")[0], 200)
        self.assertEqual(p.handle("GET", "/clusters")[0], 200)
        self.assertEqual(p.handle("GET", "/summaries")[0], 200)
        self.assertGreater(p.train_language_model()["vocabulary"], 0)
    def test_cli_advanced_commands(self):
        for argv, needle in [(["keywords", LONG], "القاهرة"),
                             (["summarize", LONG], "القاهرة"),
                             (["transliterate", "كتاب"], "ktab")]:
            buf = io.StringIO()
            with redirect_stdout(buf):
                self.assertEqual(cli_main(argv), 0)
            self.assertIn(needle, buf.getvalue())

if __name__ == "__main__":
    unittest.main()
