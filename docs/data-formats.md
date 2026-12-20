# Data formats

## JSONL corpus (canonical)

One JSON object per line; `text` is required, everything else optional:

```json
{"id": "d1", "title": "القاهرة", "source": "news", "text": "القاهرة مدينة كبيرة", "metadata": {"year": 2026}}
```

Exported JSONL adds computed fields: `word_count`, `sentence_count`,
`arabic_ratio`, `dialect`. Import ignores unknown computed fields safely
because only `id/title/source/text/metadata` are read back.

## CSV

Export columns: `id,title,source,dialect,word_count,arabic_ratio,text`.
Import (`ingest_csv`) requires a `text` column; `title` is optional.

## CoNLL

`to_conll(text)` emits `token<TAB>B-LABEL|O` lines using rule-based NER,
suitable as a starting point for manual annotation correction.

## SQLite

Table `documents(id, title, source, text, metadata-json)` with an index on
`source`. `SQLiteStore` supports CRUD, source filtering, pagination,
title substring search and whole-corpus save/load.
