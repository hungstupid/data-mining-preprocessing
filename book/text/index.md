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

Sau khi lọc mô tả hoặc nhãn không hợp lệ, nhóm xung đột và bản trùng, còn 27.752 mô tả. Hai mô tả được nối nếu Jaccard trên tập chuỗi con 5 ký tự đạt ít nhất 0,90, hoặc nếu chúng cho cùng chuỗi trong một dạng xử lý đã định trước. Mỗi thành phần liên thông là một họ. Giữ nguyên từng họ khi chia với seed 42, thu được 22.220 dòng huấn luyện và 5.532 dòng giữ lại. Hai tập không giao nhau theo mã dòng, họ hay các chuỗi đầu vào đã kiểm tra. EDA dùng toàn nguồn. Nhãn tham gia lọc xung đột và phân tầng.

Chương 02 đo độ dài và tỷ lệ ngoài từ vựng (OOV) của bốn cách tách token trên cùng đầu vào. Chương 03–04 dùng chung năm fold phân tầng theo họ. Từ vựng, IDF và bộ phân lớp học trong phần huấn luyện của từng fold. Word2Vec NumPy học trên toàn tập huấn luyện để phân tích không gian vector. MiniLM dùng trọng số đóng băng.

Chương 04 chọn TF-IDF unigram qua kiểm định chéo (CV), sau đó khớp hai Linear SVM trên cùng tập huấn luyện, một dùng TF-IDF và một dùng MiniLM. F1-macro được tính trên 5.532 dòng giữ lại. Các biến thể dưới ngưỡng tương đồng vẫn có thể thuộc hai phía. [Phép chia theo họ](02_normalization_tokenization.ipynb) · [Chọn và chấm mô hình](04_representations.ipynb)

Mỗi notebook đọc CSV gốc và dùng kernel `hcmus-wids`. Mã trong `src/text_data.py` dựng lại phép chia. `src/text_preprocessing.py` định nghĩa các phép chuẩn hóa dùng chung. [Hướng dẫn tải dữ liệu và chạy](https://github.com/hungstupid/data-mining-preprocessing#l%E1%BA%A5y-d%E1%BB%AF-li%E1%BB%87u-g%E1%BB%91c) · [Đối chiếu tiêu chí văn bản](../../RUBRIC_AUDIT.md#van-ban)
