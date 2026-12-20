"""Rule-based named-entity recognition for Arabic text."""
import re
from dataclasses import dataclass, asdict

@dataclass(frozen=True)
class Entity:
    text: str
    label: str
    start: int
    end: int
    def to_dict(self):
        return asdict(self)

LOCATIONS = ["القاهرة","الإسكندرية","الرياض","جدة","دبي","أبوظبي","الدوحة","الكويت",
             "بغداد","دمشق","بيروت","عمان","القدس","الخرطوم","تونس","الجزائر",
             "الرباط","طرابلس","صنعاء","مسقط","المنامة","مصر","السعودية","الأردن",
             "سوريا","العراق","لبنان","فلسطين","المغرب","الجزائر","ليبيا","السودان","اليمن","قطر","الإمارات"]
ORG_HINTS = ["جامعة","شركة","مؤسسة","وزارة","مستشفى","مدرسة","معهد","بنك","منظمة","هيئة"]
PERSON_RE = re.compile(r"(?:السيد|الأستاذ|الشيخ|المهندس|الكاتب)\s+([\u0600-\u06FF]+(?:\s+[\u0600-\u06FF]+){0,2})")
DATE_RE = re.compile(r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b|\b\d{4}\b\s*(?:م|هـ|ميلادية|هجرية)?")
NUMBER_RE = re.compile(r"\b\d+(?:[.,]\d+)?\b")
MONEY_RE = re.compile(r"\b\d+(?:[.,]\d+)?\s*(?:جنيه|ريال|درهم|دينار|دولار|يورو)\b")

def extract_entities(text):
    src = text or ""
    found = []
    occupied = []
    def add(ent):
        for s, e in occupied:
            if ent.start < e and s < ent.end:
                return
        occupied.append((ent.start, ent.end))
        found.append(ent)
    for m in MONEY_RE.finditer(src):
        add(Entity(m.group(0), "MONEY", m.start(), m.end()))
    for m in DATE_RE.finditer(src):
        if len(m.group(0).strip()) >= 4:
            add(Entity(m.group(0).strip(), "DATE", m.start(), m.start()+len(m.group(0).strip())))
    for loc in sorted(set(LOCATIONS), key=len, reverse=True):
        for m in re.finditer(re.escape(loc), src):
            add(Entity(loc, "LOCATION", m.start(), m.end()))
    for hint in ORG_HINTS:
        for m in re.finditer(re.escape(hint) + r"\s+[\u0600-\u06FF]+", src):
            add(Entity(m.group(0), "ORGANIZATION", m.start(), m.end()))
    for m in PERSON_RE.finditer(src):
        add(Entity(m.group(1), "PERSON", m.start(1), m.end(1)))
    for m in NUMBER_RE.finditer(src):
        add(Entity(m.group(0), "NUMBER", m.start(), m.end()))
    return sorted(found, key=lambda e: e.start)

def entities_by_label(text):
    out = {}
    for ent in extract_entities(text):
        out.setdefault(ent.label, []).append(ent.text)
    return out
