ĐỒ ÁN CƠ SỞ NGÀNH: TÓM TẮT VĂN BẢN TRÍCH RÚT BẰNG THUẬT TOÁN TEXTRANK
SO SÁNH VỚI BASELINE LEAD-K VÀ CÁC BIẾN THỂ ĐỘ TƯƠNG ĐỒNG TRÊN TIN TỨC TIẾNG VIỆT

1. THÔNG TIN CHUNG
- Học phần: Đồ án Cơ sở ngành
- Đề tài: Tóm tắt trích rút bằng thuật toán TextRank trên tin tức tiếng Việt
- Sinh viên thực hiện: Ngô Tấn Thiện
- Mã số sinh viên: 65133341
- Lớp sinh viên: 65.CNTT-1 - Khoa Công nghệ Thông tin, Trường Đại học Nha Trang
- Giảng viên hướng dẫn: ThS. Ngô Nguyễn Tường Nghi (nghinnt@ntu.edu.vn)
- Hạn nộp báo cáo Tuần 5: 23:59:59 ngày 02/12/2026

--------------------------------------------------------------------------------

2. CẬP NHẬT KHẮC PHỤC GÓP Ý TUẦN 4 VÀ NHIỆM VỤ TUẦN 5
- Khôi phục nguồn kiểm chứng: Toàn bộ 40/40 bài báo trong data/vietnamese_news_dataset.json đều lưu đầy đủ trường source và source_url (URL gốc trên kho ThanhChinhBK/vietnews) để kiểm chứng trực tiếp.
- Chuẩn hóa kho mã nguồn: Cấu hình .gitignore đầy đủ (loại bỏ hoàn toàn __pycache__/ và tệp bytecode khỏi repo).
- Chọn K động và báo cáo đầy đủ Precision / Recall / F1:
  + So sánh K = 3 cố định với K = K_ref (số câu tóm tắt tham chiếu, TB 1.32 câu) và K theo tỉ lệ độ dài bài báo (10% và 15%).
  + Báo cáo đầy đủ Precision, Recall và F1 cho cả 3 độ đo ROUGE-1, ROUGE-2 và ROUGE-L.
- So sánh TextRank gốc với 2 biến thể trên cùng 40 bài báo (tự cài đặt bằng Python thuần):
  + TextRank gốc: Độ tương đồng chuẩn hóa logarit độ dài (Mihalcea & Tarau, 2004).
  + Biến thể 1 (Bỏ log): Đếm trực tiếp số từ chung (Raw Overlap).
  + Biến thể 2 (TF-IDF Cosine): Độ tương đồng Cosine trên vector TF-IDF (smooth IDF).
- Phân tích lỗi chuyên sâu: Phân tích 5 bài TextRank thua Lead-3 nhiều nhất và 5 bài TextRank thắng Lead-3 nhiều nhất theo delta ROUGE-1 F1.
- Tổ chức module hóa rõ ràng: Tách độc lập từng module trong src/ và tách bộ kiểm thử tự động thành 5 tệp riêng trong tests/ (13/13 PASS).

--------------------------------------------------------------------------------

3. CẤU TRÚC THƯ MỤC DỰ ÁN

Thư mục dữ liệu (data/):
- data/vietnamese_news_dataset.json : Bộ dữ liệu 40 bài báo thật từ VietNews (12 đến 20 câu/bài, đầy đủ source_url kiểm chứng).

Thư mục mã nguồn lõi (src/):
- src/preprocessing.py : Tách câu tiếng Việt (bảo vệ từ viết tắt, số thập phân), chuẩn hóa và lọc hư từ.
- src/similarity.py    : Ma trận tương đồng W (log_overlap gốc, raw_overlap bỏ log và điều phối tfidf_cosine).
- src/tfidf.py         : Tự cài đặt vector TF-IDF (smooth IDF) và độ tương đồng Cosine.
- src/pagerank.py      : Chuẩn hóa ma trận chuyển tiếp Markov M và thuật toán PageRank lặp.
- src/textrank.py      : Giải thuật tóm tắt trích rút TextRank Top-K (giữ thứ tự xuất hiện ban đầu).
- src/baseline.py      : Phương pháp đường cơ sở Lead-K (trích K câu đầu bài báo).
- src/k_selection.py   : Các chiến lược chọn số câu K động (theo số câu tham chiếu và theo tỉ lệ độ dài).
- src/rouge.py         : Tự cài đặt ROUGE-1, ROUGE-2, ROUGE-L (Precision, Recall, F1) và tổng hợp kết quả.
- src/evaluation.py    : Đọc dữ liệu, đánh giá mô hình trên toàn bộ tập dữ liệu và phân tích bài thắng / thua.

Thư mục kiểm thử đơn vị (tests/):
- tests/test_preprocessing.py : Kiểm thử tách câu tiếng Việt và lọc hư từ.
- tests/test_similarity.py    : Kiểm thử ma trận đối xứng, biến thể bỏ log và biến thể Cosine TF-IDF.
- tests/test_pagerank.py      : Kiểm thử tổng PageRank xấp xỉ 1, bài toán 3 câu tính tay và PageRank trên TF-IDF.
- tests/test_summarizers.py   : Kiểm thử Top-K giữ thứ tự gốc, Lead-K baseline và chọn K động.
- tests/test_rouge.py         : Kiểm thử ROUGE-1, ROUGE-2, ROUGE-L và tổng hợp P / R / F1.

Tệp gốc dự án:
- main.py    : Điểm chạy chính thực hiện toàn bộ thực nghiệm Tuần 5.
- .gitignore : Loại trừ __pycache__, tệp bytecode, tệp tạm và tệp báo cáo khỏi kho mã nguồn.
- README.md  : Tài liệu mô tả dự án và hướng dẫn chạy thực nghiệm.

--------------------------------------------------------------------------------

4. HƯỚNG DẪN THỰC THI

Yêu cầu môi trường: Python 3.9 trở lên (máy thực nghiệm sử dụng Python 3.15).
Khuyến nghị thêm cờ -B để Python không tạo thư mục __pycache__ cục bộ.

a. Chạy toàn bộ bộ kiểm thử tự động (13 Unit Tests trên 5 tệp):
python3.15 -B -m unittest discover -s tests -v

Hoặc chạy riêng từng tệp kiểm thử, ví dụ:
python3.15 -B -m unittest -v tests/test_pagerank.py

b. Chạy chương trình thực nghiệm Tuần 5 trên toàn bộ 40 bài báo:
python3.15 -B main.py

--------------------------------------------------------------------------------

5. TÓM TẮT KẾT QUẢ THỰC NGHIỆM TRÊN 40 BÀI BÁO VIETNEWS

a. Tại K = 3 cố định (Precision / Recall / F1):
- TextRank gốc (chuẩn hóa log) : R-1 = 0.1457 / 0.5287 / 0.2241 | R-2 F1 = 0.1119 | R-L F1 = 0.1492
- TextRank biến thể 1 (bỏ log) : R-1 = 0.1396 / 0.5481 / 0.2189 | R-2 F1 = 0.1098 | R-L F1 = 0.1467
- TextRank biến thể 2 (TF-IDF) : R-1 = 0.1656 / 0.5466 / 0.2473 | R-2 F1 = 0.1305 | R-L F1 = 0.1731
- Lead-3 (Baseline)            : R-1 = 0.1696 / 0.5148 / 0.2502 | R-2 F1 = 0.1433 | R-L F1 = 0.1833

b. Tại K = K_ref theo số câu tham chiếu (TB 1.32 câu, Precision / Recall / F1):
- TextRank gốc (chuẩn hóa log) : R-1 = 0.1938 / 0.3518 / 0.2411 | R-2 F1 = 0.1089 | R-L F1 = 0.1587
- TextRank biến thể 1 (bỏ log) : R-1 = 0.1879 / 0.3566 / 0.2384 | R-2 F1 = 0.1113 | R-L F1 = 0.1570
- TextRank biến thể 2 (TF-IDF) : R-1 = 0.2438 / 0.3547 / 0.2738 | R-2 F1 = 0.1383 | R-L F1 = 0.1955
- Lead-K_ref (Baseline)        : R-1 = 0.2294 / 0.3329 / 0.2624 | R-2 F1 = 0.1559 | R-L F1 = 0.2024

c. Tại K theo tỉ lệ độ dài (không cần biết trước tóm tắt tham chiếu):
- TextRank gốc (K = 10%, TB 1.57 câu) : R-1 P/R/F1 = 0.1854 / 0.3851 / 0.2387 | R-L F1 = 0.1636
- Lead-K (K = 10%, TB 1.57 câu)       : R-1 P/R/F1 = 0.2100 / 0.3613 / 0.2483 | R-L F1 = 0.1937
- TextRank gốc (K = 15%, TB 2.27 câu) : R-1 P/R/F1 = 0.1670 / 0.4676 / 0.2384 | R-L F1 = 0.1580
- Lead-K (K = 15%, TB 2.27 câu)       : R-1 P/R/F1 = 0.1857 / 0.4540 / 0.2559 | R-L F1 = 0.1941
