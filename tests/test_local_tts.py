import unittest

from local_tts import _parse_multipart, _same_origin, MAX_TEXT_CHARS
from vizipvoice_runner import _prepare_text
import re


def multipart(fields, filename="voice.wav", file_bytes=b"RIFF" + b"\x00" * 40):
    boundary = "----PhongThuBoundary7MA4YWxk"
    chunks = []
    for name, value in fields.items():
        chunks.extend([
            f"--{boundary}\r\n".encode(),
            f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode(),
            value.encode("utf-8"),
            b"\r\n",
        ])
    chunks.extend([
        f"--{boundary}\r\n".encode(),
        f'Content-Disposition: form-data; name="reference_audio"; filename="{filename}"\r\n'.encode(),
        b"Content-Type: audio/wav\r\n\r\n",
        file_bytes,
        b"\r\n",
        f"--{boundary}--\r\n".encode(),
    ])
    return f"multipart/form-data; boundary={boundary}", b"".join(chunks)


class LocalTtsMultipartTests(unittest.TestCase):
    def test_vietnamese_utf8_fields_and_audio(self):
        content_type, body = multipart({
            "prompt_text": "Xin chào, tôi là giọng mẫu.",
            "text": "Giọt buồn đọng lại trên khung cửa kính mờ.",
            "start_seconds": "1.5",
        })
        fields, reference = _parse_multipart(content_type, body)
        self.assertEqual(fields["prompt_text"], "Xin chào, tôi là giọng mẫu.")
        self.assertEqual(fields["text"], "Giọt buồn đọng lại trên khung cửa kính mờ.")
        self.assertEqual(reference[0], "reference.wav")
        self.assertTrue(reference[1].startswith(b"RIFF"))

    def test_reject_unsupported_audio_extension(self):
        content_type, body = multipart({"text": "Xin chào"}, filename="voice.exe")
        with self.assertRaises(ValueError):
            _parse_multipart(content_type, body)

    def test_reject_non_multipart(self):
        with self.assertRaises(ValueError):
            _parse_multipart("application/json", b"{}")

    def test_text_limit_is_bounded(self):
        self.assertEqual(MAX_TEXT_CHARS, 5000)

    def test_local_host_is_allowed(self):
        class Handler:
            headers = {"Host": "127.0.0.1:8765", "Origin": "http://127.0.0.1:8765"}
        self.assertTrue(_same_origin(Handler()))

    def test_dns_rebinding_host_is_rejected(self):
        class Handler:
            headers = {"Host": "attacker.example:8765", "Origin": "http://attacker.example:8765"}
        self.assertFalse(_same_origin(Handler()))

    def test_cross_origin_is_rejected(self):
        class Handler:
            headers = {"Host": "127.0.0.1:8765", "Origin": "http://attacker.example"}
        self.assertFalse(_same_origin(Handler()))

    def test_long_unpunctuated_text_is_split_for_cpu_memory(self):
        text = " ".join(["tiếng Việt"] * 100)
        prepared = _prepare_text(text, max_sentence_chars=80)
        parts = re.split(r"(?<=[.!?。！？])\s+", prepared)
        self.assertGreater(len(parts), 1)
        self.assertTrue(all(len(part) <= 81 for part in parts), [len(part) for part in parts])

    def test_section_labels_are_not_spoken(self):
        prepared = _prepare_text("Verse 2\nĐây là một câu thử nghiệm\n(ghi chú sân khấu)")
        self.assertNotIn("Verse", prepared)
        self.assertNotIn("ghi chú sân khấu", prepared)
        self.assertIn("Đây là một câu thử nghiệm", prepared)


if __name__ == "__main__":
    unittest.main()
