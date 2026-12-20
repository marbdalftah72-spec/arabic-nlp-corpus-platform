"""Platform configuration with validation."""
from dataclasses import dataclass, asdict
from .errors import ValidationError

@dataclass
class PlatformConfig:
    normalize_teh_marbuta: bool = False
    remove_stopwords: bool = True
    min_words: int = 3
    min_arabic_ratio: float = 0.3
    duplicate_threshold: float = 0.8
    search_top_k: int = 10
    def validate(self):
        if self.min_words < 0:
            raise ValidationError("min_words must be >= 0")
        if not 0.0 <= self.min_arabic_ratio <= 1.0:
            raise ValidationError("min_arabic_ratio must be in [0,1]")
        if not 0.0 <= self.duplicate_threshold <= 1.0:
            raise ValidationError("duplicate_threshold must be in [0,1]")
        if self.search_top_k <= 0:
            raise ValidationError("search_top_k must be positive")
        return self
    def to_dict(self):
        return asdict(self)
    @classmethod
    def from_dict(cls, data):
        known = {f for f in cls.__dataclass_fields__}
        unknown = set(data or {}) - known
        if unknown:
            raise ValidationError("unknown config keys: " + ", ".join(sorted(unknown)))
        return cls(**(data or {})).validate()
