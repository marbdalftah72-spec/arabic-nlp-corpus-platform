# API reference

## Library

```python
from arabic_nlp import CorpusPlatform, create_platform, analyze_text, normalize_text
from arabic_nlp.corpus import Corpus, Document, ingest_csv, ingest_lines
from arabic_nlp.search import InvertedIndex
from arabic_nlp.persistence import SQLiteStore
from arabic_nlp.annotation import AnnotationSet, cohen_kappa, span_agreement
from arabic_nlp.statistics import tfidf, collocations, word_frequencies
from arabic_nlp.deduplication import find_duplicates, deduplicate
from arabic_nlp.exporters import export_corpus, to_conll, markdown_report
```

### CorpusPlatform

| Method | Returns |
|---|---|
| `add_document(text, title, source, metadata, doc_id)` | document dict |
| `get_document(id)` / `delete_document(id)` / `list_documents(dialect, source)` | dict / dict / list |
| `analyze(text)` | full pipeline dict |
| `search(query, top)` | BM25 results `[{id, title, score}]` |
| `stats()` | corpus stats + TF-IDF + collocations |
| `quality()` | per-document issues and scores |
| `duplicates(threshold)` | near-duplicate pairs |
| `export(fmt)` | jsonl / csv / json / markdown / html string |
| `report()` | Markdown report |
| `health()` | `{status, documents, vocabulary}` |
| `handle(method, path, payload)` | `(status, body)` REST-like dispatch |

### analyze_text(text) keys

`normalized, tokens, content_tokens, stems, sentences, word_count,
sentence_count, arabic_ratio, language, dialect, dialect_scores,
dialect_confidence, sentiment, entities, stopword_ratio, lexical_diversity,
avg_sentence_length, readability, quality_score, issues`

## CLI

`analyze, normalize, tokenize, sentiment, dialect, demo, stats, search,
export, ingest, health` — run `python3 -m arabic_nlp --help`.
