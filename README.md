ĐỒ ÁN CƠ SỞ NGÀNH: TÓM TẮT VĂN BẢN TRÍCH RÚT BẰNG THUẬT TOÁN TEXTRANK
ĐÁNH GIÁ THỐNG KÊ, ĐA CHUYÊN MỤC VÀ CHỌN K KHÔNG DÙNG TÓM TẮT MẪU TRÊN VIETNEWS

1. THÔNG TIN CHUNG
- Học phần: Đồ án Cơ sở ngành
- Đề tài: Tóm tắt trích rút bằng thuật toán TextRank trên tin tức tiếng Việt
- Sinh viên thực hiện: Ngô Tấn Thiện
- Mã số sinh viên: 65133341
- Lớp sinh viên: 65.CNTT-1 - Khoa Công nghệ Thông tin, Trường Đại học Nha Trang
- Giảng viên hướng dẫn: ThS. Ngô Nguyễn Tường Nghi (nghinnt@ntu.edu.vn)

--------------------------------------------------------------------------------

2. CẬP NHẬT TUẦN 6 VÀ DẶN DÒ BỔ SUNG
- Hiệu chỉnh diễn đạt khoa học: Bỏ cách diễn đạt đánh giá chủ quan, khẳng định quá mức và ghi chú rõ K = K_ref là cấu hình tham khảo (Oracle, biết trước độ dài tóm tắt mẫu).
- Kiểm định ý nghĩa thống kê trên 40 bài gốc (tự cài đặt Python thuần trong src/statistics_test.py):
  + Paired Bootstrap resampling (B = 1000 lần lấy mẫu lại, cố định seed = 42), báo cáo khoảng tin cậy CI 95% và p-value hai phía.
  + Kiểm định dấu hai phía chính xác (Exact Two-Sided Binomial Sign Test), báo cáo số bài thắng/thua/hòa và p-value.
- Mở rộng dữ liệu đa chuyên mục kiểm tra giả thuyết Lead Bias:
  + Bổ sung 40 bài báo VietNews thật (VN_041 đến VN_080) thuộc 3 chuyên mục khác: 14 Kinh tế, 13 Giáo dục, 13 Thể thao (12 đến 20 câu/bài, 40/40 URL gốc kiểm chứng trực tiếp trên kho ThanhChinhBK/vietnews).
  + Nâng tổng tập thực nghiệm lên 80 bài báo thật (80/80 URL kiểm chứng).
- Chọn K không dùng độ dài tóm tắt mẫu:
  + Khảo sát toàn diện dải tỉ lệ 10%, 15%, 20% tổng số câu của bài báo (so sánh với K = 3 cố định và cấu hình tham khảo K = K_ref) với đầy đủ Precision, Recall và F1.
- Mở rộng kiểm thử đơn vị: 7 tệp kiểm thử độc lập với 18 Unit Tests (18/18 PASS).

--------------------------------------------------------------------------------

3. CẤU TRÚC THƯ MỤC DỰ ÁN

Thư mục dữ liệu (data/):
- data/vietnamese_news_dataset.json       : 40 bài báo VietNews gốc (37 Pháp luật / Tòa án, 2 Kinh tế / Tài chính, 1 Xã hội / Đời sống; 40/40 source_url).
- data/vietnews_multicategory_dataset.json: 40 bài báo VietNews mở rộng (14 Kinh tế, 13 Giáo dục, 13 Thể thao; 40/40 source_url xác minh trực tiếp).

Thư mục mã nguồn lõi (src/):
- src/preprocessing.py   : Tách câu tiếng Việt (bảo vệ viết tắt, số thập phân), chuẩn hóa và lọc hư từ.
- src/similarity.py      : Ma trận tương đồng W (log_overlap gốc, raw_overlap bỏ log và điều phối tfidf_cosine).
- src/tfidf.py           : Tự cài đặt vector TF-IDF (smooth IDF) và độ tương đồng Cosine.
- src/pagerank.py        : Chuẩn hóa ma trận chuyển tiếp Markov M và thuật toán PageRank lặp.
- src/textrank.py        : Giải thuật tóm tắt trích rút TextRank Top-K (giữ thứ tự xuất hiện ban đầu).
- src/baseline.py        : Phương pháp đường cơ sở Lead-K (trích K câu đầu bài báo).
- src/k_selection.py     : Chọn K theo tỉ lệ độ dài (10%, 15%, 20% - thực tế) và K_ref (cấu hình tham khảo).
- src/rouge.py           : Tự cài đặt ROUGE-1, ROUGE-2, ROUGE-L (Precision, Recall, F1) và tổng hợp trung bình.
- src/statistics_test.py : Tự cài đặt Paired Bootstrap (B = 1000, CI 95%) và Exact Two-Sided Sign Test.
- src/evaluation.py      : Đọc dữ liệu, đánh giá toàn tập, phân tích thắng/thua và in bảng kết quả.

Thư mục kiểm thử đơn vị (tests/):
- tests/test_preprocessing.py : Kiểm thử tách câu tiếng Việt và lọc hư từ.
- tests/test_similarity.py    : Kiểm thử ma trận đối xứng, biến thể bỏ log và biến thể Cosine TF-IDF.
- tests/test_pagerank.py      : Kiểm thử tổng PageRank xấp xỉ 1, bài toán 3 câu tính tay và PageRank trên TF-IDF.
- tests/test_summarizers.py   : Kiểm thử Top-K giữ thứ tự gốc, Lead-K và chọn K động (10%, 15%, 20%, K_ref).
- tests/test_rouge.py         : Kiểm thử ROUGE-1, ROUGE-2, ROUGE-L và tổng hợp P / R / F1.
- tests/test_statistics.py    : Kiểm thử Paired Bootstrap (CI 95%, p-value, tái lập seed) và Exact Sign Test.
- tests/test_dataset.py       : Kiểm thử toàn vẹn dữ liệu 80 bài (không trùng lặp, đủ 10 trường, 80/80 URL gốc).

Tệp gốc dự án:
- main.py    : Chạy toàn bộ thực nghiệm Tuần 6 (kiểm định thống kê, chọn K không dùng mẫu, đa chuyên mục).
- .gitignore : Loại trừ __pycache__, tệp bytecode, tệp tạm và tệp báo cáo khỏi kho mã nguồn.
- README.md  : Tài liệu mô tả dự án và kết quả thực nghiệm.

--------------------------------------------------------------------------------

4. HƯỚNG DẪN THỰC THI

Yêu cầu môi trường: Python 3.9 trở lên (máy thực nghiệm sử dụng Python 3.15).
Khuyến nghị thêm cờ -B để Python không tạo thư mục __pycache__ cục bộ.

a. Chạy toàn bộ 18 Unit Tests trên 7 tệp độc lập:
python3.15 -B -m unittest discover -s tests -v

b. Chạy chương trình thực nghiệm Tuần 6 trên toàn bộ 80 bài báo:
python3.15 -B main.py

--------------------------------------------------------------------------------

5. TÓM TẮT KẾT QUẢ THỰC NGHIỆM TUẦN 6

a. Kiểm định ý nghĩa thống kê trên 40 bài gốc (TextRank-TF-IDF vs Lead-K, Bootstrap B = 1000, CI 95%):
- K = 10% (không mẫu, TB 1.57 câu): R-1 F1 = 0.2600 vs 0.2483 | Diff = +0.0118 | CI 95% = [-0.0289, +0.0492] | p_boot = 0.5580 | Sign 20/15/5 (p = 0.4996)
- K = 15% (không mẫu, TB 2.27 câu): R-1 F1 = 0.2500 vs 0.2559 | Diff = -0.0059 | CI 95% = [-0.0478, +0.0343] | p_boot = 0.7850 | Sign 20/19/1 (p = 1.0000)
- K = 20% (không mẫu, TB 3.00 câu): R-1 F1 = 0.2456 vs 0.2483 | Diff = -0.0027 | CI 95% = [-0.0378, +0.0317] | p_boot = 0.8630 | Sign 19/20/1 (p = 1.0000)
- K = 3 (cố định, TB 3.00 câu)    : R-1 F1 = 0.2473 vs 0.2502 | Diff = -0.0029 | CI 95% = [-0.0360, +0.0296] | p_boot = 0.8410 | Sign 20/20/0 (p = 1.0000)
- K = K_ref (cấu hình tham khảo)  : R-1 F1 = 0.2738 vs 0.2624 | Diff = +0.0114 | CI 95% = [-0.0432, +0.0643] | p_boot = 0.7080 | Sign 18/17/5 (p = 1.0000)
-> Kết luận: Mọi khoảng tin cậy CI 95% đều chứa 0 (p > 0.05), chưa đủ bằng chứng thống kê để kết luận TextRank-TF-IDF vượt trội Lead-K (hai phương pháp tương đương thống kê trên tập 40 bài). Ngược lại, khi so nội bộ TextRank-TF-IDF với TextRank gốc tại K = 3, mức tăng có ý nghĩa thống kê trên cả 3 độ đo (R-1 Diff = +0.0232, CI 95% = [+0.0082, +0.0387], p_boot = 0.0040; R-2 p_boot = 0.0060; R-L p_boot = 0.0040).

b. Kiểm tra giả thuyết Lead Bias theo chuyên mục (K = 10%, không dùng tóm tắt mẫu):
- Pháp luật / Tòa án (37 bài gốc) : TR-TFIDF = 0.2566 vs Lead-10% = 0.2446 (Diff = +0.0120, CI 95% = [-0.0300, +0.0570])
- Kinh tế (14 bài mới)            : TR-TFIDF = 0.2619 vs Lead-10% = 0.2794 (Diff = -0.0175, CI 95% = [-0.0608, +0.0370])
- Giáo dục (13 bài mới)           : TR-TFIDF = 0.2982 vs Lead-10% = 0.3160 (Diff = -0.0178, CI 95% = [-0.0761, +0.0403])
- Thể thao (13 bài mới)           : TR-TFIDF = 0.2341 vs Lead-10% = 0.2369 (Diff = -0.0028, CI 95% = [-0.0672, +0.0470])
- Toàn bộ 40 bài mới (KT/GD/TT)   : TR-TFIDF = 0.2647 vs Lead-10% = 0.2775 (Diff = -0.0128, CI 95% = [-0.0469, +0.0176], p_boot = 0.4450)
- Toàn bộ 80 bài gộp              : TR-TFIDF = 0.2624 vs Lead-10% = 0.2629 (Diff = -0.0005, CI 95% = [-0.0279, +0.0259], p_boot = 0.9660)

c. Chọn K không dùng độ dài tóm tắt mẫu trên toàn bộ 80 bài gộp (TextRank-TF-IDF):
- K = 10% (TB 1.55 câu): R-1 P/R/F1 = 0.2231 / 0.3846 / 0.2624 | R-2 F1 = 0.1289 | R-L F1 = 0.1877 (điểm trung bình cao nhất trong nhóm không dùng mẫu)
- K = 15% (TB 2.29 câu): R-1 P/R/F1 = 0.1823 / 0.4656 / 0.2522 | R-2 F1 = 0.1255 | R-L F1 = 0.1775
- K = 20% (TB 2.99 câu): R-1 P/R/F1 = 0.1631 / 0.5195 / 0.2403 | R-2 F1 = 0.1215 | R-L F1 = 0.1694
- K = 3 cố định (3.00) : R-1 P/R/F1 = 0.1643 / 0.5306 / 0.2444 | R-2 F1 = 0.1241 | R-L F1 = 0.1695
- K = K_ref (tham khảo): R-1 P/R/F1 = 0.2436 / 0.3473 / 0.2709 | R-2 F1 = 0.1302 | R-L F1 = 0.1934
