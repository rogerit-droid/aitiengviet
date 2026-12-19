import unittest, unicodedata
from vietnamese_g2p import analyze_syllable

class VietnameseG2PTests(unittest.TestCase):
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

if __name__=="__main__": unittest.main()
