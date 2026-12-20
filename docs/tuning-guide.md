# Tuning guide

- **Teh marbuta folding** (`PlatformConfig(normalize_teh_marbuta=True)`)
  merges ة/ه variants — helpful for dialect-heavy corpora, lossy for MSA.
- **Stopwords**: pass `extra=[...]` to `remove_stopwords` /
  `is_stopword` for domain terms; statistics and TF-IDF already drop the
  built-in MSA + dialect lists.
- **Dialect markers** live in `arabic_nlp.dialect.DIALECT_MARKERS`; add
  regional vocabulary there. Detection is marker counting, so longer
  documents classify more reliably.
- **Sentiment lexicons** live in `arabic_nlp.sentiment.POSITIVE/NEGATIVE`;
  negation flips polarity within a two-token window, intensifiers double
  the weight.
- **NER gazetteer**: extend `arabic_nlp.ner.LOCATIONS` and `ORG_HINTS`.
- **Duplicate threshold**: 0.8 catches lightly edited copies; 0.95 keeps
  only near-identical texts. Shingle size trades sensitivity for speed.
- **BM25** `k1`/`b` are constructor parameters of `InvertedIndex`.
- **Quality gates**: `min_words` and `min_arabic_ratio` in
  `PlatformConfig` control which documents are flagged.
