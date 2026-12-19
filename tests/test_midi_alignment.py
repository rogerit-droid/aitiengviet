import unittest
from midi_alignment import align_notes

class MidiAlignmentTests(unittest.TestCase):
    def test_ordered_segments_cover_note(self):
        x=align_notes([{"lyric":"tiếng","midi":64,"start":0,"duration":1}])
        p=x["notes"][0]["phonemes"]
        self.assertEqual([v["type"] for v in p],["onset","nucleus","coda"])
        self.assertAlmostEqual(sum(v["duration"] for v in p),1,places=5)
        self.assertEqual(p[1]["tone"],"sac")
    def test_dialect_passes_through(self):
        x=align_notes([{"lyric":"gia","midi":60,"start":0,"duration":.5}],"south")
        self.assertEqual(x["notes"][0]["syllable"]["onset"],"gi")
    def test_rejects_phrase_on_one_note(self):
        with self.assertRaises(ValueError):
            align_notes([{"lyric":"xin chào","midi":60,"start":0,"duration":1}])
    def test_rejects_overlaps(self):
        with self.assertRaises(ValueError):
            align_notes([{"lyric":"xin","midi":60,"start":0,"duration":1},
                         {"lyric":"chào","midi":62,"start":.5,"duration":1}])
    def test_rejects_unknown_spelling(self):
        with self.assertRaises(ValueError):
            align_notes([{"lyric":"xyz","midi":60,"start":0,"duration":1}])

if __name__=="__main__": unittest.main()
