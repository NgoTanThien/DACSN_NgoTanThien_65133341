import argparse
import os
import sys
from typing import Any, Dict, Optional

from src.preprocessing import split_sentences
from src.k_selection import select_k_by_ratio
from src.textrank import summarize_textrank
from src.baseline import summarize_lead_k
from src.evaluation import load_dataset
from src.rouge import evaluate_summary


def summarize_article_demo(
    text: str,
    k: Optional[int] = None,
    ratio: float = 0.10
) -> Dict[str, Any]:
    """
    Chạy tóm tắt 1 bài báo đầu vào bằng TextRank-TF-IDF và Lead-K trên cùng số câu K.
    - Nếu k được chỉ định (k > 0): dùng cố định min(k, N).
    - Nếu k là None: chọn K tự động theo tỉ lệ độ dài bài báo (mặc định 10% số câu, tối thiểu 1 câu).
    """
    sentences = split_sentences(text)
    total_sentences = len(sentences)
    if total_sentences == 0:
        return {
            "total_sentences": 0,
            "k_used": 0,
            "k_mode": "empty",
            "textrank_summary": "",
            "textrank_selected": [],
            "lead_summary": "",
            "lead_selected": [],
        }

    if k is not None and k > 0:
        k_used = min(k, total_sentences)
        k_mode = f"K cố định = {k_used}"
    else:
        k_used = select_k_by_ratio(total_sentences, ratio=ratio, min_k=1)
        k_mode = f"K theo tỉ lệ {int(round(ratio * 100))}% số câu = {k_used}"

    tr_summary, tr_details = summarize_textrank(
        text,
        top_k=k_used,
        similarity_method="tfidf_cosine"
    )
    tr_selected = sorted(
        [d for d in tr_details if d.get("selected")],
        key=lambda d: d["original_index"]
    )

    lead_summary = summarize_lead_k(text, top_k=k_used)
    lead_selected = [
        {"original_index": idx, "sentence": sentences[idx]}
        for idx in range(k_used)
    ]

    return {
        "total_sentences": total_sentences,
        "k_used": k_used,
        "k_mode": k_mode,
        "textrank_summary": tr_summary,
        "textrank_selected": tr_selected,
        "lead_summary": lead_summary,
        "lead_selected": lead_selected,
    }


def load_sample_article(sample_id: str) -> Optional[Dict[str, Any]]:
    """Tìm một bài báo mẫu theo mã (ví dụ VN_032 hoặc VN_041) trong 2 tệp dữ liệu 80 bài."""
    base_dir = os.path.dirname(__file__)
    paths = [
        os.path.join(base_dir, "data", "vietnamese_news_dataset.json"),
        os.path.join(base_dir, "data", "vietnews_multicategory_dataset.json"),
    ]
    target = sample_id.strip().upper()
    for p in paths:
        if os.path.exists(p):
            for art in load_dataset(p):
                if art["id"].upper() == target:
                    return art
    return None


def read_pasted_article() -> str:
    """Đọc văn bản bài báo dán trực tiếp từ bàn phím (nhấn Enter 2 lần liên tiếp để kết thúc)."""
    print("\nDán nội dung bài báo tiếng Việt bên dưới (nhấn Enter 2 lần liên tiếp trên dòng trống để bắt đầu tóm tắt):")
    lines = []
    empty_streak = 0
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip() == "":
            empty_streak += 1
            if lines and empty_streak >= 2:
                break
        else:
            empty_streak = 0
            lines.append(line.strip())
    return "\n".join(lines).strip()


def print_demo_result(
    result: Dict[str, Any],
    title: Optional[str] = None,
    reference_summary: Optional[str] = None
) -> None:
    print("\n" + "=" * 100)
    print("KẾT QUẢ DEMO TÓM TẮT VĂN BẢN TIẾNG VIỆT: TEXTRANK-TF-IDF SO VỚI LEAD-K")
    print("=" * 100)
    if title:
        print(f"Tiêu đề bài báo : {title}")
    print(f"Tổng số câu     : {result['total_sentences']} câu | Chiến lược chọn K: {result['k_mode']}")
    print("-" * 100)

    print(f"\n[1] TÓM TẮT TEXTRANK-TF-IDF ({result['k_used']} câu, giữ nguyên thứ tự gốc):")
    for item in result["textrank_selected"]:
        idx = item["original_index"] + 1
        score = item["score"]
        print(f"  - [Câu {idx} | PR={score:.4f}] {item['sentence']}")
    print(f"\n  => Đoạn tóm tắt TextRank-TF-IDF:\n  {result['textrank_summary']}")

    print("\n" + "-" * 100)
    print(f"\n[2] TÓM TẮT LEAD-K BASELINE ({result['k_used']} câu mở đầu):")
    for item in result["lead_selected"]:
        idx = item["original_index"] + 1
        print(f"  - [Câu {idx}] {item['sentence']}")
    print(f"\n  => Đoạn tóm tắt Lead-K:\n  {result['lead_summary']}")

    if reference_summary:
        tr_scores = evaluate_summary(result["textrank_summary"], reference_summary)
        ld_scores = evaluate_summary(result["lead_summary"], reference_summary)
        print("\n" + "-" * 100)
        print(f"\n[3] ĐỐI CHIẾU TÓM TẮT THAM CHIẾU (SAPO):\n  {reference_summary}")
        print(
            f"\n  - TextRank-TF-IDF : R-1 F1 = {tr_scores['rouge_1']['f1']:.4f} | "
            f"R-2 F1 = {tr_scores['rouge_2']['f1']:.4f} | R-L F1 = {tr_scores['rouge_l']['f1']:.4f}"
        )
        print(
            f"  - Lead-K Baseline : R-1 F1 = {ld_scores['rouge_1']['f1']:.4f} | "
            f"R-2 F1 = {ld_scores['rouge_2']['f1']:.4f} | R-L F1 = {ld_scores['rouge_l']['f1']:.4f}"
        )
    print("=" * 100)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Demo tóm tắt 1 bài báo tiếng Việt bằng TextRank-TF-IDF và Lead-K."
    )
    parser.add_argument("--k", type=int, default=None, help="Số câu K cố định (ví dụ --k 3). Nếu bỏ trống sẽ dùng --ratio.")
    parser.add_argument("--ratio", type=float, default=0.10, help="Tỉ lệ số câu trích rút khi không đặt --k (mặc định 0.10 = 10%%).")
    parser.add_argument("--file", type=str, default=None, help="Đường dẫn tệp .txt chứa bài báo đầu vào (UTF-8).")
    parser.add_argument("--sample", type=str, default=None, help="Mã bài báo mẫu trong bộ 80 bài VietNews (ví dụ VN_032, VN_041).")
    args = parser.parse_args()

    title = None
    ref_summary = None
    k_val = args.k
    ratio_val = args.ratio

    if args.sample:
        art = load_sample_article(args.sample)
        if art is None:
            print(f"Không tìm thấy mã bài '{args.sample}' trong bộ dữ liệu (hỗ trợ VN_001 đến VN_080).")
            sys.exit(1)
        title = f"[{art['id']} - {art['category']}] {art['title']}"
        text = art["content"]
        ref_summary = art["reference_summary"]
    elif args.file:
        with open(args.file, "r", encoding="utf-8") as f:
            text = f.read().strip()
        title = f"Tệp tin: {args.file}"
    else:
        print("=" * 100)
        print("DEMO TÓM TẮT VĂN BẢN TIẾNG VIỆT (TEXTRANK-TF-IDF VS LEAD-K)")
        print("=" * 100)
        text = read_pasted_article()
        if not text:
            print("Chưa có nội dung bài báo đầu vào. Chương trình kết thúc.")
            return
        if k_val is None:
            user_k = input("\nNhập số câu K (ví dụ 3) hoặc tỉ lệ (ví dụ 15%) [Enter để dùng mặc định 10%]: ").strip()
            if user_k:
                try:
                    if user_k.endswith("%"):
                        ratio_val = max(0.01, float(user_k[:-1].strip()) / 100.0)
                    else:
                        k_val = max(1, int(user_k))
                except ValueError:
                    print("Giá trị K không hợp lệ, chương trình dùng mặc định K = 10% số câu.")

    result = summarize_article_demo(text, k=k_val, ratio=ratio_val)
    if result["total_sentences"] == 0:
        print("Không tách được câu hợp lệ nào từ văn bản đầu vào (mỗi câu cần tối thiểu 15 ký tự).")
        return

    print_demo_result(result, title=title, reference_summary=ref_summary)


if __name__ == "__main__":
    main()
