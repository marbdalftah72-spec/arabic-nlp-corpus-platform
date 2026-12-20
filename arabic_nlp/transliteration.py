"""Arabic transliteration: readable Latin, reverse mapping and Buckwalter."""
AR_TO_LATIN = {
    "ا":"a","ب":"b","ت":"t","ث":"th","ج":"j","ح":"h","خ":"kh","د":"d","ذ":"dh",
    "ر":"r","ز":"z","س":"s","ش":"sh","ص":"s","ض":"d","ط":"t","ظ":"z","ع":"'",
    "غ":"gh","ف":"f","ق":"q","ك":"k","ل":"l","م":"m","ن":"n","ه":"h","و":"w",
    "ي":"y","ة":"a","ى":"a","ؤ":"'","ئ":"'","ء":"'","آ":"a","أ":"a","إ":"i",
}
LATIN_DIGRAPHS = {"sh":"ش","kh":"خ","th":"ث","dh":"ذ","gh":"غ"}
LATIN_SINGLE = {"a":"ا","b":"ب","t":"ت","j":"ج","h":"ه","d":"د","r":"ر","z":"ز",
                "s":"س","f":"ف","q":"ق","k":"ك","l":"ل","m":"م","n":"ن","w":"و",
                "y":"ي","i":"ي","u":"و","o":"و","e":"ي","p":"ب","g":"ج","v":"ف"}
BUCKWALTER = {
    "ء":"'","آ":"|","أ":">","ؤ":"&","إ":"<","ئ":"}","ا":"A","ب":"b","ة":"p",
    "ت":"t","ث":"v","ج":"j","ح":"H","خ":"x","د":"d","ذ":"*","ر":"r","ز":"z",
    "س":"s","ش":"$","ص":"S","ض":"D","ط":"T","ظ":"Z","ع":"E","غ":"g","ف":"f",
    "ق":"q","ك":"k","ل":"l","م":"m","ن":"n","ه":"h","و":"w","ى":"Y","ي":"y",
}
BUCKWALTER_REVERSE = {v: k for k, v in BUCKWALTER.items()}

def arabic_to_latin(text):
    return "".join(AR_TO_LATIN.get(c, c) for c in (text or ""))

def latin_to_arabic(text):
    src = (text or "").lower()
    out, i = [], 0
    while i < len(src):
        pair = src[i:i+2]
        if pair in LATIN_DIGRAPHS:
            out.append(LATIN_DIGRAPHS[pair]); i += 2
        elif src[i] in LATIN_SINGLE:
            out.append(LATIN_SINGLE[src[i]]); i += 1
        else:
            out.append(src[i]); i += 1
    return "".join(out)

def buckwalter_encode(text):
    return "".join(BUCKWALTER.get(c, c) for c in (text or ""))

def buckwalter_decode(text):
    return "".join(BUCKWALTER_REVERSE.get(c, c) for c in (text or ""))
