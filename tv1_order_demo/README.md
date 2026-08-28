# Demo TV1 – Module đặt hàng dành cho khách sỉ

Demo Flask + SQLite cho luồng **tạo đơn đặt sỉ**. Hệ thống hiển thị khách sỉ mẫu và các biến thể đang kinh doanh, kiểm tra dữ liệu phía máy chủ, lấy lại đơn giá từ SQLite, rồi lưu `orders` và `order_items` trong cùng một transaction. Đơn mới luôn có trạng thái `PENDING_APPROVAL` (Chờ duyệt).

## Cài đặt và chạy

Từ thư mục `tv1_order_demo`:

```bash
python -m venv .venv
```

Kích hoạt môi trường ảo trên Windows:

```bash
.venv\Scripts\activate
```

Cài thư viện, khởi tạo dữ liệu và chạy ứng dụng:

```bash
pip install -r requirements.txt
python init_db.py
python app.py
```

Truy cập: <http://127.0.0.1:5000/dat-hang>

`init_db.py` có thể chạy lại an toàn: bảng được tạo với `IF NOT EXISTS`, còn dữ liệu mẫu dùng `INSERT OR IGNORE` nên không bị nhân đôi. Dữ liệu đơn hàng đã tạo không bị xóa khi chạy lại.

## Kiểm thử

```bash
python -m unittest discover -s tests -v
```

Bộ test dùng một SQLite tạm, không làm thay đổi `instance/wholesale_demo.db`.

## Phạm vi

Chỉ triển khai tạo đơn đặt sỉ TV1. Demo không có đăng nhập thật, tồn kho, chiết khấu, duyệt/từ chối đơn, thanh toán, công nợ hoặc thông báo. JavaScript chỉ hỗ trợ tính tổng trên giao diện; kết quả chính thức luôn do server tính lại từ dữ liệu trong SQLite.

## Khi tích hợp cơ sở dữ liệu chung

Cần đối chiếu lại tên bảng/cột, kiểu dữ liệu tiền tệ, mã trạng thái, khóa ngoại, chiến lược sinh mã đơn và cơ chế migration. SQLite trong thư mục `instance` chỉ phục vụ demo cá nhân; các truy vấn đã tách riêng trong `sql/` để thuận tiện thay thế.
