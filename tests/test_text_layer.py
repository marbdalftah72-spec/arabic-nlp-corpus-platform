import unittest
from arabic_nlp.normalization import (normalize_text, strip_diacritics, arabic_ratio,
                                      contains_arabic, detect_script, normalize_digits)
from arabic_nlp.tokenization import (tokenize_words, tokenize_sentences, ngrams,
                                     char_ngrams, tokenize_with_offsets, split_clitics)
from arabic_nlp.stopwords import is_stopword, remove_stopwords, stopword_ratio
from arabic_nlp.morphology import stem, analyze, guess_gender, guess_number, LightStemmer

class TestNormalization(unittest.TestCase):
    def test_strip_diacritics(self):
        self.assertEqual(strip_diacritics("ٱلسَّلَام"), "ٱلسلام")
    def test_alef_and_yeh(self):
        self.assertEqual(normalize_text("إلى المدرسة"), "الي المدرسة")
    def test_teh_marbuta_optional(self):
        self.assertEqual(normalize_text("مدرسة", teh_marbuta=True), "مدرسه")
        self.assertEqual(normalize_text("مدرسة"), "مدرسة")
    def test_digits(self):
        self.assertEqual(normalize_digits("١٢٣"), "123")
        self.assertEqual(normalize_text("عام ٢٠٢٦"), "عام 2026")
    def test_tatweel_removed(self):
        self.assertEqual(normalize_text("كتـــاب"), "كتاب")
    def test_arabic_ratio(self):
        self.assertEqual(arabic_ratio("كتاب"), 1.0)
        self.assertEqual(arabic_ratio("book"), 0.0)
        self.assertTrue(0 < arabic_ratio("كتاب book") < 1)
    def test_contains_and_script(self):
        self.assertTrue(contains_arabic("hello كتاب"))
        self.assertEqual(detect_script("كتاب جميل"), "arabic")
        self.assertEqual(detect_script("hello world"), "latin")
        self.assertEqual(detect_script("123"), "none")
    def test_empty(self):
        self.assertEqual(normalize_text(""), "")
        self.assertEqual(arabic_ratio(""), 0.0)

class TestTokenization(unittest.TestCase):
    def test_words(self):
        self.assertEqual(tokenize_words("تعلم العربية ممتع"), ["تعلم","العربية","ممتع"])
    def test_words_with_numbers(self):
        self.assertIn("2026", tokenize_words("عام 2026 جميل"))
    def test_sentences(self):
        self.assertEqual(len(tokenize_sentences("ذهب الولد. عاد الولد؟ نعم!")), 3)
    def test_ngrams(self):
        self.assertEqual(ngrams(["ا","ب","ج"], 2), [("ا","ب"),("ب","ج")])
        with self.assertRaises(ValueError):
            ngrams(["ا"], 0)
    def test_char_ngrams(self):
        self.assertEqual(char_ngrams("كتاب", 2), ["كت","تا","اب"])
    def test_offsets(self):
        toks = tokenize_with_offsets("كتاب جميل")
        self.assertEqual(toks[0].start, 0)
        self.assertEqual(toks[1].text, "جميل")
        self.assertEqual(toks[0].kind, "arabic")
    def test_clitics(self):
        self.assertEqual(split_clitics("وكتاب"), ["و","كتاب"])
        self.assertEqual(split_clitics("كتاب"), ["كتاب"])

class TestStopwordsMorphology(unittest.TestCase):
    def test_stopwords(self):
        self.assertTrue(is_stopword("في"))
        self.assertFalse(is_stopword("كتاب"))
        self.assertEqual(remove_stopwords(["في","كتاب","على"]), ["كتاب"])
    def test_stopword_ratio(self):
        self.assertEqual(stopword_ratio(["في","كتاب"]), 0.5)
        self.assertEqual(stopword_ratio([]), 0.0)
    def test_stem_article(self):
        self.assertEqual(stem("الكتاب"), "كتاب")
    def test_stem_suffixes(self):
        self.assertEqual(stem("كتاباتهم"), "كتاب")
        self.assertEqual(stem("المكتبة"), "مكتب")
    def test_stem_short_word_unchanged(self):
        self.assertEqual(stem("باب"), "باب")
    def test_analyze(self):
        info = analyze("الكتاب")
        self.assertTrue(info["has_article"])
        self.assertEqual(info["stem"], "كتاب")
    def test_guess_gender_number(self):
        self.assertEqual(guess_gender("مدرسة"), "feminine")
        self.assertEqual(guess_number("معلمون"), "plural_or_dual")
        self.assertEqual(guess_number("كتاب"), "singular_or_unknown")
    def test_stemmer_class(self):
        self.assertEqual(LightStemmer().stem_tokens(["الكتاب","المدرسة"]), ["كتاب","مدرس"])

if __name__ == "__main__":
    unittest.main()
