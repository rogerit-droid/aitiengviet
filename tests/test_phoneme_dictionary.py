import tempfile
import unittest
from pathlib import Path

from phoneme_dictionary import DictionaryError, load_dictionary, resolve_syllable


class DictionaryTests(unittest.TestCase):
    def write(self, text):
        tmp = tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False)
        tmp.write(text)
        tmp.close()
        self.addCleanup(Path(tmp.name).unlink, missing_ok=True)
        return tmp.name

    def test_load_and_resolve_unicode(self):
        path = self.write("# Vietnamese\nmưa\tm uw1 @\n")
        dictionary = load_dictionary(path)
        self.assertEqual(resolve_syllable("mu\u031b\u0300a", dictionary), ["m", "uw1", "@"])

    def test_unknown_syllable_fails_closed(self):
        dictionary = {"mưa": ["m", "uw1", "@"]}
        with self.assertRaises(DictionaryError):
            resolve_syllable("nắng", dictionary)

    def test_duplicate_is_rejected(self):
        path = self.write("mưa\tm uw1\nmưa\tm uw2\n")
        with self.assertRaises(DictionaryError):
            load_dictionary(path)

    def test_requires_tab(self):
        path = self.write("mưa m uw1\n")
        with self.assertRaises(DictionaryError):
            load_dictionary(path)


if __name__ == "__main__":
    unittest.main()
