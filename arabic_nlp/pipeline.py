"""End-to-end analysis pipeline composing every subsystem."""
from .config import PlatformConfig
from .dialect import detect_dialect
from .morphology import stem_tokens
from .ner import extract_entities
from .normalization import arabic_ratio, normalize_text
from .quality import detect_language, quality_score, validate_document
from .sentiment import analyze_sentiment
from .statistics import avg_sentence_length, lexical_diversity, readability
from .stopwords import remove_stopwords, stopword_ratio
from .keywords import extract_keyphrases, extract_keywords
from .summarization import extractive_summary
from .tokenization import tokenize_sentences, tokenize_words
from .transliteration import arabic_to_latin

class Pipeline:
    def __init__(self, config=None):
        self.config = (config or PlatformConfig()).validate()
    def process_text(self, text):
        normalized = normalize_text(text, teh_marbuta=self.config.normalize_teh_marbuta)
        tokens = tokenize_words(normalized)
        content = remove_stopwords(tokens) if self.config.remove_stopwords else tokens
        label, scores, confidence = detect_dialect(text)
        return {
            "text": text,
            "normalized": normalized,
            "tokens": tokens,
            "content_tokens": content,
            "stems": stem_tokens(content),
            "sentences": tokenize_sentences(text),
            "word_count": len(tokens),
            "sentence_count": len(tokenize_sentences(text)),
            "arabic_ratio": round(arabic_ratio(text), 4),
            "language": detect_language(text),
            "dialect": label,
            "dialect_scores": scores,
            "dialect_confidence": confidence,
            "sentiment": analyze_sentiment(text),
            "entities": [e.to_dict() for e in extract_entities(text)],
            "stopword_ratio": round(stopword_ratio(tokens), 4),
            "lexical_diversity": lexical_diversity(text),
            "avg_sentence_length": avg_sentence_length(text),
            "readability": readability(text),
            "quality_score": quality_score(text),
            "keywords": extract_keywords(text, top=5),
            "keyphrases": extract_keyphrases(text, top=5),
            "summary": extractive_summary(text, sentences=1),
            "transliteration": arabic_to_latin(normalized),
            "issues": validate_document(text, self.config.min_words,
                                         self.config.min_arabic_ratio),
        }
    def process_document(self, doc):
        result = self.process_text(doc.text)
        result.update({"id": doc.id, "title": doc.title, "source": doc.source})
        return result
    def process_corpus(self, corpus):
        return [self.process_document(doc) for doc in corpus]

def analyze_text(text, config=None):
    return Pipeline(config).process_text(text)
