"""Fail-closed loader/auditor for the ViCa DiffSinger YAML dictionary.

This deliberately does not guess syllable segmentation or resolve conflicting
grapheme entries. A checkpoint must use the exact dictionary it was trained
with; this module is an audited adapter, not a substitute for that checkpoint.
"""
from __future__ import annotations

import argparse
import json
import unicodedata
from pathlib import Path

import yaml


class ViCaDictionaryError(ValueError):
    """Raised when the source dictionary is ambiguous or invalid."""


def _normalize(value: str) -> str:
    return unicodedata.normalize("NFC", str(value).strip()).casefold()


def inspect_dictionary(path: str | Path) -> tuple[dict, dict[str, list[str]]]:
    source = Path(path)
    if not source.is_file():
        raise ViCaDictionaryError(f"Dictionary not found: {source}")

    try:
        # BaseLoader keeps Vietnamese syllables such as 'no' and 'co' as strings;
        # YAML 1.1 safe_load otherwise coerces yes/no/on/off to booleans.
        document = yaml.load(source.read_text(encoding="utf-8"), Loader=yaml.BaseLoader)
    except (OSError, UnicodeError, yaml.YAMLError) as exc:
        raise ViCaDictionaryError(f"Cannot read ViCa YAML dictionary: {exc}") from exc

    if not isinstance(document, dict):
        raise ViCaDictionaryError("Dictionary root must be a YAML mapping.")

    raw_symbols = document.get("symbols")
    raw_entries = document.get("entries")
    if not isinstance(raw_symbols, list) or not isinstance(raw_entries, list):
        raise ViCaDictionaryError("Dictionary must contain 'symbols' and 'entries' lists.")

    symbols: set[str] = set()
    for item in raw_symbols:
        if not isinstance(item, dict) or not isinstance(item.get("symbol"), str):
            raise ViCaDictionaryError("Every symbol declaration must contain a string 'symbol'.")
        symbol = item["symbol"].strip()
        if not symbol or symbol in symbols:
            raise ViCaDictionaryError(f"Empty or duplicate phoneme symbol: {symbol!r}")
        symbols.add(symbol)

    mapping: dict[str, list[str]] = {}
    conflicts: list[dict] = []
    unknown_symbols: list[dict] = []
    malformed_entries: list[int] = []

    for line_number, item in enumerate(raw_entries, start=1):
        if not isinstance(item, dict):
            malformed_entries.append(line_number)
            continue
        grapheme = item.get("grapheme")
        phonemes = item.get("phonemes")
        if not isinstance(grapheme, str) or not grapheme.strip():
            malformed_entries.append(line_number)
            continue
        if not isinstance(phonemes, list) or not phonemes or not all(
            isinstance(token, str) and token.strip() for token in phonemes
        ):
            malformed_entries.append(line_number)
            continue

        key = _normalize(grapheme)
        sequence = [token.strip() for token in phonemes]
        missing = [token for token in sequence if token not in symbols]
        if missing:
            unknown_symbols.append({
                "grapheme": grapheme,
                "unknown": sorted(set(missing)),
            })

        previous = mapping.get(key)
        if previous is not None and previous != sequence:
            conflicts.append({
                "grapheme": key,
                "first": previous,
                "conflicting": sequence,
            })
        elif previous is None:
            mapping[key] = sequence

    report = {
        "source": str(source),
        "symbol_count": len(symbols),
        "entry_count": len(raw_entries),
        "unique_grapheme_count": len(mapping),
        "conflicts": conflicts,
        "unknown_symbols": unknown_symbols,
        "malformed_entries": malformed_entries,
        "ready": bool(mapping) and not conflicts and not unknown_symbols and not malformed_entries,
    }
    return report, mapping


def load_dictionary(path: str | Path) -> dict[str, list[str]]:
    report, mapping = inspect_dictionary(path)
    if not report["ready"]:
        details = {
            "conflicts": report["conflicts"],
            "unknown_symbols": report["unknown_symbols"],
            "malformed_entries": report["malformed_entries"],
        }
        raise ViCaDictionaryError(
            "ViCa dictionary rejected; resolve source inconsistencies before inference: "
            + json.dumps(details, ensure_ascii=False)
        )
    return mapping


def resolve_syllable(syllable: str, mapping: dict[str, list[str]]) -> list[str]:
    key = _normalize(syllable)
    if not key or key not in mapping:
        raise ViCaDictionaryError(
            f"Unknown Vietnamese syllable {syllable!r}; no phoneme guess will be made."
        )
    return list(mapping[key])


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit the ViCa DiffSinger YAML dictionary.")
    parser.add_argument("dictionary", type=Path)
    args = parser.parse_args()
    report, _ = inspect_dictionary(args.dictionary)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ready"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
