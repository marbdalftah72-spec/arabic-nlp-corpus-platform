# Corpus Card and Data Governance

This document describes how to document any corpus built, cleaned, annotated,
searched, or reported on with this platform. It follows the dataset-card
practice used by leading NLP projects: a corpus is only reusable when its
contents, creation process, limits, and licence are stated plainly.

> Fill one copy of this card per released corpus. Do not publish counts,
> metrics, or licences you have not verified from the actual files.

## 1. Corpus summary

- **Name / version:**
- **Language and variety:** Arabic; state MSA, dialect(s), or mixed, and how
  variety was determined (manual label, classifier, source metadata).
- **Domain / genre:** e.g. news, social text, educational, religious,
  customer support. State what is *not* included.
- **Intended use:** tokenization, morphology, dialect identification,
  retrieval (TF-IDF / BM25), annotation, evaluation, or reporting.
- **Out-of-scope use:** uses the corpus was not collected or consented for.

## 2. Contents

| Field | Value |
|---|---|
| Documents | verified count |
| Tokens (after stated tokenization) | verified count |
| Characters | verified count |
| Splits | train / dev / test sizes, or "no split" |
| Annotation layers | e.g. token, lemma, POS, dialect, sentiment |
| File formats | see `docs/data-formats.md` |

Include one real, short example record (JSON) with every field explained.
Never include private text, credentials, phone numbers, or personal data in
examples.

## 3. Creation and provenance

- **Source:** where the text came from, collection date, and collection method.
- **Rights:** licence or permission for every source, by name. If rights are
  unclear, say so and do not redistribute the text.
- **Cleaning pipeline, in order:** deduplication, boilerplate removal,
  language filtering, and every normalization step actually applied.
- **Normalization decisions:** record each choice explicitly, because Arabic
  normalization is lossy. For every corpus state whether you normalized:
  diacritics (tashkeel), tatweel, alef forms, yaa/alef-maqsura,
  taa-marbuta/haa, Arabic-Indic digits, punctuation, and emoji. Keep the raw
  text alongside the normalized text whenever licence and storage allow.
- **Annotation:** who annotated, guidelines used, adjudication process, and
  inter-annotator agreement if measured. If not measured, write
  "not measured" rather than estimating.

## 4. Considerations and limits

- **Bias and coverage gaps:** dialects, registers, topics, time periods, and
  speaker groups that are under-represented.
- **Known problems:** mislabelled items, OCR errors, duplicated near-copies,
  code-switching, or mixed-script tokens.
- **Privacy:** how personal data was detected and removed, and what residual
  risk remains.
- **Leakage:** confirm near-duplicates do not cross train/test splits, and
  that evaluation text was not used to tune preprocessing.

## 5. Evaluation and reproducibility

- Report the exact command, platform version/commit, Python version, and
  random seed for every published number.
- For retrieval, state the tokenizer, normalization, and ranking function
  (TF-IDF or BM25 with its parameters) next to every score.
- For classification or dialect identification, report per-class results,
  not only a single aggregate score, and name the test split used.
- A result without its split, preprocessing, and command is a claim, not a
  measurement.

## 6. Versioning and citation

- Version corpora immutably (`name-v1.0`, `name-v1.1`); never silently
  overwrite a released corpus. Record changes in `CHANGELOG.md`.
- Publish a checksum (SHA-256) per released file so users can verify they
  have the exact data behind a reported result.
- Provide a citation block naming the corpus, version, author, and year.

## References for this practice

- CAMeL Tools (CAMeL Lab, NYU Abu Dhabi): component-wise Arabic NLP toolkit
  with installation, dataset tiers, guided tour, full CLI/API documentation,
  and a citation block.
- AraBERT (AUB MIND Lab): model variants table with size, pre-segmentation,
  and training-data scale stated next to each variant, plus preprocessing
  requirements.
- Hugging Face dataset cards: structured summary, structure, creation,
  considerations, and additional information sections.
