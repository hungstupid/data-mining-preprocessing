# Phần B · Dữ liệu văn bản

## Bài toán và dữ liệu

E-commerce Text Classification chứa 50.425 bản ghi từ một nền tảng thương mại điện tử ở Ấn Độ. Mỗi bản ghi gồm mô tả (`text`) và danh mục (`label`), thuộc một trong bốn lớp Household, Books, Clothing & Accessories và Electronics. Tệp gốc có một mô tả thiếu và 22.622 dòng dư do trùng chính xác trong phạm vi hợp lệ. [Kaggle](https://www.kaggle.com/datasets/saurabhshahane/ecommerce-text-classification) · [Zenodo, phiên bản 2, CC BY 4.0](https://zenodo.org/records/3355823)

## Các chương

| Chương | Câu hỏi |
|---|---|
| [01. Phân tích khám phá](01_eda.ipynb) | Độ dài, từ thường gặp, TTR và Zipf khác thế nào theo lớp và sau bỏ trùng? |
| [02. Chuẩn hóa và tách token](02_normalization_tokenization.ipynb) | Mỗi phép chuẩn hóa đổi văn bản ra sao? Tách theo từ, câu, ký tự và BPE khác gì về OOV và độ dài? |
| [03. Từ dừng và xử lý hình thái](03_stopwords_morphology.ipynb) | Bỏ từ dừng đổi MI và Naive Bayes thế nào? Các cách đưa từ về gốc ảnh hưởng va chạm và Logistic Regression ra sao? |
| [04. Biểu diễn văn bản](04_representations.ipynb) | BoW, TF-IDF, Word2Vec và MiniLM khác gì về độ thưa, không gian, phân cụm và Linear SVM? |

## Giao thức đánh giá

Sau khi loại mô tả hoặc nhãn không hợp lệ, khóa xung đột và trùng, còn 27.752 mô tả chuẩn tắc duy nhất. Chia phân tầng 80/20 với seed 42, được 22.201 dòng huấn luyện và 5.551 dòng đánh giá. Hai tập tách biệt về mã dòng và khóa chuẩn tắc. EDA dùng nội dung và nhãn toàn nguồn. Khâu dựng phép chia dùng nhãn để kiểm tra xung đột và phân tầng. Chương 02 dùng tập giữ lại để đo OOV và độ dài chuỗi.

Các chương 03–04 dùng cùng năm tập xác thực. Phần khớp bỏ những dòng thuộc nhóm gần trùng với dòng xác thực. Nhóm là thành phần liên thông của các cặp có Jaccard ≥ 0,90 trên tập chuỗi con 5 ký tự. Từ vựng, IDF và bộ phân lớp học từ phần khớp của mỗi fold. MiniLM dùng trọng số đóng băng. Word2Vec NumPy học trên 22.201 dòng huấn luyện để mô tả cosine, silhouette, K-Means và t-SNE. Biến thể dưới ngưỡng Jaccard vẫn có thể xuất hiện ở nhiều fold.

Chương 04 dùng nội dung 5.551 mô tả giữ lại để nhận diện trùng và loại các dòng liên quan khỏi train trước khi khớp hai cấu hình đã định. Nhãn giữ lại được đọc sau dự đoán để chấm điểm, tính khoảng bootstrap và đếm cặp khác nhãn. Kết quả là điểm đánh giá nội bộ trên toàn bộ 5.551 dòng, với tập train được chọn theo nội dung holdout.

Mỗi notebook đọc CSV gốc và dùng kernel `hcmus-wids`. Mã trong `src/text_data.py` dựng lại phép chia, còn `src/text_preprocessing.py` định nghĩa các phép chuẩn hóa dùng chung. [Hướng dẫn tải dữ liệu và chạy](https://github.com/hungstupid/data-mining-preprocessing#l%E1%BA%A5y-d%E1%BB%AF-li%E1%BB%87u-g%E1%BB%91c) · [Đối chiếu tiêu chí văn bản](../../RUBRIC_AUDIT.md#van-ban)
