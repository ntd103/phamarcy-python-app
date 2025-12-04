# Ứng dụng Quản lý Hiệu thuốc (Pharmacy Management System)

Chào mừng bạn đến với dự án **Pharmacy Management System** - một giải pháp phần mềm toàn diện được thiết kế để tối ưu hóa quy trình vận hành của các nhà thuốc hiện đại. Ứng dụng cung cấp bộ công cụ mạnh mẽ giúp quản lý kho dược phẩm, bán hàng, nhân sự và chăm sóc khách hàng một cách hiệu quả và chính xác.

## Tổng quan

Hệ thống được xây dựng trên nền tảng Python với giao diện đồ họa trực quan, thân thiện với người dùng. Điểm nhấn đặc biệt của dự án là việc tích hợp trí tuệ nhân tạo (AI) để hỗ trợ tra cứu thông tin và tư vấn, mang lại trải nghiệm vượt trội cho dược sĩ và người quản lý.

## Tính năng nổi bật

### 1. Quản lý Bán hàng (Point of Sale)

* Giao diện bán hàng chuyên nghiệp, thao tác nhanh chóng.
* Hỗ trợ tạo và in hóa đơn tự động.
* Tích hợp tính năng tìm kiếm thuốc thông minh ngay tại quầy.

### 2. Quản lý Kho Dược phẩm

* **Danh mục thuốc**: Quản lý chi tiết thông tin thuốc (tên, hàm lượng, quy cách, hãng sản xuất, giá bán).
* **Phân loại**: Tổ chức thuốc theo nhóm/loại dược phẩm khoa học.
* **Nhập kho**: Quy trình nhập hàng từ nhà cung cấp được số hóa, tự động cập nhật số lượng tồn kho.
* **Nhà cung cấp**: Quản lý danh sách và thông tin đối tác cung ứng.

### 3. Trợ lý ảo AI thông minh

* Tích hợp **Google Gemini AI** đóng vai trò là trợ lý ảo thông minh.
* Hỗ trợ nhân viên tra cứu nhanh thông tin thuốc, công dụng, liều dùng.
* Giải đáp các thắc mắc liên quan đến tồn kho và nghiệp vụ nhà thuốc bằng ngôn ngữ tự nhiên.

### 4. Quản lý Đối tượng

* **Nhân viên**: Quản lý hồ sơ nhân sự, phân quyền truy cập chi tiết (Admin, Manager, Employee).
* **Bệnh nhân/Khách hàng**: Lưu trữ lịch sử mua hàng và thông tin cá nhân để chăm sóc khách hàng tốt hơn.

### 5. Báo cáo & Thống kê

* Hệ thống báo cáo doanh thu trực quan bằng biểu đồ.
* Thống kê chi tiết theo thời gian thực, giúp chủ nhà thuốc nắm bắt tình hình kinh doanh chính xác.

## Công nghệ sử dụng

Dự án được phát triển dựa trên các công nghệ tin cậy:

* **Ngôn ngữ**: Python 3.x
* **Giao diện (GUI)**: Tkinter (với các tùy biến hiện đại)
* **Cơ sở dữ liệu**: SQLite (Lưu trữ cục bộ, an toàn và nhẹ nhàng)
* **Trí tuệ nhân tạo**: Google Generative AI (Gemini Model)
* **Thư viện hỗ trợ**: Pillow (Xử lý hình ảnh), Matplotlib (Biểu đồ), Bcrypt (Bảo mật mật khẩu).

## Yêu cầu hệ thống

* Hệ điều hành: Windows, macOS hoặc Linux.
* Python: Phiên bản 3.8 trở lên.
* Kết nối Internet (để sử dụng tính năng Chatbot AI).

## Hướng dẫn cài đặt

1. **Sao chép mã nguồn về máy:**

   ```bash
   git clone https://github.com/ntd103/phamarcy-python-app.git
   cd phamarcy-python-app
   ```

2. **Cài đặt các thư viện phụ thuộc:**

   ```bash
   pip install -r pharmacy_app/requirements.txt
   ```

3. **Khởi chạy ứng dụng:**

   ```bash
   python pharmacy_app/main.py
   ```

## Tài khoản mặc định

Khi khởi chạy lần đầu, bạn có thể cần đăng ký một tài khoản quản trị viên mới hoặc sử dụng tài khoản mặc định (nếu có trong cơ sở dữ liệu khởi tạo).

---

*Dự án được phát triển với sự tâm huyết và chỉn chu.*

Andy Ng
