import unittest
from src.preprocessing import split_sentences
from src.textrank import summarize_textrank
from src.baseline import summarize_lead_k
from src.k_selection import select_k_by_reference, select_k_by_ratio


class TestSummarizers(unittest.TestCase):
    """Kiểm thử tóm tắt TextRank Top-K, baseline Lead-K và chọn K động."""

    def test_top_k_order_preservation(self):
        """Top-K trích chọn giữ nguyên thứ tự xuất hiện ban đầu của câu."""
        text = (
            "Câu mở đầu giới thiệu bối cảnh. "
            "Câu thứ hai nêu chi tiết công nghệ trí tuệ nhân tạo học máy. "
            "Câu thứ ba nói về ứng dụng học máy trí tuệ nhân tạo trong y tế thực tế. "
            "Câu thứ tư kết luận ngắn gọn."
        )
        summary, details = summarize_textrank(text, top_k=2)

        selected_sentences = split_sentences(summary)
        self.assertEqual(len(selected_sentences), 2)

        orig_sentences = split_sentences(text)
        idx1 = orig_sentences.index(selected_sentences[0])
        idx2 = orig_sentences.index(selected_sentences[1])
        self.assertLess(idx1, idx2)
        self.assertEqual(sum(1 for d in details if d["selected"]), 2)

    def test_lead_k_baseline(self):
        """Phương pháp cơ sở Lead-K trích đúng K câu mở đầu."""
        text = "Câu 1 là mở đầu. Câu 2 là thân bài. Câu 3 là dẫn chứng. Câu 4 là kết."
        lead_2 = summarize_lead_k(text, top_k=2)
        sentences = split_sentences(lead_2)
        self.assertEqual(len(sentences), 2)
        self.assertEqual(sentences[0], "Câu 1 là mở đầu.")
        self.assertEqual(sentences[1], "Câu 2 là thân bài.")

    def test_dynamic_k_selection(self):
        """Chọn K theo số câu tham chiếu và theo tỉ lệ độ dài bài báo."""
        ref_1 = "Ngày 25/2, TAND TP. Đà Nẵng tuyên phạt Hồ Xuân Huy 12 năm tù."
        ref_2 = "Vụ tai nạn xảy ra vào sáng nay tại TP. HCM. Cơ quan chức năng đang điều tra làm rõ."

        self.assertEqual(select_k_by_reference(ref_1, total_sentences=15), 1)
        self.assertEqual(select_k_by_reference(ref_2, total_sentences=15), 2)
        self.assertEqual(select_k_by_reference(ref_2, total_sentences=1), 1)

        self.assertEqual(select_k_by_ratio(total_sentences=15, ratio=0.10), 2)
        self.assertEqual(select_k_by_ratio(total_sentences=12, ratio=0.15), 2)
        self.assertEqual(select_k_by_ratio(total_sentences=20, ratio=0.15), 3)
        self.assertEqual(select_k_by_ratio(total_sentences=15, ratio=0.20), 3)
        self.assertEqual(select_k_by_ratio(total_sentences=20, ratio=0.20), 4)
        self.assertEqual(select_k_by_ratio(total_sentences=3, ratio=0.10), 1)


if __name__ == "__main__":
    unittest.main()
