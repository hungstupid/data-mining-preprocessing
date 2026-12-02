# Đối chiếu với đề bài

Đồ án chọn dữ liệu bảng ở phần (a) và văn bản ở phần (b). Đối chiếu với commit `3dbb9cc` và hai CSV đúng SHA-256 ghi trong README. [Đề và rubric HCMUS](https://hcmus-cs-ta.github.io/lab-book/data-mining/projects/preprocessing/)

## Dữ liệu bảng

Rubric chấm 10% cho EDA và kiểm định MCAR, 10% cho phát hiện ngoại lai và mã hóa, 10% cho lựa chọn đặc trưng có CV F1-score.

| Yêu cầu | Notebook và mục | Thư viện và cách cài đặt | Kết quả hoặc minh chứng |
|---|---|---|---|
| Ít nhất 10.000 dòng, 10 thuộc tính, có biến số, biến phân loại và một cột thiếu ≥ 5% | [01 · Dữ liệu và kiểu biến](book/tabular/01_eda.ipynb) | Pandas, mã kiểm tra cấu trúc | 12.906 dòng, 83 cột. BMI thiếu 69,46%. |
| Kiểm định phân phối theo cỡ mẫu | [01 · Kiểm định phân phối](book/tabular/01_eda.ipynb) | Shapiro–Wilk và D’Agostino–Pearson qua SciPy | 1 biến dùng $n\leq 5\,000$, 68 biến dùng $n>5\,000$. Cả 69 bác bỏ chuẩn ở mức 0,05. Bảng giữ log p-value khi giá trị trả về bị tràn dưới. |
| Pearson, Spearman, cặp tương quan mạnh | [01 · Tương quan đa biến](book/tabular/01_eda.ipynb) | Pandas, Seaborn | Hai heatmap và 17 cặp mạnh. Thảo luận cụm biến khu vực và đề xuất kiểm tra VIF. |
| Ma trận thiếu, Little’s MCAR, MCAR/MAR/MNAR | [01 · Thiếu dữ liệu và kiểm định Little](book/tabular/01_eda.ipynb) | Missingno vẽ ma trận. EM, Little và bootstrap tham số tự cài bằng NumPy. SciPy cho tham chiếu χ². | Tuổi–BMI có $p=0{,}061127$ và khoảng chênh tuổi theo ZIP [−0,059, +0,990] năm. Sáu biến trên 739 ZIP có $D^2=15{,}197417$, $df=11$, $p_{\mathrm{boot}}=0{,}148$. Bộ 67 biến khu vực có hạng 65 trên hồ sơ ZIP đủ quan sát. |
| Mean, median, mode, kNN 3/5/10 và MICE với mask MCAR 10%, RMSE | [02 · Điền khuyết](book/tabular/02_preprocessing.ipynb) | Scikit-learn. Tự sinh mask và tính RMSE/NRMSE | Cùng 14.181 ô quan sát được che trong tập xác thực. Macro NRMSE thấp nhất là 0,676330 với kNN10. MICE có ba bộ điền hậu nghiệm, lấy trung bình sai số của từng bộ. |
| IQR, Z-score, Isolation Forest 0,01/0,05/0,10, LOF 10/20/50, DBSCAN | [03 · Ngoại lai và tác động phân phối](book/tabular/03_outliers.ipynb) | NumPy, Pandas cho quy tắc và Jaccard. API scikit-learn cho ba mô hình. SciPy cho KS | Chín bộ cờ, 36 cặp Jaccard, 621 phép so sánh KS. IQR gắn cờ 60,60%. DBSCAN có 16 cụm và 291 điểm nhiễu. KS được đọc theo D và p-value danh nghĩa do mẫu lồng nhau. |
| Min-Max, Z-score, Robust, Quantile, violin và Levene | [04 · Co giãn](book/tabular/04_scaling.ipynb) | API scikit-learn và SciPy. Matplotlib, Seaborn cho hình | So sánh uniform và normal. W Levene của BMI là 4,285635 với gốc và các phép affine. Quantile đổi hình dạng, khoảng cách và phần đuôi. |
| One-Hot, Ordinal, Target OOF, Binary trên biến trên 20 mức, Frequency và VIF | [05 · Mã hóa](book/tabular/05_encoding.ipynb) | One-Hot và Ordinal qua scikit-learn. Tự cài ba mã nâng cao và VIF | Dùng 5 fold theo ZIP, có 0 ZIP giao nhau trong Target OOF. Bang có 46 mức quan sát, mã nhị phân 6 bit. Thiết kế từ 67 cột One-Hot xuống 27 cột Binary kết hợp. VIF dùng cùng 6 cột số làm mốc và SVD kiểm tra hạng toàn thiết kế. |
| ANOVA, Chi-square, MI, RF, GB, RFE và đồ thị F1 theo số cột | [06 · CV và lựa chọn đặc trưng](book/tabular/06_feature_selection.ipynb) | API scikit-learn, chuẩn hóa, bộ chọn và LR khớp từng fold ZIP | 22 cấu hình và 110 lượt chấm. F1-macro mốc 0,452154. ANOVA k=50 là cấu hình rút gọn tốt nhất, đạt 0,451716. |
| PCA, t-SNE và UMAP | [06 · Trực quan hóa giảm chiều](book/tabular/06_feature_selection.ipynb) | PCA, t-SNE và trustworthiness qua scikit-learn. UMAP tự cài với NumPy và đồ thị SciPy CSR | Cùng 2.000 dòng khớp và chấm từ 50 PC, trustworthiness k=10 của PCA, t-SNE và UMAP là 0,91591, 0,99349 và 0,98662. Chạy riêng UMAP trên 8.173 dòng cho 158.976 cạnh và 42 thành phần liên thông. |
| Nâng cao · SMOTE, ADASYN, RUS, Precision, Recall, Macro-F1, AUC-ROC | [07 · Mất cân bằng lớp](book/tabular/07_class_imbalance.ipynb) | Imbalanced-learn lấy mẫu lại trong pipeline huấn luyện. Scikit-learn cho LR và chỉ số | So sánh trên fold nguyên tỷ lệ lớp. RUS tăng F1 CV từ 0,426654 lên 0,509298, AUC giảm từ 0,533587 xuống 0,528749. Trên 2.652 dòng dự trữ, RUS đạt F1 0,500629 và AUC 0,529792. |

MICE dùng `IterativeImputer(sample_posterior=True)` với Bayesian Ridge và ba seed. Chương đo khả năng khôi phục giá trị của từng bộ điền. Suy luận gộp theo Rubin nằm ngoài mục tiêu đo RMSE. Tổng cộng 912 dự đoán của các biến tỷ lệ vượt miền [0, 100] qua ba bộ điền. [Điền khuyết WiDS](book/tabular/02_preprocessing.ipynb)

(van-ban)=
## Văn bản

Rubric chấm 10% cho EDA và Zipf, 10% cho chuẩn hóa và so sánh OOV của các bộ tách, 10% cho vector hóa có silhouette và Sentence Transformer.

| Yêu cầu | Notebook và mục | Thư viện và cách cài đặt | Kết quả hoặc minh chứng |
|---|---|---|---|
| Ít nhất 10.000 mẫu và 2 nhãn, kiểm tra trùng và xung đột | [01 · Dữ liệu và trùng chuỗi](book/text/01_eda.ipynb), [02 · Tái dựng tập](book/text/02_normalization_tokenization.ipynb) | Pandas, chuẩn tắc và quy tắc lọc tự cài, chia phân tầng scikit-learn | 50.425 dòng, 4 nhãn, 1 mô tả thiếu, 0 nhóm xung đột. Sau lọc còn 27.752, chia 22.201/5.551 với seed 42. |
| Phân phối độ dài theo lớp và Mann–Whitney U | [01 · Độ dài văn bản](book/text/01_eda.ipynb) | Matplotlib, Seaborn, SciPy và hiệu chỉnh Holm qua Statsmodels | Số từ và ký tự, 12 phép kiểm chính và 12 kiểm tra độ nhạy sau bỏ trùng chính xác, kèm cỡ ảnh hưởng. |
| Đám mây từ, bảng top-50, TTR và phân phối Zipf | [01 · Từ thường gặp, TTR và Zipf](book/text/01_eda.ipynb) | Đếm và bố trí từ tự cài với thư viện chuẩn, NumPy và renderer Matplotlib | 150 từ hiển thị ở mỗi lớp, 0 từ hết vị trí. Giữ bảng top-50 từng lớp. TTR gộp 0,013776. Dốc Zipf gộp −1,17265 với $R^2=0{,}97718$. |
| Chuẩn hóa và biến động từ vựng, độ dài ở mỗi bước | [02 · Thay đổi từng bước](book/text/02_normalization_tokenization.ipynb) | Tự cài bằng thư viện chuẩn Python, thống kê bằng Pandas và NumPy | NFKC, chữ thường, thẻ và thực thể HTML, URL, mention, hashtag, ký hiệu, số, khoảng trắng. Bỏ thân hashtag chủ đề, giữ tham chiếu dạng số và mã có nhãn rõ. So với chỉ bỏ dấu, 44 mô tả thay đổi. |
| Word, sentence, character, byte-level BPE, OOV và độ dài | [02 · So sánh bộ tách](book/text/02_normalization_tokenization.ipynb) | NLTK, ký tự Python, Hugging Face Tokenizers cho BPE | OOV theo lượt lần lượt 3,0714%, 75,6723%, 0,0029% và 0%. BPE có 8.000 mục và đủ 256 byte nên mã hóa được ký tự mới. Hai tập đầu vào chung có 0 chuỗi trùng nhau. |
| Stopwords, giảm từ vựng, MI và Naive Bayes | [03 · Các mục A1–A3](book/text/03_stopwords_morphology.ipynb) | Danh sách NLTK, tự tính MI nhị phân, scikit-learn cho Naive Bayes | 72.288 → 72.108 loại. MI trung bình 0,00041232 → 0,00039881 nat. F1-macro 0,936582 → 0,939004 khi bỏ từ dừng. |
| Porter, Snowball, WordNet, tỷ lệ va chạm và LR năm fold | [03 · Các mục B1–B2](book/text/03_stopwords_morphology.ipynb) | NLTK, tự tính tỷ lệ va chạm, scikit-learn cho TF-IDF và LR | Tỷ lệ loại token tham gia va chạm lần lượt 31,5350%, 31,5806%, 14,8835%. Snowball đạt F1-macro 0,947231 so với mốc 0,945453. |
| BoW, TF-IDF theo n-gram và Word2Vec huấn luyện trên dữ liệu | [04 · Các mục 1–4](book/text/04_representations.ipynb) | Scikit-learn cho BoW unigram và TF-IDF 1, 1–2, 1–3. CBOW tự cài NumPy | Cùng 22.201 dòng. Word2Vec có 100 chiều, 40.877 từ, 1 vector 0. Bảng in kích thước, độ thưa và loss từng epoch. |
| Cosine cùng/khác lớp, silhouette và t-SNE | [04 · Các mục 5–7](book/text/04_representations.ipynb) | NumPy, SciPy và scikit-learn | 2.400 cặp cùng lớp, 2.400 cặp khác lớp và 1.200 dòng chung. Silhouette trong không gian gốc, sáu hình t-SNE trên cùng dòng. |
| Nâng cao · Sentence Transformer, K-Means và Linear SVM | [04 · Các mục 3, 6, 8 và 9](book/text/04_representations.ipynb) | Sentence Transformers và PyTorch CPU cho MiniLM đóng băng. K-Means và LinearSVC qua scikit-learn | Cùng các dòng so sánh và năm tập xác thực. Trọng số ghim revision. Sau khi lọc train theo nội dung giữ lại, F1-macro trên 5.551 mô tả đạt 0,955181 với TF-IDF unigram và 0,939364 với MiniLM. Có F1 từng lớp và khoảng bootstrap theo nhóm. |

Dạng đầu vào dùng cho OOV có 0 chuỗi trùng giữa hai tập. Dạng token mô hình có 13 chuỗi trùng trước lọc. CV giữ nguyên dấu vân tay của năm tập xác thực. Đồ thị có 885 nhóm gần trùng nhiều dòng trong phần 80%. Loại 3.440 lượt dòng khớp cho Naive Bayes và 3.423 cho Logistic Regression, gồm nhóm Jaccard và đối chiếu chính xác sau phép biến đổi. Linear SVM bỏ 3.423 lượt trong CV.

Trước khi khớp, đối chiếu nội dung 5.551 mô tả giữ lại với train, phát hiện 2.950 cặp gần trùng có 856 dòng train tham gia. Sau khi loại toàn bộ thành phần train có cặp trực tiếp và các dòng trùng chuỗi token, còn 21.276 dòng để khớp cả hai mô hình, tức loại 925 dòng. Nhãn giữ lại được dùng sau dự đoán để chấm điểm, tính khoảng bootstrap và xác định 73 cặp gần trùng khác nhãn. EDA đã dùng nhãn toàn nguồn, và quy trình dựng phép chia dùng nhãn để kiểm tra xung đột và phân tầng. Kết quả phản ánh đánh giá nội bộ với train được lọc theo nội dung giữ lại. [Chuẩn hóa](book/text/02_normalization_tokenization.ipynb) · [Từ dừng và hình thái](book/text/03_stopwords_morphology.ipynb) · [Biểu diễn](book/text/04_representations.ipynb)

## Mã tự triển khai

| Phương pháp | Phần tự cài và vị trí | Kiểm chứng |
|---|---|---|
| Little’s MCAR | `src/little_mcar.py` ước lượng trung bình, hiệp phương sai Gaussian bằng EM và hiệu chuẩn bằng bootstrap tham số | Đối chiếu công thức tuổi–BMI, kiểm thử mặt nạ và xác suất đuôi bootstrap. |
| Target Encoding | `group_target_oof` trong [Tabular 05](book/tabular/05_encoding.ipynb), đếm và làm trơn theo prior chỉ của phần khớp | ZIP rời giữa fold, kiểm thử đổi nhãn phía giữ lại. |
| Binary Encoding | `fit_binary_category` và `transform_binary_category` trong [Tabular 05](book/tabular/05_encoding.ipynb), ánh xạ mức và tách bit | Mã riêng cho mức thiếu và mức mới. Bang dùng 6 bit. |
| Frequency Encoding | Ô Frequency trong [Tabular 05](book/tabular/05_encoding.ipynb), thống kê tần suất khớp trên train và ánh xạ | Tổng tần suất mỗi trường bằng 1. Bang có 47 mức kể cả thiếu, tương ứng 40 giá trị tần suất. |
| VIF | `encoding_vif` trong [Tabular 05](book/tabular/05_encoding.ipynb), hồi quy phụ có chặn với NumPy | Phân biệt cột hằng, phụ thuộc gần hoàn hảo và VIF hữu hạn. Kiểm thử ma trận biết trước. |
| Word2Vec CBOW | `src/word2vec.py` và pooling trong `src/text_representations.py` | Sai phân hữu hạn hai ma trận, chỉ số lặp, phân phối âm điều kiện, seed, loss và OOV. |
| Đám mây từ | `src/word_cloud.py`, cỡ chữ theo tần suất, xoắn ốc có seed và kiểm tra khung bao | Đo lại khung bao glyph, kiểm thử độ tái lập, chồng lấn, hết vị trí và đầu vào rỗng. |
| UMAP | `src/umap.py`, membership cục bộ, hợp mờ, khởi tạo và tối ưu tọa độ | Đồ thị thưa đối xứng, trọng số hợp lệ, seed và trustworthiness trên Swiss roll. |
| Phát hiện gần trùng | `src/text_duplicates.py`, lọc ứng viên bằng chỉ mục chuỗi con và tính chính xác Jaccard. SciPy tìm thành phần liên thông. | Đối chiếu phép tìm với duyệt mọi cặp trên mẫu kiểm thử, gồm chuỗi mới và ngưỡng đúng 0,90. |

(library-policy)=
## Phụ thuộc trước và sau

| Thành phần | Baseline `3dbb9cc` | Bản audit |
|---|---|---|
| CBOW | Gensim từ fork GitHub | Mã NumPy trong `src/word2vec.py` |
| Đám mây từ | Gói `wordcloud` 1.9.6 | Matplotlib renderer và NumPy |
| `smart_open` | Phụ thuộc của CBOW qua gói cũ | Bỏ khỏi môi trường và lockfile |
| `threadpoolctl` | Ghim trong lock, dùng trực tiếp để giới hạn luồng | Ghi rõ trong manifest với cùng phiên bản. Scikit-learn cũng yêu cầu gói này. |
| `transformers` | MiniLM và một import trực tiếp để đổi hiển thị tiến độ | Giữ phiên bản gián tiếp cho Sentence Transformers. Bỏ import đổi hiển thị. |
| `huggingface_hub` | Tải trọng số đúng revision | Giữ tải và kiểm tra tệp model. Ghi rõ cùng phiên bản 2.4.0 trong manifest. |
| IPython và nbformat | Công cụ khớp phiên bản gián tiếp | Ghim phiên bản hiện có trong manifest vì được gọi trực tiếp để trình bày, chạy hoặc kiểm thử. |
| Tổng số mục | 21 trực tiếp, 158 mục lockfile | 23 trực tiếp, 155 mục lockfile. Các gói còn lại giữ phiên bản. |

`scripts/check_library_compliance.py` đọc AST của mọi tệp Python trong `src/`, `tests/` và `scripts/`, cùng 157 ô code của 11 notebook. Kiểm tra cả alias, lời gọi import động thông dụng và hai tệp phụ thuộc. Kaggle CLI được gọi để tải CSV. Hugging Face Hub tải trọng số. BPE và Sentence Transformers dùng đúng mục Văn bản. Notebook, build, giới hạn luồng và bộ kiểm thử có các phụ thuộc chạy riêng theo chức năng.

## Chất lượng mã nguồn và báo cáo

| Yêu cầu | Minh chứng |
|---|---|
| Mã sạch và tái lập (10%) | Các hàm thuật toán có unit test và đối chiếu số. `scripts/run_notebooks.py` tạo kernel mới, xóa output cũ trước khi chạy và kiểm tra lỗi trước khi lưu. |
| Repo cá nhân, mục lục và README (10%) | [README](https://github.com/hungstupid/data-mining-preprocessing#c%C3%A0i-%C4%91%E1%BA%B7t-%C4%91%E1%BB%83-t%C3%A1i-l%E1%BA%ADp) ghi MSSV, hai nguồn dữ liệu, SHA-256 và cách dựng. `myst.yml` khai báo 11 chương. CI kiểm tra thư viện, chạy unit test, dựng HTML từ output đã lưu và xuất bản từ `main`. |
| Phân tích, đối chiếu và thảo luận (20%) | Các chương dùng công thức, bảng và hình có diễn giải. [Tổng kết](book/ket-luan.md) liên kết các kết luận thực nghiệm và phạm vi áp dụng. |

## Kết quả trước và sau

Hai cột lịch sử lấy từ output đã lưu tại các commit tương ứng. Bản này giữ nguyên tệp, seed, mã dòng xác thực, cặp cosine và 1.200 dòng dùng để chiếu văn bản. Điểm CV đổi khi cả quy tắc hashtag và dữ liệu khớp được cập nhật. Mục trên tập giữ lại đo thêm khả năng phân loại sau khi tách nhóm gần trùng.

| Phép đo | Baseline `3dbb9cc` | Audit `1c239f4` | Bản này |
|---|---:|---:|---:|
| Kích thước Word2Vec | 22.201 × 100 | 22.201 × 100 | 22.201 × 100 |
| Từ vựng, OOV theo lượt, vector 0 | 40.880, 1,2329%, 1 | 40.880, 1,2329%, 1 | 40.877, 1,2327%, 1 |
| Độ thưa Word2Vec | 0,000045 | 0,000045 | 0,000045 |
| Loss CBOW trung bình epoch đầu → cuối | — | 3,002782 → 1,661534 | 3,003676 → 1,660967 |
| Cosine cùng lớp / khác lớp | 0,55810 / 0,34296 | 0,81808 / 0,69950 | 0,81707 / 0,69807 |
| Chênh lệch cosine cùng lớp − khác lớp | 0,21514 | 0,11858 | 0,11900 |
| Silhouette cosine Word2Vec theo nhãn / theo cụm | 0,18767 / 0,27045 | 0,23790 / 0,29634 | 0,23751 / 0,29460 |
| ARI K-Means Word2Vec | 0,41370 | 0,47395 | 0,46892 |
| KL t-SNE Word2Vec, cùng 1.200 dòng | 1,06120 | 1,04647 | 1,04242 |
| Linear SVM · BoW | 0,953122 | 0,953069 | 0,952398 |
| Linear SVM · TF-IDF 1 | 0,957556 | 0,957573 | 0,956214 |
| Linear SVM · TF-IDF 1–2 | 0,955508 | 0,955312 | 0,954475 |
| Linear SVM · TF-IDF 1–3 | 0,954285 | 0,954246 | 0,953356 |
| Linear SVM · MiniLM | 0,937778 | 0,937784 | 0,937174 |
| Logistic Regression · mốc giữ hình thái | 0,947796 | 0,947745 | 0,945453 |
| Logistic Regression · Porter | 0,948326 | 0,948132 | 0,946809 |
| Logistic Regression · Snowball | 0,948839 | 0,948532 | 0,947231 |
| Logistic Regression · WordNet danh từ | 0,948857 | 0,948751 | 0,947142 |
| Naive Bayes · bỏ từ dừng | 0,939891 | 0,939891 | 0,939004 |
| F1-macro mốc chọn đặc trưng WiDS | 0,452154 | 0,452154 | 0,452154 |
| Trustworthiness UMAP khớp toàn train, chấm 2.000 dòng | — | 0,87393 | 0,87393 |
| Trustworthiness UMAP khớp và chấm 2.000 dòng | — | — | 0,98662 |
| Little theo ZIP, p bootstrap | — | — | 0,148 |
| F1-macro tập giữ lại · TF-IDF 1 | — | — | 0,955181 |
| F1-macro tập giữ lại · MiniLM | — | — | 0,939364 |

Trên tập giữ lại, chênh lệch F1-macro MiniLM − TF-IDF là −0,015817 với khoảng bootstrap 95% [−0,020504, −0,010647]. Word2Vec khớp và gộp vector trong 236,0 giây. Silhouette và K-Means dùng không gian gốc. KL t-SNE mô tả phép chiếu trong từng biểu diễn. [Biểu diễn văn bản](book/text/04_representations.ipynb)

## Nghiệm thu thực thi

Môi trường Python 3.13.3 macOS arm64 cài mới từ manifest và lockfile. `pip check` đạt, 155 phiên bản khớp ảnh chụp môi trường, 70/70 kiểm thử đạt và kiểm tra thư viện bằng AST đạt. Bộ kiểm thử cũng chạy đạt trong môi trường chỉ cài nhóm phụ thuộc của CI tĩnh.

Lượt thực nghiệm lưu tại `28bca78` chạy từng notebook từ kernel mới theo thứ tự dưới đây. Cả 157 ô code có số thứ tự thực thi và 0 output exception. Hai CSV, tài nguyên NLTK và trọng số MiniLM đúng revision được dùng lại ở dạng tệp gốc. Các vector, mặt nạ, mô hình, điểm số, bảng và hình đều được tính lại.

| Notebook | Ô code | Thời gian (giây) | Kết quả đã lưu |
|---|---:|---:|---|
| [Tabular 01 · EDA](book/tabular/01_eda.ipynb) | 17 | 10,5 | Đạt |
| [Tabular 02 · Điền khuyết](book/tabular/02_preprocessing.ipynb) | 16 | 59,4 | Đạt |
| [Tabular 03 · Ngoại lai](book/tabular/03_outliers.ipynb) | 15 | 9,0 | Đạt |
| [Tabular 04 · Co giãn](book/tabular/04_scaling.ipynb) | 11 | 6,8 | Đạt |
| [Tabular 05 · Mã hóa](book/tabular/05_encoding.ipynb) | 11 | 5,8 | Đạt |
| [Tabular 06 · Đặc trưng](book/tabular/06_feature_selection.ipynb) | 11 | 47,7 | Đạt |
| [Tabular 07 · Mất cân bằng](book/tabular/07_class_imbalance.ipynb) | 9 | 22,6 | Đạt |
| [Text 01 · EDA](book/text/01_eda.ipynb) | 18 | 17,5 | Đạt |
| [Text 02 · Chuẩn hóa và tách token](book/text/02_normalization_tokenization.ipynb) | 22 | 48,3 | Đạt |
| [Text 03 · Từ dừng và hình thái](book/text/03_stopwords_morphology.ipynb) | 12 | 64,6 | Đạt |
| [Text 04 · Biểu diễn](book/text/04_representations.ipynb) | 15 | 663,8 | Đạt |

## Bản dựng Jupyter Book

Jupyter Book 2.1.7 và Node.js 24 dựng thành công 16 trang nội dung tại tiền tố `/data-mining-preprocessing/`, kèm hai chuyển hướng cũ. Chromium tải 49 hình, hiển thị bảng kết quả và công thức KaTeX, mở đúng trang qua điều hướng và chuyển hướng đến đúng mục. Kiểm tra các đường dẫn nội bộ và tài nguyên HTTPS đã liên kết. Các trang đã sửa được kiểm tra thêm ở chiều rộng 390 px.

Bản dựng tĩnh phục vụ từ đầu ra notebook đã lưu. MyST chuyển sang tải tài liệu HTML đầy đủ sau yêu cầu `.data` không có trong bản tĩnh. Hành vi này cũng xuất hiện ở bản Pages của `main`, với trang HTML vẫn trả HTTP 200. Nhánh audit được nghiệm thu bằng bản dựng cục bộ theo cùng tiền tố Pages.

## Tệp thay đổi

| Phạm vi | Tệp |
|---|---|
| Thuật toán và ranh giới huấn luyện | `src/word2vec.py`, `src/word_cloud.py`, `src/umap.py`, `src/little_mcar.py`, `src/text_preprocessing.py`, `src/text_duplicates.py`, `src/text_representations.py` |
| Kiểm thử | `tests/test_word2vec.py`, `tests/test_word_cloud.py`, `tests/test_umap.py`, `tests/test_little_mcar.py`, `tests/test_text_duplicates.py`, `tests/test_text_stage02.py`, `tests/test_text_stage04.py` |
| Notebook và đầu ra đã tính lại | 11 tệp `.ipynb` trong bảng nghiệm thu bên trên |
| Phụ thuộc | `requirements.txt`, `requirements-lock.txt` |
| Chạy lại và CI | `scripts/run_notebooks.py`, `scripts/check_library_compliance.py`, `.github/workflows/deploy.yml` |
| Hướng dẫn và báo cáo | `README.md`, `RUBRIC_AUDIT.md`, `book/index.md`, `book/tabular/index.md`, `book/text/index.md`, `book/ket-luan.md` |
