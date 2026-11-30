# Tổng kết

## Dữ liệu dạng bảng

WiDS có cột thiếu nhiều và các biến cùng mô tả một khu vực. Kiểm định Little trên tuổi và BMI cho χ² = 3,506534 và p = 0,061127, với một bậc tự do. Ở mức 0,05, hai mẫu hình được xét chưa cho đủ bằng chứng để bác bỏ giả thuyết MCAR theo tham chiếu Gaussian. Cơ chế thiếu của toàn bảng vẫn chưa xác định. [EDA WiDS](tabular/01_eda.ipynb)

- **Giá trị thiếu.** kNN10 cho Macro NRMSE 0,676330, thấp nhất khi bảy cấu hình khôi phục cùng 14.181 ô trên 69 đặc trưng. MICE có RMSE gộp thấp hơn nhưng 912 dự đoán của biến tỷ lệ vượt biên qua ba lần lấy mẫu. Tiêu chí chuẩn hóa theo biến và tính hợp lệ của giá trị đều quan trọng khi triển khai. [So sánh cách điền](tabular/02_preprocessing.ipynb)
- **Ngoại lai.** Giữ toàn bộ dòng. Nếu loại theo IQR, mất 319 trong 443 ZIP huấn luyện. Các quy tắc đưa ra những tập cờ khác nhau, nên có thể dùng cờ để kiểm tra từng trường hợp. [So sánh ngoại lai](tabular/03_outliers.ipynb)
- **Co giãn và mã hóa.** Z-score là mốc cho các mô hình nhạy thang đo. Đối chiếu Robust và ánh xạ phân vị khi quan tâm ảnh hưởng của cực trị hoặc hình dạng phân phối. One-Hot giữ khác biệt giữa mức định danh, còn Binary giảm số cột từ 67 xuống 27. Phụ thuộc địa lý vẫn xuất hiện trong VIF. Target Encoding cần tính ngoài fold để tách nhãn của dòng đang mã hóa. [Co giãn](tabular/04_scaling.ipynb) · [Mã hóa](tabular/05_encoding.ipynb)
- **Đặc trưng và tỷ lệ lớp.** Giữ mốc toàn bộ cột trong phép so sánh chọn đặc trưng vì F1-macro 0,452154 vẫn cao nhất trên cùng năm fold. Trong phép so sánh riêng trên biến số, RUS tăng F1-macro từ 0,426654 lên 0,509298. AUC giảm và Brier tăng. Trên 2.652 dòng dự trữ, RUS có F1-macro 0,500629 và AUC 0,529792. [Lựa chọn đặc trưng](tabular/06_feature_selection.ipynb) · [Lấy mẫu lại](tabular/07_class_imbalance.ipynb)
- **Giảm chiều để quan sát.** UMAP tự triển khai khớp trên 8.173 dòng huấn luyện và tạo đồ thị có 42 thành phần liên thông. Trên cùng 2.000 dòng hiển thị, trustworthiness ở k = 10 là 0,91626 với PCA, 0,99349 với t-SNE và 0,87393 với UMAP. t-SNE khớp ngay trên tập con hiển thị, còn PCA và UMAP khớp trên toàn tập huấn luyện. [Chiếu hai chiều](tabular/06_feature_selection.ipynb)

Chia theo ZIP giữ các dòng cùng khu vực về một phía. Các con số trên là thực nghiệm hồi cứu. Dữ liệu thiếu tự nhiên, thời điểm ghi BMI và các dấu hiệu lâm sàng giới hạn khả năng dùng kết quả để dự báo khi tiếp nhận bệnh nhân.

## Dữ liệu văn bản

Chuỗi lặp xuất hiện nhiều trong dữ liệu E-commerce. Quy tắc khử trùng giữ một mô tả theo khóa chuẩn tắc và cho 27.752 dòng đủ điều kiện. Đám mây từ đặt được 150 từ ở mỗi lớp. Giữ số trong dạng chuẩn hóa vì phép thử bỏ số đứng riêng làm mất 1.086 loại token. Đầu vào kiểm tra tokenization giữ thêm chữ hoa và dấu câu để so sánh cả bộ tách theo câu. [EDA văn bản](text/01_eda.ipynb) · [Chuẩn hóa và tách token](text/02_normalization_tokenization.ipynb)

- **Tách token.** BPE bao phủ tập đánh giá với OOV bằng 0 nhờ bảng byte. Tách theo câu có OOV 75,6723% theo đơn vị toàn câu. OOV và độ dài chuỗi giúp chọn độ mịn phù hợp với mục tiêu sử dụng.
- **Từ dừng và hình thái.** Bỏ từ dừng làm MI trung bình giảm từ 0,00041228 xuống 0,00039877 nat và F1-macro Naive Bayes tăng từ 0,938031 lên 0,939891. WordNet có F1-macro Logistic Regression 0,948751, cao hơn mốc 0,947745 khoảng 0,00101. Porter, Snowball và WordNet đều nén số loại token theo cách có thể gộp từ khác nghĩa. [Thực nghiệm từ dừng và hình thái](text/03_stopwords_morphology.ipynb)
- **Biểu diễn.** TF-IDF unigram đạt F1-macro cao nhất (0,957573) với Linear SVM cố định. MiniLM đạt ARI 0,727192, còn Word2Vec đạt 0,47395 trên cùng 1.200 dòng. Word2Vec có cosine trung bình cùng lớp 0,81808 và khác lớp 0,69950, cho thấy nhiều mô tả khác lớp vẫn có vector gần nhau. Loss CBOW giảm từ 3,002782 xuống 1,661534 qua 10 epoch. [So sánh biểu diễn](text/04_representations.ipynb)

Các so sánh phân lớp giữ cùng năm tập xác thực và bỏ dòng trùng sau tách token ở phía khớp. Biến thể sản phẩm còn lại có thể làm kết quả nội bộ cao hơn kết quả trên nguồn mới. Với MiniLM, 12,90% mô tả huấn luyện vượt giới hạn 256 token con nên có thể mất nội dung ở cuối.

## Bài học từ hai phần

Chọn thước đo trước khi so sánh. RMSE gộp ưu tiên cột có sai số theo đơn vị lớn, còn Macro NRMSE cân bằng theo thang đo. F1 theo ngưỡng và AUC theo xếp hạng có thể đổi ngược chiều. Silhouette, ARI và F1 phản ánh các mục đích khác nhau. Giữ thiết lập đánh giá chung và học mọi bước trong đúng phần huấn luyện giúp đọc được từng đánh đổi.
