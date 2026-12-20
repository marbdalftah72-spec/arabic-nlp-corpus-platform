"""Runnable demo: python3 examples/demo.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from arabic_nlp import CorpusPlatform, analyze_text

def main():
    platform = CorpusPlatform("demo")
    platform.add_document("القاهرة مدينة تاريخية كبيرة وعاصمة مصر", title="القاهرة", source="news")
    platform.add_document("تعلم العربية ممتع ومفيد جدا للقراءة والكتابة", title="تعلم", source="blog")
    platform.add_document("أنا عايز أروح دلوقتي علشان الجو حلو قوي", title="لهجة", source="social")
    print("health:", platform.health())
    print("search القاهرة:", platform.search("القاهرة"))
    print("stats:", platform.stats()["documents"], "documents")
    print("analysis:", analyze_text("هذا كتاب رائع ومفيد جدا")["sentiment"])
    print(platform.report())

if __name__ == "__main__":
    main()
