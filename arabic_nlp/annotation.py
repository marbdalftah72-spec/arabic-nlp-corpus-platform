"""Span annotation, validation and inter-annotator agreement."""
from collections import Counter
from dataclasses import dataclass, asdict
from .errors import ValidationError

@dataclass(frozen=True)
class Span:
    start: int
    end: int
    label: str
    annotator: str = ""
    def text_of(self, document_text):
        return document_text[self.start:self.end]
    def overlaps(self, other):
        return self.start < other.end and other.start < self.end
    def to_dict(self):
        return asdict(self)

def validate_span(span, text_length):
    if span.start < 0 or span.end > text_length or span.start >= span.end:
        raise ValidationError("span out of bounds: %s-%s / %s" % (span.start, span.end, text_length))
    if not span.label:
        raise ValidationError("span label is required")
    return True

class AnnotationSet:
    def __init__(self, document_id, text=""):
        self.document_id = document_id
        self.text = text
        self.spans = []
    def add(self, start, end, label, annotator=""):
        span = Span(start, end, label, annotator)
        if self.text:
            validate_span(span, len(self.text))
        elif start < 0 or start >= end:
            raise ValidationError("invalid span bounds")
        self.spans.append(span)
        return span
    def by_label(self, label):
        return [s for s in self.spans if s.label == label]
    def label_distribution(self):
        return dict(Counter(s.label for s in self.spans))
    def overlapping_pairs(self):
        pairs = []
        for i, a in enumerate(self.spans):
            for b in self.spans[i+1:]:
                if a.overlaps(b):
                    pairs.append((a, b))
        return pairs
    def to_dict(self):
        return {"document_id": self.document_id, "spans": [s.to_dict() for s in self.spans]}

def cohen_kappa(labels_a, labels_b):
    """Cohen kappa for two equal-length label sequences."""
    a, b = list(labels_a), list(labels_b)
    if len(a) != len(b) or not a:
        raise ValidationError("label sequences must be non-empty and equal length")
    n = len(a)
    observed = sum(1 for x, y in zip(a, b) if x == y) / n
    ca, cb = Counter(a), Counter(b)
    expected = sum((ca[k]/n) * (cb[k]/n) for k in set(ca) | set(cb))
    if expected == 1.0:
        return 1.0
    return round((observed - expected) / (1 - expected), 4)

def percent_agreement(labels_a, labels_b):
    a, b = list(labels_a), list(labels_b)
    if len(a) != len(b) or not a:
        raise ValidationError("label sequences must be non-empty and equal length")
    return round(sum(1 for x, y in zip(a, b) if x == y) / len(a), 4)

def span_agreement(spans_a, spans_b):
    """Exact-match span F1 between two annotators."""
    set_a = {(s.start, s.end, s.label) for s in spans_a}
    set_b = {(s.start, s.end, s.label) for s in spans_b}
    if not set_a and not set_b:
        return {"precision": 1.0, "recall": 1.0, "f1": 1.0}
    tp = len(set_a & set_b)
    precision = tp / len(set_b) if set_b else 0.0
    recall = tp / len(set_a) if set_a else 0.0
    f1 = 2*precision*recall/(precision+recall) if precision+recall else 0.0
    return {"precision": round(precision,4), "recall": round(recall,4), "f1": round(f1,4)}
