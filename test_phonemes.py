import unittest
from vietnamese_g2p import analyze_syllable, annotate_notes

class VietnameseTests(unittest.TestCase):
    def test_tones(self):
        expected={'ma':'ngang','mà':'huyen','má':'sac','mả':'hoi','mã':'nga','mạ':'nang'}
        for token,tone in expected.items():
            self.assertEqual(analyze_syllable(token)['tone'],tone)
    def test_segment(self):
        self.assertEqual(analyze_syllable('những')['onset'],'nh')
        self.assertEqual(analyze_syllable('nghiêng')['onset'],'ngh')
        self.assertEqual(analyze_syllable('trăng')['coda'],'ng')
        self.assertEqual(analyze_syllable('mưa')['nucleus'],'ưa')
    def test_unicode(self):
        self.assertEqual(analyze_syllable('ma\u0301'),analyze_syllable('má'))
    def test_timing_preserved(self):
        n=annotate_notes([{'lyric':'mưa','midi':62,'start':0.5,'duration':0.8}])[0]
        self.assertEqual(n['start'],0.5)
        self.assertEqual(n['duration'],0.8)
if __name__=='__main__':unittest.main()
