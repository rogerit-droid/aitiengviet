"""Vietnamese syllable analysis for SVS front-end alignment.
NOT a pretrained phonemizer. Output is orthographic segments and tone;
runner must map these to the exact phoneme dictionary of its checkpoint.
"""
import re
import unicodedata

TONES = {'\u0300': 'huyen', '\u0301': 'sac', '\u0309': 'hoi', '\u0303': 'nga', '\u0323': 'nang'}
ONSETS = ('ngh', 'ng', 'gh', 'gi', 'kh', 'nh', 'ph', 'th', 'tr', 'ch', 'qu',
          'b','c','d','đ','g','h','k','l','m','n','p','r','s','t','v','x')
CODAS = ('ng','nh','ch','c','m','n','p','t')
# Keep tone removal and the Vietnamese vowel quality marks separate.

def analyze_syllable(token):
    token = unicodedata.normalize('NFC', str(token).strip().lower())
    token = re.sub(r'^[^\wđ]+|[^\wđ]+$', '', token, flags=re.UNICODE)
    decomposed = unicodedata.normalize('NFD', token)
    tone = next((name for mark, name in TONES.items() if mark in decomposed), 'ngang')
    plain = unicodedata.normalize('NFC', ''.join(ch for ch in decomposed if ch not in TONES))
    onset = next((c for c in ONSETS if plain.startswith(c)), '')
    rest = plain[len(onset):]
    coda = next((c for c in CODAS if rest.endswith(c) and len(rest)>len(c)), '')
    nucleus = rest[:-len(coda)] if coda else rest
    # "gi" and "qu" have ambiguous glide/vowel boundaries; preserve original spelling.
    valid = bool(nucleus and re.search(r'[aăâeêioôơuưy]', nucleus))
    return {'text':token,'normalized':plain,'onset':onset,'nucleus':nucleus,
            'coda':coda,'tone':tone,'needs_review':not valid or onset in ('gi','qu')}


def annotate_notes(notes):
    return [{**n, 'syllable':analyze_syllable(n['lyric'])} for n in notes]
