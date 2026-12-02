import math
import unittest
from src.similarity import build_similarity_matrix
from src.pagerank import run_pagerank_iterative


class TestPageRank(unittest.TestCase):
    """Kiểm thử hội tụ PageRank lặp, tổng điểm xấp xỉ 1 và bài toán 3 câu tính tay."""

    def test_pagerank_sum_to_one(self):
        """Tổng điểm PageRank trên toàn bộ đồ thị phải xấp xỉ 1.0."""
        matrix_w = [
            [0.0, 0.4, 0.2, 0.0],
            [0.4, 0.0, 0.5, 0.1],
            [0.2, 0.5, 0.0, 0.0],
            [0.0, 0.1, 0.0, 0.0]
        ]
        scores, iterations = run_pagerank_iterative(
            matrix_w, damping_factor=0.85, epsilon=1e-6, max_iterations=200
        )
        self.assertEqual(len(scores), 4)
        self.assertAlmostEqual(sum(scores), 1.0, places=5)
        self.assertGreater(iterations, 0)
        self.assertEqual(scores.index(max(scores)), 1)

    def test_three_sentences_hand_calculated(self):
        """Bài toán 3 câu tính tay khớp nghiệm giải tích (20/43, 20/43, 3/43)."""
        tokenized = [
            ["học", "sinh", "học"],
            ["học", "sinh", "thi", "đại", "học"],
            ["trời", "mưa", "to"]
        ]
        matrix_w = build_similarity_matrix(tokenized, method="log_overlap")

        expected_w12 = 2.0 / (math.log(4.0) + math.log(6.0))
        self.assertAlmostEqual(matrix_w[0][1], expected_w12, places=6)
        self.assertAlmostEqual(matrix_w[1][0], expected_w12, places=6)
        self.assertEqual(matrix_w[0][2], 0.0)
        self.assertEqual(matrix_w[1][2], 0.0)

        scores, _ = run_pagerank_iterative(
            matrix_w, damping_factor=0.85, epsilon=1e-6, max_iterations=200
        )

        self.assertAlmostEqual(scores[0], 20.0 / 43.0, places=4)
        self.assertAlmostEqual(scores[1], 20.0 / 43.0, places=4)
        self.assertAlmostEqual(scores[2], 3.0 / 43.0, places=4)
        self.assertAlmostEqual(sum(scores), 1.0, places=5)

    def test_pagerank_on_tfidf_matrix(self):
        """Kiểm thử PageRank hội tụ và xếp hạng đúng trên ma trận TF-IDF Cosine."""
        tokenized = [
            ["tòa", "án", "tuyên", "phạt", "bị", "cáo"],
            ["tòa", "án", "tuyên", "phạt", "bị", "cáo"],
            ["bị", "cáo", "khai", "nhận", "hành", "vi"],
            ["trời", "mưa", "rất", "to"]
        ]
        matrix_w = build_similarity_matrix(tokenized, method="tfidf_cosine")
        scores, _ = run_pagerank_iterative(matrix_w, damping_factor=0.85, epsilon=1e-6)
        self.assertAlmostEqual(sum(scores), 1.0, places=5)
        self.assertGreater(scores[0], scores[3])


if __name__ == "__main__":
    unittest.main()
