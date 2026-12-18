import tempfile
import unittest
from pathlib import Path

from vica_phonemizer import (
    ViCaDictionaryError,
    inspect_dictionary,
    load_dictionary,
    resolve_syllable,
)


ROOT = Path(__file__).resolve().parents[1]
VICA_DICTIONARY = ROOT / "data" / "phonemizers" / "vica" / "dsdict-vi.yaml"


class ViCaPhonemizerTests(unittest.TestCase):
    def _write(self, content):
        handle = tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".yaml", delete=False)
        self.addCleanup(lambda: Path(handle.name).unlink(missing_ok=True))
        handle.write(content)
        handle.close()
        return Path(handle.name)

    def test_normalizes_unicode_and_resolves_exact_syllable(self):
        path = self._write(
            "symbols:\n"
            "  - {symbol: vi/a, type: vowel}\n"
            "entries:\n"
            "  - {grapheme: 'á', phonemes: [vi/a]}\n"
        )
        mapping = load_dictionary(path)
        self.assertEqual(resolve_syllable("a\u0301", mapping), ["vi/a"])

    def test_rejects_conflicting_duplicate_after_normalization(self):
        path = self._write(
            "symbols:\n"
            "  - {symbol: vi/a, type: vowel}\n"
            "  - {symbol: vi/b, type: stop}\n"
            "entries:\n"
            "  - {grapheme: ao, phonemes: [vi/a]}\n"
            "  - {grapheme: AO, phonemes: [vi/b]}\n"
        )
        report, _ = inspect_dictionary(path)
        self.assertFalse(report["ready"])
        self.assertEqual(report["conflicts"][0]["grapheme"], "ao")
        with self.assertRaises(ViCaDictionaryError):
            load_dictionary(path)

    def test_rejects_undeclared_phoneme(self):
        path = self._write(
            "symbols: []\n"
            "entries:\n"
            "  - {grapheme: a, phonemes: [vi/missing]}\n"
        )
        report, _ = inspect_dictionary(path)
        self.assertFalse(report["ready"])
        self.assertEqual(report["unknown_symbols"][0]["unknown"], ["vi/missing"])

    def test_unknown_syllable_fails_closed(self):
        path = self._write(
            "symbols:\n"
            "  - {symbol: vi/a, type: vowel}\n"
            "entries:\n"
            "  - {grapheme: a, phonemes: [vi/a]}\n"
        )
        mapping = load_dictionary(path)
        with self.assertRaises(ViCaDictionaryError):
            resolve_syllable("không-có", mapping)

    def test_upstream_vica_dictionary_is_currently_blocked_by_ao_conflict(self):
        report, mapping = inspect_dictionary(VICA_DICTIONARY)
        self.assertEqual(report["entry_count"], 4843)
        self.assertEqual(report["symbol_count"], 48)
        self.assertEqual(report["unknown_symbols"], [])
        self.assertEqual(report["malformed_entries"], [])
        # YAML 1.1 treats bare "no" as boolean false; BaseLoader must retain it.
        self.assertEqual(mapping["no"], ["vi/n", "vi/ao"])
        self.assertEqual(
            report["conflicts"],
            [{
                "grapheme": "ao",
                "first": ["Q", "vi/a", "vi/W"],
                "conflicting": ["Q", "vi/ao"],
            }],
        )
        self.assertFalse(report["ready"])
        with self.assertRaises(ViCaDictionaryError):
            load_dictionary(VICA_DICTIONARY)


if __name__ == "__main__":
    unittest.main()
