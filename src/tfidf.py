import math
from collections import Counter
from typing import Dict, List


def compute_tfidf_vectors(tokenized_sentences: List[List[str]]) -> List[Dict[str, float]]:
    """
    Tính vector TF-IDF cho từng câu trong văn bản (tự cài đặt bằng Python thuần):
    - TF(t, S_i) = count(t, S_i) / |S_i|
    - IDF(t) = ln((N + 1) / (df(t) + 1)) + 1 (smooth IDF)
    - TF-IDF(t, S_i) = TF(t, S_i) * IDF(t)
    """
    n = len(tokenized_sentences)
    if n == 0:
        return []

    doc_freq: Counter = Counter()
    for tokens in tokenized_sentences:
        for term in set(tokens):
            doc_freq[term] += 1

    idf: Dict[str, float] = {
        term: math.log((n + 1.0) / (df + 1.0)) + 1.0
        for term, df in doc_freq.items()
    }

    vectors: List[Dict[str, float]] = []
    for tokens in tokenized_sentences:
        if not tokens:
            vectors.append({})
            continue
        term_counts = Counter(tokens)
        total_terms = float(len(tokens))
        vec = {
            term: (count / total_terms) * idf[term]
            for term, count in term_counts.items()
        }
        vectors.append(vec)

    return vectors


def compute_cosine_similarity(vec_i: Dict[str, float], vec_j: Dict[str, float]) -> float:
    """
    Tính độ tương đồng Cosine giữa hai vector thưa biểu diễn bằng dict:
    cos(v_i, v_j) = (v_i . v_j) / (||v_i||_2 * ||v_j||_2)
    """
    if not vec_i or not vec_j:
        return 0.0

    smaller, larger = (vec_i, vec_j) if len(vec_i) <= len(vec_j) else (vec_j, vec_i)
    dot_product = sum(val * larger[term] for term, val in smaller.items() if term in larger)
    if dot_product <= 0.0:
        return 0.0

    norm_i = math.sqrt(sum(val * val for val in vec_i.values()))
    norm_j = math.sqrt(sum(val * val for val in vec_j.values()))
    if norm_i <= 0.0 or norm_j <= 0.0:
        return 0.0

    return dot_product / (norm_i * norm_j)


def build_tfidf_cosine_matrix(tokenized_sentences: List[List[str]]) -> List[List[float]]:
    """
    Xây dựng ma trận tương đồng đối xứng N x N (đường chéo bằng 0) bằng Cosine TF-IDF.
    """
    n = len(tokenized_sentences)
    matrix_w = [[0.0 for _ in range(n)] for _ in range(n)]
    vectors = compute_tfidf_vectors(tokenized_sentences)

    for i in range(n):
        for j in range(i + 1, n):
            sim = compute_cosine_similarity(vectors[i], vectors[j])
            matrix_w[i][j] = sim
            matrix_w[j][i] = sim

    return matrix_w
