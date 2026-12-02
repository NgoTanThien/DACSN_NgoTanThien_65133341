import unittest
from src.rouge import (
    compute_rouge_n,
    compute_rouge_l,
    evaluate_summary,
    aggregate_rouge_scores,
    rouge_tokenize,
)


class TestRouge(unittest.TestCase):
    """Kiểm thử độ đo ROUGE-1, ROUGE-2, ROUGE-L tự cài đặt và hàm tổng hợp P/R/F1."""

    def test_rouge_metrics(self):
        cand = "Học sinh đi học chăm chỉ"
        ref = "Học sinh đi học mỗi ngày"

        cand_tokens = rouge_tokenize(cand)
        ref_tokens = rouge_tokenize(ref)

        r1 = compute_rouge_n(cand_tokens, ref_tokens, n=1)
        self.assertAlmostEqual(r1["recall"], 4.0 / 6.0, places=4)
        self.assertAlmostEqual(r1["precision"], 4.0 / 6.0, places=4)

        r2 = compute_rouge_n(cand_tokens, ref_tokens, n=2)
        self.assertAlmostEqual(r2["recall"], 3.0 / 5.0, places=4)
        self.assertAlmostEqual(r2["precision"], 3.0 / 5.0, places=4)

        rl = compute_rouge_l(cand_tokens, ref_tokens)
        self.assertAlmostEqual(rl["recall"], 4.0 / 6.0, places=4)
        self.assertAlmostEqual(rl["precision"], 4.0 / 6.0, places=4)

    def test_aggregate_rouge_scores(self):
        e1 = evaluate_summary("học sinh đi học", "học sinh đi học")
        e2 = evaluate_summary("trời mưa to", "học sinh đi học")
        agg = aggregate_rouge_scores([e1, e2])
        self.assertAlmostEqual(agg["rouge_1"]["precision"], 0.5, places=6)
        self.assertAlmostEqual(agg["rouge_1"]["recall"], 0.5, places=6)
        self.assertAlmostEqual(agg["rouge_1"]["f1"], 0.5, places=6)


if __name__ == "__main__":
    unittest.main()
