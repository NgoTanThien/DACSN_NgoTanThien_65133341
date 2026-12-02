import math
from typing import List
from src.tfidf import build_tfidf_cosine_matrix


def compute_sentence_similarity(tokens_i: List[str], tokens_j: List[str]) -> float:
    """
    Độ tương đồng TextRank gốc (Mihalcea & Tarau, 2004):
    w_ij = |S_i ∩ S_j| / (ln(|S_i| + 1) + ln(|S_j| + 1))
    """
    if not tokens_i or not tokens_j:
        return 0.0

    overlap_count = len(set(tokens_i).intersection(set(tokens_j)))
    if overlap_count == 0:
        return 0.0

    denominator = math.log(len(tokens_i) + 1.0) + math.log(len(tokens_j) + 1.0)
    if denominator <= 0.0:
        return 0.0

    return overlap_count / denominator


def compute_raw_overlap_similarity(tokens_i: List[str], tokens_j: List[str]) -> float:
    """
    Biến thể bỏ chuẩn hóa logarit độ dài (Raw Overlap):
    w_ij = |S_i ∩ S_j|
    """
    if not tokens_i or not tokens_j:
        return 0.0
    return float(len(set(tokens_i).intersection(set(tokens_j))))


def build_similarity_matrix(
    tokenized_sentences: List[List[str]],
    method: str = "log_overlap"
) -> List[List[float]]:
    """
    Xây dựng ma trận tương đồng đối xứng W kích thước N x N (đường chéo bằng 0).
    Hỗ trợ 3 phương pháp:
    - 'log_overlap'  : TextRank gốc có chuẩn hóa log độ dài (mặc định).
    - 'raw_overlap'  : Biến thể bỏ chuẩn hóa log (đếm số từ chung trực tiếp).
    - 'tfidf_cosine' : Biến thể Cosine trên vector TF-IDF (src/tfidf.py).
    """
    if method == "tfidf_cosine":
        return build_tfidf_cosine_matrix(tokenized_sentences)

    if method == "log_overlap":
        sim_fn = compute_sentence_similarity
    elif method == "raw_overlap":
        sim_fn = compute_raw_overlap_similarity
    else:
        raise ValueError(f"Phương pháp độ tương đồng không được hỗ trợ: {method}")

    n = len(tokenized_sentences)
    matrix_w = [[0.0 for _ in range(n)] for _ in range(n)]

    for i in range(n):
        for j in range(i + 1, n):
            sim = sim_fn(tokenized_sentences[i], tokenized_sentences[j])
            matrix_w[i][j] = sim
            matrix_w[j][i] = sim

    return matrix_w
