from typing import Any, Dict, List, Tuple
from src.preprocessing import preprocess_document
from src.similarity import build_similarity_matrix
from src.pagerank import run_pagerank_iterative


def summarize_textrank(
    document: str,
    top_k: int = 3,
    damping_factor: float = 0.85,
    epsilon: float = 1e-5,
    max_iterations: int = 100,
    similarity_method: str = "log_overlap"
) -> Tuple[str, List[Dict[str, Any]]]:
    """
    Tóm tắt trích rút văn bản bằng giải thuật TextRank:
    - Xây dựng ma trận tương đồng theo similarity_method ('log_overlap', 'raw_overlap', 'tfidf_cosine').
    - Chạy PageRank lặp đến khi hội tụ để xếp hạng câu.
    - Trích chọn Top-K câu điểm cao nhất và sắp xếp lại theo thứ tự xuất hiện ban đầu.
    """
    original_sentences, tokenized_sentences = preprocess_document(document)
    total_sentences = len(original_sentences)

    if total_sentences == 0 or top_k <= 0:
        return "", []

    if total_sentences <= top_k:
        details = [
            {
                "original_index": idx,
                "sentence": s,
                "score": 1.0 / total_sentences,
                "rank": idx + 1,
                "selected": True
            }
            for idx, s in enumerate(original_sentences)
        ]
        return " ".join(original_sentences), details

    matrix_w = build_similarity_matrix(tokenized_sentences, method=similarity_method)
    scores, _ = run_pagerank_iterative(
        matrix_w,
        damping_factor=damping_factor,
        epsilon=epsilon,
        max_iterations=max_iterations
    )

    ranked_items = sorted(
        enumerate(scores),
        key=lambda item: item[1],
        reverse=True
    )

    top_k_items = ranked_items[:top_k]
    selected_index_set = {idx for idx, _ in top_k_items}

    # Sắp xếp lại theo chỉ số xuất hiện ban đầu (giữ thứ tự gốc)
    preserved_order_items = sorted(top_k_items, key=lambda item: item[0])

    selected_sentences = [original_sentences[idx] for idx, _ in preserved_order_items]
    summary_text = " ".join(selected_sentences)

    details = [
        {
            "original_index": idx,
            "sentence": original_sentences[idx],
            "score": score,
            "rank": rank + 1,
            "selected": idx in selected_index_set
        }
        for rank, (idx, score) in enumerate(ranked_items)
    ]

    return summary_text, details
