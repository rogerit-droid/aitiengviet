"""Deterministic front-end timing proposal for lyric syllables and MIDI notes.

Not a DiffSinger duration predictor. Calibrate segment ratios against a selected,
licensed acoustic checkpoint and aligned singing data before production use.
"""
from __future__ import annotations
import math
from vietnamese_g2p import analyze_syllable, DIALECTS

def _number(value, name):
    try: result=float(value)
    except (TypeError,ValueError): raise ValueError(f"{name} phải là số.") from None
    if not math.isfinite(result): raise ValueError(f"{name} phải là số hữu hạn.")
    return result

def align_notes(notes, dialect="north"):
    if dialect not in DIALECTS: raise ValueError(f"Dialect không hợp lệ: {dialect}")
    if not isinstance(notes,list) or not notes: raise ValueError("Cần ít nhất một nốt MIDI.")
    aligned, timeline=[],[]
    previous_end=-1.0
    for index,note in enumerate(notes):
        if not isinstance(note,dict) or not isinstance(note.get("lyric"),str):
            raise ValueError(f"Nốt {index+1}: thiếu lời ca.")
        lyric=note["lyric"].strip()
        if not lyric or any(ch.isspace() for ch in lyric):
            raise ValueError(f"Nốt {index+1}: mỗi nốt phải chứa đúng một âm tiết.")
        midi=_number(note.get("midi"),"midi")
        start=_number(note.get("start"),"start")
        duration=_number(note.get("duration"),"duration")
        if not 0<=midi<=127 or start<0 or duration<=0 or duration>30:
            raise ValueError(f"Nốt {index+1}: MIDI, thời điểm hoặc thời lượng ngoài giới hạn.")
        if start<previous_end-1e-6:
            raise ValueError("Các nốt giọng hát bị chồng lấn hoặc chưa sắp theo thời gian.")
        previous_end=start+duration
        syllable=analyze_syllable(lyric,dialect)
        if syllable["needs_review"]:
            raise ValueError(f"Âm tiết '{lyric}' chưa phân tích chắc chắn; cần rà soát thủ công.")
        parts=[]
        if syllable["onset"]: parts.append(("onset",f"O:{syllable['onset']}",syllable["onset_ipa_approx"],0.18))
        parts.append(("nucleus",f"V:{syllable['nucleus']}",syllable["nucleus_ipa_approx"],0.68))
        if syllable["coda"]: parts.append(("coda",f"C:{syllable['coda']}",syllable["coda_ipa_approx"],0.14))
        total=sum(p[3] for p in parts)
        cursor=start
        segments=[]
        for kind,symbol,ipa_approx,weight in parts:
            span=duration*weight/total
            seg={"type":kind,"symbol":symbol,"start":round(cursor,6),"duration":round(span,6),
                 "end":round(cursor+span,6),"midi":int(round(midi)),"ipa_approx":ipa_approx,
                 "tone":syllable["tone"] if kind=="nucleus" else None}
            segments.append(seg); timeline.append({**seg,"note_index":index,"lyric":lyric}); cursor+=span
        aligned.append({"note_index":index,"lyric":lyric,"midi":int(round(midi)),
                        "start":start,"duration":duration,"syllable":syllable,"phonemes":segments})
    return {"dialect":dialect,"notes":aligned,"segments":timeline,
            "duration":max(x["start"]+x["duration"] for x in aligned),
            "warning":"Phân tích âm vị và chia thời lượng thử nghiệm; không phải phoneme/duration của checkpoint DiffSinger."}
