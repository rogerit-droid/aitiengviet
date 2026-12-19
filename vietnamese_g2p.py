"""Dialect-aware Vietnamese syllable parsing for the Phong Thu SVS front-end.

The output is a research representation, not a checkpoint phoneme inventory.
IPA is broad/approximate and requires native-speaker review before training.
"""
from __future__ import annotations
import re
import unicodedata

DIALECTS = {"north", "central_hue", "south"}
TONES = {"\u0300":"huyen", "\u0301":"sac", "\u0309":"hoi", "\u0303":"nga", "\u0323":"nang"}
ONSETS = ("ngh","ch","gh","gi","kh","ng","nh","ph","th","tr","qu","b","c","d","đ","g","h","k","l","m","n","p","r","s","t","v","x")
CODAS = ("ng","nh","ch","c","m","n","p","t")
VOWELS = set("aăâeêioôơuưy")
VOWEL_IPA = {
 "a":"aː","ă":"ă","â":"ə","e":"ɛ","ê":"e","i":"i","y":"i","o":"ɔ","ô":"o","ơ":"ɤ","u":"u","ư":"ɯ",
 "ai":"aːj","ao":"aːw","au":"aw","ay":"ăj","âu":"əw","ây":"əj","eo":"ɛw","êu":"ew",
 "ia":"iə","iê":"iə","ya":"iə","yê":"iə","iu":"iw","iêu":"iəw","yêu":"iəw",
 "oa":"waː","oai":"waːj","oe":"wɛ","oi":"ɔj","ôi":"oj","ơi":"ɤj",
 "ua":"uə","uâ":"uə","uê":"we","ui":"uj","ưi":"ɯj","ưu":"ɯw","ưa":"ɯə","ươ":"ɯə",
 "ươi":"ɯəj","ươu":"ɯəw","uô":"uə","uy":"uj","uya":"wiə","uyê":"wiə","uây":"wəj","uôi":"uəj"
}
ONSET_IPA = {"b":"ɓ","c":"k","k":"k","đ":"ɗ","g":"ɣ","gh":"ɣ","h":"h","kh":"x","l":"l","m":"m","n":"n","ng":"ŋ","ngh":"ŋ","nh":"ɲ","ph":"f","th":"tʰ","tr":"ʈ","ch":"c","p":"p","t":"t","v":"v","x":"s","s":"ʂ"}
CODA_IPA = {"c":"k̚","ch":"c̚","m":"m","n":"n","ng":"ŋ","nh":"ɲ","p":"p̚","t":"t̚"}
TONE_CONTOURS = {
 "north":{"ngang":[0,0],"sac":[0,2],"huyen":[0,-2],"hoi":[0,1,-1],"nga":[0,2,0],"nang":[0,-2,-3]},
 "central_hue":{"ngang":[0,0],"sac":[0,2],"huyen":[0,-2],"hoi":[0,1,-1],"nga":[0,2,0],"nang":[0,-2,-3]},
 "south":{"ngang":[0,0],"sac":[0,2],"huyen":[0,-2],"hoi":[0,-1],"nga":[0,2],"nang":[0,-2,-3]}
}

def _strip_tone(text):
    decomposed = unicodedata.normalize("NFD", text)
    tone = next((name for mark,name in TONES.items() if mark in decomposed), "ngang")
    base = "".join(ch for ch in decomposed if ch not in TONES)
    return unicodedata.normalize("NFC", base), tone

def _clean(value):
    token = unicodedata.normalize("NFC", str(value).strip().casefold())
    return re.sub(r"^[^\wđ]+|[^\wđ]+$", "", token, flags=re.UNICODE)

def analyze_syllable(token, dialect="north"):
    """Parse one written syllable using north, central_hue, or south profile."""
    if dialect not in DIALECTS:
        raise ValueError(f"Dialect không hợp lệ: {dialect}")
    original = _clean(token)
    plain, tone = _strip_tone(original)
    onset = next((x for x in ONSETS if plain.startswith(x)), "")
    rest = plain[len(onset):]
    coda = next((x for x in CODAS if rest.endswith(x) and len(rest)>len(x)), "")
    nucleus = rest[:-len(coda)] if coda else rest

    # Vietnamese "gi" spelling: preserve the /i/ nucleus in standalone
    # gi syllables and restore the iê nucleus before a written ê.
    if onset == "gi":
        if not rest:
            nucleus = "i"
        elif nucleus.startswith("ê"):
            nucleus = "i" + nucleus

    valid = bool(nucleus) and all(ch in VOWELS for ch in nucleus)
    vowel_ipa = VOWEL_IPA.get(nucleus)
    needs_review = not valid or vowel_ipa is None or not original
    onset_ipa = ONSET_IPA.get(onset, "")
    if onset in ("gi","d"):
        onset_ipa = {"north":"z","central_hue":"j","south":"j"}[dialect]
    elif onset == "r":
        onset_ipa = {"north":"z","central_hue":"r","south":"r"}[dialect]
    elif onset == "qu":
        onset_ipa = "kw"
    coda_ipa = CODA_IPA.get(coda, "")
    if dialect == "south" and coda == "ch":
        coda_ipa = "k̚"
    elif dialect == "south" and coda == "nh":
        coda_ipa = "ŋ"
    ipa = " ".join(x for x in (onset_ipa, vowel_ipa or "", coda_ipa) if x)
    return {
      "text":original,"normalized":plain,"onset":onset,"nucleus":nucleus,"coda":coda,
      "tone":tone,"dialect":dialect,
      "orthographic_tokens":([f"O:{onset}"] if onset else []) + ([f"V:{nucleus}"] if nucleus else []) + ([f"C:{coda}"] if coda else []),
      "phoneme_tokens":([onset_ipa] if onset_ipa else []) + ([vowel_ipa] if vowel_ipa else []) + ([coda_ipa] if coda_ipa else []),
      "onset_ipa_approx":onset_ipa,"nucleus_ipa_approx":vowel_ipa or "","coda_ipa_approx":coda_ipa,
      "ipa_approx":ipa,"tone_contour_hint":list(TONE_CONTOURS[dialect][tone]),
      "ipa_is_approximate":True,"needs_review":needs_review
    }

def annotate_notes(notes, dialect="north"):
    return [{**note,"syllable":analyze_syllable(note["lyric"],dialect)} for note in notes]
