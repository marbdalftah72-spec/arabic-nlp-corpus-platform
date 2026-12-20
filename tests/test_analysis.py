import unittest
from arabic_nlp.dialect import detect_dialect, is_dialectal, dialect_scores
from arabic_nlp.sentiment import analyze_sentiment, sentiment_label
from arabic_nlp.ner import extract_entities, entities_by_label
from arabic_nlp.quality import detect_language, validate_document, quality_score
from arabic_nlp.statistics import (word_frequencies, tfidf, collocations,
                                   type_token_ratio, hapax_legomena, readability,
                                   lexical_diversity, avg_sentence_length)

class TestDialect(unittest.TestCase):
    def test_egyptian(self):
        label, scores, conf = detect_dialect("أنا عايز أروح دلوقتي علشان الجو حلو قوي")
        self.assertEqual(label, "egyptian"); self.assertGreater(conf, 0)
    def test_levantine(self):
        self.assertEqual(detect_dialect("شو هيك هلق بدي روح")[0], "levantine")
    def test_gulf(self):
        self.assertEqual(detect_dialect("شنو هذا وايد زين الحين")[0], "gulf")
    def test_maghrebi(self):
        self.assertEqual(detect_dialect("بغيت نمشي دابا بزاف مزيان")[0], "maghrebi")
    def test_msa_default(self):
        label, _s, conf = detect_dialect("ذهب الولد الى المدرسة صباحا")
        self.assertEqual(label, "msa"); self.assertEqual(conf, 0.0)
        self.assertFalse(is_dialectal("ذهب الولد الى المدرسة"))
    def test_scores_keys(self):
        self.assertEqual(set(dialect_scores("نص")), {"egyptian","levantine","gulf","maghrebi","msa"})

class TestSentiment(unittest.TestCase):
    def test_positive(self):
        r = analyze_sentiment("هذا كتاب رائع وجميل ومفيد")
        self.assertEqual(r["label"], "positive"); self.assertGreater(r["score"], 0)
    def test_negative(self):
        self.assertEqual(sentiment_label("هذا عمل سيئ وفاشل وممل"), "negative")
    def test_neutral(self):
        self.assertEqual(sentiment_label("ذهب الولد الى السوق"), "neutral")
    def test_negation_flips(self):
        self.assertEqual(sentiment_label("هذا الكتاب ليس جميل"), "negative")
    def test_intensifier_weights(self):
        plain = analyze_sentiment("جميل")["score"]
        strong = analyze_sentiment("جميل جدا")["score"]
        self.assertGreater(strong, plain)

class TestNER(unittest.TestCase):
    def test_location_and_date(self):
        labels = entities_by_label("سافر الى القاهرة عام 2026")
        self.assertIn("القاهرة", labels["LOCATION"])
        self.assertTrue(any("2026" in d for d in labels["DATE"]))
    def test_money(self):
        labels = entities_by_label("دفع 500 ريال اليوم")
        self.assertIn("500 ريال", labels["MONEY"])
    def test_organization(self):
        labels = entities_by_label("درست في جامعة النور سنوات")
        self.assertTrue(any("جامعة" in o for o in labels["ORGANIZATION"]))
    def test_person(self):
        labels = entities_by_label("حضر السيد أحمد محمد.")
        self.assertIn("أحمد محمد", labels["PERSON"])
    def test_offsets(self):
        ents = extract_entities("في القاهرة")
        loc = [e for e in ents if e.label == "LOCATION"][0]
        self.assertEqual("في القاهرة"[loc.start:loc.end], "القاهرة")

class TestQualityStats(unittest.TestCase):
    def test_detect_language(self):
        self.assertEqual(detect_language("كتاب جميل مفيد"), "ar")
        self.assertEqual(detect_language("hello world book"), "other")
    def test_validate_short_and_latin(self):
        self.assertIn("too_short", validate_document("كتاب"))
        self.assertIn("low_arabic_ratio", validate_document("hello world this is english text"))
    def test_quality_score_range(self):
        good = quality_score("القاهرة مدينة تاريخية كبيرة تضم متاحف عظيمة وحدائق جميلة واسعة")
        self.assertTrue(0 <= good <= 100)
        self.assertEqual(quality_score(""), 0.0)
    def test_word_frequencies(self):
        freq = word_frequencies(["كتاب كتاب قلم"])
        self.assertEqual(freq["كتاب"], 2)
    def test_tfidf(self):
        result = tfidf(["كتاب قلم كتاب", "بحر سماء بحر"], top=2)
        self.assertEqual(len(result), 2)
        self.assertTrue(result[0])
    def test_collocations(self):
        cols = collocations(["لغة عربية جميلة", "لغة عربية مفيدة", "لغة عربية قوية"], min_count=2)
        self.assertTrue(any(pair == ("لغة","عربية") for pair, _c, _p in cols))
    def test_diversity_and_readability(self):
        self.assertEqual(type_token_ratio(["ا","ب","ا"]), round(2/3,4))
        self.assertIn("قلم", hapax_legomena(["كتاب كتاب قلم"]))
        self.assertTrue(0 <= readability("ذهب الولد الى المدرسة. قرأ كتابا جميلا.") <= 100)
        self.assertEqual(lexical_diversity("كتاب كتاب قلم")["types"], 2)
        self.assertGreater(avg_sentence_length("ذهب الولد الى المدرسة اليوم."), 0)

if __name__ == "__main__":
    unittest.main()
