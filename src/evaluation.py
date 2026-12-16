import json
from typing import Any, Callable, Dict, List, Tuple
from src.preprocessing import split_sentences
from src.textrank import summarize_textrank
from src.baseline import summarize_lead_k
from src.rouge import evaluate_summary, aggregate_rouge_scores


def load_dataset(dataset_path: str) -> List[Dict[str, Any]]:
    """Đọc tập dữ liệu tin tức tiếng Việt từ tệp JSON."""
    with open(dataset_path, "r", encoding="utf-8") as f:
        return json.load(f)


def evaluate_method_on_dataset(
    dataset: List[Dict[str, Any]],
    k_selector: Callable[[Dict[str, Any], int], int],
    method_type: str,
    similarity_method: str = "log_overlap"
) -> Tuple[Dict[str, Dict[str, float]], List[Dict[str, Any]], float]:
    """
    Đánh giá một phương pháp tóm tắt trên toàn bộ tập dữ liệu theo chiến lược chọn K.
    Trả về (điểm trung bình P/R/F1, danh sách kết quả từng bài, giá trị K trung bình).
    """
    eval_list: List[Dict[str, Dict[str, float]]] = []
    per_article: List[Dict[str, Any]] = []
    k_values: List[int] = []

    for article in dataset:
        content = article["content"]
        ref = article["reference_summary"]
        sentences = split_sentences(content)
        total_sentences = len(sentences)
        k = k_selector(article, total_sentences)
        k_values.append(k)

        if method_type == "lead":
            summary = summarize_lead_k(content, top_k=k)
            selected_indices = list(range(min(k, total_sentences)))
        elif method_type == "textrank":
            summary, details = summarize_textrank(
                content,
                top_k=k,
                similarity_method=similarity_method
            )
            selected_indices = sorted(
                d["original_index"] for d in details if d.get("selected")
            )
        else:
            raise ValueError(f"Phương pháp không hợp lệ: {method_type}")

        scores = evaluate_summary(summary, ref)
        eval_list.append(scores)
        per_article.append({
            "id": article["id"],
            "title": article["title"],
            "source_url": article.get("source_url", ""),
            "sentence_count": total_sentences,
            "ref_sentence_count": len(split_sentences(ref)),
            "k_used": k,
            "selected_indices": selected_indices,
            "summary": summary,
            "reference": ref,
            "scores": scores,
        })

    aggregated = aggregate_rouge_scores(eval_list)
    avg_k = sum(k_values) / len(k_values) if k_values else 0.0
    return aggregated, per_article, avg_k


def analyze_wins_and_losses(
    tr_per_article: List[Dict[str, Any]],
    ld_per_article: List[Dict[str, Any]],
    top_n: int = 5
) -> Dict[str, Any]:
    """
    So sánh từng bài giữa TextRank và Lead-K theo hiệu số Delta ROUGE-1 F1.
    Trả về thống kê số bài thắng/thua/hòa cùng top_n bài thua nhiều nhất và top_n bài thắng nhiều nhất.
    """
    comparisons = []
    for tr_item, ld_item in zip(tr_per_article, ld_per_article):
        tr_r1 = tr_item["scores"]["rouge_1"]["f1"]
        ld_r1 = ld_item["scores"]["rouge_1"]["f1"]
        comparisons.append({
            "id": tr_item["id"],
            "title": tr_item["title"],
            "source_url": tr_item["source_url"],
            "sentence_count": tr_item["sentence_count"],
            "tr_indices": [i + 1 for i in tr_item["selected_indices"]],
            "tr_r1": tr_r1,
            "ld_r1": ld_r1,
            "diff_r1": tr_r1 - ld_r1,
            "tr_r2": tr_item["scores"]["rouge_2"]["f1"],
            "ld_r2": ld_item["scores"]["rouge_2"]["f1"],
            "tr_rl": tr_item["scores"]["rouge_l"]["f1"],
            "ld_rl": ld_item["scores"]["rouge_l"]["f1"],
        })

    return {
        "wins": sum(1 for c in comparisons if c["diff_r1"] > 0),
        "losses": sum(1 for c in comparisons if c["diff_r1"] < 0),
        "ties": sum(1 for c in comparisons if c["diff_r1"] == 0),
        "worst": sorted(comparisons, key=lambda x: x["diff_r1"])[:top_n],
        "best": sorted(comparisons, key=lambda x: x["diff_r1"], reverse=True)[:top_n],
    }


def print_prf_table(title: str, rows: List[Tuple[str, float, Dict[str, Dict[str, float]]]]) -> None:
    """In bảng kết quả đầy đủ Precision / Recall / F1 cho ROUGE-1, ROUGE-2, ROUGE-L."""
    print("\n" + "=" * 124)
    print(title)
    print("=" * 124)
    header = (
        f"{'PHƯƠNG PHÁP':<30} | {'TB K':<4} | "
        f"{'R-1 P':<6} {'R-1 R':<6} {'R-1 F1':<6} | "
        f"{'R-2 P':<6} {'R-2 R':<6} {'R-2 F1':<6} | "
        f"{'R-L P':<6} {'R-L R':<6} {'R-L F1':<6}"
    )
    print(header)
    print("-" * 124)
    for name, avg_k, agg in rows:
        r1, r2, rl = agg["rouge_1"], agg["rouge_2"], agg["rouge_l"]
        print(
            f"{name:<30} | {avg_k:<4.2f} | "
            f"{r1['precision']:<6.4f} {r1['recall']:<6.4f} {r1['f1']:<6.4f} | "
            f"{r2['precision']:<6.4f} {r2['recall']:<6.4f} {r2['f1']:<6.4f} | "
            f"{rl['precision']:<6.4f} {rl['recall']:<6.4f} {rl['f1']:<6.4f}"
        )
    print("=" * 124)


def print_statistical_comparison_table(
    title: str,
    rows: List[Tuple[str, str, Dict[str, Any]]],
    label_a: str = "TR",
    label_b: str = "LEAD"
) -> None:
    """
    In bảng kiểm định ý nghĩa thống kê (Paired Bootstrap CI 95%, p_boot và Exact Sign Test).
    Mỗi phần tử trong rows là bộ (tên cấu hình, tên thước đo, dict {'bootstrap': ..., 'sign_test': ...}).
    """
    print("\n" + "=" * 124)
    print(title)
    print("=" * 124)
    header = (
        f"{'CẤU HÌNH':<26} | {'ĐỘ ĐO':<8} | {label_a:<6} {label_b:<6} {'DIFF':<7} | "
        f"{'CI 95% (BOOTSTRAP)':<20} | {'P_BOOT':<6} | {'SIGN (W/L/T)':<12} {'P_SIGN':<6} | {'KẾT LUẬN'}"
    )
    print(header)
    print("-" * 124)
    for cfg_name, metric_label, res in rows:
        b = res["bootstrap"]
        s = res["sign_test"]
        ci_str = f"[{b['ci_low']:+.4f}, {b['ci_high']:+.4f}]"
        wlt_str = f"{s['wins']}/{s['losses']}/{s['ties']}"
        is_sig = b.get("is_significant", b["significant_ci"] and b["significant_p"])
        sig_label = "Có ý nghĩa" if is_sig else "Chưa đủ ý nghĩa"
        print(
            f"{cfg_name:<26} | {metric_label:<8} | {b['mean_a']:<6.4f} {b['mean_b']:<6.4f} {b['obs_diff']:<+7.4f} | "
            f"{ci_str:<20} | {b['p_value']:<6.4f} | {wlt_str:<12} {s['p_value']:<6.4f} | {sig_label}"
        )
    print("=" * 124)
