import os
import unittest
from src.evaluation import load_dataset
from src.preprocessing import split_sentences

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
EXPECTED_KEYS = {
    "id",
    "guid",
    "source",
    "source_url",
    "category",
    "title",
    "sentence_count",
    "reference_sentence_count",
    "reference_summary",
    "content",
}


class TestDatasetIntegrity(unittest.TestCase):
    """Kiểm thử tính toàn vẹn, không trùng lặp và nguồn URL kiểm chứng của 2 tập dữ liệu VietNews."""

    def test_original_and_multicategory_datasets_integrity(self):
        orig = load_dataset(os.path.join(DATA_DIR, "vietnamese_news_dataset.json"))
        multi = load_dataset(os.path.join(DATA_DIR, "vietnews_multicategory_dataset.json"))

        self.assertEqual(len(orig), 40)
        self.assertGreaterEqual(len(multi), 30)
        self.assertLessEqual(len(multi), 40)

        combined = orig + multi
        ids = [a["id"] for a in combined]
        guids = [a["guid"] for a in combined]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(guids), len(set(guids)))

        for art in combined:
            self.assertEqual(set(art.keys()), EXPECTED_KEYS)
            self.assertTrue(art["source_url"].startswith("https://github.com/ThanhChinhBK/vietnews/blob/master/data/test_tokenized/"))
            self.assertEqual(len(split_sentences(art["content"])), art["sentence_count"])
            self.assertEqual(len(split_sentences(art["reference_summary"])), art["reference_sentence_count"])

        multi_cats = {a["category"] for a in multi}
        self.assertEqual(multi_cats, {"Kinh tế", "Giáo dục", "Thể thao"})


if __name__ == "__main__":
    unittest.main()
