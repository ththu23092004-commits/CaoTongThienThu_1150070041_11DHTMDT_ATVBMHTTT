# Hướng tới quản lý an ninh mạng hiệu quả: Mô hình quy trình phân cấp kết hợp đánh giá hiệu suất
## 1. Thông tin sinh viên
Họ và tên: Cao Tống Thiên Thư
Mã số sinh viên: 1150070041
Lớp: 11DHTMDT
Môn học: An toàn và bảo mật hệ thống thông tin
Năm học: 2026
## 2. Giới thiệu đề tài
Đề tài thực hiện tái lập mô hình quản lý an ninh mạng phân cấp CSMPA dựa trên bài báo của Liu và cộng sự (2025).
Nội dung thực hiện gồm tái lập 36 quy trình quản lý an ninh mạng, đối chiếu kết quả Delphi vòng 3, kiểm tra bảng ánh xạ tiêu chuẩn và kiểm chứng các công thức đánh giá của mô hình. Đồng thời, sử dụng thêm dữ liệu NIST và NVD để mở rộng nội dung phân tích.
## 3. Công nghệ sử dụng
Python 3.12
Pandas
NumPy
Matplotlib
OpenPyXL
Python-docx
Visual Studio Code
Git LFS
## 4. Cấu trúc thư mục
data/raw: Lưu trữ dữ liệu gốc.
data/processed: Lưu trữ dữ liệu đã xử lý.
notebooks: Thư mục notebook.
paper: Lưu trữ tài liệu nghiên cứu.
results/figures: Lưu trữ hình ảnh và biểu đồ kết quả.
results/tables: Lưu trữ các bảng kết quả thực nghiệm.
results/reports: Lưu trữ báo cáo tổng hợp kết quả.
src: Chứa mã nguồn Python.
## 5. Hướng dẫn cài đặt và chạy chương trình
Cài đặt Git LFS và tải mã nguồn từ GitHub.
git lfs install
git clone https://github.com/ththu23092004-commits/CaoTongThienThu_1150070041_11DHTMDT_ATVBMHTTT.git
cd CaoTongThienThu_1150070041_11DHTMDT_ATVBMHTTT
git lfs pull
cd CUOIKI_ATVBM
Cài đặt các thư viện cần thiết.
python -m pip install pandas numpy matplotlib openpyxl python-docx
Chạy chương trình kiểm chứng công thức.
python src/66_csmpa_formula_engine.py
Chạy chương trình đối chiếu phụ lục.
python src/67_validate_original_appendices.py
Chạy chương trình tạo hình ảnh và biểu đồ.
python src/68_generate_reproduction_figures.py
Chạy chương trình tổng hợp kết quả.
python src/69_finalize_reproduction_results.py
Chạy chương trình đối chiếu tiêu chuẩn NIST.
python src/81_reconcile_nist_crosswalk.py
Chạy chương trình tổng hợp trạng thái tái lập.
python src/82_build_reproduction_status_report.py
Các chương trình trên sử dụng dữ liệu đã được xử lý và lưu sẵn trong project.
## 6. Kết quả thực hiện
Tái lập cấu trúc 36 quy trình quản lý an ninh mạng, gồm 6 quy trình cấp chiến lược, 11 quy trình cấp chiến thuật và 19 quy trình cấp vận hành.
Tái lập số liệu thống kê Delphi vòng 3 của 36 quy trình.
Đối chiếu thành công 330/330 trường dữ liệu thuộc các phụ lục A1, C1 và D1 trong phạm vi kiểm chứng.
Hoàn thành 23/23 trường hợp kiểm thử công thức trên dữ liệu giả lập.
Đối chiếu 740 dòng tham chiếu NIST, trong đó có 729 dòng khớp với thủ tục đánh giá.
Tạo 6 hình ảnh minh họa chính phục vụ báo cáo kết quả tái lập.
Các kết quả chi tiết được lưu trong thư mục results.
## 7. Giới hạn của đề tài
Do không có đầy đủ dữ liệu phản hồi gốc của các chuyên gia và dữ liệu đánh giá thực tế của tổ chức, đề tài chưa thể tái lập toàn bộ kết quả đánh giá thực nghiệm của mô hình CSMPA.
Việc kiểm thử công thức được thực hiện trên dữ liệu giả lập. Dữ liệu NIST và NVD được sử dụng để mở rộng nội dung phân tích, không thay thế dữ liệu gốc của bài báo.
## 8. Tài liệu nghiên cứu chính
Liu et al. (2025). Toward effective cybersecurity management: a hierarchical process model with performance assessment.
https://doi.org/10.1093/cybsec/tyaf020
