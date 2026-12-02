import unittest
from src.similarity import build_similarity_matrix
from src.tfidf import build_tfidf_cosine_matrix


class TestSimilarity(unittest.TestCase):
    """Kiểm thử ma trận tương đồng gốc (log_overlap) và 2 biến thể (raw_overlap, tfidf_cosine)."""

    def test_similarity_matrix_symmetry_and_zero_diagonal(self):
        """Ma trận đối xứng W_ij = W_ji và đường chéo chính W_ii = 0."""
        tokenized = [
            ["trí", "tuệ", "nhân", "tạo", "phát", "triển"],
            ["mô", "hình", "trí", "tuệ", "nhân", "tạo", "học", "máy"],
            ["du", "lịch", "biển", "đảo", "nha", "trang"],
            ["thời", "tiết", "mát", "mẻ"]
        ]
        matrix_w = build_similarity_matrix(tokenized, method="log_overlap")
        n = len(tokenized)

        self.assertEqual(len(matrix_w), n)
        for i in range(n):
            self.assertEqual(len(matrix_w[i]), n)
            self.assertEqual(matrix_w[i][i], 0.0)
            for j in range(n):
                self.assertAlmostEqual(matrix_w[i][j], matrix_w[j][i], places=7)

        self.assertGreater(matrix_w[0][1], 0.0)
        self.assertEqual(matrix_w[0][2], 0.0)

    def test_raw_overlap_variant_matrix(self):
        """Biến thể 1: Bỏ chuẩn hóa log (đếm số từ chung trực tiếp)."""
        tokenized = [
            ["công", "an", "điều", "tra", "vụ", "án"],
            ["công", "an", "bắt", "giữ", "nghi", "phạm"],
            ["thời", "tiết", "hôm", "nay", "nắng", "đẹp"]
        ]
        matrix_w = build_similarity_matrix(tokenized, method="raw_overlap")
        self.assertEqual(matrix_w[0][0], 0.0)
        self.assertEqual(matrix_w[0][1], 2.0)
        self.assertEqual(matrix_w[1][0], 2.0)
        self.assertEqual(matrix_w[0][2], 0.0)

    def test_tfidf_cosine_variant_matrix(self):
        """Biến thể 2: Độ tương đồng Cosine trên vector TF-IDF."""
        tokenized = [
            ["tòa", "án", "tuyên", "phạt", "bị", "cáo"],
            ["tòa", "án", "tuyên", "phạt", "bị", "cáo"],
            ["bị", "cáo", "khai", "nhận", "hành", "vi"],
            ["trời", "mưa", "rất", "to"]
        ]
        matrix_w = build_tfidf_cosine_matrix(tokenized)
        n = len(tokenized)
        for i in range(n):
            self.assertEqual(matrix_w[i][i], 0.0)
            for j in range(n):
                self.assertAlmostEqual(matrix_w[i][j], matrix_w[j][i], places=7)
                self.assertGreaterEqual(matrix_w[i][j], 0.0)
                self.assertLessEqual(matrix_w[i][j], 1.0 + 1e-9)

        self.assertAlmostEqual(matrix_w[0][1], 1.0, places=6)
        self.assertEqual(matrix_w[0][3], 0.0)


if __name__ == "__main__":
    unittest.main()
