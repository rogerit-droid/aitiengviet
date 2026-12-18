"""Strict Vietnamese syllable-to-phoneme dictionary support.

DiffSinger format: NFC-normalized syllable, TAB, whitespace-separated phonemes.
Unknown syllables fail closed; this module never guesses phonemes.
"""
from pathlib import Path
import unicodedata


class DictionaryError(ValueError):
    pass


def load_dictionary(path):
    source = Path(path)
    if not source.is_file():
        raise DictionaryError(f"Không tìm thấy từ điển phoneme: {source}")
    mapping = {}
    for line_no, raw in enumerate(source.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if "\t" not in line:
            raise DictionaryError(f"Dòng {line_no}: cần phân tách bằng TAB.")
        syllable, sequence = line.split("\t", 1)
        key = unicodedata.normalize("NFC", syllable.strip().lower())
        phonemes = sequence.split()
        if not key or not phonemes:
            raise DictionaryError(f"Dòng {line_no}: âm tiết hoặc chuỗi phoneme rỗng.")
        if key in mapping:
            raise DictionaryError(f"Dòng {line_no}: âm tiết bị khai báo trùng: {key}")
        mapping[key] = phonemes
    if not mapping:
        raise DictionaryError("Từ điển phoneme không có mục hợp lệ.")
    return mapping


def resolve_syllable(syllable, mapping):
    key = unicodedata.normalize("NFC", str(syllable).strip().lower())
    if key not in mapping:
        raise DictionaryError(
            f"Âm tiết '{key}' chưa có trong từ điển của checkpoint; "
            "không tự suy đoán phoneme."
        )
    return list(mapping[key])
