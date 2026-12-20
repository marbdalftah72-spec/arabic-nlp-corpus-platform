"""Lexicon-based Arabic sentiment with negation and intensifiers."""
from .normalization import normalize_text
from .tokenization import tokenize_words

POSITIVE = {normalize_text(w) for w in """
جميل رائع ممتاز سعيد حب أحب نجاح ناجح أفضل أحسن جيد عظيم مبهر مبهج فرح
سرور أمل تفاؤل إنجاز فوز قوي مبدع لطيف كريم صادق مفيد سهل سريع نظيف
""".split()}
NEGATIVE = {normalize_text(w) for w in """
سيئ حزين كره أكره فشل فاشل أسوأ ضعيف قبيح مؤلم غضب خوف قلق مشكلة صعب
بطيء قذر ظلم فساد خسارة هزيمة ممل مزعج خطأ كارثة أزمة عنف
""".split()}
NEGATIONS = {normalize_text(w) for w in "لا ما مش ليس ليست لم لن غير".split()}
INTENSIFIERS = {normalize_text(w) for w in "جدا جداً قوي أوي كثيراً للغاية تماما".split()}

def analyze_sentiment(text):
    toks = tokenize_words(normalize_text(text))
    pos = neg = 0
    hits = []
    for i, tok in enumerate(toks):
        polarity = 0
        if tok in POSITIVE:
            polarity = 1
        elif tok in NEGATIVE:
            polarity = -1
        if not polarity:
            continue
        window = toks[max(0, i-2):i]
        if any(w in NEGATIONS for w in window):
            polarity = -polarity
        weight = 2 if (i+1 < len(toks) and toks[i+1] in INTENSIFIERS) else 1
        if polarity > 0:
            pos += weight
        else:
            neg += weight
        hits.append({"token": tok, "polarity": polarity, "weight": weight})
    score = pos - neg
    label = "positive" if score > 0 else "negative" if score < 0 else "neutral"
    total = pos + neg
    return {"label": label, "score": score, "positive": pos, "negative": neg,
            "confidence": round(abs(score)/total, 4) if total else 0.0, "hits": hits}

def sentiment_label(text):
    return analyze_sentiment(text)["label"]
