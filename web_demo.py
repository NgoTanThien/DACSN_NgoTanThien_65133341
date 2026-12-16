import argparse
import json
import os
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, List
from urllib.parse import urlparse

from demo import summarize_article_demo
from src.evaluation import load_dataset
from src.rouge import evaluate_summary


def load_all_samples() -> List[Dict[str, Any]]:
    """Nạp toàn bộ 80 bài báo VietNews từ 2 tệp dữ liệu trong thư mục data/."""
    base_dir = os.path.dirname(__file__)
    paths = [
        os.path.join(base_dir, "data", "vietnamese_news_dataset.json"),
        os.path.join(base_dir, "data", "vietnews_multicategory_dataset.json"),
    ]
    articles: List[Dict[str, Any]] = []
    for path in paths:
        if os.path.exists(path):
            articles.extend(load_dataset(path))
    return articles


def build_summarize_response(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Xử lý yêu cầu tóm tắt JSON từ giao diện Web và trả về kết quả chi tiết."""
    text = str(payload.get("text", "")).strip()
    ref_summary = str(payload.get("reference_summary", "")).strip()
    mode = str(payload.get("mode", "ratio")).strip()

    k_val = None
    ratio_val = 0.10
    if mode == "fixed":
        try:
            k_val = max(1, int(payload.get("k", 3)))
        except (TypeError, ValueError):
            k_val = 3
    else:
        try:
            ratio_val = max(0.01, min(1.0, float(payload.get("ratio", 0.10))))
        except (TypeError, ValueError):
            ratio_val = 0.10

    result = summarize_article_demo(text, k=k_val, ratio=ratio_val)
    if result["total_sentences"] == 0:
        return {
            "ok": False,
            "error": "Không tách được câu hợp lệ nào từ văn bản đầu vào (mỗi câu cần tối thiểu 15 ký tự).",
        }

    response: Dict[str, Any] = {
        "ok": True,
        "total_sentences": result["total_sentences"],
        "k_used": result["k_used"],
        "k_mode": result["k_mode"],
        "textrank_summary": result["textrank_summary"],
        "textrank_words": len(result["textrank_summary"].split()),
        "textrank_selected": [
            {
                "sentence_number": item["original_index"] + 1,
                "score": round(float(item["score"]), 4),
                "sentence": item["sentence"],
            }
            for item in result["textrank_selected"]
        ],
        "lead_summary": result["lead_summary"],
        "lead_words": len(result["lead_summary"].split()),
        "lead_selected": [
            {
                "sentence_number": item["original_index"] + 1,
                "sentence": item["sentence"],
            }
            for item in result["lead_selected"]
        ],
        "rouge": None,
    }

    if ref_summary:
        tr_rouge = evaluate_summary(result["textrank_summary"], ref_summary)
        ld_rouge = evaluate_summary(result["lead_summary"], ref_summary)
        response["rouge"] = {
            "textrank": tr_rouge,
            "lead": ld_rouge,
        }

    return response


HTML_PAGE = """<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Demo Tóm Tắt Văn Bản Tiếng Việt - TextRank vs Lead-K</title>
  <style>
    :root {
      --navy: #003366;
      --navy-dark: #002244;
      --slate: #475569;
      --bg: #f4f7fb;
      --card: #ffffff;
      --border: #d9e2ec;
      --accent-soft: #e8f1fa;
      --green-soft: #e6f4ea;
      --green-text: #137333;
      --text: #1e293b;
      --muted: #64748b;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: "Segoe UI", Tahoma, Arial, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.55;
    }
    header {
      background: linear-gradient(135deg, var(--navy), var(--navy-dark));
      color: #fff;
      padding: 22px 24px;
      box-shadow: 0 2px 10px rgba(0, 34, 68, 0.18);
    }
    .container {
      max-width: 1120px;
      margin: 0 auto;
      padding: 20px 18px 42px;
    }
    header .inner {
      max-width: 1120px;
      margin: 0 auto;
    }
    header h1 {
      margin: 0 0 6px;
      font-size: 1.45rem;
      font-weight: 700;
    }
    header p {
      margin: 0;
      font-size: 0.94rem;
      color: #d6e4f0;
    }
    .card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 18px 20px;
      margin-bottom: 18px;
      box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
    }
    .card h2 {
      margin: 0 0 12px;
      font-size: 1.08rem;
      color: var(--navy);
    }
    label {
      display: block;
      font-weight: 600;
      font-size: 0.9rem;
      margin-bottom: 6px;
      color: #334155;
    }
    select, textarea, input[type="number"] {
      width: 100%;
      padding: 10px 12px;
      border: 1px solid #cbd5e1;
      border-radius: 8px;
      font-family: inherit;
      font-size: 0.94rem;
      color: var(--text);
      background: #fff;
    }
    textarea {
      resize: vertical;
    }
    select:focus, textarea:focus, input[type="number"]:focus {
      outline: none;
      border-color: var(--navy);
      box-shadow: 0 0 0 3px rgba(0, 51, 102, 0.12);
    }
    .row {
      display: flex;
      gap: 14px;
      flex-wrap: wrap;
      align-items: flex-end;
    }
    .col-grow { flex: 1 1 280px; }
    .col-sm { flex: 0 1 190px; }
    .btn {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      padding: 10px 18px;
      border-radius: 8px;
      border: none;
      font-size: 0.94rem;
      font-weight: 600;
      cursor: pointer;
      transition: background 0.15s ease;
    }
    .btn-primary {
      background: var(--navy);
      color: #fff;
    }
    .btn-primary:hover { background: var(--navy-dark); }
    .btn-secondary {
      background: #e2e8f0;
      color: #1e293b;
    }
    .btn-secondary:hover { background: #cbd5e1; }
    .meta-strip {
      display: flex;
      gap: 12px;
      flex-wrap: wrap;
      margin-bottom: 16px;
    }
    .pill {
      display: inline-block;
      background: var(--accent-soft);
      color: var(--navy);
      border: 1px solid #bfd7f2;
      border-radius: 999px;
      padding: 4px 12px;
      font-size: 0.85rem;
      font-weight: 600;
    }
    .grid-2 {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(340px, 1fr));
      gap: 18px;
      margin-bottom: 18px;
    }
    .result-card {
      background: var(--card);
      border: 1px solid var(--border);
      border-top: 4px solid var(--navy);
      border-radius: 10px;
      padding: 16px 18px;
      box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
    }
    .result-card.lead {
      border-top-color: var(--slate);
    }
    .result-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
      margin-bottom: 12px;
    }
    .result-header h3 {
      margin: 0;
      font-size: 1.03rem;
      color: var(--navy);
    }
    .result-card.lead .result-header h3 {
      color: var(--slate);
    }
    .word-badge {
      font-size: 0.8rem;
      font-weight: 600;
      color: var(--muted);
      background: #f1f5f9;
      padding: 3px 9px;
      border-radius: 6px;
    }
    .sent-list {
      list-style: none;
      padding: 0;
      margin: 0 0 12px;
    }
    .sent-list li {
      padding: 9px 11px;
      margin-bottom: 8px;
      background: #f8fafc;
      border: 1px solid #e2e8f0;
      border-radius: 8px;
      font-size: 0.92rem;
    }
    .sent-tag {
      display: inline-block;
      font-size: 0.78rem;
      font-weight: 700;
      color: #fff;
      background: var(--navy);
      padding: 2px 7px;
      border-radius: 5px;
      margin-right: 6px;
    }
    .result-card.lead .sent-tag {
      background: var(--slate);
    }
    .pr-tag {
      display: inline-block;
      font-size: 0.78rem;
      font-weight: 600;
      color: var(--navy);
      background: var(--accent-soft);
      padding: 2px 7px;
      border-radius: 5px;
      margin-right: 6px;
    }
    .summary-box {
      background: #f1f5f9;
      border-left: 3px solid var(--navy);
      padding: 10px 12px;
      border-radius: 0 8px 8px 0;
      font-size: 0.93rem;
    }
    .result-card.lead .summary-box {
      border-left-color: var(--slate);
    }
    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 0.9rem;
    }
    th, td {
      border: 1px solid var(--border);
      padding: 8px 10px;
      text-align: center;
    }
    th {
      background: var(--navy);
      color: #fff;
      font-weight: 600;
    }
    td:first-child, th:first-child {
      text-align: left;
    }
    .win {
      background: var(--green-soft);
      color: var(--green-text);
      font-weight: 700;
    }
    .error-box {
      display: none;
      background: #fef2f2;
      border: 1px solid #fecaca;
      color: #991b1b;
      padding: 10px 14px;
      border-radius: 8px;
      margin-bottom: 14px;
      font-size: 0.92rem;
    }
    .hidden { display: none; }
    .hint {
      font-size: 0.82rem;
      color: var(--muted);
      margin-top: 5px;
    }
    footer {
      text-align: center;
      color: var(--muted);
      font-size: 0.84rem;
      margin-top: 12px;
    }
  </style>
</head>
<body>
  <header>
    <div class="inner">
      <h1>Demo Tóm Tắt Trích Rút Văn Bản Tiếng Việt — TextRank (TF-IDF) vs Lead-K</h1>
      <p>Đồ án Cơ sở ngành | Ngô Tấn Thiện (65133341 - 65.CNTT-1) | Cài đặt thuần Python, không phụ thuộc thư viện ngoài</p>
    </div>
  </header>

  <main class="container">
    <section class="card">
      <h2>1. Nhập hoặc chọn bài báo tiếng Việt</h2>

      <div class="row" style="margin-bottom: 14px;">
        <div class="col-grow">
          <label for="sampleSelect">Chọn nhanh bài báo mẫu trong bộ 80 bài VietNews (tùy chọn):</label>
          <select id="sampleSelect">
            <option value="">-- Tự dán bài báo mới --</option>
          </select>
        </div>
        <div>
          <button type="button" class="btn btn-secondary" id="clearBtn">Xóa trắng</button>
        </div>
      </div>

      <div style="margin-bottom: 14px;">
        <label for="articleText">Nội dung bài báo tiếng Việt:</label>
        <textarea id="articleText" rows="8" placeholder="Dán toàn bộ nội dung 1 bài báo tiếng Việt vào đây..."></textarea>
      </div>

      <div style="margin-bottom: 14px;">
        <label for="refText">Bản tóm tắt tham chiếu / Sapo (tùy chọn — điền để xem bảng điểm ROUGE):</label>
        <textarea id="refText" rows="2" placeholder="Bỏ trống nếu chỉ muốn xem bản tóm tắt của TextRank-TF-IDF và Lead-K..."></textarea>
      </div>

      <div class="row">
        <div class="col-sm">
          <label for="kMode">Chế độ chọn số câu K:</label>
          <select id="kMode">
            <option value="ratio" selected>Theo tỉ lệ độ dài bài (%)</option>
            <option value="fixed">Số câu K cố định</option>
          </select>
        </div>
        <div class="col-sm" id="ratioGroup">
          <label for="ratioSelect">Tỉ lệ trích rút:</label>
          <select id="ratioSelect">
            <option value="0.10" selected>10% số câu (Mặc định)</option>
            <option value="0.15">15% số câu</option>
            <option value="0.20">20% số câu</option>
          </select>
        </div>
        <div class="col-sm hidden" id="fixedGroup">
          <label for="fixedK">Số câu K:</label>
          <input type="number" id="fixedK" min="1" max="15" value="3" />
        </div>
        <div>
          <button type="button" class="btn btn-primary" id="runBtn">Tóm tắt và So sánh</button>
        </div>
      </div>
      <div class="hint">Lưu ý: TextRank-TF-IDF sử dụng đồ thị câu Cosine TF-IDF + PageRank lặp (d = 0.85) và khôi phục thứ tự câu gốc.</div>
    </section>

    <div id="errorBox" class="error-box"></div>

    <section id="resultSection" class="hidden">
      <div class="meta-strip" id="metaStrip"></div>

      <div class="grid-2">
        <div class="result-card">
          <div class="result-header">
            <h3>TextRank-TF-IDF (Giữ thứ tự gốc)</h3>
            <span class="word-badge" id="trWordBadge"></span>
          </div>
          <ul class="sent-list" id="trList"></ul>
          <div class="summary-box" id="trSummary"></div>
        </div>

        <div class="result-card lead">
          <div class="result-header">
            <h3>Baseline Lead-K (K câu mở đầu)</h3>
            <span class="word-badge" id="ldWordBadge"></span>
          </div>
          <ul class="sent-list" id="ldList"></ul>
          <div class="summary-box" id="ldSummary"></div>
        </div>
      </div>

      <div id="rougeCard" class="card hidden">
        <h2>2. Đối chiếu điểm ROUGE với bản tóm tắt tham chiếu</h2>
        <table>
          <thead>
            <tr>
              <th>Phương pháp</th>
              <th>ROUGE-1 P</th>
              <th>ROUGE-1 R</th>
              <th>ROUGE-1 F1</th>
              <th>ROUGE-2 F1</th>
              <th>ROUGE-L F1</th>
            </tr>
          </thead>
          <tbody id="rougeBody"></tbody>
        </table>
      </div>
    </section>

    <footer>
      Khoa Công nghệ Thông tin — Trường Đại học Nha Trang | Thuật toán TextRank cài đặt thuần Python
    </footer>
  </main>

  <script>
    let samplesCache = [];

    const sampleSelect = document.getElementById("sampleSelect");
    const articleText = document.getElementById("articleText");
    const refText = document.getElementById("refText");
    const kMode = document.getElementById("kMode");
    const ratioGroup = document.getElementById("ratioGroup");
    const fixedGroup = document.getElementById("fixedGroup");
    const ratioSelect = document.getElementById("ratioSelect");
    const fixedK = document.getElementById("fixedK");
    const runBtn = document.getElementById("runBtn");
    const clearBtn = document.getElementById("clearBtn");
    const errorBox = document.getElementById("errorBox");
    const resultSection = document.getElementById("resultSection");

    kMode.addEventListener("change", () => {
      if (kMode.value === "fixed") {
        ratioGroup.classList.add("hidden");
        fixedGroup.classList.remove("hidden");
      } else {
        fixedGroup.classList.add("hidden");
        ratioGroup.classList.remove("hidden");
      }
    });

    clearBtn.addEventListener("click", () => {
      sampleSelect.value = "";
      articleText.value = "";
      refText.value = "";
      errorBox.style.display = "none";
      resultSection.classList.add("hidden");
    });

    sampleSelect.addEventListener("change", () => {
      const id = sampleSelect.value;
      const found = samplesCache.find(item => item.id === id);
      if (found) {
        articleText.value = found.content;
        refText.value = found.reference_summary || "";
      }
    });

    async function loadSamples() {
      try {
        const res = await fetch("/api/samples");
        samplesCache = await res.json();
        samplesCache.forEach(item => {
          const opt = document.createElement("option");
          opt.value = item.id;
          opt.textContent = `[${item.id} - ${item.category}] ${item.title}`;
          sampleSelect.appendChild(opt);
        });
      } catch (e) {
        console.error("Không tải được danh sách bài mẫu:", e);
      }
    }

    function escapeHtml(str) {
      return str
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
    }

    async function runSummarize() {
      errorBox.style.display = "none";
      const text = articleText.value.trim();
      if (!text) {
        errorBox.textContent = "Vui lòng dán nội dung 1 bài báo hoặc chọn bài mẫu trước khi chạy.";
        errorBox.style.display = "block";
        return;
      }

      runBtn.disabled = true;
      runBtn.textContent = "Đang xử lý...";
      try {
        const res = await fetch("/api/summarize", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            text: text,
            reference_summary: refText.value.trim(),
            mode: kMode.value,
            ratio: parseFloat(ratioSelect.value),
            k: parseInt(fixedK.value, 10)
          })
        });
        const data = await res.json();
        if (!data.ok) {
          errorBox.textContent = data.error || "Có lỗi xảy ra khi tóm tắt.";
          errorBox.style.display = "block";
          resultSection.classList.add("hidden");
          return;
        }

        document.getElementById("metaStrip").innerHTML =
          `<span class="pill">Tổng số câu bài gốc: ${data.total_sentences} câu</span>` +
          `<span class="pill">Chiến lược: ${escapeHtml(data.k_mode)}</span>` +
          `<span class="pill">Số câu trích rút: ${data.k_used} câu</span>`;

        document.getElementById("trWordBadge").textContent = `${data.k_used} câu / ${data.textrank_words} từ`;
        document.getElementById("ldWordBadge").textContent = `${data.k_used} câu / ${data.lead_words} từ`;

        document.getElementById("trList").innerHTML = data.textrank_selected
          .map(s => `<li><span class="sent-tag">Câu ${s.sentence_number}</span><span class="pr-tag">PR = ${s.score.toFixed(4)}</span>${escapeHtml(s.sentence)}</li>`)
          .join("");
        document.getElementById("trSummary").textContent = data.textrank_summary;

        document.getElementById("ldList").innerHTML = data.lead_selected
          .map(s => `<li><span class="sent-tag">Câu ${s.sentence_number}</span>${escapeHtml(s.sentence)}</li>`)
          .join("");
        document.getElementById("ldSummary").textContent = data.lead_summary;

        const rougeCard = document.getElementById("rougeCard");
        if (data.rouge) {
          const tr = data.rouge.textrank;
          const ld = data.rouge.lead;
          const trWin1 = tr.rouge_1.f1 >= ld.rouge_1.f1 ? "win" : "";
          const ldWin1 = ld.rouge_1.f1 > tr.rouge_1.f1 ? "win" : "";
          const trWin2 = tr.rouge_2.f1 >= ld.rouge_2.f1 ? "win" : "";
          const ldWin2 = ld.rouge_2.f1 > tr.rouge_2.f1 ? "win" : "";
          const trWinL = tr.rouge_l.f1 >= ld.rouge_l.f1 ? "win" : "";
          const ldWinL = ld.rouge_l.f1 > tr.rouge_l.f1 ? "win" : "";
          document.getElementById("rougeBody").innerHTML = `
            <tr>
              <td><strong>TextRank-TF-IDF</strong></td>
              <td>${tr.rouge_1.precision.toFixed(4)}</td>
              <td>${tr.rouge_1.recall.toFixed(4)}</td>
              <td class="${trWin1}">${tr.rouge_1.f1.toFixed(4)}</td>
              <td class="${trWin2}">${tr.rouge_2.f1.toFixed(4)}</td>
              <td class="${trWinL}">${tr.rouge_l.f1.toFixed(4)}</td>
            </tr>
            <tr>
              <td><strong>Baseline Lead-K</strong></td>
              <td>${ld.rouge_1.precision.toFixed(4)}</td>
              <td>${ld.rouge_1.recall.toFixed(4)}</td>
              <td class="${ldWin1}">${ld.rouge_1.f1.toFixed(4)}</td>
              <td class="${ldWin2}">${ld.rouge_2.f1.toFixed(4)}</td>
              <td class="${ldWinL}">${ld.rouge_l.f1.toFixed(4)}</td>
            </tr>
          `;
          rougeCard.classList.remove("hidden");
        } else {
          rougeCard.classList.add("hidden");
        }

        resultSection.classList.remove("hidden");
      } catch (e) {
        errorBox.textContent = "Không kết nối được tới máy chủ cục bộ.";
        errorBox.style.display = "block";
      } finally {
        runBtn.disabled = false;
        runBtn.textContent = "Tóm tắt và So sánh";
      }
    }

    runBtn.addEventListener("click", runSummarize);
    loadSamples();
  </script>
</body>
</html>
"""


class DemoRequestHandler(BaseHTTPRequestHandler):
    samples: List[Dict[str, Any]] = []

    def _send_json(self, data: Any, status: int = 200) -> None:
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _send_html(self, html: str, status: int = 200) -> None:
        raw = html.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path in ("/", "/index.html"):
            self._send_html(HTML_PAGE)
        elif path == "/api/samples":
            self._send_json(self.samples)
        else:
            self._send_json({"ok": False, "error": "Not found"}, status=404)

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        if path == "/api/summarize":
            length = int(self.headers.get("Content-Length", "0"))
            raw_body = self.rfile.read(length) if length > 0 else b"{}"
            try:
                payload = json.loads(raw_body.decode("utf-8"))
            except json.JSONDecodeError:
                self._send_json({"ok": False, "error": "Dữ liệu JSON không hợp lệ."}, status=400)
                return
            result = build_summarize_response(payload)
            self._send_json(result, status=200)
        else:
            self._send_json({"ok": False, "error": "Not found"}, status=404)

    def log_message(self, format: str, *args: Any) -> None:
        return


def create_server(host: str = "127.0.0.1", port: int = 8000) -> ThreadingHTTPServer:
    DemoRequestHandler.samples = load_all_samples()
    return ThreadingHTTPServer((host, port), DemoRequestHandler)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Khởi chạy giao diện Web Demo cục bộ cho TextRank-TF-IDF vs Lead-K (Python thuần)."
    )
    parser.add_argument("--host", type=str, default="127.0.0.1", help="Địa chỉ lắng nghe (mặc định 127.0.0.1).")
    parser.add_argument("--port", type=int, default=8000, help="Cổng HTTP (mặc định 8000).")
    parser.add_argument("--no-browser", action="store_true", help="Không tự động mở trình duyệt.")
    args = parser.parse_args()

    server = create_server(host=args.host, port=args.port)
    url = f"http://{args.host}:{args.port}"
    print("=" * 85)
    print("WEB DEMO TÓM TẮT VĂN BẢN TIẾNG VIỆT (TEXTRANK-TF-IDF VS LEAD-K)")
    print(f"Địa chỉ truy cập : {url}")
    print("Nhấn Ctrl + C trong cửa sổ dòng lệnh để dừng máy chủ.")
    print("=" * 85)
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nĐã dừng máy chủ Web Demo.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
