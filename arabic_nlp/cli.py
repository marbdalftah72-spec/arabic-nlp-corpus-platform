"""Command-line interface: arabic-nlp <command> ..."""
import argparse
import json
import sys
from .api import CorpusPlatform
from .corpus import Corpus
from .dialect import detect_dialect
from .exporters import export_corpus
from .normalization import normalize_text
from .pipeline import analyze_text
from .search import InvertedIndex
from .sentiment import analyze_sentiment
from .keywords import extract_keywords
from .summarization import extractive_summary
from .tokenization import tokenize_words
from .transliteration import arabic_to_latin, buckwalter_encode

DEMO_TEXTS = [
    ("القاهرة مدينة كبيرة", "القاهرة مدينة كبيرة وتاريخية، وهي عاصمة مصر منذ قرون طويلة."),
    ("تعلم اللغة", "تعلم اللغة العربية ممتع ومفيد جدا، والقراءة اليومية تبني مفردات قوية."),
    ("لهجة مصرية", "أنا عايز أروح دلوقتي علشان الجو حلو قوي وكمان عندي وقت كتير."),
    ("خبر اقتصادي", "أعلنت شركة النور عن نجاح كبير وفوز مهم في السوق خلال عام 2026."),
]

def build_demo_platform():
    platform = CorpusPlatform("demo")
    for title, text in DEMO_TEXTS:
        platform.add_document(text, title=title, source="demo")
    return platform

def _print_json(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2))

def build_parser():
    parser = argparse.ArgumentParser(prog="arabic-nlp",
                                     description="Arabic NLP Corpus Platform")
    sub = parser.add_subparsers(dest="command", required=True)
    for name, help_text in [("analyze","full pipeline analysis"),
                            ("normalize","normalize text"),
                            ("tokenize","tokenize text"),
                            ("sentiment","sentiment analysis"),
                            ("dialect","dialect detection"),
                            ("keywords","keyword extraction"),
                            ("summarize","extractive summary"),
                            ("transliterate","Arabic to Latin transliteration")]:
        p = sub.add_parser(name, help=help_text)
        p.add_argument("text")
    p = sub.add_parser("demo", help="run the built-in demo corpus")
    p.add_argument("--query", default="القاهرة")
    p = sub.add_parser("stats", help="statistics for a JSONL corpus file")
    p.add_argument("path")
    p = sub.add_parser("search", help="BM25 search inside a JSONL corpus file")
    p.add_argument("path"); p.add_argument("query"); p.add_argument("--top", type=int, default=10)
    p = sub.add_parser("export", help="export a JSONL corpus file")
    p.add_argument("path"); p.add_argument("--format", default="markdown")
    p = sub.add_parser("ingest", help="ingest a text file and print its analysis")
    p.add_argument("path")
    sub.add_parser("health", help="platform health check")
    return parser

def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.command == "analyze":
        _print_json(analyze_text(args.text))
    elif args.command == "normalize":
        print(normalize_text(args.text))
    elif args.command == "tokenize":
        _print_json(tokenize_words(normalize_text(args.text)))
    elif args.command == "sentiment":
        _print_json(analyze_sentiment(args.text))
    elif args.command == "dialect":
        label, scores, confidence = detect_dialect(args.text)
        _print_json({"dialect": label, "scores": scores, "confidence": confidence})
    elif args.command == "keywords":
        _print_json(extract_keywords(args.text))
    elif args.command == "summarize":
        print(extractive_summary(args.text, sentences=2))
    elif args.command == "transliterate":
        _print_json({"latin": arabic_to_latin(args.text),
                     "buckwalter": buckwalter_encode(args.text)})
    elif args.command == "demo":
        platform = build_demo_platform()
        _print_json({"health": platform.health(), "stats": platform.stats(),
                     "search": platform.search(args.query),
                     "quality": platform.quality()})
        print(platform.report())
    elif args.command == "stats":
        corpus = Corpus.load_jsonl(args.path)
        platform = CorpusPlatform(corpus.name)
        for doc in corpus:
            platform.corpus.add(doc); platform.index.add(doc.id, doc.text, doc.title)
        _print_json(platform.stats())
    elif args.command == "search":
        corpus = Corpus.load_jsonl(args.path)
        index = InvertedIndex().add_corpus(corpus)
        _print_json(index.search(args.query, top=args.top))
    elif args.command == "export":
        corpus = Corpus.load_jsonl(args.path)
        print(export_corpus(corpus, args.format))
    elif args.command == "ingest":
        with open(args.path, encoding="utf-8") as fh:
            _print_json(analyze_text(fh.read()))
    elif args.command == "health":
        _print_json(build_demo_platform().health())
    return 0

if __name__ == "__main__":
    sys.exit(main())
