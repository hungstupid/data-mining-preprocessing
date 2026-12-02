# Tổng kết

## Dữ liệu dạng bảng

WiDS có cột thiếu nhiều và các biến cùng mô tả một khu vực. Little cho tuổi–BMI có p danh nghĩa 0,061127. Chênh tuổi giữa nhóm thiếu và có BMI là +0,477 năm, với khoảng bootstrap theo ZIP từ −0,059 đến +0,990 năm. Kiểm định bổ sung trên sáu biến khu vực của 739 ZIP cho p bootstrap 0,148. Kết quả chỉ có phạm vi các biến và đơn vị đã xét. Ma trận tương quan của 67 biến khu vực có hạng 65 trên 731 ZIP đủ quan sát. [EDA WiDS](tabular/01_eda.ipynb)

- **Giá trị thiếu.** kNN10 cho Macro NRMSE 0,676330, thấp nhất khi bảy cấu hình khôi phục cùng 14.181 ô trên 69 đặc trưng. MICE có RMSE gộp thấp hơn nhưng 912 dự đoán của biến tỷ lệ vượt biên qua ba lần lấy mẫu. Tiêu chí chuẩn hóa theo biến và tính hợp lệ của giá trị đều quan trọng khi triển khai. [So sánh cách điền](tabular/02_preprocessing.ipynb)
- **Ngoại lai.** Giữ toàn bộ dòng. Nếu loại theo IQR, mất 319 trong 443 ZIP huấn luyện. Các quy tắc đưa ra những tập cờ khác nhau, nên có thể dùng cờ để kiểm tra từng trường hợp. [So sánh ngoại lai](tabular/03_outliers.ipynb)
- **Co giãn và mã hóa.** Z-score là mốc cho các mô hình nhạy thang đo. Đối chiếu Robust và ánh xạ phân vị khi quan tâm ảnh hưởng của cực trị hoặc hình dạng phân phối. One-Hot giữ khác biệt giữa mức định danh, còn Binary giảm số cột từ 67 xuống 27. Phụ thuộc địa lý vẫn xuất hiện trong VIF. Target Encoding cần tính ngoài fold để tách nhãn của dòng đang mã hóa. [Co giãn](tabular/04_scaling.ipynb) · [Mã hóa](tabular/05_encoding.ipynb)
- **Đặc trưng và tỷ lệ lớp.** Giữ mốc toàn bộ cột trong phép so sánh chọn đặc trưng vì F1-macro 0,452154 vẫn cao nhất trên cùng năm fold. Trong phép so sánh riêng trên biến số, RUS tăng F1-macro từ 0,426654 lên 0,509298. AUC giảm và Brier tăng. Trên 2.652 dòng dự trữ, RUS có F1-macro 0,500629 và AUC 0,529792. [Lựa chọn đặc trưng](tabular/06_feature_selection.ipynb) · [Lấy mẫu lại](tabular/07_class_imbalance.ipynb)
- **Giảm chiều để quan sát.** Khớp và chấm cùng 2.000 dòng từ đầu vào 50 thành phần PCA, trustworthiness ở k = 10 là 0,91591 với PCA, 0,99349 với t-SNE và 0,98662 với UMAP. Chạy riêng UMAP trên toàn bộ 8.173 dòng cho 42 thành phần liên thông và đạt 0,87393 khi chỉ chấm tập con hiển thị. [Chiếu hai chiều](tabular/06_feature_selection.ipynb)

Chia theo ZIP giữ các dòng cùng khu vực về một phía. Các con số trên là thực nghiệm hồi cứu. Dữ liệu thiếu tự nhiên, thời điểm ghi BMI và các dấu hiệu lâm sàng giới hạn khả năng dùng kết quả để dự báo khi tiếp nhận bệnh nhân.

## Dữ liệu văn bản

Quy tắc khử trùng theo khóa chuẩn tắc cho 27.752 mô tả đủ điều kiện. Đám mây từ đặt được 150 từ ở mỗi lớp. Chuẩn hóa bỏ thân hashtag chủ đề, giữ số thứ tự và mã sản phẩm có nhãn rõ. Đầu vào kiểm tra tokenization giữ thêm chữ hoa và dấu câu để so sánh cả bộ tách theo câu. [EDA văn bản](text/01_eda.ipynb) · [Chuẩn hóa và tách token](text/02_normalization_tokenization.ipynb)

- **Tách token.** BPE bao phủ tập đánh giá với OOV bằng 0 nhờ bảng byte. Tách theo câu có OOV 75,6723% theo đơn vị toàn câu. OOV và độ dài chuỗi giúp chọn độ mịn phù hợp với mục tiêu sử dụng.
- **Từ dừng và hình thái.** Bỏ từ dừng làm MI trung bình giảm từ 0,00041232 xuống 0,00039881 nat và F1-macro Naive Bayes tăng từ 0,936582 lên 0,939004. Snowball đạt F1-macro Logistic Regression 0,947231, cao hơn mốc 0,945453 khoảng 0,00178. Cả ba cách đưa từ về gốc đều nén từ vựng và có thể gộp từ khác nghĩa. [Thực nghiệm từ dừng và hình thái](text/03_stopwords_morphology.ipynb)
- **Biểu diễn.** Trên cùng 1.200 dòng huấn luyện, MiniLM có ARI 0,72719 và Word2Vec có ARI 0,46892. Cosine trung bình Word2Vec cùng lớp là 0,81707 và khác lớp là 0,69807. Loss CBOW giảm từ 3,003676 xuống 1,660967 trong 10 epoch. [So sánh biểu diễn](text/04_representations.ipynb)

**Tập giữ lại.** Dùng nội dung 5.551 mô tả giữ lại để đối chiếu trùng và loại 925 dòng khỏi train trước khi khớp. Chấm cả 5.551 dòng theo nhãn gốc sau dự đoán. F1-macro là 0,955181 với TF-IDF unigram và 0,939364 với MiniLM. Chênh lệch MiniLM − TF-IDF là −0,015817 với khoảng bootstrap 95% theo nhóm [−0,020504, −0,010647]. TF-IDF đạt F1 cao hơn ở bốn lớp, chênh nhiều nhất ở Electronics (0,940952 so với 0,919943). Kết quả phụ thuộc vào ngưỡng Jaccard ký tự và nội dung dùng để lọc train. Tập giữ lại cùng nguồn đã khảo sát trong EDA. [So sánh trên tập giữ lại](text/04_representations.ipynb)

## Bài học từ hai phần

Chọn thước đo trước khi so sánh. RMSE gộp ưu tiên cột có sai số theo đơn vị lớn, còn Macro NRMSE cân bằng theo thang đo. F1 theo ngưỡng và AUC theo xếp hạng có thể đổi ngược chiều. Silhouette, ARI và F1 phản ánh các mục đích khác nhau. Giữ thiết lập đánh giá chung, ghi rõ cách chọn dòng huấn luyện và khớp tham số trên các dòng đó giúp đọc được từng đánh đổi.
