"""N-gram language model with add-k smoothing, perplexity and generation."""
import math
import random
from collections import Counter, defaultdict
from .normalization import normalize_text
from .tokenization import tokenize_words

class NGramLanguageModel:
    def __init__(self, n=2, smoothing=0.1):
        if n < 1:
            raise ValueError("n must be >= 1")
        self.n = n
        self.smoothing = smoothing
        self.counts = defaultdict(Counter)      # context -> Counter(next)
        self.context_totals = Counter()
        self.vocabulary = set()
    def _tokens(self, text):
        return ["<s>"] * (self.n - 1) + tokenize_words(normalize_text(text)) + ["</s>"]
    def train(self, texts):
        for text in texts:
            toks = self._tokens(text)
            self.vocabulary.update(toks)
            for i in range(self.n - 1, len(toks)):
                context = tuple(toks[i-(self.n-1):i]) if self.n > 1 else ()
                self.counts[context][toks[i]] += 1
                self.context_totals[context] += 1
        return self
    def probability(self, context, word):
        context = tuple(context)[-(self.n-1):] if self.n > 1 else ()
        vocab = max(1, len(self.vocabulary))
        count = self.counts.get(context, Counter()).get(word, 0)
        total = self.context_totals.get(context, 0)
        return (count + self.smoothing) / (total + self.smoothing * vocab)
    def log_probability(self, text):
        toks = self._tokens(text)
        total = 0.0
        for i in range(self.n - 1, len(toks)):
            context = tuple(toks[i-(self.n-1):i]) if self.n > 1 else ()
            total += math.log(self.probability(context, toks[i]))
        return total
    def perplexity(self, text):
        toks = self._tokens(text)
        predicted = max(1, len(toks) - (self.n - 1))
        return round(math.exp(-self.log_probability(text) / predicted), 4)
    def generate(self, seed_word=None, length=10, seed=42):
        rng = random.Random(seed)
        context = ["<s>"] * (self.n - 1)
        out = []
        if seed_word:
            out.append(seed_word)
            context = (context + [seed_word])[-(self.n-1):] if self.n > 1 else []
        for _ in range(length):
            options = self.counts.get(tuple(context), Counter())
            if not options:
                break
            words = list(options)
            nxt = rng.choices(words, weights=[options[w] for w in words])[0]
            if nxt == "</s>":
                break
            out.append(nxt)
            context = (context + [nxt])[-(self.n-1):] if self.n > 1 else []
        return " ".join(out)
