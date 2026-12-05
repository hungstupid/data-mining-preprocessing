# Tổng kết

## Dữ liệu dạng bảng

**Mẫu hình thiếu và cách điền.** Little cho kết quả khác nhau giữa khối không khí và khối nhà ở. Phạm vi biến, mẫu hình thiếu hiếm và sự phụ thuộc theo ZIP đều ảnh hưởng đến kết luận về MCAR. Trên các ô che nhân tạo, kNN10 dẫn đầu khi cân đều theo thang của từng biến (Macro NRMSE 0,6782), MICE dẫn đầu theo RMSE gộp và Mean có sai số BMI thấp nhất. Kết quả khôi phục chỉ áp dụng cho các ô có giá trị gốc để đối chiếu. [Cơ chế thiếu](tabular/01_eda.ipynb) · [Điền giá trị thiếu](tabular/02_preprocessing.ipynb)

**Giữ ngoại lai và xem xét cấu trúc đầu vào.** Lọc IQR sẽ làm mất 319 trong 443 ZIP huấn luyện, nên đồ án giữ các dòng và lưu cờ để xem lại. Các ánh xạ phân vị làm thay đổi hình dạng của những biến lệch mạnh như mật độ. Mã Binary làm thiết kế gọn hơn One-Hot, nhưng cả hai còn cột VIF vô hạn vì thiết kế vẫn có quan hệ phụ thuộc. [Ngoại lai](tabular/03_outliers.ipynb) · [Co giãn](tabular/04_scaling.ipynb) · [Mã hóa](tabular/05_encoding.ipynb)

**Đánh giá theo ZIP.** ANOVA với $k=50$ giảm số cột và có điểm gần cấu hình giữ toàn bộ, chênh F1-macro CV khoảng 0,00044. Khi xét mất cân bằng, RUS dẫn đầu qua CV (0,5093) và đạt 0,5006 trên 2.652 dòng giữ lại. ADASYN cao hơn khoảng 0,0009 trên cùng tập. Quyết định vẫn dựa trên CV. AUC gần 0,5 và thời điểm ghi BMI, điều trị chưa phù hợp với diễn giải dự báo sớm. [Lựa chọn đặc trưng](tabular/06_feature_selection.ipynb) · [Lấy mẫu lại](tabular/07_class_imbalance.ipynb)

## Dữ liệu văn bản

**Chuẩn hóa và chia theo họ.** Sau lọc trùng, đồ án gom 27.752 mô tả thành 25.660 họ trước khi chia. Viết thường giảm 24,36% số loại từ trên tập huấn luyện. BPE có OOV 0% nhờ bảng byte. Tách theo câu tính OOV trên đơn vị lớn hơn, nên hai tỷ lệ trả lời hai câu hỏi khác nhau. Các biến thể dưới ngưỡng Jaccard vẫn có thể thuộc hai phía của phép chia. [EDA văn bản](text/01_eda.ipynb) · [Chuẩn hóa và chia tập](text/02_normalization_tokenization.ipynb)

**Từ dừng và hình thái.** Bỏ từ dừng tăng F1-macro Naive Bayes khoảng 0,002 dù MI trung bình giảm nhẹ. WordNet xử lý danh từ chỉ hơn mốc Logistic Regression khoảng 0,0005. Kết quả cho thấy giảm từ vựng có thể tác động khác nhau lên tín hiệu từng từ và lên bộ phân lớp. [Từ dừng và hình thái](text/03_stopwords_morphology.ipynb)

**Cụm và phân loại.** Word2Vec có silhouette theo nhãn cao nhất, còn cụm K-Means của MiniLM khớp nhãn thật nhất theo ARI. Với Linear SVM trên 5.532 mô tả giữ lại, TF-IDF unigram đạt F1-macro 0,957570 và MiniLM đạt 0,937920. Chênh lệch MiniLM trừ TF-IDF là −0,019650, với khoảng bootstrap 95% theo họ từ −0,025784 đến −0,013905. Các thước đo hình học mô tả không gian vector, còn điểm giữ lại đánh giá dự đoán theo nhãn của nguồn E-commerce này. [Biểu diễn và chấm trên tập giữ lại](text/04_representations.ipynb)

Bảng đối chiếu ghi vị trí bằng chứng, dấu vân tay phép chia và thông tin tái lập. [Đối chiếu với đề bài](../RUBRIC_AUDIT.md)
