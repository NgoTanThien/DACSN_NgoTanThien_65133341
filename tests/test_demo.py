import unittest
from demo import summarize_article_demo, load_sample_article
from web_demo import build_summarize_response, load_all_samples


class TestDemo(unittest.TestCase):
    """Kiểm thử chức năng demo CLI và Web Demo tóm tắt 1 bài báo bằng TextRank-TF-IDF và Lead-K."""

    def test_summarize_article_demo_ratio_and_fixed_k(self):
        art = load_sample_article("VN_032")
        self.assertIsNotNone(art)

        # Chế độ mặc định không dùng mẫu: K = 10%
        res_ratio = summarize_article_demo(art["content"], k=None, ratio=0.10)
        self.assertEqual(res_ratio["total_sentences"], art["sentence_count"])
        self.assertGreaterEqual(res_ratio["k_used"], 1)
        self.assertEqual(len(res_ratio["textrank_selected"]), res_ratio["k_used"])
        self.assertEqual(len(res_ratio["lead_selected"]), res_ratio["k_used"])
        self.assertTrue(len(res_ratio["textrank_summary"]) > 0)
        self.assertTrue(len(res_ratio["lead_summary"]) > 0)

        # Chế độ K cố định = 3
        res_k3 = summarize_article_demo(art["content"], k=3)
        self.assertEqual(res_k3["k_used"], 3)
        self.assertEqual(len(res_k3["textrank_selected"]), 3)
        self.assertEqual(len(res_k3["lead_selected"]), 3)
        indices = [item["original_index"] for item in res_k3["textrank_selected"]]
        self.assertEqual(indices, sorted(indices))

    def test_web_demo_summarize_response(self):
        samples = load_all_samples()
        self.assertEqual(len(samples), 80)
        art = samples[0]
        resp = build_summarize_response({
            "text": art["content"],
            "reference_summary": art["reference_summary"],
            "mode": "fixed",
            "k": 2,
        })
        self.assertTrue(resp["ok"])
        self.assertEqual(resp["k_used"], 2)
        self.assertEqual(len(resp["textrank_selected"]), 2)
        self.assertEqual(len(resp["lead_selected"]), 2)
        self.assertIsNotNone(resp["rouge"])
        self.assertIn("rouge_1", resp["rouge"]["textrank"])


if __name__ == "__main__":
    unittest.main()
