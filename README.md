# Tiền xử lý dữ liệu

**Nguyễn Đức Hưng · 24127174**

Đồ án cá nhân môn Khai phá dữ liệu và ứng dụng, HCMUS.

Đồ án khảo sát cách xử lý giá trị thiếu, ngoại lai, thang đo và đặc trưng trên WiDS, đồng thời so sánh chuẩn hóa, tách token và biểu diễn mô tả sản phẩm trên E-commerce. Có thể đọc toàn bộ bảng và hình ngay trên sách công khai. [Jupyter Book](https://hungstupid.github.io/data-mining-preprocessing/) · [Đề và rubric](https://hcmus-cs-ta.github.io/lab-book/data-mining/projects/preprocessing/) · [Bảng đối chiếu](RUBRIC_AUDIT.md)

| Phần | Dữ liệu | Kết quả chính |
|---|---|---|
| A. Dữ liệu bảng | 12.906 dòng, 83 cột. [WiDS Datathon 2024 Challenge #1](https://www.kaggle.com/competitions/widsdatathon2024-challenge1/data) | kNN10 có Macro NRMSE 0,678161 ± 0,011628 qua ba mặt nạ với 14.181 ô mỗi lần. RUS được chọn qua CV, đạt F1-macro 0,500629 trên tập giữ lại. |
| B. Văn bản | 50.425 mô tả, bốn nhãn gốc. [E-commerce Text Classification](https://www.kaggle.com/datasets/saurabhshahane/ecommerce-text-classification) | Chia theo họ trước khi huấn luyện. Linear SVM đạt F1-macro 0,957570 với TF-IDF unigram và 0,937920 với MiniLM trên cùng 5.532 mô tả giữ lại. |

Bắt đầu ở [tổng quan phần A](book/tabular/index.md) hoặc [tổng quan phần B](book/text/index.md). [Tổng kết](book/ket-luan.md) nêu quyết định, bằng chứng và giới hạn của từng phần.

## Cài đặt để tái lập

Dùng Python **3.13.3**, Git và Node.js **24.x**. Môi trường thực nghiệm dùng macOS arm64. Lệnh dưới đây dùng lockfile làm ràng buộc để trình cài chỉ chọn phụ thuộc phù hợp với nền tảng.

```bash
git clone https://github.com/hungstupid/data-mining-preprocessing.git
cd data-mining-preprocessing
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt -c requirements-lock.txt
python -m pip check
python -m ipykernel install --sys-prefix --name hcmus-wids --display-name "Python (HCMUS WiDS .venv)"
```

`requirements.txt` ghim các phụ thuộc trực tiếp. `requirements-lock.txt` là ảnh chụp `pip freeze` từ môi trường mới. Word2Vec, đám mây từ và UMAP có mã triển khai trong `src/`. BPE dùng Hugging Face Tokenizers và MiniLM dùng Sentence Transformers theo đề. [Đối chiếu thư viện và mã tự triển khai](RUBRIC_AUDIT.md#library-policy)

## Lấy dữ liệu gốc

### WiDS Datathon 2024 Challenge #1

Xác thực Kaggle ngoài repo, chấp nhận điều khoản cuộc thi và đặt tệp `training.csv` ở `data/raw/training.csv`. Lệnh kiểm tra đọc đúng tệp này theo mặc định và in SHA-256. [Điều khoản WiDS](https://www.kaggle.com/competitions/widsdatathon2024-challenge1/rules) · [Xác thực Kaggle](https://github.com/Kaggle/kaggle-cli/blob/main/docs/README.md#authentication)

```bash
kaggle competitions download widsdatathon2024-challenge1 -p data/raw
python -m zipfile -e data/raw/widsdatathon2024-challenge1.zip data/raw
python src/validate_dataset.py
```

SHA-256 của tệp đã dùng là `e9947ecfe1cdacafbf9cbcdc0abd024396f617c701b056fa54e5881f1bb9bbe9`. Notebook EDA có tùy chọn `DOWNLOAD_IF_MISSING` để chuẩn bị khi chưa có tệp. Kiểm tra cấu trúc và các điều kiện về kiểu biến, tỷ lệ thiếu nằm trong chương EDA. Quyền tải do Kaggle quản lý. Dữ liệu thô và thông tin xác thực được giữ ngoài Git.

### E-commerce Text Classification

Đặt tệp CSV gốc không có hàng tiêu đề tại `data/raw/ecommerce/ecommerceDataset.csv`. Notebook EDA có thể tải qua Kaggle nếu chưa có tệp và dùng lại ZIP đã tải. Bản Zenodo CC BY 4.0 được đối chiếu trùng từng byte với bản Kaggle. Có thể tải trực tiếp từ nguồn này. [Kaggle](https://www.kaggle.com/datasets/saurabhshahane/ecommerce-text-classification) · [Zenodo, DOI 10.5281/zenodo.3355823](https://zenodo.org/records/3355823)

```bash
mkdir -p data/raw/ecommerce
if [ ! -f data/raw/ecommerce/ecommerceDataset.csv ]; then
  curl -fL https://zenodo.org/records/3355823/files/ecommerceDataset.csv \
    -o data/raw/ecommerce/ecommerceDataset.csv
fi
shasum -a 256 data/raw/ecommerce/ecommerceDataset.csv
```

Chỉ tải khi chưa có tệp gốc. SHA-256 đã xác minh là `1d44be1780bc9558f40ab4cee5b32051ddfe90647cd525b9652b47cdb233593f`. MD5 theo Zenodo là `6f2cfdb475096244916aeed6f776c1a6`. Notebook giữ văn bản tiếng Anh và nhãn nguồn, nhận trường CSV rỗng là thiếu và giữ nguyên chuỗi như `NA`.

## Chạy notebook và kiểm thử

Mở Jupyter Lab từ thư mục repo, chọn kernel `hcmus-wids` và dùng **Restart Kernel and Run All**. Script dưới đây chạy lần lượt bảy chương Tabular và bốn chương Text, mỗi chương một kernel mới. Script xóa output cũ trong bản đang chạy và chỉ ghi notebook sau khi tất cả ô hoàn tất. Huấn luyện Word2Vec và mã hóa MiniLM trong chương cuối chiếm phần lớn thời gian chạy CPU.

```bash
python scripts/check_library_compliance.py
MPLBACKEND=Agg PYTHONHASHSEED=0 python scripts/run_notebooks.py
python -m unittest discover -s tests -v
```

Kiểm thử đơn vị dùng dữ liệu nhỏ có đáp án biết trước, gồm kiểm tra gradient CBOW bằng sai phân hữu hạn, khung bao đám mây từ và đồ thị UMAP. Chạy đầy đủ notebook cần hai CSV gốc. Các chương tách token, hình thái và biểu diễn tự tải tài nguyên NLTK `punkt_tab`, `stopwords`, `wordnet` khi thiếu. Có thể tải trước bằng lệnh sau.

```bash
python -m nltk.downloader -d .cache/nltk_data punkt_tab stopwords wordnet
```

Chương biểu diễn dùng `sentence-transformers/all-MiniLM-L6-v2` trên CPU, ghim revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`. Trọng số công khai tải lần đầu và lưu trong `.cache/huggingface/`. Việc chạy lại tính lại vector từ trọng số đó. [Thẻ mô hình](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)

## Dựng và đọc sách

Lệnh dựng dùng đầu ra đã lưu trong notebook, chạy được với môi trường chỉ có Jupyter Book 2.1.7 và Node.js 24.x, không cần quyền tải dữ liệu. Lượt đầu cần mạng để lấy theme. Lệnh xem trực tiếp chạy từ thư mục repo.

```bash
jupyter book start
```

Dựng bản tĩnh cho GitHub Pages bằng:

```bash
export BASE_URL=/data-mining-preprocessing
jupyter book build --html
python scripts/localize_book.py
```

Kết quả ở `_build/html/`. Script đặt ngôn ngữ trang tiếng Việt, Việt hóa các nút đọc sách, thêm liên kết mở hình gốc và kiểm tra đích của hai URL phụ lục cũ. GitHub Actions kiểm tra import, chạy kiểm thử đơn vị và dựng bản tĩnh từ kết quả đã lưu. Bước xuất bản Pages chạy từ `main`.

Để xem bản tĩnh tại gốc `localhost`, dựng với `BASE_URL` rỗng rồi mở `http://127.0.0.1:8000/`.

```bash
BASE_URL= jupyter book build --html
python scripts/localize_book.py
python -m http.server 8000 --bind 127.0.0.1 --directory _build/html
```

| Vị trí | Nội dung |
|---|---|
| `book/tabular/`, `book/text/` | 11 notebook, kết quả đã lưu và hướng dẫn đọc |
| `myst.yml` | Tên sách, mục lục và cấu hình dựng |
| `src/` | Xử lý dữ liệu dùng chung, phép kiểm, biểu diễn và nhãn trình bày |
| `tests/` | Kiểm tra công thức, dữ liệu và các ranh giới huấn luyện |
| `data/raw/` | Nơi đặt dữ liệu tải từ nguồn, Git chỉ lưu tệp đánh dấu thư mục |
| `RUBRIC_AUDIT.md` | Vị trí bằng chứng theo đề bài |

## Phạm vi kết quả và công cụ

WiDS chia theo ZIP. Điền khuyết dùng cùng mặt nạ cho mọi cách điền, lặp ở ba seed 2024–2026. PCA, t-SNE và UMAP trực quan hóa cùng 2.000 dòng với đầu vào 50 thành phần PCA. Chương mất cân bằng cố định bốn cấu hình theo CV trước khi chấm trên 2.652 dòng giữ lại.

Phần văn bản gom họ trước khi chia, dựa trên Jaccard của tập chuỗi con 5 ký tự và đẳng thức đầu vào đã xử lý. Seed 42 và quy tắc cân nhãn cho 22.220 dòng huấn luyện, 5.532 dòng giữ lại. Năm fold chia theo họ. Từ vựng, IDF và mô hình học trong phần huấn luyện của từng fold. Dải TF-IDF chọn theo F1-macro CV, rồi cùng MiniLM được chấm trên tập giữ lại. [Giao thức văn bản](book/text/index.md) · [Đối chiếu và giới hạn](RUBRIC_AUDIT.md)

AI hỗ trợ rà soát, tinh gọn mã, biên tập báo cáo và kiểm thử. Notebook và mã nguồn lưu cách tính cùng kết quả để kiểm tra và chạy lại. [Quy định triển khai và nộp bài](https://hcmus-cs-ta.github.io/lab-book/data-mining/projects/preprocessing/)
