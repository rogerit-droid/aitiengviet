import unittest, unicodedata
from vietnamese_g2p import analyze_syllable

class VietnameseG2PTests(unittest.TestCase):

    def test_extended_rimes_with_final_codas(self):
        expected = {
            "buông": ("b", "uô", "ng"),
            "hương": ("h", "ươ", "ng"),
            "riêng": ("r", "iê", "ng"),
            "biết": ("b", "iê", "t"),
            "tuốt": ("t", "uô", "t"),
            "sườn": ("s", "ươ", "n"),
            "thương": ("th", "ươ", "ng"),
            "chiếc": ("ch", "iê", "c"),
            "bướm": ("b", "ươ", "m"),
            "bánh": ("b", "a", "nh"),
            "sách": ("s", "a", "ch"),
            "hoàng": ("h", "oa", "ng"),
            "doanh": ("d", "oa", "nh"),
            "khoanh": ("kh", "oa", "nh"),
            "thoáng": ("th", "oa", "ng"),
            "khoảng": ("kh", "oa", "ng"),
            "tiếng": ("t", "iê", "ng"),
            "giếng": ("gi", "iê", "ng"),
            "nước": ("n", "ươ", "c"),
            "mướp": ("m", "ươ", "p"),
        }

        for word, parts in expected.items():
            with self.subTest(word=word):
                result = analyze_syllable(word)
                actual = (
                    result["onset"],
                    result["nucleus"],
                    result["coda"],
                )
                self.assertEqual(actual, parts, result)
                self.assertFalse(result["needs_review"], result)
                self.assertTrue(result["phoneme_tokens"])

    def test_six_tones(self):
        self.assertEqual([analyze_syllable(w)["tone"] for w in ["ma","má","mà","mả","mã","mạ"]],
                         ["ngang","sac","huyen","hoi","nga","nang"])
    def test_nfc_nfd(self):
        a=analyze_syllable("tiếng"); b=analyze_syllable(unicodedata.normalize("NFD","tiếng"))
        self.assertEqual((a["tone"],a["nucleus"],a["coda"]),(b["tone"],b["nucleus"],b["coda"]))
    def test_gi_dialect_profiles(self):
        self.assertEqual(analyze_syllable("gia","north")["onset"],"gi")
        self.assertEqual(analyze_syllable("gia","north")["ipa_approx"].split()[0],"z")
        self.assertEqual(analyze_syllable("gia","south")["ipa_approx"].split()[0],"j")
    def test_gi_standalone_vowel_and_tones(self):
        expected = {
            "gì": "huyen",
            "gỉ": "hoi",
            "gí": "sac",
            "gĩ": "nga",
            "gị": "nang",
        }
        for word, tone in expected.items():
            for dialect in ("north", "central_hue", "south"):
                with self.subTest(word=word, dialect=dialect):
                    x = analyze_syllable(word, dialect)
                    self.assertEqual(x["onset"], "gi")
                    self.assertEqual(x["nucleus"], "i")
                    self.assertEqual(x["tone"], tone)
                    self.assertFalse(x["needs_review"])
                    self.assertIn("i", x["phoneme_tokens"])

    def test_giê_nucleus_and_coda(self):
        for word, coda in (("giếng", "ng"), ("giết", "t"), ("giêng", "ng")):
            with self.subTest(word=word):
                x = analyze_syllable(word)
                self.assertEqual((x["onset"], x["nucleus"], x["coda"]),
                                 ("gi", "iê", coda))
                self.assertIn("iə", x["phoneme_tokens"])
                self.assertFalse(x["needs_review"])

    def test_other_gi_vowels_unchanged(self):
        expected = {
            "gia": "a",
            "giữa": "ưa",
            "giỏi": "oi",
            "giơ": "ơ",
            "giữ": "ư",
        }
        for word, nucleus in expected.items():
            with self.subTest(word=word):
                self.assertEqual(analyze_syllable(word)["nucleus"], nucleus)

    def test_qu_and_final_coda(self):
        x=analyze_syllable("quốc")
        self.assertEqual((x["onset"],x["nucleus"],x["coda"]),("qu","ô","c"))
        self.assertTrue(x["ipa_approx"].startswith("kw "))
    def test_diphthong_and_coda(self):
        x=analyze_syllable("tiếng")
        self.assertEqual((x["nucleus"],x["coda"]),("iê","ng"))
        self.assertIn("iə",x["phoneme_tokens"])
        self.assertIn("V:iê",x["orthographic_tokens"])
    def test_hue_profile(self):
        self.assertEqual(analyze_syllable("rừng","central_hue")["dialect"],"central_hue")
    def test_invalid_dialect(self):
        with self.assertRaises(ValueError): analyze_syllable("mưa","other")

    def test_extended_onsets(self):
        expected = {
            "nghi": ("ngh", "i", ""),
            "nghề": ("ngh", "ê", ""),
            "nghiêng": ("ngh", "iê", "ng"),
            "ngô": ("ng", "ô", ""),
            "ngủ": ("ng", "u", ""),
            "nhà": ("nh", "a", ""),
            "nhường": ("nh", "ươ", "ng"),
            "chê": ("ch", "ê", ""),
            "chuối": ("ch", "uôi", ""),
            "tre": ("tr", "e", ""),
            "trăng": ("tr", "ă", "ng"),
            "tha": ("th", "a", ""),
            "thuốc": ("th", "uô", "c"),
            "pha": ("ph", "a", ""),
            "phượng": ("ph", "ươ", "ng"),
        }

        for word, expected_parts in expected.items():
            with self.subTest(word=word):
                result = analyze_syllable(word)
                actual = (
                    result["onset"],
                    result["nucleus"],
                    result["coda"],
                )
                self.assertEqual(actual, expected_parts, result)
                self.assertFalse(result["needs_review"], result)

    def test_extended_final_codas(self):
        expected = {
            "bác": ("a", "c"),
            "ách": ("a", "ch"),
            "ấm": ("â", "m"),
            "ăn": ("ă", "n"),
            "ăng": ("ă", "ng"),
            "ánh": ("a", "nh"),
            "áp": ("a", "p"),
            "át": ("a", "t"),
        }

        for word, expected_parts in expected.items():
            with self.subTest(word=word):
                result = analyze_syllable(word)
                actual = (result["nucleus"], result["coda"])
                self.assertEqual(actual, expected_parts, result)
                self.assertFalse(result["needs_review"], result)

    def test_extended_onsets_across_dialects(self):
        words = ["nghi", "ngô", "nhà", "chê", "tre", "tha", "pha"]

        for dialect in ("north", "central_hue", "south"):
            for word in words:
                with self.subTest(word=word, dialect=dialect):
                    result = analyze_syllable(word, dialect)
                    self.assertTrue(result["onset"])
                    self.assertFalse(result["needs_review"], result)
                    self.assertEqual(result["dialect"], dialect)

    def test_all_six_tones_are_detected(self):
        expected = {
            "ma": "ngang",
            "má": "sac",
            "mà": "huyen",
            "mả": "hoi",
            "mã": "nga",
            "mạ": "nang",
        }

        for word, tone in expected.items():
            with self.subTest(word=word):
                result = analyze_syllable(word)
                self.assertEqual(result["tone"], tone)

if __name__=="__main__": unittest.main()
