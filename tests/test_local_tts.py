import unittest

from local_tts import _parse_multipart, MAX_TEXT_CHARS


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


if __name__ == "__main__":
    unittest.main()
