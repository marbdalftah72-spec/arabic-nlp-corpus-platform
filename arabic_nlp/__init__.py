"""Arabic NLP Corpus Platform.

Subsystems: normalization, tokenization, stopwords, light morphology,
dialect identification, sentiment, rule-based NER, corpus containers and
ingestion, annotation and agreement, statistics (TF-IDF, PMI collocations),
BM25 search, near-duplicate detection, quality validation, exporters,
SQLite persistence, an end-to-end pipeline, an API-like facade and a CLI.
Standard library only.
"""
__version__ = "1.0.0"
from .api import CorpusPlatform, create_platform
from .corpus import Corpus, Document
from .normalization import normalize_text
from .pipeline import Pipeline, analyze_text
from .search import InvertedIndex
__all__ = ["CorpusPlatform", "create_platform", "Corpus", "Document",
           "normalize_text", "Pipeline", "analyze_text", "InvertedIndex", "__version__"]
