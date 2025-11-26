# Detailed Use Cases (Report Format)

This document lists formal, structured use cases for the Pharmacy Management desktop application. Specialized terms use English (POS, Invoice, Prescription, Inventory, Stock Import, Discount, Tax, Cart, Checkout, Revenue). Narratives are written in Vietnamese for clarity.

---

## UC-01: Authentication (Login)
- **Scope**: Desktop application
- **Primary Actors**: Employee, Manager, Admin
- **Supporting Actors**: None
- **Stakeholders**: Store Owner, Cashiers
- **Preconditions**: User tồn tại trong bảng Users; database đã khởi tạo.
- **Assumptions**: Kết nối file SQLite hợp lệ; UI đang ở màn hình Login.
- **Trigger**: User mở ứng dụng và yêu cầu đăng nhập.
- **Main Flow**
  1) User nhập username và password.
  2) (Optional) Tick Remember me để lưu phiên.
  3) Hệ thống xác thực bằng `UserController.login` (bcrypt compare với hash).
  4) Nếu Remember me, lưu `session.json` với dữ liệu user.
  5) Điều hướng vào Dashboard theo `role`.
- **Alternate/Exception Flows**
  - A1: Sai thông tin → hiển thị lỗi và vẫn ở màn hình Login.
- **Business Rules**: Password hash bcrypt; role ∈ {admin, manager, employee}.
- **Data Inputs**: username, password
- **Outputs/State Changes**: Tạo session (optional), hiển thị Dashboard.
- **Permissions**: Public (trước đăng nhập)
- **Non-functional**: Phản hồi nhanh, lỗi hiển thị rõ ràng.
- **Priority**: High

## UC-02: Register Account
- **Actors**: Guest/User
- **Preconditions**: Mở form Register từ Login.
- **Postconditions**: Users thêm mới hoặc báo lỗi nếu trùng.
- **Main Flow**
  1) Nhập username, password, confirm password.
  2) Validate khớp mật khẩu.
  3) Gọi `UserController.register` → insert Users với bcrypt hash.
  4) Thông báo thành công, đóng form.
- **Alternate**: Username đã tồn tại → báo lỗi.
- **Permissions**: Public (không tự gán admin)
- **Priority**: Medium

## UC-03: Change Password
- **Actors**: Logged-in User
- **Preconditions**: Đang đăng nhập; có user id.
- **Main Flow**
  1) Mở dialog Đổi mật khẩu từ POS toolbar.
  2) Nhập New password và Confirm.
  3) Validate khớp; `UserController.change_password(user_id, new_pw)`.
  4) Thông báo thành công; đóng dialog.
- **Exceptions**: Không khớp → báo lỗi.
- **State Changes**: Cập nhật password hash trong Users.
- **Permissions**: Owner-only
- **Priority**: High

## UC-04: Logout / Session Restore
- **Actors**: Logged-in User
- **Preconditions**: Có thể đã lưu `session.json`.
- **Main Flow**
  - Logout: Xoá/invalid session, quay lại Login.
  - Restore: Khi mở app, nếu Remember me → tự đăng nhập bằng `session.json`.
- **Permissions**: All roles
- **Priority**: Medium

## UC-05: Patient Management (CRUD)
- **Actors**: Employee, Admin
- **Preconditions**: Đăng nhập.
- **Main Flow (Create)**
  1) Mở PatientView → New.
  2) Nhập name, dob, gender, phone, address.
  3) Save → `PatientController.them` → refresh list.
- **Update/Delete**: Chọn dòng → Edit/Delete → refresh.
- **Alternates**: Thiếu name → cảnh báo.
- **Data**: Patients(id, name, dob, gender, phone, address)
- **Permissions**: Employee/Admin
- **Priority**: High

## UC-06: Employee Management (CRUD)
- **Actors**: Admin
- **Scope**: Quản trị nhân sự nội bộ
- **Main Flow**
  1) Mở EmployeeView.
  2) Add/Edit/Delete hồ sơ (tên, giới tính, ngày sinh, địa chỉ, sđt, email, chức vụ, lương, hình ảnh).
  3) Tìm kiếm theo tên.
  4) Lưu và refresh danh sách (UI card).
- **Business Rules**: Chỉ Admin truy cập UI này.
- **Permissions**: Admin-only
- **Priority**: Medium

## UC-07: Supplier Management
- **Actors**: Admin (CRUD), Manager (View/Search)
- **Main Flow**: Thêm/Sửa/Xoá (Admin) hoặc tra cứu (Manager).
- **Data**: NhaCungCap(id, ten, loai, mo_ta)
- **Permissions**: Admin full; Manager view-only
- **Priority**: Medium

## UC-08: Category Management
- **Actors**: Admin (CRUD), Others (View/Search)
- **Data**: LoaiDuocPham(id, ten_loai_thuoc, mo_ta)
- **Permissions**: Admin full; Others read-only
- **Priority**: Medium

## UC-09: Drug Management (CRUD)
- **Actors**: Admin (CRUD), Others (View/Search)
- **Preconditions**: Có Category, Supplier.
- **Main Flow (Create)**
  1) Add Drug với: Category, Supplier, hàm lượng/quy cách, prices, units, base unit, quantity, expiry, description.
  2) Save → `ThuocController.them` → refresh.
- **Update/Delete**: Edit fields; Delete với confirm.
- **Data**: Thuoc(...so_luong, han_su_dung, ...)
- **Permissions**: Admin full; Others read-only
- **Priority**: High

## UC-10: Stock Import (Inventory Increment)
- **Actors**: Admin, Manager
- **Goal**: Tăng tồn kho và (tùy chọn) cập nhật Expiry.
- **Main Flow**
  1) ImportView → chọn Drug.
  2) Nhập Quantity (>0) và (optional) Expiry.
  3) `ThuocController.cap_nhat` với so_luong = so_luong hiện tại + qty; cập nhật han_su_dung nếu nhập.
- **Alternates**: Quantity <= 0 → cảnh báo; chưa chọn drug → nhắc chọn.
- **Permissions**: Admin/Manager
- **Priority**: High

## UC-11: Prescription Create/Manage
- **Actors**: Employee, Admin
- **Preconditions**: Có Patient và Drug.
- **Main Flow (Create)**
  1) PrescriptionView → chọn Patient.
  2) Nhập Doctor/Diagnosis/Note.
  3) Tìm Drug → thêm dòng với Dosage, Quantity.
  4) Save → tạo Prescriptions + PrescriptionItems.
- **List/Detail/Delete**: Xem danh sách; xem dòng; xoá đơn.
- **Integration**: Từ POS, nhập Prescription ID để nạp Cart.
- **Permissions**: Employee/Admin
- **Priority**: High

## UC-12: POS Checkout (Sales)
- **Actors**: Employee, Manager, Admin
- **Goal**: Bán hàng, tính tiền, tạo Invoice, trừ Inventory.
- **Main Flow**
  1) Tìm/Filter Drug, add vào Cart (double-click/nút), chỉnh Quantity inline.
  2) (Optional) Hold Cart / Recall Cart.
  3) Nhập Discount% và Tax% → hệ thống tính Grand Total.
  4) (Optional) Attach Patient.
  5) Nhập Cash → tính Change.
  6) Checkout → `InvoiceController` tạo Invoice + InvoiceItems; trừ `Thuoc.so_luong`.
  7) Clear Cart; refresh danh sách.
- **Alternates**: Quantity > tồn → cảnh báo; Cart rỗng → thông báo.
- **Payment Option**: Generate VietQR (preview, save PNG).
- **Data**: Invoices(discount_percent, tax_percent, subtotal, cash, change, grand_total), InvoiceItems, Thuoc.so_luong
- **Permissions**: All roles có POS
- **Priority**: Critical

## UC-13: Invoice Management (List/Detail/Export PDF)
- **Actors**: Employee, Manager, Admin
- **Main Flow**
  1) SalesView → tab Invoices.
  2) Lọc theo keyword hoặc date range.
  3) Chọn invoice → hiển thị items.
  4) Export PDF danh sách hiện tại bằng ReportLab (nếu đã cài).
- **Alternates**: Không có dữ liệu → thông báo; thiếu reportlab → hướng dẫn cài đặt.
- **Permissions**: Employee được phép export PDF.
- **Priority**: High

## UC-14: Statistics Viewing
- **Actors**: All roles
- **Main Flow**
  1) StatsView → chọn khoảng thời gian.
  2) Hệ thống tính: total items, estimated stock value, low stock (<=10), near expiry (<=30 ngày), invoice count, revenue, average/invoice, top-selling.
  3) Hiển thị bảng Low Stock, Near Expiry, Top Selling.
- **Permissions**: All roles
- **Priority**: Medium

## UC-15: Sales Report Viewing
- **Actors**: All roles
- **Main Flow**
  1) SalesReportView → lấy tổng doanh thu, số hóa đơn.
  2) Doanh thu theo ngày (group by date), danh sách hóa đơn gần đây.
- **Permissions**: All roles
- **Priority**: Medium

## UC-16: Utilities Launch (Admin)
- **Actors**: Admin
- **Main Flow**
  - Từ POS toolbar: mở Calculator, Notepad, Word.
- **Alternates**: Word không có trên máy → cảnh báo.
- **Permissions**: Admin-only
- **Priority**: Low

## UC-17: Drug Info Tab Inline Update/Delete (Admin)
- **Actors**: Admin
- **Preconditions**: Đang ở SalesView tab Drug Info; đã chọn một Drug.
- **Main Flow**
  1) Edit: mở form, cập nhật fields → Save → `ThuocController.cap_nhat`.
  2) Delete: confirm → `ThuocController.xoa` → reload info.
- **Permissions**: Admin-only
- **Priority**: Medium

---

End of Detailed Use Cases.

- **Change Password**
  - Actor: User đã đăng nhập
  - Main flow: Mở đổi mật khẩu trong POS, nhập mật khẩu mới và xác nhận, hệ thống cập nhật

- **Dashboard**
  - Actor: All Roles
  - Main flow: Xem lời chào, thông tin cửa hàng, quick stats (tổng thuốc, nhân viên, thuốc sắp hết)

- **Role-based Management Area**
  - Admin: Employee/Supplier/Category/Drug management, Stock Import, Statistics
  - Manager: Supplier (view-only), Category/Drug management, Stock Import, Statistics
  - Employee: View Category/Drug, Statistics; luôn có Patient và POS

- **Employee Management (Admin)**
  - CRUD nhân viên, tải danh sách, tìm kiếm, xóa
  - Postconditions: Dữ liệu nhân viên được cập nhật

- **Supplier Management**
  - Admin: Thêm/Sửa/Xóa; Manager: Xem danh sách, tìm kiếm

- **Category Management**
  - Admin: Thêm/Sửa/Xóa; Vai trò khác: Xem, tìm kiếm

- **Drug Management**
  - Admin: Thêm/Sửa/Xóa với thông tin chi tiết (Category, Supplier, giá, số lượng, Expiry, mô tả...)
  - Vai trò khác: Xem danh sách, tìm kiếm, lọc theo Category/Supplier

- **Stock Import (Admin/Manager)**
  - Chọn Drug, nhập Quantity, tùy chọn cập nhật Expiry
  - Postconditions: Inventory (và Expiry nếu có) được cập nhật

- **Patient Management (Employee/Admin)**
  - CRUD Patient, tìm kiếm theo tên
  - Postconditions: Danh sách Patient được cập nhật; dùng trong POS/Prescription

- **Prescription**
  - Create: Chọn Patient, nhập Doctor/Diagnosis/Note
  - Add thuốc vào đơn với Dosage và Quantity, lưu đơn
  - View list/chi tiết, Delete đơn
  - POS integration: nhập Prescription ID trong POS để nạp vào Cart

- **POS (Sales)**
  - Product search + Category filter; double-click để add vào Cart
  - Cart operations: inline edit Quantity, remove line, clear cart, Hold/Recall Cart
  - Pricing: Discount (%), Tax (%); nhập Cash → tính Change
  - Patient attach: refresh/add/edit/delete Patient ngay trong POS
  - Checkout: tạo Invoice, trừ Inventory tương ứng
  - Payment: tạo VietQR payment (preview, save PNG)

- **Drug Info tab (within POS)**
  - View thông tin chi tiết & Inventory
  - Admin có thể update/delete Drug ngay trong tab này

- **Invoice**
  - Xem danh sách invoices, tìm kiếm keyword, lọc theo date range
  - Xem chi tiết items theo invoice đã chọn
  - Export current view to PDF (Employee permitted)

- **Statistics**
  - Inventory: total items, estimated stock value, low stock, near expiry
  - Sales: invoice count, revenue, average per invoice; top-selling items

- **Utilities (Admin)**
  - Quick launch: Calculator, Notepad, Word từ POS toolbar

- **Logout / Session**
  - Logout xoá Session; nếu Remember me đã bật, lần sau mở app sẽ tự đăng nhập

---

Ghi chú phạm vi:
- Tài liệu này tổng hợp từ các view/controller hiện có trong thư mục ứng dụng và hành vi giao diện.
- Một số hành động bị giới hạn tùy vai trò; nhân viên vẫn luôn thấy mục Bệnh nhân và có thể xuất PDF hóa đơn.

# Thuật ngữ chuyên ngành (dùng English)
- **POS**: Point of Sale (màn hình bán hàng)
- **Invoice**: Hóa đơn
- **Prescription**: Đơn thuốc
- **Patient**: Bệnh nhân
- **Drug/Medicine**: Thuốc
- **Category**: Loại dược phẩm
- **Supplier**: Nhà cung cấp
- **Inventory**: Tồn kho
- **Stock Import**: Nhập kho
- **Discount (%)**: Giảm giá phần trăm
- **Tax (%)**: Thuế phần trăm
- **Cart**: Giỏ hàng
- **Checkout**: Thanh toán
- **Revenue**: Doanh thu
- **Dashboard**: Trang tổng quan
- **Export PDF/CSV**: Xuất dữ liệu ra PDF/CSV
- **Session/Remember me**: Ghi nhớ đăng nhập
- **Role**: Vai trò (Admin/Manager/Employee)

# Use cases (chuẩn hoá với English terms)

- **Authentication (Login/Register) & Session**
  - Actor: Employee/Admin
  - Preconditions: Có tài khoản hoặc đăng ký mới
  - Main flow: Login với username/password, tùy chọn Remember me (lưu Session)
  - Alt flow: Register tài khoản; báo lỗi khi xác thực sai
  - Postconditions: Điều hướng vào Dashboard theo Role

- **Change Password**
  - Actor: User đã đăng nhập
  - Main flow: Mở dialog đổi mật khẩu từ POS toolbar → nhập mật khẩu mới → xác nhận → cập nhật thành công

- **Dashboard**
  - Actor: All Roles
  - Main flow: Hiển thị thông tin cửa hàng, quick stats (drug count, employee count, low stock)

- **Role-based Management Area**
  - Admin: Employee/Supplier/Category/Drug management, Stock Import, Statistics
  - Manager: Supplier (view-only trong form), Category/Drug management, Stock Import, Statistics
  - Employee: View Category/Drug, Statistics; luôn có Patient và POS

- **Employee Management (Admin)**
  - Actions: CRUD, search, delete; card UI; upload avatar path
  - Postconditions: Dữ liệu nhân viên được cập nhật

- **Supplier Management**
  - Admin: CRUD Supplier
  - Manager: View/search

- **Category Management**
  - Admin: CRUD Category
  - Others: View/search

- **Drug Management**
  - Admin: CRUD Drug với đầy đủ fields (Category, Supplier, prices, units, quantity, expiry, description)
  - Others: View/search, filter theo Category

- **Stock Import (Admin/Manager)**
  - Actions: Chọn Drug → nhập Quantity → tùy chọn cập nhật Expiry → cập nhật Inventory
  - Postconditions: Tồn kho và (nếu có) Expiry được cập nhật

- **Patient Management (Employee/Admin)**
  - Actions: CRUD Patient, search
  - Usage: Dùng gắn vào Invoice, và trong Prescription

- **Prescription**
  - Create: Chọn Patient, nhập Doctor/Diagnosis/Note → thêm Drug lines (dosage, quantity) → lưu
  - View: Danh sách prescription, chi tiết lines
  - Delete: Xóa prescription
  - POS Integration: Nhập Prescription ID trong POS để nạp vào Cart

- **POS (Sales)**
  - Product search + Category filter, double-click để add vào Cart
  - Cart operations: inline edit Quantity, remove line, clear cart, Hold Cart/Recall Cart
  - Pricing: Discount (%), Tax (%) → auto-calc Total; nhập Cash → tính Change
  - Patient attach: refresh/add/edit/delete Patient ngay trong POS
  - Checkout: tạo Invoice, trừ Inventory tương ứng
  - Payment: tạo VietQR payment (preview, save PNG)

- **Drug Info tab (within POS)**
  - View detail & stock
  - Admin: update/delete Drug tại chỗ

- **Invoice**
  - List/filter: keyword + date range
  - Detail: xem Invoice items
  - Export: Export current view to PDF (employee permitted)
  - CSV: Có hàm export CSV nội bộ (nếu cần dùng)

- **Statistics / Reports**
  - Inventory stats: total items, estimated stock value, low stock, near expiry
  - Sales stats: invoice count, revenue, average per invoice, top-selling items
  - Sales by day & recent invoices (Sales Report)

- **Utilities (Admin)**
  - Quick launch: Calculator, Notepad, Word từ POS toolbar

- **Logout / Session**
  - Logout: xoá Session
  - Auto-login: nếu Remember me đã bật trước đó

## Comprehensive Feature Report

### 1. System Overview
- Ứng dụng desktop quản lý nhà thuốc sử dụng Tkinter (UI), SQLite (database), mô hình tách lớp View/Controller/Model.
- Đối tượng sử dụng: Admin, Manager, Employee. Các thuật ngữ chuyên ngành sử dụng English (POS, Invoice, Prescription, Inventory...).

### 2. Architecture & Components
- UI: Tkinter, ttk, tkcalendar, PIL (Image/ImageTk) cho icon và ảnh.
- Views: `HomeView`, `ManageView`, `SalesView (POS)`, `PatientView`, `EmployeeView`, `SupplierView`, `CategoryView`, `DrugView`, `ImportView`, `StatsView`, `SalesReportView`, `PrescriptionView`, `LoginView`.
- Controllers: nghiệp vụ CRUD cho Users, Employees, Suppliers, Categories, Drugs, Patients, Prescriptions, Invoices.
- Models/DB: SQLite với các bảng được tạo trong `model/database.py`.
- Optional integrations: ReportLab (PDF export), VietQR (QR thanh toán qua URL hình ảnh), tiện ích mở Calculator/Notepad/Word.

### 3. Roles & Permissions
- Admin: Full access tất cả module quản trị (Employee/Supplier/Category/Drug, Stock Import, Statistics), POS, Patient, Invoice export.
- Manager: Quản lý Category/Drug, Stock Import, Statistics; Supplier xem (view-limited); không quản trị Employee.
- Employee: Xem Category/Drug/Statistics; thao tác Patient; sử dụng POS; xem/Export PDF Invoices.

### 4. Modules & Capabilities
- Authentication & Session: Login, Register, Remember me (session.json), Logout, Change Password.
- Master Data: Employee (admin), Supplier, Category, Drug.
- Operations: POS (Sales), Prescription, Stock Import (inventory increment), Patient.
- Analytics/Reporting: Statistics (inventory & sales), Sales Report (by day, recent invoices), Export Invoices to PDF.
- Utilities: Calculator, Notepad, Word launch (Admin in POS toolbar).

### 5. Detailed Use Cases (expanded)
- Authentication (Login/Register) & Session
  - Preconditions: User tồn tại hoặc đăng ký mới.
  - Main flow: Nhập username/password → Remember me (optional) → điều hướng Dashboard theo Role.
  - Errors: Sai thông tin đăng nhập hiển thị message box; username trùng khi đăng ký.
  - Postconditions: `session.json` lưu user khi Remember me.
- Change Password
  - Mở từ POS toolbar → nhập Password mới và Confirm → cập nhật qua `UserController.change_password`.
- Employee Management (Admin)
  - CRUD, tìm kiếm theo tên (UI card-based), upload đường dẫn ảnh đại diện.
- Supplier Management
  - Admin: CRUD; Manager: view/search; Employee: không quản trị.
- Category Management
  - Admin: CRUD; Others: view/search.
- Drug Management
  - Admin: CRUD đầy đủ thuộc tính (Category, Supplier, dosage/packaging, prices, units, base unit, quantity, expiry, description).
  - Others: view/search; filter theo Category.
- Stock Import (Admin/Manager)
  - Chọn thuốc → nhập số lượng nhập → (optional) cập nhật Expiry → cập nhật tồn kho.
- Patient Management (Employee/Admin)
  - CRUD, search; dùng attach vào Invoice và trong Prescription.
- Prescription
  - Create: chọn Patient, nhập Doctor/Diagnosis/Note, thêm Drug lines (Dosage, Quantity).
  - View/Delete: danh sách và chi tiết; POS integration: nạp Prescription ID vào giỏ hàng.
- POS (Sales)
  - Tìm kiếm/Filter, thêm vào Cart (double‑click), chỉnh sửa Quantity inline, Hold/Recall Cart, Discount%, Tax%, Cash→Change, attach Patient, Checkout tạo Invoice trừ tồn.
  - Payment: tạo VietQR và lưu ảnh PNG.
- Invoice
  - List + filter theo keyword & date range, xem chi tiết items, Export PDF (nhân viên cũng được phép).
- Statistics / Reports
  - Inventory: tổng items, ước tính giá trị tồn, low stock, near expiry (30 ngày).
  - Sales: số invoices, revenue, average/invoice, top-selling; Sales by day & recent invoices.

### 6. Data Model (from database.py)
- Users(id, username, password(hash bcrypt), role['admin','employee','manager'], nhanvien_id?)
- NhanVien(id, ten, gioi_tinh, ngay_sinh, dia_chi, so_dien_thoai, email, chuc_vu, luong, hinh_anh)
- NhaCungCap(id, ten_nha_cung_cap, loai_nha_cung_cap, mo_ta)
- LoaiDuocPham(id, ten_loai_thuoc, mo_ta)
- Thuoc(id, ten_thuoc, loai_duoc_pham_id, nha_cung_cap_id, ham_luong, quy_cach_dong_goi, hang_san_xuat, gia_quy_doi, gia_ban, don_vi_ban, so_luong_theo_don_vi, don_vi_co_ban, so_luong, han_su_dung, gia_ban_theo_don_vi, mo_ta)
- Patients(id, name, dob, gender, phone, address)
- Prescriptions(id, patient_id, doctor, diagnosis, note, created_at)
- PrescriptionItems(id, prescription_id, drug_id, dosage, quantity, instruction)
- Invoices(id, patient_id, cashier, total, note, created_at, discount_percent, tax_percent, subtotal, cash, change, grand_total)
- InvoiceItems(id, invoice_id, drug_id, quantity, price)

### 7. Key Workflows
- Checkout (POS)
  1) Xây giỏ (Cart) → 2) Tính subtotal → 3) Discount% → 4) Tax% → 5) Grand Total → 6) Cash/Change → 7) Create Invoice + Items → 8) Trừ tồn `Thuoc.so_luong` → 9) Clear giỏ.
- Prescription → POS
  - Nhập Prescription ID trong POS → nạp các drug lines và qty vào Cart.
- Stock Import
  - Chọn thuốc → nhập số lượng nhập → (optional) cập nhật Expiry → cập nhật tồn kho.
- Invoice Export PDF
  - Lọc hóa đơn theo từ khóa/ngày → Export current treeview → generate PDF bằng ReportLab (nếu đã cài đặt).

### 8. Business Rules & Validations
- Role checks: Admin/Manager/Employee được kiểm soát tại View (nút CRUD/nhập kho/employee management).
- Inventory không được âm; POS chặn add qty > available, và validate khi edit inline.
- Discount/Tax không âm; Change = max(0, Cash − Grand Total).
- Low stock threshold: <= 10; Near expiry: trong vòng 30 ngày (StatsView).
- Hóa đơn tính toán: subtotal → discount → taxable → tax → grand_total.

### 9. Security & Privacy
- Password: băm bằng bcrypt trong Users.
- Session: lưu file `session.json` ở app folder (auto-login). Cần cân nhắc mã hoá/ẩn với hệ điều hành nếu triển khai thực tế.
- Phân quyền dựa trên `role` tại thời điểm render view và nút chức năng.

### 10. Non‑Functional Requirements (observed)
- Offline first (SQLite, desktop Tkinter), startup nhanh; phụ thuộc Windows utilities (calc/notepad/word) cho tiện ích.
- Khả năng mở rộng: code controller/model tách lớp; PDF export yêu cầu cài `reportlab`.
- Khả năng đóng gói: đề xuất PyInstaller cho bản phát hành Windows.

### 11. Integrations
- VietQR: render QR thanh toán qua URL ảnh, cho phép lưu PNG.
- ReportLab: tạo bảng hóa đơn PDF từ danh sách đang hiển thị.

### 12. Limitations & Known Issues
- CSV export hàm nội bộ có trong SalesView nhưng chưa gắn nút UI cạnh PDF.
- Session lưu plain JSON; chưa có timeout/expiry.
- Không có audit log (ai sửa/xóa khi nào), chưa có phân quyền chi tiết cấp trường.
- Tiện ích Word có thể không tồn tại trên máy; cần bắt lỗi (đã có cảnh báo UI).
- Ứng dụng tối ưu cho Windows; một số tiện ích có thể không chạy trên OS khác.

### 13. Future Roadmap (đề xuất)
- Bổ sung nút Export CSV trong Invoice view; Export chi tiết item của một invoice sang PDF.
- Barcode/QR scan cho POS; in hoá đơn (printer template); hỗ trợ trả hàng/refund.
- Inventory ledger (nhập/xuất tồn chi tiết), cảnh báo tồn tối thiểu cấu hình theo item.
- Batch import/export master data (CSV/Excel) cho Drug/Supplier/Category.
- RBAC chi tiết (per-action), audit logging, backup/restore DB, multi-store/multi-register.
  302→- UI/UX: Dark mode, accessibility; test coverage; packaging & auto-update.
  303→
  304→### 14. Summary
  305→- Hệ thống đáp ứng đầy đủ nghiệp vụ cốt lõi cho nhà thuốc: POS, quản trị danh mục, nhập kho, bệnh nhân, đơn thuốc, hóa đơn, thống kê; đã có export PDF và QR thanh toán. Đề xuất mở rộng ở trên giúp nâng chất lượng và khả năng triển khai thực tế.
  306→
### 15. Detailed Use Cases (Report Format)

- UC-01: Authentication (Login)
  - Goal: Cho phép User đăng nhập hệ thống an toàn.
  - Scope: Desktop app
  - Primary Actor: Employee/Admin/Manager
  - Preconditions: User đã được tạo trong Users; ứng dụng khởi tạo DB.
  - Postconditions: User đăng nhập thành công, điều hướng Dashboard; (optional) Session lưu nếu Remember me.
  - Trigger: User mở ứng dụng → màn hình Login.
  - Main Flow:
    1) User nhập username và password.
    2) (Optional) Tick Remember me.
    3) Hệ thống xác thực qua `UserController.login` (bcrypt compare).
    4) Nếu Remember me, lưu `session.json` với thông tin user.
    5) Điều hướng vào MainView → Dashboard theo `role`.
  - Alternate Flows:
    - A1: Sai thông tin → hiển thị lỗi “Tên đăng nhập hoặc mật khẩu không đúng”.
  - Data: Users(username, password hash, role)
  - Permissions: Public (trước đăng nhập)

- UC-02: Register Account
  - Goal: Tạo tài khoản mới cho người dùng nội bộ.
  - Actor: Guest/User
  - Preconditions: Mở form Register từ Login.
  - Postconditions: Tài khoản mới tạo trong Users hoặc báo lỗi nếu trùng.
  - Main Flow:
    1) Nhập username, password, confirm password.
    2) Validate khớp mật khẩu.
    3) Gọi `UserController.register` → insert Users với bcrypt hash.
    4) Thông báo thành công, đóng form.
  - Alternate Flows:
    - A1: Username trùng → báo lỗi “Tên đăng nhập đã tồn tại”.
  - Permissions: Public (trước đăng nhập), bị giới hạn bởi UI (không tự gán role admin).

- UC-03: Change Password
  - Goal: Người dùng đổi mật khẩu của chính mình từ POS toolbar.
  - Actor: Logged-in User
  - Preconditions: Đang đăng nhập; có `id` trong session.
  - Postconditions: Password được cập nhật trong DB.
  - Main Flow:
    1) Mở dialog Change Password.
    2) Nhập New password và Confirm.
    3) Hệ thống validate khớp; gọi `UserController.change_password(user_id, new_pw)`.
    4) Thông báo thành công, đóng dialog.
  - Alternate Flows:
    - A1: Không khớp → báo lỗi.
  - Data: Users(password hash)
  - Permissions: Owner-only.

- UC-04: Patient Management (CRUD)
  - Goal: Quản lý thông tin Patient để gắn vào Prescription/Invoice.
  - Actor: Employee/Admin
  - Preconditions: Đăng nhập.
  - Postconditions: Bản ghi Patients được thêm/sửa/xóa; danh sách cập nhật.
  - Main Flow (Create):
    1) Mở PatientView → New.
    2) Nhập name, dob, gender, phone, address.
    3) Save → `PatientController.them` → refresh list.
  - Update/Delete tương tự qua chọn dòng → Edit/Delete.
  - Alternate Flows:
    - A1: Thiếu name → cảnh báo thiếu dữ liệu.
  - Data: Patients(id, name, dob, gender, phone, address)
  - Permissions: Employee/Admin.

- UC-05: Drug Management (CRUD)
  - Goal: Quản lý master data Drug.
  - Actor: Admin (CRUD), Others (View/Search)
  - Preconditions: Đăng nhập; Category/Supplier có sẵn.
  - Postconditions: Thuốc được thêm/sửa/xóa; danh sách phản ánh tồn kho/HSD.
  - Main Flow (Create):
    1) Mở DrugView (admin) → Add.
    2) Nhập: Category, Supplier, dosage/packaging, prices, units, base unit, quantity, expiry, description.
    3) Save → `ThuocController.them` → refresh.
  - Update/Delete tương tự; View/Search cho non-admin.
  - Alternate Flows: Thiếu trường bắt buộc → cảnh báo.
  - Data: Thuoc(..., so_luong, han_su_dung,...)
  - Permissions: Admin full; Others read-only.

- UC-06: Stock Import (Inventory Increment)
  - Goal: Nhập kho tăng số lượng tồn và (tùy chọn) cập nhật Expiry.
  - Actor: Admin/Manager
  - Preconditions: Có Drug trong danh mục.
  - Postconditions: `Thuoc.so_luong` tăng; `han_su_dung` cập nhật nếu được nhập.
  - Main Flow:
    1) Mở ImportView → chọn Drug.
    2) Nhập Quantity ( > 0 ) và (optional) Expiry.
    3) Submit → `ThuocController.cap_nhat` với số lượng mới (cộng thêm) và HSD nếu có.
    4) Thông báo thành công, refresh list.
  - Alternate Flows: Quantity <= 0 → cảnh báo; không chọn drug → nhắc chọn.
  - Permissions: Admin/Manager.

- UC-07: Create Prescription
  - Goal: Tạo Prescription cho Patient và các thuốc kèm liều dùng.
  - Actor: Employee/Admin
  - Preconditions: Có Patient; có Drug trong danh mục.
  - Postconditions: Lưu Prescriptions và PrescriptionItems.
  - Main Flow:
    1) Mở PrescriptionView → chọn Patient.
    2) Nhập Doctor/Diagnosis/Note.
    3) Tìm Drug → thêm dòng với Dosage, Quantity.
    4) Save → `PrescriptionController.tao_don` + `them_dong`.
  - Alternate Flows: Chưa chọn Patient hoặc không có items → cảnh báo.
  - POS Integration: Nhập Prescription ID trong POS để nạp Cart.

- UC-08: POS Checkout (Sales)
  - Goal: Bán thuốc, tính tiền, tạo Invoice và trừ Inventory.
  - Actor: Employee/Admin/Manager
  - Preconditions: Đăng nhập; có Drug tồn kho.
  - Postconditions: Invoice + InvoiceItems được tạo; Inventory giảm tương ứng; Cart cleared.
  - Main Flow:
    1) Tìm/Filter Drug → add vào Cart (double-click/nút), set Quantity.
    2) Optional: Hold Cart / Recall Cart.
    3) Nhập Discount% và Tax% → hệ thống tính Grand Total.
    4) (Optional) Gắn Patient.
    5) Nhập Cash → tính Change.
    6) Checkout → `InvoiceController.create_invoice` + `add_item` từng dòng.
    7) Cập nhật `Thuoc.so_luong` (trừ số lượng bán) qua `ThuocController.cap_nhat`.
    8) Thông báo thành công, clear Cart, reload sản phẩm.
  - Alternate Flows:
    - A1: Quantity vượt tồn → cảnh báo “Không đủ tồn”.
    - A2: Cart rỗng → thông báo.
  - Payment Option: Tạo mã VietQR, preview và lưu PNG.
  - Data: Invoices(discount_percent, tax_percent, subtotal, cash, change, grand_total), InvoiceItems, Thuoc.so_luong
  - Permissions: All roles có POS.

- UC-09: Invoice Management (List/Detail/Export PDF)
  - Goal: Tra cứu hóa đơn, xem chi tiết items, xuất PDF danh sách đang lọc.
  - Actor: Employee/Admin/Manager
  - Preconditions: Đã có Invoice.
  - Postconditions: Xuất file PDF (nếu chọn export); xem chi tiết items.
  - Main Flow:
    1) Mở tab Invoices trong SalesView.
    2) Lọc theo keyword/date range.
    3) Chọn Invoice → hiển thị items.
    4) Nhấn Export PDF → tạo PDF bằng ReportLab (nếu cài) chứa dữ liệu hiện đang hiển thị.
  - Alternate Flows:
    - A1: Không có data trong danh sách → thông báo “Không có dữ liệu để xuất”.
    - A2: Thiếu reportlab → thông báo cài đặt.
  - Permissions: Employee được phép export PDF.

- UC-10: Statistics Viewing
  - Goal: Xem thống kê kho và bán hàng theo khoảng thời gian.
  - Actor: All roles
  - Postconditions: Không thay đổi dữ liệu; cung cấp insights.
  - Main Flow:
    1) Mở StatsView → chọn from/to date.
    2) Hệ thống tính: total items, estimated stock value, low stock (<=10), near expiry (<=30 ngày), invoice count, revenue, average/invoice, top-selling.
    3) Hiển thị danh sách low stock, near expiry, top-selling và summary.
  - Data: Thuoc(...), Invoices(...), InvoiceItems(...)

- UC-11: Employee Management (Admin)
  - Goal: Quản trị hồ sơ nhân viên.
  - Actor: Admin
  - Preconditions: Đăng nhập vai trò Admin.
  - Postconditions: Thêm/Sửa/Xóa nhân viên; danh sách cập nhật.
  - Main Flow: Tải danh sách → Add/Edit/Delete → Save → Refresh; tìm kiếm theo tên.
  - Alternate Flows: Thiếu dữ liệu bắt buộc (tên, ngày sinh, chức vụ) → cảnh báo.
  - Permissions: Admin-only trong UI.

- UC-12: Drug Info Tab Inline Update/Delete (Admin)
  - Goal: Quản trị nhanh thuốc trong tab Info của SalesView.
  - Actor: Admin
  - Preconditions: Đăng nhập Admin; đã chọn một Drug trong Info tab.
  - Postconditions: Cập nhật hoặc xóa thuốc; danh sách Info reload.
  - Main Flow: Chọn Drug → Edit (mở form) → cập nhật trường → Save; hoặc Delete → Confirm.
  - Alternate Flows: Không có quyền → cảnh báo “Chỉ quản trị viên”.
  - Permissions: Admin-only.
