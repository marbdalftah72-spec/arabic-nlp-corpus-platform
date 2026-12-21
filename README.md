# Arabic NLP Corpus Platform

A runnable, standard-library-only Python platform for building,
cleaning, annotating, searching and reporting on Arabic text corpora.
No third-party dependencies: everything runs on a stock Python 3.9+.

## Subsystems

| Area | Module | What it does |
|---|---|---|
| Normalization | `arabic_nlp.normalization` | diacritics/tatweel stripping, alef/yeh/teh-marbuta/hamza folding, Arabic-Indic digits, script detection |
| Tokenization | `arabic_nlp.tokenization` | word/sentence/char tokens with offsets, n-grams, char n-grams, clitic splitting |
| Stopwords | `arabic_nlp.stopwords` | MSA + dialect stopword lists, removal, ratios |
| Morphology | `arabic_nlp.morphology` | transparent light stemmer, prefix/suffix stripping, gender/number guessing |
| Dialect | `arabic_nlp.dialect` | Egyptian / Levantine / Gulf / Maghrebi / MSA marker-based identification |
| Sentiment | `arabic_nlp.sentiment` | lexicon sentiment with negation window and intensifiers |
| NER | `arabic_nlp.ner` | rule-based PERSON / LOCATION / ORGANIZATION / DATE / MONEY / NUMBER |
| Corpus | `arabic_nlp.corpus` | `Document` + `Corpus`, JSONL/CSV/lines/directory ingestion |
| Annotation | `arabic_nlp.annotation` | spans, validation, Cohen kappa, percent agreement, span F1 |
| Statistics | `arabic_nlp.statistics` | frequencies, TF-IDF, PMI collocations, TTR, hapax, readability |
| Search | `arabic_nlp.search` | inverted index, BM25 ranking, boolean AND/OR |
| Deduplication | `arabic_nlp.deduplication` | word shingles, Jaccard, SHA-256 fingerprints |
| Quality | `arabic_nlp.quality` | validation issues, language detection, 0-100 quality score |
| Export | `arabic_nlp.exporters` | JSONL, CSV, JSON, CoNLL (BIO), Markdown and HTML reports |
| Persistence | `arabic_nlp.persistence` | SQLite store with CRUD, filtering, title search |
| Pipeline | `arabic_nlp.pipeline` | one-call end-to-end text/document/corpus analysis |
| API | `arabic_nlp.api` | `CorpusPlatform` facade + REST-like `handle(method, path, payload)` dispatcher |
| CLI | `arabic_nlp.cli` | `arabic-nlp` command with 14 subcommands |
| Transliteration | `arabic_nlp.transliteration` | Arabic→Latin, Latin→Arabic, Buckwalter encode/decode |
| Keywords | `arabic_nlp.keywords` | keyword ranking + RAKE-style keyphrases |
| Summarization | `arabic_nlp.summarization` | extractive sentence-scored summaries |
| Similarity | `arabic_nlp.similarity` | TF cosine similarity, nearest neighbours, greedy clustering |
| Language model | `arabic_nlp.language_model` | n-gram LM, add-k smoothing, perplexity, generation |
| Config/errors | `arabic_nlp.config`, `arabic_nlp.errors` | validated config, typed errors |

## Quick start

```bash
cd project13-arabic-nlp-corpus-platform
python3 -m arabic_nlp demo
python3 -m arabic_nlp analyze "القاهرة مدينة جميلة ومفيدة جدا"
python3 -m arabic_nlp sentiment "هذا كتاب رائع وممتع"
python3 -m arabic_nlp dialect "أنا عايز أروح دلوقتي علشان الجو حلو"
python3 -m arabic_nlp normalize "ٱلسَّلَامُ عَلَيْكُمْ ١٢٣"
python3 -m arabic_nlp tokenize "تعلم العربية ممتع. القراءة مفيدة!"
python3 -m arabic_nlp health
```

## Python API

```python
from arabic_nlp import CorpusPlatform, analyze_text

platform = CorpusPlatform("news", db_path="corpus.db")   # SQLite persistence
platform.add_document("القاهرة مدينة تاريخية كبيرة", title="القاهرة", source="news")
platform.add_document("تعلم العربية ممتع ومفيد جدا", title="تعلم", source="blog")

print(platform.search("القاهرة"))          # BM25 ranked results
print(platform.stats())                    # counts, dialects, TF-IDF, collocations
print(platform.quality())                  # per-document issues + scores
print(platform.duplicates())               # near-duplicate pairs
print(platform.report())                   # Markdown report
print(analyze_text("أنا عايز أروح دلوقتي"))  # full pipeline dict

# REST-like dispatcher (no network needed; mount behind any adapter)
status, body = platform.handle("POST", "/documents", {"text": "نص عربي جديد هنا"})
status, body = platform.handle("GET", "/search", {"q": "عربي"})
status, body = platform.handle("GET", "/health")
print(platform.similar("d1"), platform.clusters(), platform.summaries())
```

Routes: `GET /health`, `POST|GET /documents`, `GET|DELETE /documents/<id>`,
`POST /analyze`, `GET /search`, `GET /stats`, `GET /quality`,
`GET /duplicates`, `GET /report`, `GET /export`.

## Corpus files

JSONL, one document per line:

```json
{"id": "d1", "title": "القاهرة", "source": "news", "text": "القاهرة مدينة كبيرة"}
```

```bash
python3 -m arabic_nlp stats examples/sample_corpus.jsonl
python3 -m arabic_nlp search examples/sample_corpus.jsonl القاهرة
python3 -m arabic_nlp export examples/sample_corpus.jsonl --format markdown
python3 -m arabic_nlp export examples/sample_corpus.jsonl --format csv
```

## Tests

```bash
python3 -m unittest discover -s tests -v
```

100 tests cover every subsystem: normalization, tokenization, morphology,
dialect, sentiment, NER, corpus ingestion, annotation agreement, statistics,
BM25 search, deduplication, quality, exporters, SQLite persistence, the
pipeline, the API dispatcher and the CLI.

## Design notes

- **Transparent rules, no black boxes.** The stemmer, dialect detector,
  sentiment lexicon and NER are documented heuristics you can read and tune;
  they do not claim lexicon-grade root extraction or ML accuracy.
- **Normalization is configurable** (`PlatformConfig`) and applied
  consistently by indexing, search, statistics and deduplication, so a query
  written with إ/ى/١٢٣ still matches text written with ا/ي/123.
- **Validation:** documents reject empty text, spans reject
  out-of-bounds offsets, config rejects out-of-range values, and the API
  dispatcher returns 400/404 instead of raising.
- See `docs/` for architecture, API reference, data formats and a tuning guide.

## License

MIT — see [LICENSE](LICENSE).


## 🖼️ Project Snapshot

<p align="center"><img src="https://capsule-render.vercel.app/api?type=waving&color=0:11998e,100:38ef7d&height=160&section=header&text=Arabic%20NLP%20Corpus%20Platform&fontSize=36&fontColor=ffffff&animation=fadeIn" alt="Arabic NLP Corpus Platform cover" width="100%"/></p>

<p align="center"><a href="https://github.com/marbdalftah72-spec/arabic-nlp-corpus-platform"><img src="https://github-readme-stats.vercel.app/api/pin/?username=marbdalftah72-spec&repo=arabic-nlp-corpus-platform&theme=tokyonight&hide_border=true" alt="Arabic NLP Corpus Platform card"/></a></p>

<p align="center"><a href="https://marbdalftah72-spec.github.io/portfolio/">🌐 Portfolio</a> · <a href="https://github.com/marbdalftah72-spec">GitHub Profile</a></p>
