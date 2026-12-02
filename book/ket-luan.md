# Tổng kết

## Dữ liệu dạng bảng

Little trên tuổi–BMI ở cấp bệnh nhân cho p danh nghĩa 0,061127. Chênh tuổi giữa nhóm thiếu và có BMI là +0,477 năm, với khoảng bootstrap theo ZIP [−0,059, +0,990]. Với một hồ sơ mỗi ZIP3, khối sáu biến có p bootstrap 0,148. Kiểm tra độ nhạy theo khối cho p Holm 0,602 với không khí + mật độ và 0,004 với nhà ở, nguồn lực + PM25. Kết luận MCAR phụ thuộc phạm vi biến và tham chiếu Gaussian. Mẫu hình thiếu hiếm và khả năng các ZIP có liên hệ không gian giới hạn suy luận. Dữ liệu quan sát có thể phù hợp với cả MAR và MNAR. [EDA và cơ chế thiếu](tabular/01_eda.ipynb)

- **Điền khuyết.** kNN10 dẫn đầu Macro NRMSE trong cả ba lần che, trung bình 0,678161 ± 0,011628. MICE có RMSE gộp thấp nhất, còn Mean có sai số BMI thấp nhất trong cả ba lần. kNN3 và kNN5 đổi thứ hạng theo RMSE gộp ở seed 2025. MICE có 2.537 lượt dự đoán tỷ lệ vượt [0, 100] trên ô che và 58 trên ô thiếu tự nhiên. Sai số khôi phục chỉ tính ở ô đã che. [Điền giá trị thiếu](tabular/02_preprocessing.ipynb)
- **Ngoại lai.** Giữ toàn bộ dòng và lưu cờ. Nếu lọc theo IQR, mất 319/443 ZIP huấn luyện. Mức đổi ECDF lớn nhất là 24,36 điểm phần trăm ở tỷ lệ học dưới trung học. D của KS đo chênh lệch ECDF, còn p-value danh nghĩa chịu ảnh hưởng vì mẫu sau lọc lồng trong mẫu trước. [Ngoại lai và tác động](tabular/03_outliers.ipynb)
- **Co giãn và mã hóa.** Violin cho đủ 69 biến cho thấy phép phân vị có thể đổi hình dạng và khoảng cách. Levene minh họa BMI quan sát ở hai nhóm tuổi. One-Hot và Binary kết hợp tạo lần lượt 136 và 96 cột khi ghép cùng khối 69 biến số, với 55 và 12 VIF vô hạn. Target OOF học từ ZIP ngoài fold của dòng đang mã hóa. [Co giãn](tabular/04_scaling.ipynb) · [Mã hóa](tabular/05_encoding.ipynb)
- **Chọn đặc trưng và chiếu 2D.** Mốc giữ 133–136 cột có F1-macro cao nhất (0,452154), gần ANOVA k = 50 (0,451716). Trên cùng 2.000 dòng, trustworthiness k = 10 lần lượt là 0,91591, 0,99349 và 0,98662 cho PCA, t-SNE và UMAP. Khi khớp UMAP toàn train, điểm trên mẫu hiển thị là 0,87393 với 42 thành phần liên thông. [Lựa chọn đặc trưng và giảm chiều](tabular/06_feature_selection.ipynb)
- **Mất cân bằng.** RUS được chọn với F1-macro CV 0,509298, so với mốc biến số 0,426654. Cả bốn cấu hình đã khóa chạy trên cùng 2.652 dòng dự trữ. ADASYN có F1-macro 0,501525, nhỉnh hơn RUS 0,500629 trên tập đó. RUS giữ vai trò cấu hình đã chọn theo CV, với AUC dự trữ 0,529792. [Đánh giá lấy mẫu lại](tabular/07_class_imbalance.ipynb)

Các số liệu WiDS là thực nghiệm hồi cứu. Dữ liệu thiếu tự nhiên, mốc ghi BMI và điều trị, cùng AUC gần 0,5 giới hạn khả năng diễn giải cho dự báo thực tế.

## Dữ liệu văn bản

Sau lọc và khử trùng theo khóa chuẩn tắc, 27.752 mô tả được gom thành 25.660 họ trước khi chia. Train có 22.220 dòng và tập giữ lại có 5.532 dòng. Những ranh giới này và năm fold trong train có 0 giao theo mã dòng, họ và chuỗi xử lý đã kiểm tra. EDA dùng toàn nguồn, và các biến thể dưới ngưỡng Jaccard vẫn có thể xuất hiện ở hai phía. [EDA](text/01_eda.ipynb) · [Chia theo họ](text/02_normalization_tokenization.ipynb)

- **Chuẩn hóa và tách token.** Lowercase giảm 96.173 → 72.742 loại (24,36%). Phép chia cũ tái lập 96.377 → 72.801 (24,46%). BPE có OOV 0% nhờ bảng byte. Tách theo câu có OOV 82,6086% vì mỗi đơn vị là một câu hoàn chỉnh. [Chuẩn hóa và tokenizer](text/02_normalization_tokenization.ipynb)
- **Từ dừng và hình thái.** Bỏ từ dừng làm MI trung bình từ 0,00041289 thành 0,00039922 nat và tăng F1-macro Naive Bayes từ 0,937217 lên 0,939161, với một fold giảm. WordNet danh từ đạt 0,946560 qua LR, cao hơn mốc 0,946079 khoảng 0,000481. Porter và Snowball nén từ vựng mạnh hơn và gộp nhiều loại khác nhau hơn. [Từ dừng và hình thái](text/03_stopwords_morphology.ipynb)
- **Biểu diễn.** Word2Vec NumPy có 100 chiều và cosine cùng lớp/khác lớp là 0,81411/0,69478. Trên 1.199 dòng chung, Word2Vec có silhouette theo nhãn 0,20711 và ARI 0,44062. MiniLM có ARI 0,71748, cao hơn TF-IDF unigram 0,25979 trong K-Means. Định dạng ít dấu câu và giới hạn token con ảnh hưởng cách MiniLM đọc mô tả dài. [Các biểu diễn và cấu trúc cụm](text/04_representations.ipynb)

TF-IDF unigram được chọn bằng CV với F1-macro 0,955598 rồi đạt 0,957570 trên tập giữ lại. MiniLM đạt 0,937920, thấp hơn TF-IDF 0,019650 với khoảng bootstrap 95% theo họ [−0,025784, −0,013905]. Cả năm cấu hình SVM có điểm CV thấp hơn PR #3, còn điểm giữ lại MiniLM giảm từ 0,939364. Bảng lịch sử ghi rõ đây là các lần chia khác nhau. [Chấm cùng tập giữ lại](text/04_representations.ipynb) · [Đối chiếu lịch sử](../RUBRIC_AUDIT.md#van-ban)

## Đọc các chỉ số

RMSE gộp ưu tiên cột có sai số theo đơn vị lớn, còn Macro NRMSE cân bằng theo thang của từng biến. F1 theo ngưỡng và AUC theo xếp hạng có thể đổi ngược chiều. Silhouette theo nhãn đo độ tách của danh mục, silhouette theo cụm đo cấu trúc K-Means, ARI đo sự khớp giữa hai cách gán và F1 đo dự đoán có giám sát. Mỗi chỉ số cần được đọc cùng đơn vị, mẫu và giao thức của nó.
