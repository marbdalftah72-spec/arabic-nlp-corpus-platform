"""Arabic stopword lists (MSA plus common dialect particles)."""
MSA_STOPWORDS = frozenset("""
في من إلى على عن أن إن ما لا لم لن هو هي كان كانت يكون تكون هذا هذه ذلك تلك
التي الذي الذين مع عند لدى بين غير كل أي بعد قبل عندئذ ثم أو و ف ب ل ك
قد لقد ما زال أصبح بات ظل ليس ليست له لها به بها فيه فيها عليه عليها منه منها
إليه إليها نحن أنا أنت أنتم هم هن يا أيها ذات نفس نحو دون ضد لدى عبر خلال
""".split())
DIALECT_STOPWORDS = frozenset("مش كده كدا علشان عشان هيك شو ليش وين هلق برشا بزاف وايد واجد".split())
ALL_STOPWORDS = MSA_STOPWORDS | DIALECT_STOPWORDS

def is_stopword(word, extra=None):
    pool = ALL_STOPWORDS | set(extra or [])
    return word in pool

def remove_stopwords(tokens, extra=None):
    return [t for t in tokens if not is_stopword(t, extra)]

def stopword_ratio(tokens):
    toks = list(tokens)
    if not toks:
        return 0.0
    return sum(1 for t in toks if is_stopword(t)) / len(toks)

def content_words(tokens, extra=None):
    return remove_stopwords(tokens, extra)
