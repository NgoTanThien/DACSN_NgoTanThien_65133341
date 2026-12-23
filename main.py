import os
from collections import Counter
from src.preprocessing import split_sentences
from src.k_selection import select_k_by_reference, select_k_by_ratio
from src.evaluation import (
    load_dataset,
    evaluate_method_on_dataset,
    print_prf_table,
    print_statistical_comparison_table,
)
from src.statistics_test import compare_methods_statistically


def summarize_dataset_header(label: str, dataset: list) -> None:
    total = len(dataset)
    sent_counts = [len(split_sentences(a["content"])) for a in dataset]
    ref_counts = [len(split_sentences(a["reference_summary"])) for a in dataset]
    urls_valid = sum(1 for a in dataset if a.get("source_url"))
    cats = Counter(a.get("category", "Khác") for a in dataset)
    cat_str = ", ".join(f"{k}: {v}" for k, v in cats.items())
    print(
        f"- {label}: {total} bài | URL kiểm chứng: {urls_valid}/{total} | "
        f"Câu bài: {min(sent_counts)}-{max(sent_counts)} (TB {sum(sent_counts)/total:.2f}) | "
        f"Câu mẫu: {min(ref_counts)}-{max(ref_counts)} (TB {sum(ref_counts)/total:.2f})"
    )
    print(f"  Phân bố chuyên mục: {cat_str}")


def run_week6_evaluation() -> None:
    base_dir = os.path.dirname(__file__)
    orig_path = os.path.join(base_dir, "data", "vietnamese_news_dataset.json")
    multi_path = os.path.join(base_dir, "data", "vietnews_multicategory_dataset.json")

    orig_ds = load_dataset(orig_path)
    multi_ds = load_dataset(multi_path)
    all_ds = orig_ds + multi_ds

    print("=" * 124)
    print("CHƯƠNG TRÌNH THỰC NGHIỆM TÓM TẮT VĂN BẢN TIẾNG VIỆT - TEXTRANK VS LEAD-K")
    summarize_dataset_header("Tập ban đầu (40 bài)", orig_ds)
    summarize_dataset_header("Tập mở rộng đa chuyên mục (40 bài mới)", multi_ds)
    summarize_dataset_header("Tập gộp toàn bộ (80 bài)", all_ds)
    print("=" * 124)

    k_strategies = [
        ("K = 10% (không mẫu)", lambda art, n: select_k_by_ratio(n, ratio=0.10, min_k=1)),
        ("K = 15% (không mẫu)", lambda art, n: select_k_by_ratio(n, ratio=0.15, min_k=1)),
        ("K = 20% (không mẫu)", lambda art, n: select_k_by_ratio(n, ratio=0.20, min_k=1)),
        ("K = 3 (cố định)", lambda art, n: 3),
        ("K = K_ref (tham khảo)", lambda art, n: select_k_by_reference(art["reference_summary"], n)),
    ]

    # -------------------------------------------------------------------------
    # PHẦN 1: KIỂM ĐỊNH Ý NGHĨA THỐNG KÊ TRÊN 40 BÀI BAN ĐẦU (BOOTSTRAP 1000 & SIGN TEST)
    # -------------------------------------------------------------------------
    orig_prf_rows = []
    orig_stat_rows = []
    orig_internal_stat_rows = []

    for label, k_sel in k_strategies:
        tr_log_agg, tr_log_per, avg_k = evaluate_method_on_dataset(orig_ds, k_sel, "textrank", "log_overlap")
        tr_tf_agg, tr_tf_per, _ = evaluate_method_on_dataset(orig_ds, k_sel, "textrank", "tfidf_cosine")
        ld_agg, ld_per, _ = evaluate_method_on_dataset(orig_ds, k_sel, "lead")

        orig_prf_rows.append((f"TR-Gốc ({label})", avg_k, tr_log_agg))
        orig_prf_rows.append((f"TR-TFIDF ({label})", avg_k, tr_tf_agg))
        orig_prf_rows.append((f"Lead-K ({label})", avg_k, ld_agg))

        stats_vs_lead = compare_methods_statistically(
            tr_tf_per, ld_per, n_resamples=1000, alpha=0.05, seed=42
        )
        for metric_key, metric_name in (("rouge_1", "R-1 F1"), ("rouge_2", "R-2 F1"), ("rouge_l", "R-L F1")):
            orig_stat_rows.append((label, metric_name, stats_vs_lead[metric_key]))

        if label in ("K = 10% (không mẫu)", "K = 3 (cố định)", "K = K_ref (tham khảo)"):
            stats_vs_log = compare_methods_statistically(
                tr_tf_per, tr_log_per, n_resamples=1000, alpha=0.05, seed=42
            )
            for metric_key, metric_name in (("rouge_1", "R-1 F1"), ("rouge_2", "R-2 F1"), ("rouge_l", "R-L F1")):
                orig_internal_stat_rows.append((label, metric_name, stats_vs_log[metric_key]))

    print_statistical_comparison_table(
        "[PHẦN 1A] KIỂM ĐỊNH THỐNG KÊ TRÊN 40 BÀI BAN ĐẦU (BOOTSTRAP B=1000, CI 95% & SIGN TEST): TEXTRANK-TF-IDF VS LEAD-K",
        orig_stat_rows
    )
    print_statistical_comparison_table(
        "[PHẦN 1B] ĐỐI CHỨNG NỘI BỘ TRÊN 40 BÀI BAN ĐẦU (BOOTSTRAP B=1000, CI 95% & SIGN TEST): TEXTRANK-TF-IDF VS TEXTRANK GỐC",
        orig_internal_stat_rows,
        label_a="TFIDF",
        label_b="GỐC"
    )

    # -------------------------------------------------------------------------
    # PHẦN 2: CHỌN K KHÔNG DÙNG ĐỘ DÀI TÓM TẮT MẪU (10%, 15%, 20%) VS K=3 VÀ K_REF (THAM KHẢO)
    # -------------------------------------------------------------------------
    print_prf_table(
        "[PHẦN 2A] 40 BÀI BAN ĐẦU: SO SÁNH K KHÔNG DÙNG MẪU (10%, 15%, 20%) VS K = 3 VÀ K = K_REF (CẤU HÌNH THAM KHẢO)",
        orig_prf_rows
    )

    multi_prf_rows = []
    multi_stat_rows = []
    all_prf_rows = []
    all_stat_rows = []

    for label, k_sel in k_strategies:
        # 40 bài mới (Kinh tế, Giáo dục, Thể thao)
        m_log_agg, _, m_avg_k = evaluate_method_on_dataset(multi_ds, k_sel, "textrank", "log_overlap")
        m_tf_agg, m_tf_per, _ = evaluate_method_on_dataset(multi_ds, k_sel, "textrank", "tfidf_cosine")
        m_ld_agg, m_ld_per, _ = evaluate_method_on_dataset(multi_ds, k_sel, "lead")

        multi_prf_rows.append((f"TR-Gốc ({label})", m_avg_k, m_log_agg))
        multi_prf_rows.append((f"TR-TFIDF ({label})", m_avg_k, m_tf_agg))
        multi_prf_rows.append((f"Lead-K ({label})", m_avg_k, m_ld_agg))

        m_stats = compare_methods_statistically(m_tf_per, m_ld_per, n_resamples=1000, alpha=0.05, seed=42)
        for metric_key, metric_name in (("rouge_1", "R-1 F1"), ("rouge_2", "R-2 F1"), ("rouge_l", "R-L F1")):
            multi_stat_rows.append((label, metric_name, m_stats[metric_key]))

        # 80 bài gộp
        a_log_agg, _, a_avg_k = evaluate_method_on_dataset(all_ds, k_sel, "textrank", "log_overlap")
        a_tf_agg, a_tf_per, _ = evaluate_method_on_dataset(all_ds, k_sel, "textrank", "tfidf_cosine")
        a_ld_agg, a_ld_per, _ = evaluate_method_on_dataset(all_ds, k_sel, "lead")

        all_prf_rows.append((f"TR-Gốc ({label})", a_avg_k, a_log_agg))
        all_prf_rows.append((f"TR-TFIDF ({label})", a_avg_k, a_tf_agg))
        all_prf_rows.append((f"Lead-K ({label})", a_avg_k, a_ld_agg))

        a_stats = compare_methods_statistically(a_tf_per, a_ld_per, n_resamples=1000, alpha=0.05, seed=42)
        for metric_key, metric_name in (("rouge_1", "R-1 F1"), ("rouge_2", "R-2 F1"), ("rouge_l", "R-L F1")):
            all_stat_rows.append((label, metric_name, a_stats[metric_key]))

    print_prf_table(
        "[PHẦN 2B] 40 BÀI MỚI (KINH TẾ, GIÁO DỤC, THỂ THAO): SO SÁNH K KHÔNG DÙNG MẪU (10%, 15%, 20%) VS K = 3 VÀ K_REF",
        multi_prf_rows
    )
    print_prf_table(
        "[PHẦN 2C] TOÀN BỘ 80 BÀI GỘP: SO SÁNH K KHÔNG DÙNG MẪU (10%, 15%, 20%) VS K = 3 VÀ K = K_REF (THAM KHẢO)",
        all_prf_rows
    )

    # -------------------------------------------------------------------------
    # PHẦN 3: KIỂM TRA GIẢ THUYẾT LEAD BIAS THEO CHUYÊN MỤC & KIỂM ĐỊNH TRÊN 40 BÀI MỚI / 80 BÀI
    # -------------------------------------------------------------------------
    print_statistical_comparison_table(
        "[PHẦN 3A] KIỂM ĐỊNH THỐNG KÊ TRÊN 40 BÀI MỚI (KINH TẾ / GIÁO DỤC / THỂ THAO): TEXTRANK-TF-IDF VS LEAD-K",
        multi_stat_rows
    )
    print_statistical_comparison_table(
        "[PHẦN 3B] KIỂM ĐỊNH THỐNG KÊ TRÊN TOÀN BỘ 80 BÀI GỘP (BOOTSTRAP B=1000, CI 95%): TEXTRANK-TF-IDF VS LEAD-K",
        all_stat_rows
    )

    category_groups = [
        ("Tập ban đầu (40 bài: 37 PL/2 KT/1 XH)", orig_ds),
        ("  - Riêng Pháp luật (37/40 bài đầu)", [a for a in orig_ds if a["category"] == "Pháp luật / Tòa án"]),
        ("Kinh tế (14 bài mở rộng)", [a for a in multi_ds if a["category"] == "Kinh tế"]),
        ("Giáo dục (13 bài mở rộng)", [a for a in multi_ds if a["category"] == "Giáo dục"]),
        ("Thể thao (13 bài mở rộng)", [a for a in multi_ds if a["category"] == "Thể thao"]),
        ("Tập mở rộng (40 bài: KT/GD/TT)", multi_ds),
        ("Tập gộp toàn bộ (80 bài)", all_ds),
    ]

    print("\n" + "=" * 124)
    print("[PHẦN 3C] PHÂN TÍCH GIẢ THUYẾT LEAD BIAS THEO TỪNG CHUYÊN MỤC (CHỌN K KHÔNG DÙNG MẪU: 10% VÀ 15%)")
    print("=" * 124)
    for ratio_label, ratio_val in (("K = 10% (TB ~1.55 câu)", 0.10), ("K = 15% (TB ~2.29 câu)", 0.15)):
        k_fn = lambda art, n, rv=ratio_val: select_k_by_ratio(n, ratio=rv, min_k=1)
        print(f"\n--- {ratio_label} ---")
        print(
            f"{'CHUYÊN MỤC / TẬP DỮ LIỆU':<34} | {'TB K':<4} | {'TR-GỐC':<6} {'TR-TFIDF':<8} {'LEAD-K':<6} | "
            f"{'DIFF R-1':<8} | {'CI 95% R-1 (BOOTSTRAP)':<20} | {'DIFF R-2':<8} | {'DIFF R-L':<8}"
        )
        print("-" * 124)
        for g_label, g_ds in category_groups:
            g_log, _, g_k = evaluate_method_on_dataset(g_ds, k_fn, "textrank", "log_overlap")
            g_tf, g_tf_per, _ = evaluate_method_on_dataset(g_ds, k_fn, "textrank", "tfidf_cosine")
            g_ld, g_ld_per, _ = evaluate_method_on_dataset(g_ds, k_fn, "lead")
            g_stats = compare_methods_statistically(g_tf_per, g_ld_per, n_resamples=1000, alpha=0.05, seed=42)
            b1 = g_stats["rouge_1"]["bootstrap"]
            b2 = g_stats["rouge_2"]["bootstrap"]
            bl = g_stats["rouge_l"]["bootstrap"]
            ci_str = f"[{b1['ci_low']:+.4f}, {b1['ci_high']:+.4f}]"
            print(
                f"{g_label:<34} | {g_k:<4.2f} | {g_log['rouge_1']['f1']:<6.4f} {b1['mean_a']:<8.4f} {b1['mean_b']:<6.4f} | "
                f"{b1['obs_diff']:<+8.4f} | {ci_str:<20} | {b2['obs_diff']:<+8.4f} | {bl['obs_diff']:<+8.4f}"
            )
    print("=" * 124)


if __name__ == "__main__":
    run_week6_evaluation()
