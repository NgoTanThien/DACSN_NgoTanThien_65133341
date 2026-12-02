import os
from src.preprocessing import split_sentences
from src.k_selection import select_k_by_reference, select_k_by_ratio
from src.evaluation import (
    load_dataset,
    evaluate_method_on_dataset,
    analyze_wins_and_losses,
    print_prf_table,
)


def print_case_table(header_title: str, items: list) -> None:
    print(f"\n--- {header_title} ---")
    print(f"{'MÃ BÀI':<8} | {'CÂU':<4} | {'CÂU TR CHỌN':<13} | {'TR R-1':<7} | {'LD R-1':<7} | {'DELTA':<8} | {'TIÊU ĐỀ'}")
    print("-" * 124)
    for item in items:
        idx_str = str(item["tr_indices"])
        short_t = item["title"][:58] + "..." if len(item["title"]) > 58 else item["title"]
        print(
            f"{item['id']:<8} | {item['sentence_count']:<4d} | {idx_str:<13} | "
            f"{item['tr_r1']:<7.4f} | {item['ld_r1']:<7.4f} | {item['diff_r1']:<+8.4f} | {short_t}"
        )


def run_week5_evaluation() -> None:
    dataset_path = os.path.join(os.path.dirname(__file__), "data", "vietnamese_news_dataset.json")
    dataset = load_dataset(dataset_path)

    total_articles = len(dataset)
    sent_counts = [len(split_sentences(a["content"])) for a in dataset]
    ref_counts = [len(split_sentences(a["reference_summary"])) for a in dataset]
    urls_valid = sum(1 for a in dataset if a.get("source_url"))

    print("=" * 124)
    print("CHƯƠNG TRÌNH THỰC NGHIỆM TÓM TẮT VĂN BẢN TIẾNG VIỆT - TUẦN 5")
    print(f"Tập dữ liệu: {total_articles} bài báo thật từ VietNews | Nguồn URL kiểm chứng: {urls_valid}/{total_articles} bài")
    print(
        f"Số câu bài báo: min={min(sent_counts)}, max={max(sent_counts)}, TB={sum(sent_counts)/total_articles:.2f} | "
        f"Số câu tóm tắt tham chiếu: min={min(ref_counts)}, max={max(ref_counts)}, TB={sum(ref_counts)/total_articles:.2f}"
    )
    print("=" * 124)

    k_fixed_3 = lambda art, n: 3
    k_by_ref = lambda art, n: select_k_by_reference(art["reference_summary"], n)
    k_ratio_10 = lambda art, n: select_k_by_ratio(n, ratio=0.10, min_k=1)
    k_ratio_15 = lambda art, n: select_k_by_ratio(n, ratio=0.15, min_k=1)

    # PHẦN 1: Chọn K động so với K = 3 (đầy đủ Precision / Recall / F1)
    tr_k3, tr_k3_per, avg_k3 = evaluate_method_on_dataset(dataset, k_fixed_3, "textrank", "log_overlap")
    ld_k3, ld_k3_per, _ = evaluate_method_on_dataset(dataset, k_fixed_3, "lead")

    tr_kref, _, avg_kref = evaluate_method_on_dataset(dataset, k_by_ref, "textrank", "log_overlap")
    ld_kref, _, _ = evaluate_method_on_dataset(dataset, k_by_ref, "lead")

    tr_r10, _, avg_kr10 = evaluate_method_on_dataset(dataset, k_ratio_10, "textrank", "log_overlap")
    ld_r10, _, _ = evaluate_method_on_dataset(dataset, k_ratio_10, "lead")

    tr_r15, _, avg_kr15 = evaluate_method_on_dataset(dataset, k_ratio_15, "textrank", "log_overlap")
    ld_r15, _, _ = evaluate_method_on_dataset(dataset, k_ratio_15, "lead")

    print_prf_table(
        "[PHẦN 1] SO SÁNH CHIẾN LƯỢC CHỌN K (K=3 CỐ ĐỊNH VS K THEO THAM CHIẾU VS K THEO TỈ LỆ ĐỘ DÀI) - ĐẦY ĐỦ P / R / F1",
        [
            ("TextRank gốc (K = 3)", avg_k3, tr_k3),
            ("Lead-K Baseline (K = 3)", avg_k3, ld_k3),
            ("TextRank gốc (K = K_ref)", avg_kref, tr_kref),
            ("Lead-K Baseline (K = K_ref)", avg_kref, ld_kref),
            ("TextRank gốc (K = 10% độ dài)", avg_kr10, tr_r10),
            ("Lead-K Baseline (K = 10%)", avg_kr10, ld_r10),
            ("TextRank gốc (K = 15% độ dài)", avg_kr15, tr_r15),
            ("Lead-K Baseline (K = 15%)", avg_kr15, ld_r15),
        ]
    )

    # PHẦN 2: So sánh TextRank gốc với 2 biến thể (Bỏ log & Cosine TF-IDF)
    tr_raw_k3, _, _ = evaluate_method_on_dataset(dataset, k_fixed_3, "textrank", "raw_overlap")
    tr_tfidf_k3, _, _ = evaluate_method_on_dataset(dataset, k_fixed_3, "textrank", "tfidf_cosine")

    tr_raw_kref, _, _ = evaluate_method_on_dataset(dataset, k_by_ref, "textrank", "raw_overlap")
    tr_tfidf_kref, _, _ = evaluate_method_on_dataset(dataset, k_by_ref, "textrank", "tfidf_cosine")

    print_prf_table(
        "[PHẦN 2A] SO SÁNH TEXTRANK GỐC VỚI 2 BIẾN THỂ TẠI K = 3 (40 BÀI VIETNEWS)",
        [
            ("TextRank gốc (Chuẩn hóa log)", avg_k3, tr_k3),
            ("TextRank biến thể 1 (Bỏ log)", avg_k3, tr_raw_k3),
            ("TextRank biến thể 2 (TF-IDF)", avg_k3, tr_tfidf_k3),
            ("Lead-3 (Baseline)", avg_k3, ld_k3),
        ]
    )

    print_prf_table(
        "[PHẦN 2B] SO SÁNH TEXTRANK GỐC VỚI 2 BIẾN THỂ TẠI K = K_REF (THEO SỐ CÂU THAM CHIẾU)",
        [
            ("TextRank gốc (Chuẩn hóa log)", avg_kref, tr_kref),
            ("TextRank biến thể 1 (Bỏ log)", avg_kref, tr_raw_kref),
            ("TextRank biến thể 2 (TF-IDF)", avg_kref, tr_tfidf_kref),
            ("Lead-K_ref (Baseline)", avg_kref, ld_kref),
        ]
    )

    # PHẦN 3: Phân tích 5 bài TextRank thua Lead-3 nhiều nhất và 5 bài thắng nhiều nhất
    analysis = analyze_wins_and_losses(tr_k3_per, ld_k3_per, top_n=5)
    print("\n" + "=" * 124)
    print(
        f"[PHẦN 3] PHÂN TÍCH LỖI (K = 3): "
        f"TEXTRANK THẮNG {analysis['wins']} BÀI | THUA {analysis['losses']} BÀI | HÒA {analysis['ties']} BÀI"
    )
    print("=" * 124)
    print_case_table("TOP 5 BÀI TEXTRANK THUA LEAD-3 NHIỀU NHẤT (THEO DELTA ROUGE-1 F1)", analysis["worst"])
    print_case_table("TOP 5 BÀI TEXTRANK THẮNG LEAD-3 NHIỀU NHẤT (THEO DELTA ROUGE-1 F1)", analysis["best"])
    print("=" * 124)


if __name__ == "__main__":
    run_week5_evaluation()
