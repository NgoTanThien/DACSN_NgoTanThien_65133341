import unittest
from src.statistics_test import (
    paired_bootstrap_test,
    paired_sign_test,
    compare_methods_statistically,
)


class TestStatistics(unittest.TestCase):
    """Kiểm thử kiểm định ý nghĩa thống kê Paired Bootstrap (CI 95%) và Sign Test."""

    def test_paired_bootstrap_significant_difference(self):
        """Khi phương pháp A vượt trội rõ rệt B trên mọi mẫu, CI 95% nằm hoàn toàn > 0 và p < 0.05."""
        scores_a = [0.40, 0.42, 0.38, 0.45, 0.41, 0.39, 0.44, 0.43, 0.46, 0.42]
        scores_b = [0.20, 0.21, 0.19, 0.22, 0.20, 0.18, 0.23, 0.21, 0.22, 0.20]
        res = paired_bootstrap_test(scores_a, scores_b, n_resamples=1000, alpha=0.05, seed=42)

        self.assertEqual(res["n"], 10)
        self.assertGreater(res["obs_diff"], 0.15)
        self.assertGreater(res["ci_low"], 0.0)
        self.assertGreater(res["ci_high"], res["ci_low"])
        self.assertTrue(res["significant_ci"])
        self.assertTrue(res["significant_p"])
        self.assertLess(res["p_value"], 0.05)

    def test_paired_bootstrap_identical_scores_and_reproducibility(self):
        """Khi A và B giống hệt nhau, diff = 0, CI = [0, 0], không có ý nghĩa thống kê; cùng seed cho kết quả y hệt."""
        scores = [0.25, 0.30, 0.18, 0.41, 0.22, 0.29]
        res_same = paired_bootstrap_test(scores, scores, n_resamples=1000, seed=42)
        self.assertAlmostEqual(res_same["obs_diff"], 0.0, places=9)
        self.assertAlmostEqual(res_same["ci_low"], 0.0, places=9)
        self.assertAlmostEqual(res_same["ci_high"], 0.0, places=9)
        self.assertFalse(res_same["significant_ci"])

        a = [0.31, 0.22, 0.28, 0.19, 0.35, 0.27]
        b = [0.25, 0.26, 0.24, 0.21, 0.30, 0.25]
        r1 = paired_bootstrap_test(a, b, n_resamples=1000, seed=123)
        r2 = paired_bootstrap_test(a, b, n_resamples=1000, seed=123)
        self.assertEqual(r1["ci_low"], r2["ci_low"])
        self.assertEqual(r1["ci_high"], r2["ci_high"])
        self.assertEqual(r1["p_value"], r2["p_value"])

    def test_paired_sign_test_exact_p_value(self):
        """Kiểm định dấu hai phía khớp xác suất nhị thức chính xác."""
        # 9 thắng, 1 thua, 0 hòa -> n=10, k=1: p = 2 * (C(10,0) + C(10,1)) / 2^10 = 22 / 1024
        scores_a = [2, 2, 2, 2, 2, 2, 2, 2, 2, 0]
        scores_b = [1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
        res = paired_sign_test(scores_a, scores_b)
        self.assertEqual(res["wins"], 9)
        self.assertEqual(res["losses"], 1)
        self.assertEqual(res["ties"], 0)
        self.assertAlmostEqual(res["p_value"], 22.0 / 1024.0, places=8)
        self.assertTrue(res["significant"])

        # 5 thắng, 5 thua, 2 hòa -> bỏ qua 2 hòa, p = 1.0
        a2 = [2, 2, 2, 2, 2, 0, 0, 0, 0, 0, 1, 1]
        b2 = [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
        res2 = paired_sign_test(a2, b2)
        self.assertEqual(res2["ties"], 2)
        self.assertEqual(res2["n_effective"], 10)
        self.assertAlmostEqual(res2["p_value"], 1.0, places=8)
        self.assertFalse(res2["significant"])

    def test_compare_methods_statistically_wrapper(self):
        """Hàm tổng hợp trả đầy đủ kết quả Bootstrap + Sign Test cho ROUGE-1, ROUGE-2, ROUGE-L."""
        per_a = [
            {"scores": {"rouge_1": {"f1": 0.30}, "rouge_2": {"f1": 0.15}, "rouge_l": {"f1": 0.22}}},
            {"scores": {"rouge_1": {"f1": 0.35}, "rouge_2": {"f1": 0.18}, "rouge_l": {"f1": 0.25}}},
            {"scores": {"rouge_1": {"f1": 0.28}, "rouge_2": {"f1": 0.12}, "rouge_l": {"f1": 0.20}}},
        ]
        per_b = [
            {"scores": {"rouge_1": {"f1": 0.20}, "rouge_2": {"f1": 0.10}, "rouge_l": {"f1": 0.15}}},
            {"scores": {"rouge_1": {"f1": 0.25}, "rouge_2": {"f1": 0.11}, "rouge_l": {"f1": 0.18}}},
            {"scores": {"rouge_1": {"f1": 0.21}, "rouge_2": {"f1": 0.09}, "rouge_l": {"f1": 0.14}}},
        ]
        out = compare_methods_statistically(per_a, per_b, n_resamples=1000, seed=42)
        self.assertEqual(set(out.keys()), {"rouge_1", "rouge_2", "rouge_l"})
        for m in ("rouge_1", "rouge_2", "rouge_l"):
            self.assertIn("bootstrap", out[m])
            self.assertIn("sign_test", out[m])
            self.assertGreater(out[m]["bootstrap"]["obs_diff"], 0.0)


if __name__ == "__main__":
    unittest.main()
