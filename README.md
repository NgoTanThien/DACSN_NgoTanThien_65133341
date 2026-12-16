ĐỒ ÁN CƠ SỞ NGÀNH: TÓM TẮT VĂN BẢN TRÍCH RÚT BẰNG THUẬT TOÁN TEXTRANK
XÂY ĐỒ THỊ CÂU, CHẠY PAGERANK LẶP, CHỌN CÂU ĐẠI DIỆN VÀ SO SÁNH VỚI LEAD-K BẰNG ROUGE

1. THÔNG TIN CHUNG
- Học phần: Đồ án Cơ sở ngành
- Đề tài: Tóm tắt trích rút văn bản tiếng Việt bằng thuật toán TextRank
- Sinh viên thực hiện: Ngô Tấn Thiện
- Mã số sinh viên: 65133341
- Lớp sinh viên: 65.CNTT-1 - Khoa Công nghệ Thông tin, Trường Đại học Nha Trang
- Giảng viên hướng dẫn: ThS. Ngô Nguyễn Tường Nghi (nghinnt@ntu.edu.vn)

--------------------------------------------------------------------------------

2. CẬP NHẬT CHÍNH CỦA DỰ ÁN
- Thống nhất tiêu chí kết luận ý nghĩa thống kê (alpha = 0.05): Một chênh lệch chỉ được kết luận là "Có ý nghĩa thống kê" khi và chỉ khi đồng thời thỏa mãn 2 điều kiện của Paired Bootstrap (B = 1.000, seed = 42): giá trị 0 không nằm trong khoảng tin cậy CI 95% và p_boot < 0.05. Kiểm định dấu (Exact Sign Test, p_sign) được báo cáo bổ sung nhằm kiểm tra độ bền theo số bài thắng/thua.
- Bộ dữ liệu 80 bài báo thật từ VietNews (80/80 URL gốc xác minh trực tiếp):
  + Tập gốc (40 bài, VN_001 đến VN_040): gồm 37 bài Pháp luật / Tòa án, 2 bài Kinh tế / Tài chính và 1 bài Xã hội / Đời sống.
  + Tập mở rộng đa chuyên mục (40 bài, VN_041 đến VN_080): gồm 14 bài Kinh tế, 13 bài Giáo dục và 13 bài Thể thao.
- Chọn K không dùng độ dài tóm tắt mẫu: Khảo sát dải 10%, 15%, 20% tổng số câu của bài (tách biệt với cấu hình tham khảo K = K_ref biết trước độ dài tham chiếu). Lưu ý: mức K = 10% được lựa chọn dựa trên điểm trung bình của chính tập 80 bài báo cáo (chưa tách tập validation độc lập).
- Chương trình Demo trực tiếp (demo.py): Cho phép dán trực tiếp 1 bài báo bất kỳ (hoặc nạp từ tệp / mã bài mẫu) để in đồng thời K câu tóm tắt của TextRank-TF-IDF và Lead-K.
- Bộ kiểm thử đơn vị: 8 tệp kiểm thử độc lập trong tests/ với 20 Unit Tests (20/20 PASS).

--------------------------------------------------------------------------------

3. CẤU TRÚC THƯ MỤC DỰ ÁN

Thư mục dữ liệu (data/):
- data/vietnamese_news_dataset.json       : 40 bài báo VietNews tập gốc (37 Pháp luật, 2 Kinh tế, 1 Xã hội; 40/40 source_url).
- data/vietnews_multicategory_dataset.json: 40 bài báo VietNews mở rộng (14 Kinh tế, 13 Giáo dục, 13 Thể thao; 40/40 source_url).

Thư mục mã nguồn lõi (src/):
- src/preprocessing.py   : Tách câu tiếng Việt (bảo vệ viết tắt, số thập phân), chuẩn hóa và lọc hư từ.
- src/similarity.py      : Ma trận tương đồng W (log_overlap gốc, raw_overlap bỏ log và điều phối tfidf_cosine).
- src/tfidf.py           : Tự cài đặt vector TF-IDF (smooth IDF) và độ tương đồng Cosine.
- src/pagerank.py        : Chuẩn hóa ma trận chuyển tiếp Markov M và thuật toán PageRank lặp.
- src/textrank.py        : Giải thuật tóm tắt trích rút TextRank Top-K (giữ thứ tự xuất hiện ban đầu).
- src/baseline.py        : Phương pháp đường cơ sở Lead-K (trích K câu đầu bài báo).
- src/k_selection.py     : Chọn K theo tỉ lệ độ dài (10%, 15%, 20% - thực tế) và K_ref (cấu hình tham khảo).
- src/rouge.py           : Tự cài đặt ROUGE-1, ROUGE-2, ROUGE-L (Precision, Recall, F1) và tổng hợp trung bình.
- src/statistics_test.py : Tự cài đặt Paired Bootstrap (B = 1.000, CI 95%) và Exact Two-Sided Sign Test.
- src/evaluation.py      : Đọc dữ liệu, đánh giá toàn tập, phân tích thắng/thua và in bảng kết quả.

Thư mục kiểm thử đơn vị (tests/):
- tests/test_preprocessing.py : Kiểm thử tách câu tiếng Việt và lọc hư từ.
- tests/test_similarity.py    : Kiểm thử ma trận đối xứng, biến thể bỏ log và biến thể Cosine TF-IDF.
- tests/test_pagerank.py      : Kiểm thử tổng PageRank xấp xỉ 1, bài toán 3 câu tính tay và PageRank trên TF-IDF.
- tests/test_summarizers.py   : Kiểm thử Top-K giữ thứ tự gốc, Lead-K và chọn K động (10%, 15%, 20%, K_ref).
- tests/test_rouge.py         : Kiểm thử ROUGE-1, ROUGE-2, ROUGE-L và tổng hợp P / R / F1.
- tests/test_statistics.py    : Kiểm thử Paired Bootstrap (CI 95%, p-value, tái lập seed) và Exact Sign Test.
- tests/test_dataset.py       : Kiểm thử toàn vẹn dữ liệu 80 bài (không trùng lặp, đủ 10 trường, 80/80 URL gốc).
- tests/test_demo.py          : Kiểm thử chức năng demo tóm tắt 1 bài báo bằng TextRank-TF-IDF và Lead-K.

Tệp gốc dự án:
- main.py     : Chạy toàn bộ thực nghiệm định lượng trên 80 bài báo và kiểm định ý nghĩa thống kê.
- demo.py     : Chương trình demo tương tác (CLI): dán 1 bài báo -> in K câu tóm tắt của TextRank-TF-IDF và Lead-K.
- web_demo.py : Giao diện Web Demo cục bộ thuần Python (http://127.0.0.1:8000) chạy trực quan trên trình duyệt.
- .gitignore  : Loại trừ __pycache__, tệp bytecode, tệp tạm và tệp báo cáo khỏi kho mã nguồn.
- README.md   : Tài liệu mô tả dự án, hướng dẫn chạy thực nghiệm và hướng dẫn chạy demo.

--------------------------------------------------------------------------------

4. HƯỚNG DẪN CHẠY DEMO VÀ THỰC NGHIỆM

Yêu cầu môi trường: Python 3.9 trở lên (máy thực nghiệm sử dụng Python 3.15).
Khuyến nghị thêm cờ -B để Python không tạo thư mục __pycache__ cục bộ.

a. Chạy WEB DEMO trực quan trên trình duyệt (Python thuần, không cần cài thư viện ngoài):
  python3.15 -B web_demo.py
  Sau khi chạy, trình duyệt sẽ tự động mở tại địa chỉ http://127.0.0.1:8000 (có thể đổi cổng bằng --port 8080).
  Trên giao diện Web, người dùng có thể:
  1) Chọn nhanh 1 trong 80 bài báo mẫu VietNews hoặc dán trực tiếp bất kỳ bài báo tiếng Việt nào.
  2) Chọn chế độ K theo tỉ lệ độ dài bài (10%, 15%, 20%) hoặc nhập số câu K cố định.
  3) Xem song song K câu tóm tắt của TextRank-TF-IDF (kèm chỉ số câu gốc và điểm PageRank), Lead-K và bảng điểm ROUGE-1/2/L (nếu có tóm tắt tham chiếu).

b. Chạy DEMO dòng lệnh (CLI) tóm tắt 1 bài báo (TextRank-TF-IDF so với Lead-K):

- Cách 1 (Tương tác - dán trực tiếp bài báo từ bàn phím):
  python3.15 -B demo.py
  Hướng dẫn thao tác:
  1) Dán nội dung bài báo tiếng Việt vào cửa sổ dòng lệnh (hỗ trợ nhiều đoạn).
  2) Nhấn Enter 2 lần liên tiếp trên dòng trống để kết thúc nhập bài báo.
  3) Nhập số câu K cố định (ví dụ: 3), hoặc tỉ lệ phần trăm (ví dụ: 15%), hoặc nhấn Enter để dùng mặc định K = 10% số câu của bài (tối thiểu 1 câu).
  4) Chương trình sẽ in ra K câu tóm tắt của TextRank-TF-IDF (kèm chỉ số câu gốc và điểm PageRank) cùng K câu mở đầu của Lead-K để đối chiếu trực tiếp.

- Cách 2 (Chạy nhanh trên một bài báo mẫu có sẵn trong bộ 80 bài VietNews, kèm đối chiếu ROUGE):
  python3.15 -B demo.py --sample VN_032
  python3.15 -B demo.py --sample VN_041 --k 3
  python3.15 -B demo.py --sample VN_068 --ratio 0.15

- Cách 3 (Đọc bài báo từ một tệp văn bản .txt chuẩn UTF-8):
  python3.15 -B demo.py --file duong_dan_bai_bao.txt --ratio 0.10

c. Chạy toàn bộ 20 Unit Tests trên 8 tệp độc lập:
  python3.15 -B -m unittest discover -s tests -v

d. Chạy toàn bộ thực nghiệm trên 80 bài báo (kiểm định Bootstrap CI 95%, Sign Test, đa chuyên mục):
  python3.15 -B main.py

--------------------------------------------------------------------------------

5. TÓM TẮT KẾT QUẢ THỰC NGHIỆM

a. Kiểm định ý nghĩa thống kê trên 40 bài tập gốc (TextRank-TF-IDF vs Lead-K, Bootstrap B = 1.000, CI 95%):
- K = 10% (không mẫu, TB 1.57 câu): R-1 F1 = 0.2600 vs 0.2483 | Diff = +0.0118 | CI 95% = [-0.0289, +0.0492] | p_boot = 0.5580 | Sign 20/15/5 (p = 0.4996) -> Chưa đủ ý nghĩa
- K = 15% (không mẫu, TB 2.27 câu): R-1 F1 = 0.2500 vs 0.2559 | Diff = -0.0059 | CI 95% = [-0.0478, +0.0343] | p_boot = 0.7850 | Sign 20/19/1 (p = 1.0000) -> Chưa đủ ý nghĩa
- K = 20% (không mẫu, TB 3.00 câu): R-1 F1 = 0.2456 vs 0.2483 | Diff = -0.0027 | CI 95% = [-0.0378, +0.0317] | p_boot = 0.8630 | Sign 19/20/1 (p = 1.0000) -> Chưa đủ ý nghĩa
- K = 3 (cố định, TB 3.00 câu)    : R-1 F1 = 0.2473 vs 0.2502 | Diff = -0.0029 | CI 95% = [-0.0360, +0.0296] | p_boot = 0.8410 | Sign 20/20/0 (p = 1.0000) -> Chưa đủ ý nghĩa
- K = K_ref (cấu hình tham khảo)  : R-1 F1 = 0.2738 vs 0.2624 | Diff = +0.0114 | CI 95% = [-0.0432, +0.0643] | p_boot = 0.7080 | Sign 18/17/5 (p = 1.0000) -> Chưa đủ ý nghĩa
-> Theo tiêu chí thống nhất (0 không thuộc CI 95% và p_boot < 0.05), chưa có bằng chứng thống kê cho thấy TextRank-TF-IDF vượt Lead-K trên 40 bài gốc. Ngược lại, khi so nội bộ TextRank-TF-IDF với TextRank gốc tại K = 3, mức tăng có ý nghĩa thống kê trên cả 3 độ đo (R-1 Diff = +0.0232, CI 95% = [+0.0082, +0.0387], p_boot = 0.0040; R-2 p_boot = 0.0060; R-L p_boot = 0.0040).

b. Đánh giá Lead Bias theo tập dữ liệu và chuyên mục (K = 10%, không dùng tóm tắt mẫu):
- Tập gốc (40 bài: 37 PL, 2 KT, 1 XH) : TR-TFIDF = 0.2600 vs Lead-10% = 0.2483 (Diff = +0.0118, CI 95% = [-0.0289, +0.0492])
  + Riêng nhóm Pháp luật (37/40 gốc)  : TR-TFIDF = 0.2566 vs Lead-10% = 0.2446 (Diff = +0.0120, CI 95% = [-0.0300, +0.0570])
- Kinh tế (14 bài mở rộng)            : TR-TFIDF = 0.2619 vs Lead-10% = 0.2794 (Diff = -0.0175, CI 95% = [-0.0608, +0.0370])
- Giáo dục (13 bài mở rộng)           : TR-TFIDF = 0.2982 vs Lead-10% = 0.3160 (Diff = -0.0178, CI 95% = [-0.0761, +0.0403])
- Thể thao (13 bài mở rộng)           : TR-TFIDF = 0.2341 vs Lead-10% = 0.2369 (Diff = -0.0028, CI 95% = [-0.0672, +0.0470])
- Tập mở rộng (40 bài: KT/GD/TT)      : TR-TFIDF = 0.2647 vs Lead-10% = 0.2775 (Diff = -0.0128, CI 95% = [-0.0469, +0.0176], p_boot = 0.4450)
- Tập gộp toàn bộ (80 bài)            : TR-TFIDF = 0.2624 vs Lead-10% = 0.2629 (Diff = -0.0005, CI 95% = [-0.0279, +0.0259], p_boot = 0.9660)

c. Chọn K không dùng độ dài tóm tắt mẫu trên toàn bộ 80 bài gộp (TextRank-TF-IDF):
- K = 10% (TB 1.55 câu): R-1 P/R/F1 = 0.2231 / 0.3846 / 0.2624 | R-2 F1 = 0.1289 | R-L F1 = 0.1877 (điểm trung bình cao nhất trên tập khảo sát)
- K = 15% (TB 2.29 câu): R-1 P/R/F1 = 0.1823 / 0.4656 / 0.2522 | R-2 F1 = 0.1255 | R-L F1 = 0.1775
- K = 20% (TB 2.99 câu): R-1 P/R/F1 = 0.1631 / 0.5195 / 0.2403 | R-2 F1 = 0.1215 | R-L F1 = 0.1694
- K = 3 cố định (3.00) : R-1 P/R/F1 = 0.1643 / 0.5306 / 0.2444 | R-2 F1 = 0.1241 | R-L F1 = 0.1695
- K = K_ref (tham khảo): R-1 P/R/F1 = 0.2436 / 0.3473 / 0.2709 | R-2 F1 = 0.1302 | R-L F1 = 0.1934
(Ghi chú: Tỉ lệ K = 10% được chọn trực tiếp trên chính tập 80 bài báo cáo, cần kiểm chứng thêm trên tập kiểm thử độc lập.)
