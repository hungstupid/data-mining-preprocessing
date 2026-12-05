# Đối chiếu với đề bài

Đồ án chọn dữ liệu bảng cho phần (a) và văn bản cho phần (b). Mỗi phần có ba dòng chấm riêng, cùng ba dòng về mã nguồn và cuốn sách. Hai CSV dùng trong bản này khớp SHA-256 ở README. [Đề và rubric HCMUS](https://hcmus-cs-ta.github.io/lab-book/data-mining/projects/preprocessing/)

## Các dòng chấm chính thức

| Yêu cầu | Điểm | Chương và bằng chứng | Giới hạn |
|---|---:|---|---|
| A · EDA thống kê, phân phối và MCAR | 10% | [Bảng 01, Kiểm định phân phối và Little](book/tabular/01_eda.ipynb). Có 69 phép kiểm theo cỡ mẫu, hai heatmap, ma trận thiếu và kiểm định ở cấp bệnh nhân và ZIP. Little tuổi–BMI cho p = 0,061127. Khối sáu biến trên 739 ZIP cho p bootstrap = 0,148. | Tham chiếu Gaussian, các mẫu hình ZIP hiếm và sự phụ thuộc địa lý giới hạn suy luận. Little có phạm vi theo từng khối. |
| A · Phát hiện ngoại lai và mã hóa | 10% | [Bảng 03, Tỷ lệ cờ, Jaccard và KS](book/tabular/03_outliers.ipynb) có 9 cấu hình, 36 cặp và 621 giá trị D. [Bảng 05, Năm cách mã hóa và VIF](book/tabular/05_encoding.ipynb) có 454 VIF theo cột trên thiết kế đầy đủ. | D đo độ đổi phân phối. p KS danh nghĩa do mẫu lồng nhau. VIF phản ánh chính thiết kế đã điền và mã hóa. |
| A · Lựa chọn đặc trưng kèm CV F1-score | 10% | [Bảng 06, F1 qua năm fold](book/tabular/06_feature_selection.ipynb). Có 110 lượt đánh giá với số chiều min–max và trung bình. Mốc 0,452154 với 133–136 cột. ANOVA k = 50 đạt 0,451716 với 114–117 cột. | Mẫu theo ZIP và LR cố định. Hai chiều t-SNE và UMAP dùng để đánh giá láng giềng. |
| B · Text EDA và Zipf | 10% | [Văn bản 01, Độ dài, Mann–Whitney, TTR và Zipf](book/text/01_eda.ipynb). Có 12 kiểm định Holm và 12 phép kiểm độ nhạy, 4 word cloud tự dựng và top-50 mỗi lớp. Dốc Zipf gộp −1,17265, R² = 0,97718. | EDA dùng toàn nguồn. Độ dài, TTR và ước lượng trên hạng Zipf chịu ảnh hưởng của mô tả lặp. |
| B · Chuẩn hóa và so sánh tokenizer bằng OOV | 10% | [Văn bản 02, Lowercase và bốn cách tách](book/text/02_normalization_tokenization.ipynb). Lowercase giảm 24,36% số loại trên train cuối. Bảng cùng đầu vào có OOV 3,4160%, 82,6086%, 0,0030% và 0%. | Đơn vị OOV khác nhau giữa từ, câu, ký tự và BPE. Quy tắc mention có thể mất tên thương hiệu. |
| B · Vector hóa, silhouette và Sentence Transformer | 10% | [Văn bản 04, Các mục 1–9](book/text/04_representations.ipynb). BoW, ba dải TF-IDF, Word2Vec NumPy và MiniLM. Sáu biểu diễn có số chiều, độ thưa, cosine, hai silhouette, ARI và t-SNE. F1-macro giữ lại là 0,957570 và 0,937920 cho TF-IDF unigram và MiniLM. | 1.199 dòng chung khác vector 0 cho hình học. MiniLM cắt đầu vào sau 256 token con. F1 giữ lại là đánh giá nội bộ cùng nguồn. |
| Mã sạch, có chú thích, tái sản xuất được | 10% | Phiên bản thư viện được ghim. Script tạo kernel mới và lưu sau khi chạy hết chương. Kiểm tra thư viện bằng AST, 75 kiểm thử đạt và 11 notebook chạy trên CSV gốc. [Mã nguồn](https://github.com/hungstupid/data-mining-preprocessing/tree/main/src) · [Kiểm thử](https://github.com/hungstupid/data-mining-preprocessing/tree/main/tests) | Chạy lại cần hai CSV, tài nguyên NLTK và trọng số MiniLM đúng revision. |
| Repo cá nhân, cấu trúc book và README đầy đủ | 10% | README ghi MSSV, nguồn dữ liệu, checksum và lệnh chạy. [README](https://github.com/hungstupid/data-mining-preprocessing#readme) · [Mục lục](book/index.md) · [Pages](https://hungstupid.github.io/data-mining-preprocessing/) | Pages hiển thị output đã lưu. Lượt tính lại từ CSV dùng runner cục bộ. |
| Phân tích so sánh và thảo luận trong các chương | 20% | Công thức đặt trước thực thi. Kết quả và nhận xét đặt cạnh bảng, hình. Có phần mở rộng cho 63 violin bổ trợ. [Tổng kết](book/ket-luan.md) giải thích sự khác biệt giữa các chỉ số và phạm vi áp dụng. | Bằng chứng mô tả hai tập nguồn và các giao thức đã định. |

## Dữ liệu bảng

| Yêu cầu | Vị trí | Bằng chứng và giới hạn |
|---|---|---|
| Từ 10.000 dòng, 10 thuộc tính, gồm biến số, biến phân loại và cột thiếu ít nhất 5% | [01 · Dữ liệu và kiểu biến](book/tabular/01_eda.ipynb) | 12.906 dòng, 83 cột. BMI thiếu 8.965 dòng (69,46%). |
| Kiểm định phân phối và tương quan | [01 · Kiểm định phân phối, Pearson và Spearman](book/tabular/01_eda.ipynb) | Shapiro–Wilk cho BMI và D’Agostino–Pearson cho 68 biến còn lại. Cả 69 bác bỏ chuẩn ở mức danh nghĩa 0,05. Có 17 cặp với trị tuyệt đối của hệ số lớn hơn 0,9 theo ít nhất một thước đo. |
| Ma trận thiếu, Little và cơ chế thiếu | [01 · Little theo bệnh nhân và theo ZIP3](book/tabular/01_eda.ipynb) | Tuổi–BMI trên 12.906 bản ghi cho D² = 3,506534, df = 1. Chênh tuổi là +0,477 năm, KTC bootstrap theo ZIP [−0,059, +0,990]. Little sáu biến khu vực cho D² = 15,197417, df = 11. Bảng cơ chế gồm BMI, chủng tộc, bảo hiểm, điều trị, địa lý, không khí và nhà ở. |
| Độ nhạy của Little | [01 · Độ nhạy theo khối biến khu vực](book/tabular/01_eda.ipynb) | Không khí + mật độ có p bootstrap Holm 0,602. Nhà ở, nguồn lực + PM25 có p bootstrap Holm 0,004. Khối gốc không khí thiếu toàn bộ ở 6 ZIP, khối nhà ở ở 1 ZIP. Khối 67 biến có hạng 65 trên 731 ZIP đầy đủ. Mô phỏng 499 lượt với mặt nạ quan sát, nên p chưa hiệu chỉnh nhỏ nhất có thể là 0,002. |
| Điền mean, median, mode, kNN 3/5/10 và MICE | [02 · Ba mặt nạ và kết quả theo biến](book/tabular/02_preprocessing.ipynb) | Seed 2024, 2025, 2026. Mỗi seed chấm cùng 14.181 ô quan sát che cho cả bảy cấu hình. kNN10 dẫn đầu Macro NRMSE với 0,678161 ± 0,011628. MICE dẫn đầu RMSE gộp với 12.437,417884 ± 124,063701 và có 2.537/58 lượt dự đoán vượt miền ở ô che/thiếu tự nhiên. kNN3 và kNN5 đổi thứ hạng RMSE gộp ở seed 2025. Mean tốt nhất cho BMI qua ba seed. Sai số dùng giá trị quan sát che nhân tạo. |
| IQR, Z-score, Isolation Forest 0,01/0,05/0,10, LOF 10/20/50, DBSCAN | [03 · Cờ ngoại lai, Jaccard và KS](book/tabular/03_outliers.ipynb) | IQR gắn cờ 60,60%. DBSCAN có 16 cụm và 291 điểm nhiễu. D lớn nhất 0,243606 ở tỷ lệ học dưới trung học khi lọc theo IQR. Mẫu sau lọc lồng trong mẫu gốc và các ZIP có thể lặp. Giữ toàn bộ dòng, lưu cờ. |
| Min-Max, Z-score, Robust, Quantile, violin và Levene | [04 · Kết quả và Mở rộng](book/tabular/04_scaling.ipynb) | Violin 69 biến ở sáu dạng gồm mốc gốc, phân vị đều và phân vị chuẩn. Sáu biến đại diện ở phần chính, 63 biến ở mục mở rộng. W Levene là 4,285635 cho BMI gốc và ba phép affine, 3,82537 và 3,87785 cho hai ánh xạ phân vị. Minh họa 1.323/1.208 BMI quan sát theo nhóm tuổi. |
| One-Hot, Ordinal, Target OOF, Binary trên trường trên 20 mức, Frequency và VIF | [05 · Các phương pháp và VIF theo cột](book/tabular/05_encoding.ipynb) | Bang có 46 mức, mã 6 bit. Có 0 ZIP giao nhau trong 5 fold Target OOF. One-Hot có 136 cột ghép và 55 VIF vô hạn. Binary kết hợp có 96 cột ghép và 12 VIF vô hạn. Ba thiết kế còn lại mỗi thiết kế có 74 cột. Số cột hằng bằng 0 theo dữ liệu thực tế. Bảng riêng giữ phạm vi sáu biến để đối chiếu. |
| ANOVA, Chi-square, MI, RF, GB, RFE, PCA | [06 · F1 và số cột](book/tabular/06_feature_selection.ipynb) | 22 cấu hình cùng năm fold ZIP. Scaler, điền và bộ chọn học trong phần khớp. PCA giữ 99% phương sai tạo 86–87 chiều qua fold, đạt F1-macro 0,433910. |
| PCA, t-SNE và UMAP trực quan hóa | [06 · Chiếu hai chiều](book/tabular/06_feature_selection.ipynb) | Khớp và chấm cùng 2.000 dòng, đầu vào 50 PC. Trustworthiness k = 10 lần lượt 0,91591, 0,99349 và 0,98662. UMAP toàn tập huấn luyện cho 42 thành phần liên thông và trustworthiness 0,87393 trên mẫu hiển thị. |
| Nâng cao · SMOTE, ADASYN, RUS và mốc | [07 · Cấu hình khóa theo CV và tập giữ lại](book/tabular/07_class_imbalance.ipynb) | Bốn pipeline huấn luyện theo ZIP, giữ nguyên tập giữ lại 2.652 dòng. Bảng có Precision, Recall, F1-macro, ROC-AUC và chỉ số từng lớp. RUS được chọn bằng CV (0,509298). ADASYN có F1 giữ lại 0,501525, RUS 0,500629. Quyết định theo CV giữ nguyên. |

(van-ban)=
## Văn bản

| Yêu cầu | Vị trí | Bằng chứng và giới hạn |
|---|---|---|
| Ít nhất 10.000 mẫu, hai nhãn, kiểm tra trùng và mâu thuẫn | [01 · Dữ liệu và trùng](book/text/01_eda.ipynb), [02 · Họ văn bản](book/text/02_normalization_tokenization.ipynb) | 50.425 dòng, 4 nhãn, 1 mô tả thiếu, 0 khóa chuẩn tắc mâu thuẫn. Sau lọc còn 27.752 mô tả và 25.660 họ, gồm 34 họ nhiều nhãn. Nhóm Jaccard giữ nhãn gốc. |
| Độ dài và Mann–Whitney U | [01 · Độ dài](book/text/01_eda.ipynb) | Hai chỉ số, tất cả cặp nhãn, hiệu chỉnh Holm và cỡ ảnh hưởng. Clothing & Accessories ngắn hơn Electronics 43 từ theo trung vị, 41 từ sau bỏ trùng chính xác. |
| Word cloud, top-50, TTR, Zipf | [01 · Từ thường gặp, TTR và Zipf](book/text/01_eda.ipynb) | 150 từ vẽ được mỗi lớp, bảng top-50 mỗi lớp. TTR gộp 0,013776. Khớp Zipf hạng 10–10.000, đối chiếu sau bỏ trùng. |
| Chuẩn hóa theo từng bước, thay đổi từ vựng và độ dài | [02 · Tác động từng bước và viết thường](book/text/02_normalization_tokenization.ipynb) | NFKC, chữ thường, HTML, URL, mention, hashtag, ký hiệu, số và khoảng trắng. Từ vựng phân biệt hoa thường giảm 96.173 → 72.742 sau viết thường. Chia theo dòng cũ tái lập đúng 96.377 → 72.801 (24,46%). Bỏ thân hashtag đổi 49 mô tả so với chỉ bỏ dấu trên tập huấn luyện hiện tại. |
| Bốn tokenizer, OOV và độ dài | [02 · Bốn cách tách token](book/text/02_normalization_tokenization.ipynb) | NLTK word và Punkt, ký tự, BPE ở mức byte với 8.000 mục. OOV BPE 0% nhờ bảng byte, trung bình 182,25 token. Từ vựng và BPE học trên tập huấn luyện. |
| Từ dừng, MI và Naive Bayes | [03 · A1–A3](book/text/03_stopwords_morphology.ipynb) | 72.215 → 72.034 loại. MI trung bình 0,00041289 → 0,00039922 nat, F1-macro Naive Bayes 0,937217 → 0,939161. Một fold giảm điểm. MI trung bình phụ thuộc tập từ lấy trung bình. |
| Porter, Snowball, WordNet, va chạm và Logistic Regression | [03 · B1–B2](book/text/03_stopwords_morphology.ipynb) | Va chạm 31,6292%, 31,7012%, 14,9166%. WordNet đạt F1-macro CV 0,946560, mốc 0,946079. Chênh 0,000481 nhỏ so với độ lệch chuẩn giữa fold. |
| BoW, TF-IDF theo n-gram và Word2Vec | [04 · Mục 1–4](book/text/04_representations.ipynb) | TF-IDF xếp theo tần suất giảm dần và token tăng dần sau `min_df`, giữ tối đa 30.000 loại trên phần khớp. Kiểm thử tình huống đồng hạng tại ngưỡng. Word2Vec 22.220 × 100, 40.736 từ, 2 vector 0, loss 3,000642 → 1,654454. |
| Cosine, silhouette và t-SNE | [04 · Mục 5–7](book/text/04_representations.ipynb) | 2.400 cặp cùng lớp, 2.400 cặp khác lớp. Sau khi lấy mẫu 1.200 dòng phân tầng, dùng chung 1.199 dòng khác vector 0. Tách riêng silhouette theo nhãn, silhouette theo K-Means và ARI. |
| Nâng cao · MiniLM, K-Means, Linear SVM | [04 · Mục 3, 6, 8–9](book/text/04_representations.ipynb) | MiniLM có silhouette cosine theo nhãn/cụm 0,08320/0,10225, ARI 0,71748. TF-IDF unigram có 0,00985/0,00857 và ARI 0,25979. F1-macro trên cùng 5.532 dòng là 0,957570 và 0,937920 cho TF-IDF unigram và MiniLM. Khoảng bootstrap theo họ cho MiniLM trừ TF-IDF là [−0,025784, −0,013905]. |

### Ranh giới huấn luyện và đối chiếu lịch sử

Dựng họ trước khi chia từ 8.975 cặp Jaccard ≥ 0,90 trên chuỗi con 5 ký tự của đầu vào mô hình và các đẳng thức chuỗi trong từng dạng xử lý. Cố định seed 42, chọn lần chia 95 trong 128 lần theo độ gần tỷ lệ đích mỗi nhãn và tổng số dòng. Tập huấn luyện có 22.220 dòng và tập giữ lại có 5.532 dòng (19,93%). Tỷ lệ giữ lại theo từng nhãn nằm trong 19,76–20,16%. Cả ranh giới giữ lại và năm fold có 0 giao theo mã dòng, họ và các chuỗi thực tế. Hàm `row_fingerprint` băm mã dòng đã sắp theo int64 little-endian. [Chia nhóm và kiểm tra giao](book/text/02_normalization_tokenization.ipynb) · [Dấu vân tay fold](book/text/03_stopwords_morphology.ipynb)

| Tập | SHA-256 |
|---|---|
| Huấn luyện | `874c4b8beabd473b12ac8a7c27fe01ff23ce8b4054c85c1d97d9bf59c47f8dfe` |
| Giữ lại | `0414e99a07065f015cd4033580a32f642af89a0da02a6b046b0b5b4a9dbe3269` |

| Chỉ số | PR #3 (`628abe5`) | Bản chia theo họ |
|---|---:|---:|
| F1-macro CV · BoW | 0,952398 | 0,950449 |
| F1-macro CV · TF-IDF 1 | 0,956214 | 0,955598 |
| F1-macro CV · TF-IDF 1–2 | 0,954475 | 0,953781 |
| F1-macro CV · TF-IDF 1–3 | 0,953356 | 0,952192 |
| F1-macro CV · MiniLM | 0,937174 | 0,936912 |
| F1-macro CV · LR giữ hình thái | 0,945453 | 0,946079 |
| F1-macro CV · LR Porter | 0,946809 | 0,945722 |
| F1-macro CV · LR Snowball | 0,947231 | 0,946249 |
| F1-macro CV · LR WordNet danh từ | 0,947142 | 0,946560 |
| F1-macro giữ lại · TF-IDF 1 | 0,955181 | 0,957570 |
| F1-macro giữ lại · MiniLM | 0,939364 | 0,937920 |
| Word2Vec · Silhouette cosine theo nhãn / cụm | 0,23751 / 0,29460 | 0,20711 / 0,27358 |
| Word2Vec · ARI | 0,46892 | 0,44062 |
| MiniLM · ARI | 0,72719 | 0,71748 |

Các cột lịch sử dùng những lần chia và tập con hình học khác nhau. Dải TF-IDF chọn bằng CV, rồi khớp trên toàn tập huấn luyện trước khi chấm. Kết quả chịu ảnh hưởng đồng thời từ thành viên tập, cách kiểm soát trùng và phá hòa từ vựng. Các biến thể dưới ngưỡng Jaccard vẫn có thể xuất hiện hai phía. [Đầu ra lịch sử](https://github.com/hungstupid/data-mining-preprocessing/blob/628abe576db4bd358b9e919a274771c3f452b5f1/RUBRIC_AUDIT.md) · [Biểu diễn văn bản](book/text/04_representations.ipynb)

(library-policy)=
## Thư viện và mã tự triển khai

| Thành phần | Cách triển khai và kiểm chứng |
|---|---|
| Little và bootstrap | `src/little_mcar.py` dùng NumPy cho EM và thống kê theo mẫu hình. SciPy cho xác suất đuôi χ². Kiểm tra công thức rút gọn tuổi–BMI, các mặt nạ và phân phối bootstrap. |
| Target OOF, Binary, Frequency và VIF | Tự cài trong [Bảng 05](book/tabular/05_encoding.ipynb). Kiểm thử OOF khi thay nhãn giữ lại, bit của mức thiếu và mới, VIF chính xác và gần phụ thuộc. |
| UMAP | `src/umap.py` tự tính đồ thị mờ và tối ưu tọa độ. Dùng các phép láng giềng, ma trận thưa và đại số đã có. Kiểm thử đối xứng, số cạnh, seed và Swiss roll. |
| Word2Vec và word cloud | `src/word2vec.py` tự cài CBOW và gradient NumPy. `src/word_cloud.py` dùng renderer Matplotlib, bố trí và kiểm tra khung bao tự cài. Giữ kiểm thử sai phân hữu hạn và chống chồng chữ. |
| Nhóm văn bản và TF-IDF | `src/text_duplicates.py` kiểm tra Jaccard chính xác sau lọc ứng viên. `src/text_data.py` dựng thành phần và phép chia. Bộ vector hóa trong `src/text_representations.py` chọn từ vựng theo thứ tự đã chốt rồi dùng TF-IDF scikit-learn. |
| BPE và MiniLM | Hugging Face Tokenizers và Sentence Transformers theo mục văn bản của đề. PyTorch chạy CPU. Hugging Face Hub và Kaggle phục vụ tải trọng số hoặc CSV. |

Danh sách cài đặt ghim 23 phụ thuộc trực tiếp. Cả 155 phiên bản của lockfile khớp môi trường thực nghiệm. Script kiểm tra AST rà các import trong notebook, mã, kiểm thử và danh sách cài đặt. Word2Vec, đám mây từ và UMAP dùng mã tự triển khai. JavaScript của bản tĩnh phục vụ đọc sách và mở hình gốc.

## Nghiệm thu thực thi

Đợt rà soát từ `63e070e` dùng Python 3.13.3 trên macOS arm64. Hai CSV khớp SHA-256 trong README. `pip check`, kiểm tra thư viện và 75 kiểm thử đạt. Cả 11 notebook hoàn tất trong kernel mới với dữ liệu gốc. MiniLM chạy CPU cùng trọng số ghim. Tổng cộng có 152 ô mã đã chạy và 70 hình. Hàm trình bày chuẩn hóa nhãn và vùng cuộn của bảng, đồng thời xuất chú thích hình bằng HTML. Việc định dạng lại các output đã lưu giữ nguyên số liệu, ảnh PNG và thứ tự thực thi.

| Notebook | Ô code | Giây |
|---|---:|---:|
| [Bảng 01 · EDA](book/tabular/01_eda.ipynb) | 17 | 17,6 |
| [Bảng 02 · Điền thiếu](book/tabular/02_preprocessing.ipynb) | 16 | 75,9 |
| [Bảng 03 · Ngoại lai](book/tabular/03_outliers.ipynb) | 15 | 9,7 |
| [Bảng 04 · Co giãn](book/tabular/04_scaling.ipynb) | 11 | 19,8 |
| [Bảng 05 · Mã hóa](book/tabular/05_encoding.ipynb) | 11 | 29,8 |
| [Bảng 06 · Chọn đặc trưng](book/tabular/06_feature_selection.ipynb) | 11 | 46,6 |
| [Bảng 07 · Mất cân bằng](book/tabular/07_class_imbalance.ipynb) | 8 | 36,0 |
| [Văn bản 01 · EDA](book/text/01_eda.ipynb) | 17 | 23,7 |
| [Văn bản 02 · Chuẩn hóa](book/text/02_normalization_tokenization.ipynb) | 21 | 207,7 |
| [Văn bản 03 · Từ dừng và hình thái](book/text/03_stopwords_morphology.ipynb) | 11 | 88,8 |
| [Văn bản 04 · Biểu diễn](book/text/04_representations.ipynb) | 14 | 741,8 |

GitHub Actions kiểm tra thư viện, chạy kiểm thử và dựng HTML từ kết quả đã lưu bằng Jupyter Book 2.1.7 với Node 24. Bước xuất bản chạy cho `main`. Bản dựng tĩnh được kiểm tra cục bộ với 16 trang, 171 công thức KaTeX, 70 ảnh và hai URL chuyển hướng. Kiểm tra bố cục ở 1440, 1024, 768 và 390 px. Dữ liệu thô, cache và thông tin xác thực ở ngoài Git. [Workflow Pages](https://github.com/hungstupid/data-mining-preprocessing/actions/workflows/deploy.yml)
