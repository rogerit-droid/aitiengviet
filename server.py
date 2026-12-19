"""Phòng Thu local server. Set PHONGTHU_SVS_RUNNER to an executable adapter.
Runner receives one JSON file path, one WAV output path, and must exit 0.
No external service or model is bundled.
"""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from tempfile import TemporaryDirectory
import json, os, subprocess, sys
from midi_alignment import align_notes
from vietnamese_g2p import DIALECTS
from local_tts import _same_origin, handle_tts, tts_status

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)

class Handler(SimpleHTTPRequestHandler):
    def respond(self, code, value):
        body = json.dumps(value, ensure_ascii=False).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == '/api/tts/status':
            if not _same_origin(self):
                return self.respond(403, {'error': 'Từ chối yêu cầu không phải localhost.'})
            return self.respond(200, tts_status())
        if self.path == '/api/status':
            runner = os.environ.get('PHONGTHU_SVS_RUNNER', '').strip()
            return self.respond(200, {'model_ready':bool(runner and Path(runner).is_file() and os.access(runner, os.X_OK)), 'warning':'Đường dẫn runner hợp lệ không đảm bảo đã cài trọng số/phoneme tiếng Việt.'})
        return super().do_GET()

    def do_POST(self):
        if self.path == '/api/tts':
            return handle_tts(self)
        if self.path not in ('/api/sing', '/api/phonemes'):
            return self.respond(404, {'error': 'Không có đường dẫn này.'})
        runner = os.environ.get('PHONGTHU_SVS_RUNNER', '').strip()
        if self.path == '/api/sing' and (not runner or not Path(runner).is_file() or not os.access(runner, os.X_OK)):
            return self.respond(503, {'error': 'Chưa cài mô hình DiffSinger tiếng Việt. Hãy cấu hình PHONGTHU_SVS_RUNNER.'})
        try:
            n = int(self.headers.get('Content-Length', '0'))
            if n < 1 or n > 500_000:
                return self.respond(413, {'error': 'Dữ liệu quá lớn.'})
            data = json.loads(self.rfile.read(n))
            notes = data.get('notes')
            dialect = data.get('dialect', 'north')
            if dialect not in DIALECTS:
                return self.respond(400, {'error': 'Giọng phát âm không hợp lệ.'})
            if not isinstance(notes, list) or not 1 <= len(notes) <= 1000:
                return self.respond(400, {'error': 'Thiếu dãy nốt hợp lệ.'})
            for note in notes:
                if not isinstance(note, dict) or not isinstance(note.get('lyric'), str) or len(note['lyric']) > 60 or not 0 <= float(note.get('midi', -1)) <= 127 or not 0 <= float(note.get('duration', -1)) <= 30 or not 0 <= float(note.get('start', -1)) <= 1800:
                    return self.respond(400, {'error': 'Nốt nhạc không hợp lệ.'})
            if self.path == '/api/phonemes':
                aligned = align_notes(notes, dialect)
                return self.respond(200, {
                    'dialect': dialect,
                    'notes': aligned['notes'],
                    'alignment': {'segments': aligned['segments'], 'duration': aligned['duration']},
                    'warning': aligned['warning'],
                })
            with TemporaryDirectory() as tmp:
                inp, out = Path(tmp)/'notes.json', Path(tmp)/'voice.wav'
                inp.write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
                # The adapter must implement Vietnamese phonemization and real inference.
                p = subprocess.run([runner, str(inp), str(out)], capture_output=True, text=True, timeout=180)
                if p.returncode != 0 or not out.is_file() or out.stat().st_size < 44:
                    return self.respond(502, {'error': 'Mô hình hát không tạo được WAV. Kiểm tra bộ chuyển đổi và trọng số.'})
                wav = out.read_bytes()
                if wav[:4] != b'RIFF' or wav[8:12] != b'WAVE':
                    return self.respond(502, {'error': 'Bộ máy không trả về WAV hợp lệ.'})
                self.send_response(200)
                self.send_header('Content-Type', 'audio/wav')
                self.send_header('Content-Length', str(len(wav)))
                self.end_headers()
                self.wfile.write(wav)
        except subprocess.TimeoutExpired:
            self.respond(504, {'error': 'Bộ máy hát vượt giới hạn thực thi.'})
        except (ValueError, TypeError, KeyError, json.JSONDecodeError):
            self.respond(400, {'error': 'Dữ liệu gửi đến không hợp lệ.'})
        except Exception:
            self.respond(500, {'error': 'Lỗi dịch vụ hát cục bộ.'})

if __name__ == '__main__':
    port = int(os.environ.get('PHONGTHU_PORT', '8765'))
    print(f'Phòng Thu: http://127.0.0.1:{port}')
    ThreadingHTTPServer(('127.0.0.1', port), Handler).serve_forever()
