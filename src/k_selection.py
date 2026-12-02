from typing import Optional
from src.preprocessing import split_sentences


def select_k_by_reference(reference_summary: str, total_sentences: int) -> int:
    """
    Chọn số câu K bằng đúng số câu của bản tóm tắt tham chiếu (giới hạn trong [1, total_sentences]).
    """
    if total_sentences <= 0:
        return 0
    ref_sentences = split_sentences(reference_summary)
    k = max(1, len(ref_sentences))
    return min(k, total_sentences)


def select_k_by_ratio(
    total_sentences: int,
    ratio: float = 0.15,
    min_k: int = 1,
    max_k: Optional[int] = None
) -> int:
    """
    Chọn số câu K theo tỉ lệ độ dài bài báo (ví dụ ratio=0.10 tương ứng 10% số câu).
    """
    if total_sentences <= 0:
        return 0
    k = max(min_k, int(round(total_sentences * ratio)))
    if max_k is not None:
        k = min(k, max_k)
    return min(k, total_sentences)
