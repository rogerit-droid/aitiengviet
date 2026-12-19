(() => {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const form = $("ttsForm");
  const audio = $("audio");
  let resultUrl = null;

  function message(element, text, kind = "") {
    element.textContent = text;
    element.className = element.id === "runtimeStatus" ? "status " + kind : "job " + kind;
  }

  async function checkStatus() {
    const box = $("runtimeStatus");
    try {
      const response = await fetch("/api/tts/status", { cache: "no-store" });
      const data = await response.json();
      if (!response.ok || !data.configured) {
        message(box, data.message || "Chưa cấu hình ViZipVoice. Hãy khởi động bằng start_phongthu.ps1.", "error");
        return;
      }
      message(box, "ViZipVoice đã cấu hình · CPU · WAV " + (data.sample_rate / 1000) + " kHz · tham chiếu tối đa " + data.max_reference_seconds + " giây.", "ready");
    } catch (_) {
      message(box, "Không kết nối được server Phòng Thu. Hãy chạy start_phongthu.ps1.", "error");
    }
  }

  $("ttsText").addEventListener("input", () => {
    $("charCount").textContent = $("ttsText").value.length;
  });

  // Keep the character counter and result panel in sync with native form reset.
  form.addEventListener("reset", () => {
    $("charCount").textContent = "0";
    $("resultPanel").hidden = true;
    message($("jobStatus"), "Đã xóa nội dung.");
    if (resultUrl) {
      URL.revokeObjectURL(resultUrl);
      resultUrl = null;
    }
    audio.removeAttribute("src");
    audio.load();
  });

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const file = $("referenceAudio").files[0];
    const prompt = $("promptText").value.trim();
    const text = $("ttsText").value.trim();
    if (!file || !prompt || !text) {
      message($("jobStatus"), "Hãy chọn file tham chiếu, nhập transcript chính xác và văn bản cần đọc.", "error");
      return;
    }
    if (file.size > 24 * 1024 * 1024) {
      message($("jobStatus"), "File tham chiếu vượt 24 MB.", "error");
      return;
    }

    const button = $("generate");
    button.disabled = true;
    message($("jobStatus"), "Đang xử lý trên CPU. Thời gian có thể dài hơn thời lượng WAV được tạo; không đóng cửa sổ này.");
    $("resultPanel").hidden = true;

    const data = new FormData(form);
    const started = performance.now();
    try {
      const response = await fetch("/api/tts", { method: "POST", body: data });
      if (!response.ok) {
        const problem = await response.json().catch(() => ({}));
        const detail = problem.detail ? "\n" + problem.detail : "";
        throw new Error((problem.error || "Yêu cầu thất bại (" + response.status + ").") + detail);
      }
      const blob = await response.blob();
      if (!blob.size || blob.type !== "audio/wav") {
        throw new Error("Server không trả về file WAV hợp lệ.");
      }
      if (resultUrl) URL.revokeObjectURL(resultUrl);
      resultUrl = URL.createObjectURL(blob);
      audio.src = resultUrl;
      $("download").href = resultUrl;
      $("resultMeta").textContent = "WAV " + (blob.size / 1048576).toFixed(2) + " MB · thời gian chờ " + ((performance.now() - started) / 1000).toFixed(1) + " giây.";
      $("resultPanel").hidden = false;
      message($("jobStatus"), "Đã tạo xong giọng nói tiếng Việt. Hãy nghe thử hoặc tải WAV.", "ready");
      audio.load();
    } catch (error) {
      message($("jobStatus"), error.message || "Không tạo được giọng nói.", "error");
    } finally {
      button.disabled = false;
    }
  });

  window.addEventListener("pagehide", () => {
    if (resultUrl) URL.revokeObjectURL(resultUrl);
  });
  checkStatus();
})();