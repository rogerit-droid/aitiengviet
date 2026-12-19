# Phòng Thu: giao diện + cổng tích hợp DiffSinger

**Trạng thái:** Bản ứng dụng khởi đầu chạy được, *chưa có giọng hát AI thực*. Không chứa trọng số mô hình tiếng Việt, dữ liệu giọng của ca sĩ hoặc bộ ngữ âm đã huấn luyện. Không phải bản thay thế Suno hoàn chỉnh. Nút "Tạo giọng AI" chỉ phát tiếng hát khi bạn cung cấp một mô hình SVS tiếng Việt hợp lệ thông qua bộ chuyển đổi.

## Chạy

Cần Python 3.9+. Trong thư mục dự án:

```sh
python server.py
```

Mở http://127.0.0.1:8765. Nhạc nền hoạt động trong trình duyệt, lưu bài dùng localStorage. Ứng dụng có manifest và service worker, nhưng cài đặt PWA tùy thuộc hỗ trợ trình duyệt; đường dẫn localhost là secure context trong trình duyệt hiện đại.

## Tích hợp bộ máy hát tiếng Việt

Dùng một mô hình SVS được **huấn luyện tiếng Việt và có quyền sử dụng hợp lệ**; mã nguồn DiffSinger đơn thuần và checkpoint tiếng Trung không tự hiểu tiếng Việt. Cần bộ chuẩn hóa chữ, G2P tiếng Việt giữ dấu thanh, ánh xạ phoneme/âm tiết sang duration/MIDI, acoustic checkpoint, vocoder, và engine suy luận đúng phiên bản checkpoint.

Tạo một chương trình executable hay script nhận hai đối số:

```text
runner <đường-dẫn-json-đầu-vào> <đường-dẫn-wav-đầu-ra>
```

JSON đầu vào giả định:

```json
{"voice":"Nữ trầm","tempo":76,"notes":[{"lyric":"Mưa","midi":69,"start":0,"duration":0.7},{"lyric":"rơi","midi":67,"start":0.7,"duration":0.7}]}
```

Runner phải thực sự chuyển chữ thành phoneme/nguyên âm/phụ âm tiếng Việt và chạy model suy luận tạo PCM WAV. Dữ liệu phải có khoảng thời gian khớp bắt đầu của từng âm tiết; nếu mô hình cần format DS, hãy chuyển danh sách nốt thành DS trước khi suy luận. Không giả định rằng nhãn Nữ trầm/Nam trầm có checkpoint tương ứng: hãy kiểm tra mapping giọng hợp lệ trong runner.

Cấu hình đường dẫn tuyệt đối bằng biến môi trường `PHONGTHU_SVS_RUNNER`, rồi khởi động server. Khi chưa cấu hình, API trả HTTP 503 với thông báo rõ ràng. Không có API bên ngoài và không cần khóa.

## Các giới hạn của bản dựng

- Nhạc nền Web Audio có tiến hợp âm, bass, trống mô phỏng; chưa trộn/mixdown bản nhạc nền và WAV do DiffSinger tạo thành một file chung.
- Giai điệu là phác thảo theo quy tắc dấu thanh, chưa phải thuật toán sáng tác chuyên nghiệp.
- Chưa hỗ trợ xuất MIDI/DS tự động từ ứng dụng hay điều chỉnh phoneme nâng cao.
- Lưu phần sáng tác trên localStorage, không lưu file WAV giọng AI sau tải lại.
- Frontend hiện luôn gọi backend cục bộ khi tạo giọng, nên không chạy suy luận AI khi mở HTML đơn lẻ.
- Không dùng dữ liệu giọng, thu âm hay tên của ca sĩ thật nếu chưa được phép.

## TTS tiếng Việt cục bộ với ViZipVoice

Nhánh tính năng `feature/vizipvoice-local-tts` bổ sung trang TTS riêng tại
`/tts.html`, API `GET /api/tts/status` và `POST /api/tts`. Chức năng này dùng
runtime ViZipVoice CPU qua môi trường Python riêng, tạo WAV mono 24 kHz.
Không dùng TTS để thay thế hoặc giả lập chức năng hát DiffSinger.

Trên máy Windows đã cài runtime tại `D:\DiffSinger-CPU`, khởi động bằng
PowerShell:

```powershell
Set-ExecutionPolicy -Scope Process Bypass -Force
& "D:\DiffSinger-CPU\source\start_phongthu.ps1"
```

Mở `http://127.0.0.1:8765/tts.html` để nhập audio tham chiếu, transcript chính
xác, văn bản cần đọc, tốc độ và số bước. Worker chỉ xử lý một job một lúc, giới
hạn file tham chiếu 24 MiB và cắt đoạn tham chiếu còn tối đa 3 giây để giảm nguy
cơ cấp phát RAM quá lớn. Chỉ sử dụng giọng của bạn hoặc giọng đã được người nói
cho phép. Chi tiết: `docs/LOCAL_VIZIPVOICE_TTS.md`.

Kết quả local đã xác nhận trước khi tích hợp: 50,97 giây WAV được tạo trong
224,9 giây (RTF 4,397) trên CPU. Đây là mốc kiểm chứng chức năng, chưa phải hiệu
năng thời gian thực.

## Tham khảo

- https://github.com/openvpi/DiffSinger
- https://github.com/anhuynh219/vietnamese_SVS

## Bổ sung trong phiên bản 0.2

- `vietnamese_g2p.py`: chuẩn hóa Unicode NFC, xác định sáu thanh điệu và tách **chữ viết** thành phụ âm đầu, phần vần, phụ âm cuối. Đây **không phải IPA** và không phải bộ G2P đã huấn luyện. Những âm như `qu`, `gi` được đánh dấu cần kiểm tra.
- `/api/phonemes`: trả JSON âm tiết + thời điểm/nốt MIDI để kiểm tra và tải từ giao diện.
- `/api/status`: cho biết đã khai báo runner hay chưa, không xác nhận chất lượng checkpoint.
- `test_phonemes.py`: bốn kiểm thử cho dấu thanh, Unicode và thời điểm nốt.

Chạy kiểm thử: `python -m unittest -v test_phonemes.py`.

## Nền tảng DiffSinger v0.3

- `phoneme_dictionary.py` đọc từ điển âm tiết → phoneme theo định dạng tab-separated; chuẩn hóa Unicode NFC và từ chối mục trùng hoặc âm tiết chưa được checkpoint hỗ trợ.
- `tests/test_phoneme_dictionary.py` bổ sung kiểm thử cho từ điển.
- `configs/diffsinger-model.example.json` là manifest cấu hình mẫu cho acoustic model, vocoder, speaker và từ điển. Đây không phải trọng số mô hình.
- `docs/DIFFSINGER_V03.md` mô tả pipeline DS → acoustic → vocoder → mixdown và kiến trúc inference worker từ xa.

**Trạng thái v0.3:** mới hoàn thành nền tảng tích hợp và kiểm soát từ điển. Chưa có checkpoint tiếng Việt công khai/có giấy phép được xác minh; chưa có suy luận hát thật, dịch vụ GPU từ xa hoặc file WAV/MP3 hòa âm cuối cùng. Không được đánh dấu mô hình sẵn sàng cho tới khi kiểm tra được trọng số và chạy thử inference thành công.


## ViCa dictionary audit (v0.3 research integration)

- The upstream ViCa DiffSinger YAML dictionary is pinned and copied verbatim to `data/phonemizers/vica/dsdict-vi.yaml`; see its attribution, license and data-availability notes in `data/phonemizers/vica/NOTICE.md`.
- The public upstream repository contains the dictionary/documentation, not the 477 WAV recordings described by its README. No audio files are included or redistributed here.
- `vica_phonemizer.py` validates the YAML schema, phoneme inventory and normalized grapheme mappings. It deliberately refuses runtime loading when the source is ambiguous.
- The audit found one conflicting duplicate key, `ao`: `[Q, vi/a, vi/W]` versus `[Q, vi/ao]`. The source owner must clarify this before the dictionary can be enabled. The adapter does not guess.
- CI installs PyYAML, runs the unit tests and emits the ViCa audit report. A passing test run means the safety checks behave as expected; it does **not** mean the ViCa dictionary is ready for singing inference.

Run the audit locally:

```sh
python -m pip install -r requirements.txt
python vica_phonemizer.py data/phonemizers/vica/dsdict-vi.yaml
```

The expected current result is exit code 2 with `ready: false`, because the source conflict is intentionally blocking inference.
