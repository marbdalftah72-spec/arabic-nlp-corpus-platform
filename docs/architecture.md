# Architecture

```
text / files ──> ingestion (corpus) ──> Document / Corpus
                                          │
        ┌──────────────┬──────────────────┼──────────────────┐
   normalization   tokenization      annotation          quality
        │              │                  │                  │
   morphology      stopwords          agreement        validation
        │              │             (kappa, F1)         scoring
   dialect ── sentiment ── NER ── statistics ── search (BM25)
                                          │
                        deduplication ── exporters ── persistence (SQLite)
                                          │
                              pipeline ── api facade ── CLI
```

## Layers

1. **Text layer** (`normalization`, `tokenization`, `stopwords`,
   `morphology`): pure functions, no state. Everything above consumes
   normalized tokens so spelling variants collapse consistently.
2. **Analysis layer** (`dialect`, `sentiment`, `ner`, `statistics`,
   `quality`): documented heuristics over the text layer.
3. **Corpus layer** (`corpus`, `annotation`, `search`, `deduplication`,
   `exporters`, `persistence`): stateful containers, the inverted index,
   and durable storage.
4. **Interface layer** (`pipeline`, `api`, `cli`): composition only; no
   business logic lives here, so the CLI, the REST-like dispatcher and
   library callers all share identical behaviour.

## Invariants

- A `Document` always has non-empty text and a unique id inside its corpus.
- The index and the SQLite store are updated in the same call that mutates
  the corpus (`CorpusPlatform.add_document` / `delete_document`).
- Exporters never mutate the corpus.
- All errors are typed (`ValidationError`, `NotFoundError`,
  `DuplicateError`) and converted to status codes at the API boundary.
