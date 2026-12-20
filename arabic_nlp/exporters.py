"""Exporters: JSONL, CSV, CoNLL, Markdown and HTML reports."""
import csv
import html
import io
import json
from .ner import extract_entities
from .statistics import corpus_statistics
from .tokenization import tokenize_words

def to_jsonl(corpus):
    return corpus.to_jsonl()

def to_csv(corpus):
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["id","title","source","dialect","word_count","arabic_ratio","text"])
    for doc in corpus:
        writer.writerow([doc.id, doc.title, doc.source, doc.dialect,
                         doc.word_count, doc.arabic_ratio, doc.text])
    return buf.getvalue()

def to_conll(text):
    """Token-per-line CoNLL with BIO tags from rule-based NER."""
    entities = extract_entities(text)
    lines = []
    for token in tokenize_words(text):
        label = "O"
        for ent in entities:
            if token in ent.text.split():
                label = "B-" + ent.label
                break
        lines.append(token + "\t" + label)
    return "\n".join(lines) + ("\n" if lines else "")

def markdown_report(corpus):
    stats = corpus.stats()
    detail = corpus_statistics(corpus)
    lines = ["# Corpus Report: " + corpus.name, "",
             "- Documents: %d" % stats["documents"],
             "- Total words: %d" % stats["total_words"],
             "- Total sentences: %d" % stats["total_sentences"],
             "- Average words per document: %s" % stats["avg_words_per_doc"],
             "- Average Arabic ratio: %s" % stats["avg_arabic_ratio"],
             "- Vocabulary size: %d" % detail["vocabulary"], "",
             "## Dialects", ""]
    for label, count in sorted(stats["dialects"].items()):
        lines.append("- %s: %d" % (label, count))
    lines += ["", "## Top terms", ""]
    for term, count in detail["top_terms"]:
        lines.append("- %s (%d)" % (term, count))
    lines += ["", "## Documents", ""]
    for doc in corpus:
        lines.append("- **%s** (%s) - %d words, dialect=%s" %
                     (doc.title, doc.id, doc.word_count, doc.dialect))
    return "\n".join(lines) + "\n"

def html_report(corpus):
    stats = corpus.stats()
    rows = "".join(
        "<tr><td>%s</td><td>%s</td><td>%d</td><td>%s</td></tr>" %
        (html.escape(d.id), html.escape(d.title), d.word_count, html.escape(d.dialect))
        for d in corpus)
    return ("<!DOCTYPE html><html lang=\"ar\" dir=\"rtl\"><head><meta charset=\"utf-8\">"
            "<title>Corpus Report</title></head><body>"
            "<h1>Corpus Report: %s</h1><p>Documents: %d | Words: %d</p>"
            "<table><tr><th>id</th><th>title</th><th>words</th><th>dialect</th></tr>%s</table>"
            "</body></html>") % (html.escape(corpus.name), stats["documents"],
                                 stats["total_words"], rows)

def export_corpus(corpus, fmt):
    fmt = (fmt or "").lower()
    if fmt == "jsonl":
        return to_jsonl(corpus)
    if fmt == "csv":
        return to_csv(corpus)
    if fmt in ("md", "markdown"):
        return markdown_report(corpus)
    if fmt == "html":
        return html_report(corpus)
    if fmt == "json":
        return json.dumps([d.to_dict() for d in corpus], ensure_ascii=False, indent=2)
    raise ValueError("unsupported export format: " + fmt)
