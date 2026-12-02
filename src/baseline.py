from src.preprocessing import split_sentences


def summarize_lead_k(document: str, top_k: int = 3) -> str:
    """
    Tóm tắt đường cơ sở Lead-K (Baseline):
    Trích chọn trực tiếp K câu mở đầu của bài báo.
    """
    original_sentences = split_sentences(document)
    if not original_sentences or top_k <= 0:
        return ""
    return " ".join(original_sentences[:top_k])
