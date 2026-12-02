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

Sau khi lọc mô tả hoặc nhãn không hợp lệ, khóa xung đột và trùng, còn 27.752 mô tả chuẩn tắc duy nhất. Dựng họ từ các thành phần liên thông của cặp có Jaccard ≥ 0,90 trên chuỗi con 5 ký tự của đầu vào mô hình, hoặc chuỗi giống hệt trong một dạng xử lý đã chốt. Giữ nguyên mỗi họ khi chia với seed 42. Phép chia có 22.220 dòng train và 5.532 dòng giữ lại, không giao mã dòng, họ hay chuỗi đầu vào. EDA dùng nội dung và nhãn toàn nguồn. Nhãn tham gia lọc xung đột và phân tầng.

Chương 02 đo độ dài và OOV của bốn tokenizer trên cùng đầu vào. Chương 03–04 dùng năm fold phân tầng theo họ chung, với từ vựng, IDF và bộ phân lớp khớp trong phần train. Word2Vec NumPy học trên toàn bộ train để phân tích không gian. MiniLM dùng trọng số đóng băng.

Chương 04 chọn TF-IDF unigram qua CV, sau đó khớp mô hình này và Linear SVM trên MiniLM từ cùng train. F1-macro được đọc trên 5.532 dòng giữ lại. Các biến thể dưới ngưỡng vẫn có thể thuộc hai phía. [Ranh giới và dấu vân tay](02_normalization_tokenization.ipynb) · [Chọn và chấm mô hình](04_representations.ipynb)

Mỗi notebook đọc CSV gốc và dùng kernel `hcmus-wids`. Mã trong `src/text_data.py` dựng lại phép chia. `src/text_preprocessing.py` định nghĩa các phép chuẩn hóa dùng chung. [Hướng dẫn tải dữ liệu và chạy](https://github.com/hungstupid/data-mining-preprocessing#l%E1%BA%A5y-d%E1%BB%AF-li%E1%BB%87u-g%E1%BB%91c) · [Đối chiếu tiêu chí văn bản](../../RUBRIC_AUDIT.md#van-ban)
