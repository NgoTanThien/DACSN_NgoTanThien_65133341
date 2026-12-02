import unittest
from src.preprocessing import split_sentences, tokenize_and_clean


class TestPreprocessing(unittest.TestCase):
    """Kiểm thử tách câu tiếng Việt (bảo vệ viết tắt) và lọc hư từ."""

    def test_split_sentences_preserves_abbreviations_and_decimals(self):
        text = (
            "Ngày 25/2, TAND TP. Đà Nẵng xét xử vụ án lừa đảo hơn 3.2 tỷ đồng. "
            "Bị cáo khai đã lừa ông Nguyễn Văn T. và vợ chồng bà H. nhiều lần."
        )
        sentences = split_sentences(text)
        self.assertEqual(len(sentences), 2)
        self.assertIn("TAND TP. Đà Nẵng", sentences[0])
        self.assertIn("3.2 tỷ đồng", sentences[0])
        self.assertIn("Nguyễn Văn T.", sentences[1])

    def test_tokenize_and_clean_removes_stopwords_and_numbers(self):
        sentence = "Tòa án và cơ quan công an đã điều tra 2 vụ việc tại Đà Nẵng."
        tokens = tokenize_and_clean(sentence, remove_stopwords=True)
        self.assertNotIn("và", tokens)
        self.assertNotIn("đã", tokens)
        self.assertNotIn("tại", tokens)
        self.assertNotIn("2", tokens)
        self.assertIn("tòa", tokens)
        self.assertIn("công", tokens)
        self.assertIn("điều", tokens)


if __name__ == "__main__":
    unittest.main()
