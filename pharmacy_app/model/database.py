import sqlite3
import bcrypt
import utils

def create_connection():
    """Kết nối hoặc tạo file database"""
    db_path = utils.get_base_path("pharmacy.db")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def create_tables():
    conn = create_connection()
    cursor = conn.cursor()

    # ===== BẢNG NHÂN VIÊN =====
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS NhanVien (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ten TEXT NOT NULL,
            gioi_tinh TEXT,
            ngay_sinh TEXT,
            dia_chi TEXT,
            so_dien_thoai TEXT,
            email TEXT,
            chuc_vu TEXT,
            luong REAL,
            hinh_anh TEXT
        )
    ''')

    # ===== BẢNG USERS (TÀI KHOẢN ĐĂNG NHẬP) =====
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT CHECK(role IN ('admin', 'employee', 'manager')) NOT NULL DEFAULT 'employee',
            nhanvien_id INTEGER,
            FOREIGN KEY (nhanvien_id) REFERENCES NhanVien(id)
        )
    ''')

    # MIGRATION: nếu bảng Users hiện tại chưa cho phép 'manager' trong CHECK, thì nâng cấp lược đồ
    try:
        cursor.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='Users'")
        ddl_row = cursor.fetchone()
        ddl_sql = ddl_row[0] if ddl_row and ddl_row[0] else ""
        if "CHECK(role IN" in ddl_sql and "'manager'" not in ddl_sql:
            # Đổi tên bảng cũ, tạo bảng mới với CHECK mở rộng, copy dữ liệu, xóa bảng cũ
            cursor.execute("ALTER TABLE Users RENAME TO Users_old")
            cursor.execute('''
                CREATE TABLE Users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL,
                    role TEXT CHECK(role IN ('admin', 'employee', 'manager')) NOT NULL DEFAULT 'employee',
                    nhanvien_id INTEGER,
                    FOREIGN KEY (nhanvien_id) REFERENCES NhanVien(id)
                )
            ''')
            cursor.execute('''
                INSERT INTO Users (id, username, password, role, nhanvien_id)
                SELECT id, username, password, role, nhanvien_id FROM Users_old
            ''')
            cursor.execute("DROP TABLE Users_old")
    except Exception:
        pass

    # ===== BẢNG NHÀ CUNG CẤP =====
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS NhaCungCap (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ten_nha_cung_cap TEXT NOT NULL,
            loai_nha_cung_cap TEXT,
            mo_ta TEXT
        )
    ''')

    # ===== BẢNG LOẠI DƯỢC PHẨM =====
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS LoaiDuocPham (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ten_loai_thuoc TEXT NOT NULL,
            mo_ta TEXT
        )
    ''')

    # ===== BẢNG THUỐC =====
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Thuoc (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ten_thuoc TEXT NOT NULL,
            loai_duoc_pham_id INTEGER,
            nha_cung_cap_id INTEGER,
            ham_luong TEXT,
            quy_cach_dong_goi TEXT,
            hang_san_xuat TEXT,
            gia_quy_doi REAL,
            gia_ban REAL,
            don_vi_ban TEXT,
            so_luong_theo_don_vi INTEGER,
            don_vi_co_ban TEXT,
            so_luong INTEGER,
            han_su_dung TEXT,
            gia_ban_theo_don_vi REAL,
            mo_ta TEXT,
            FOREIGN KEY(loai_duoc_pham_id) REFERENCES LoaiDuocPham(id),
            FOREIGN KEY(nha_cung_cap_id) REFERENCES NhaCungCap(id)
        )
    ''')

    # ===== BẢNG BỆNH NHÂN (BenhNhan) =====
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS BenhNhan (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ten_benh_nhan TEXT NOT NULL,
            ngay_sinh TEXT,
            gioi_tinh TEXT,
            so_dien_thoai TEXT,
            dia_chi TEXT,
            diem_tich_luy INTEGER DEFAULT 0
        )
    ''')

    # MIGRATION: Patients -> BenhNhan
    try:
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='Patients'")
        if cursor.fetchone():
            print("Đang chuyển đổi dữ liệu từ Patients sang BenhNhan...")
            # Copy data
            cursor.execute('''
                INSERT INTO BenhNhan (id, ten_benh_nhan, ngay_sinh, gioi_tinh, so_dien_thoai, dia_chi, diem_tich_luy)
                SELECT id, name, dob, gender, phone, address, points FROM Patients
            ''')
            # Rename old table to backup
            cursor.execute("ALTER TABLE Patients RENAME TO Patients_backup")
            print("Đã chuyển đổi xong Patients -> BenhNhan")
    except Exception as e:
        print(f"Lỗi migration Patients: {e}")

    # ===== BẢNG ĐƠN THUỐC (DonThuoc) =====
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS DonThuoc (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            benh_nhan_id INTEGER,
            bac_si TEXT,
            chan_doan TEXT,
            ghi_chu TEXT,
            ngay_tao TEXT DEFAULT (datetime('now')),
            FOREIGN KEY(benh_nhan_id) REFERENCES BenhNhan(id)
        )
    ''')

    # MIGRATION: Prescriptions -> DonThuoc
    try:
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='Prescriptions'")
        if cursor.fetchone():
            print("Đang chuyển đổi dữ liệu từ Prescriptions sang DonThuoc...")
            cursor.execute('''
                INSERT INTO DonThuoc (id, benh_nhan_id, bac_si, chan_doan, ghi_chu, ngay_tao)
                SELECT id, patient_id, doctor, diagnosis, note, created_at FROM Prescriptions
            ''')
            cursor.execute("ALTER TABLE Prescriptions RENAME TO Prescriptions_backup")
    except Exception as e:
        print(f"Lỗi migration Prescriptions: {e}")

    # ===== BẢNG CHI TIẾT ĐƠN THUỐC (ChiTietDonThuoc) =====
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ChiTietDonThuoc (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            don_thuoc_id INTEGER NOT NULL,
            thuoc_id INTEGER NOT NULL,
            lieu_luong TEXT,
            so_luong INTEGER NOT NULL,
            huong_dan TEXT,
            FOREIGN KEY(don_thuoc_id) REFERENCES DonThuoc(id),
            FOREIGN KEY(thuoc_id) REFERENCES Thuoc(id)
        )
    ''')
    
    # MIGRATION: PrescriptionItems -> ChiTietDonThuoc
    try:
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='PrescriptionItems'")
        if cursor.fetchone():
            print("Đang chuyển đổi dữ liệu từ PrescriptionItems sang ChiTietDonThuoc...")
            cursor.execute('''
                INSERT INTO ChiTietDonThuoc (id, don_thuoc_id, thuoc_id, lieu_luong, so_luong, huong_dan)
                SELECT id, prescription_id, drug_id, dosage, quantity, instruction FROM PrescriptionItems
            ''')
            cursor.execute("ALTER TABLE PrescriptionItems RENAME TO PrescriptionItems_backup")
    except Exception as e:
        print(f"Lỗi migration PrescriptionItems: {e}")

    # ===== BẢNG LÔ THUỐC (LoThuoc) =====
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS LoThuoc (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            thuoc_id INTEGER NOT NULL,
            so_lo TEXT,
            so_luong INTEGER NOT NULL DEFAULT 0,
            han_su_dung TEXT NOT NULL,
            ngay_nhap TEXT DEFAULT (datetime('now')),
            FOREIGN KEY(thuoc_id) REFERENCES Thuoc(id)
        )
    ''')

    # MIGRATION: DrugBatches -> LoThuoc
    try:
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='DrugBatches'")
        if cursor.fetchone():
            print("Đang chuyển đổi dữ liệu từ DrugBatches sang LoThuoc...")
            cursor.execute('''
                INSERT INTO LoThuoc (id, thuoc_id, so_lo, so_luong, han_su_dung, ngay_nhap)
                SELECT id, drug_id, batch_number, quantity, expiry_date, import_date FROM DrugBatches
            ''')
            cursor.execute("ALTER TABLE DrugBatches RENAME TO DrugBatches_backup")
    except Exception as e:
        print(f"Lỗi migration DrugBatches: {e}")

    # ===== BẢNG HÓA ĐƠN (HoaDon) =====
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS HoaDon (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            benh_nhan_id INTEGER,
            thu_ngan TEXT,
            tong_tien REAL NOT NULL,
            ghi_chu TEXT,
            ngay_tao TEXT DEFAULT (datetime('now', 'localtime')),
            giam_gia_percent REAL DEFAULT 0,
            thue_percent REAL DEFAULT 0,
            thanh_tien REAL DEFAULT 0,
            tien_khach_dua REAL,
            tien_thua REAL,
            tong_thanh_toan REAL,
            FOREIGN KEY(benh_nhan_id) REFERENCES BenhNhan(id)
        )
    ''')

    # MIGRATION: Invoices -> HoaDon
    try:
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='Invoices'")
        if cursor.fetchone():
            print("Đang chuyển đổi dữ liệu từ Invoices sang HoaDon...")
            # Cần map các cột cũ sang mới
            # total -> tong_tien (hoặc tong_thanh_toan tùy logic cũ, ở đây total cũ là grand_total)
            # grand_total -> tong_thanh_toan
            # subtotal -> thanh_tien
            # cash -> tien_khach_dua
            # change -> tien_thua
            # discount_percent -> giam_gia_percent
            # tax_percent -> thue_percent
            # cashier -> thu_ngan
            # patient_id -> benh_nhan_id
            # note -> ghi_chu
            # created_at -> ngay_tao
            
            # Kiểm tra xem Invoices có các cột mới (do migration cũ) chưa
            cursor.execute("PRAGMA table_info('Invoices')")
            cols = {row[1] for row in cursor.fetchall()}
            
            # Xây dựng câu query dynamic hoặc giả định đã chạy migration cũ
            # Giả định migration cũ trong file database.py đã chạy, nên Invoices có đủ cột
            
            cursor.execute('''
                INSERT INTO HoaDon (
                    id, benh_nhan_id, thu_ngan, tong_tien, ghi_chu, ngay_tao,
                    giam_gia_percent, thue_percent, thanh_tien, tien_khach_dua, tien_thua, tong_thanh_toan
                )
                SELECT 
                    id, patient_id, cashier, total, note, created_at,
                    discount_percent, tax_percent, subtotal, cash, change, grand_total
                FROM Invoices
            ''')
            cursor.execute("ALTER TABLE Invoices RENAME TO Invoices_backup")
    except Exception as e:
        print(f"Lỗi migration Invoices: {e}")

    # ===== BẢNG CHI TIẾT HÓA ĐƠN (ChiTietHoaDon) =====
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ChiTietHoaDon (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            hoa_don_id INTEGER NOT NULL,
            thuoc_id INTEGER NOT NULL,
            so_luong INTEGER NOT NULL,
            don_gia REAL NOT NULL,
            FOREIGN KEY(hoa_don_id) REFERENCES HoaDon(id),
            FOREIGN KEY(thuoc_id) REFERENCES Thuoc(id)
        )
    ''')

    # MIGRATION: InvoiceItems -> ChiTietHoaDon
    try:
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='InvoiceItems'")
        if cursor.fetchone():
            print("Đang chuyển đổi dữ liệu từ InvoiceItems sang ChiTietHoaDon...")
            cursor.execute('''
                INSERT INTO ChiTietHoaDon (id, hoa_don_id, thuoc_id, so_luong, don_gia)
                SELECT id, invoice_id, drug_id, quantity, price FROM InvoiceItems
            ''')
            cursor.execute("ALTER TABLE InvoiceItems RENAME TO InvoiceItems_backup")
    except Exception as e:
        print(f"Lỗi migration InvoiceItems: {e}")

    # ===== SEED DỮ LIỆU MẪU KHI TRỐNG =====
    # Loại dược phẩm
    try:
        cursor.execute("SELECT COUNT(*) FROM LoaiDuocPham")
        if (cursor.fetchone() or [0])[0] == 0:
            categories = [
                ("Giảm đau", "Thuốc giảm đau, hạ sốt"),
                ("Kháng sinh", "Thuốc kháng sinh"),
                ("Vitamin", "Vitamin và khoáng chất"),
            ]
            cursor.executemany("INSERT INTO LoaiDuocPham (ten_loai_thuoc, mo_ta) VALUES (?, ?)", categories)
    except Exception:
        pass

    # Nhà cung cấp
    try:
        cursor.execute("SELECT COUNT(*) FROM NhaCungCap")
        if (cursor.fetchone() or [0])[0] == 0:
            suppliers = [
                ("Cty Dược A", "Nhà sản xuất", "Nhà sản xuất dược phẩm A"),
                ("Cty Dược B", "Nhà phân phối", "Nhà phân phối dược phẩm B"),
            ]
            cursor.executemany("INSERT INTO NhaCungCap (ten_nha_cung_cap, loai_nha_cung_cap, mo_ta) VALUES (?, ?, ?)", suppliers)
    except Exception:
        pass

    # Thu thập ID danh mục và NCC để seed Thuốc
    try:
        cursor.execute("SELECT id, ten_loai_thuoc FROM LoaiDuocPham")
        cat_rows = cursor.fetchall()
        cat_map = {name: _id for (_id, name) in cat_rows}
        cursor.execute("SELECT id, ten_nha_cung_cap FROM NhaCungCap")
        sup_rows = cursor.fetchall()
        sup_map = {name: _id for (_id, name) in sup_rows}
    except Exception:
        cat_map, sup_map = {}, {}

    # Thuốc
    try:
        cursor.execute("SELECT COUNT(*) FROM Thuoc")
        if (cursor.fetchone() or [0])[0] == 0 and cat_map and sup_map:
            drugs = [
                (
                    "Paracetamol 500mg",
                    cat_map.get("Giảm đau"),
                    sup_map.get("Cty Dược A"),
                    "500mg",
                    "Hộp 10 vỉ x 10 viên",
                    "ABC Pharma",
                    0.0,
                    1500.0,
                    "vỉ",
                    10,
                    "viên",
                    200,
                    "2026-12-31",
                    150.0,
                    "Hạ sốt, giảm đau",
                ),
                (
                    "Amoxicillin 500mg",
                    cat_map.get("Kháng sinh"),
                    sup_map.get("Cty Dược B"),
                    "500mg",
                    "Hộp 10 vỉ x 10 viên",
                    "XYZ Pharma",
                    0.0,
                    2500.0,
                    "vỉ",
                    10,
                    "viên",
                    120,
                    "2026-06-30",
                    250.0,
                    "Kháng sinh nhóm beta-lactam",
                ),
                (
                    "Vitamin C 500mg",
                    cat_map.get("Vitamin"),
                    sup_map.get("Cty Dược A"),
                    "500mg",
                    "Hộp 10 vỉ x 10 viên",
                    "Nutri Co",
                    0.0,
                    1000.0,
                    "vỉ",
                    10,
                    "viên",
                    300,
                    "2027-03-31",
                    100.0,
                    "Bổ sung vitamin C",
                ),
            ]
            cursor.executemany(
                """
                INSERT INTO Thuoc (
                    ten_thuoc, loai_duoc_pham_id, nha_cung_cap_id, ham_luong, quy_cach_dong_goi,
                    hang_san_xuat, gia_quy_doi, gia_ban, don_vi_ban, so_luong_theo_don_vi,
                    don_vi_co_ban, so_luong, han_su_dung, gia_ban_theo_don_vi, mo_ta
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                drugs,
            )
    except Exception:
        pass

    # Bệnh nhân (BenhNhan)
    try:
        cursor.execute("SELECT COUNT(*) FROM BenhNhan")
        if (cursor.fetchone() or [0])[0] == 0:
            patients = [
                ("Nguyễn Văn A", "1990-01-01", "Nam", "0901234567", "Hà Nội"),
                ("Trần Thị B", "1995-05-12", "Nữ", "0912345678", "TP.HCM"),
            ]
            cursor.executemany(
                "INSERT INTO BenhNhan (ten_benh_nhan, ngay_sinh, gioi_tinh, so_dien_thoai, dia_chi) VALUES (?, ?, ?, ?, ?)",
                patients,
            )
    except Exception:
        pass

    # Nhân viên
    try:
        cursor.execute("SELECT COUNT(*) FROM NhanVien")
        if (cursor.fetchone() or [0])[0] == 0:
            employees = [
                ("Nguyễn Văn A", "Nam", "1990-02-15", "Hà Nội", "0901111111", "nva@example.com", "Dược sĩ", 12000000.0, None),
                ("Trần Thị B", "Nữ", "1993-07-20", "TP.HCM", "0912222222", "ttb@example.com", "Thu ngân", 8000000.0, None),
                ("Phạm Quốc C", "Nam", "1988-11-05", "Đà Nẵng", "0923333333", "pqc@example.com", "Quản lý ca", 15000000.0, None),
                ("Lê Thị D", "Nữ", "1996-03-12", "Cần Thơ", "0934444444", "ltd@example.com", "Bán hàng", 9000000.0, None),
                ("Hoàng Minh E", "Nam", "1992-09-28", "Hải Phòng", "0945555555", "hme@example.com", "Kho", 10000000.0, None),
            ]
            cursor.executemany(
                """
                INSERT INTO NhanVien (ten, gioi_tinh, ngay_sinh, dia_chi, so_dien_thoai, email, chuc_vu, luong, hinh_anh)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                employees,
            )
    except Exception:
        pass

    # ===== KIỂM TRA VÀ TẠO ADMIN MẶC ĐỊNH =====
    cursor.execute("SELECT * FROM Users WHERE role='admin'")
    admin_exists = cursor.fetchone()
    if not admin_exists:
        password_hash = bcrypt.hashpw("123456".encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        cursor.execute(
            "INSERT INTO Users (username, password, role) VALUES (?, ?, ?)",
            ("admin", password_hash, "admin")
        )

    # ===== TẠO TÀI KHOẢN MANAGER MẶC ĐỊNH (NẾU CHƯA CÓ) =====
    try:
        cursor.execute("SELECT * FROM Users WHERE role='manager'")
        manager_exists = cursor.fetchone()
        if not manager_exists:
            mgr_pass = bcrypt.hashpw("123456".encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
            cursor.execute(
                "INSERT INTO Users (username, password, role) VALUES (?, ?, ?)",
                ("manager", mgr_pass, "manager")
            )
    except Exception:
        pass

    # ===== MIGRATION: THÊM CỘT MỚI (AUDIT & FEFO) =====
    migrate_schema(cursor)

    # ===== VIEWS & TRIGGERS =====
    create_views_and_triggers(cursor)

    conn.commit()
    conn.close()
    print("Database và các bảng đã được tạo thành công!")

def create_views_and_triggers(cursor):
    """
    Tạo các Views và Triggers hỗ trợ báo cáo và audit.
    """
    print("Đang kiểm tra và cập nhật Views/Triggers...")

    # --- VIEWS ---
    
    # 1. View: Thuốc với tổng tồn kho và hạn sử dụng sớm nhất (FEFO)
    cursor.execute('''
        CREATE VIEW IF NOT EXISTS vw_drugs_with_stock AS
        SELECT
            d.id,
            d.ten_thuoc AS name,
            d.ham_luong AS strength,
            d.hang_san_xuat AS manufacturer,
            d.gia_ban AS selling_price,
            d.don_vi_ban AS selling_unit,
            l.ten_loai_thuoc AS category_name,
            n.ten_nha_cung_cap AS supplier_name,
            COALESCE(SUM(CASE WHEN b.han_su_dung >= date('now') THEN b.so_luong ELSE 0 END), 0) AS total_stock,
            MIN(CASE WHEN b.han_su_dung >= date('now') AND b.so_luong > 0 THEN b.han_su_dung ELSE NULL END) AS earliest_expiry,
            d.mo_ta AS description
        FROM Thuoc d
        LEFT JOIN LoaiDuocPham l ON d.loai_duoc_pham_id = l.id
        LEFT JOIN NhaCungCap n ON d.nha_cung_cap_id = n.id
        LEFT JOIN LoThuoc b ON d.id = b.thuoc_id
        GROUP BY d.id;
    ''')

    # 2. View: Lô thuốc sắp hết hạn (trong 90 ngày)
    cursor.execute('''
        CREATE VIEW IF NOT EXISTS vw_expiring_batches AS
        SELECT
            b.id AS batch_id,
            b.so_lo AS batch_number,
            b.han_su_dung AS expiry_date,
            b.so_luong AS stock_quantity,
            d.id AS drug_id,
            d.ten_thuoc AS drug_name,
            d.gia_ban AS selling_price,
            CAST(julianday(b.han_su_dung) - julianday('now') AS INTEGER) AS days_until_expiry,
            CASE
                WHEN b.han_su_dung < date('now') THEN 'Đã hết hạn'
                WHEN julianday(b.han_su_dung) - julianday('now') <= 30 THEN 'Sắp hết hạn (≤30 ngày)'
                WHEN julianday(b.han_su_dung) - julianday('now') <= 60 THEN 'Cảnh báo (≤60 ngày)'
                ELSE 'Cần theo dõi (≤90 ngày)'
            END AS status
        FROM LoThuoc b
        JOIN Thuoc d ON b.thuoc_id = d.id
        WHERE b.so_luong > 0
          AND julianday(b.han_su_dung) - julianday('now') <= 90
        ORDER BY b.han_su_dung ASC;
    ''')

    # 3. View: Thuốc tồn kho thấp (≤10)
    cursor.execute('''
        CREATE VIEW IF NOT EXISTS vw_low_stock_drugs AS
        SELECT
            d.id,
            d.ten_thuoc AS name,
            d.gia_ban AS selling_price,
            l.ten_loai_thuoc AS category_name,
            COALESCE(SUM(CASE WHEN b.han_su_dung >= date('now') THEN b.so_luong ELSE 0 END), 0) AS total_stock
        FROM Thuoc d
        LEFT JOIN LoaiDuocPham l ON d.loai_duoc_pham_id = l.id
        LEFT JOIN LoThuoc b ON d.id = b.thuoc_id
        GROUP BY d.id
        HAVING total_stock <= 10
        ORDER BY total_stock ASC;
    ''')

    # 4. View: Doanh thu theo ngày
    cursor.execute('''
        CREATE VIEW IF NOT EXISTS vw_daily_revenue AS
        SELECT
            date(ngay_tao) AS sale_date,
            COUNT(*) AS total_invoices,
            SUM(tong_thanh_toan) AS total_revenue,
            ROUND(AVG(tong_thanh_toan), 0) AS avg_invoice_value
        FROM HoaDon
        GROUP BY date(ngay_tao)
        ORDER BY sale_date DESC;
    ''')

    # --- TRIGGERS ---
    
    triggers = [
        ("trg_employees_updated_at", "NhanVien"),
        ("trg_drugs_updated_at", "Thuoc"),
        ("trg_patients_updated_at", "BenhNhan"),
        ("trg_suppliers_updated_at", "NhaCungCap"),
        ("trg_batches_updated_at", "LoThuoc"),
    ]

    for trg_name, table in triggers:
        cursor.execute(f'''
            CREATE TRIGGER IF NOT EXISTS {trg_name}
            AFTER UPDATE ON {table}
            BEGIN
                UPDATE {table} SET ngay_cap_nhat = datetime('now') WHERE id = NEW.id;
            END;
        ''')


def migrate_schema(cursor):
    """
    Tự động thêm các cột mới nếu chưa tồn tại (Audit Logs, FEFO).
    Giữ nguyên tên tiếng Việt theo yêu cầu.
    """
    print("Đang kiểm tra và cập nhật schema...")
    
    # Danh sách các bảng cần thêm cột Audit (trang_thai, ngay_tao, ngay_cap_nhat)
    audit_tables = ['Thuoc', 'NhanVien', 'BenhNhan', 'NhaCungCap', 'LoThuoc', 'HoaDon']
    
    for table in audit_tables:
        try:
            cursor.execute(f"PRAGMA table_info({table})")
            columns = {row[1] for row in cursor.fetchall()}
            
            # 1. trang_thai (is_active) - Default 1 (Active)
            if 'trang_thai' not in columns:
                print(f"Thêm cột 'trang_thai' vào bảng {table}")
                cursor.execute(f"ALTER TABLE {table} ADD COLUMN trang_thai INTEGER DEFAULT 1")
                
            # 2. ngay_tao (created_at) - Default NULL (update later if needed)
            if 'ngay_tao' not in columns:
                print(f"Thêm cột 'ngay_tao' vào bảng {table}")
                cursor.execute(f"ALTER TABLE {table} ADD COLUMN ngay_tao TEXT DEFAULT NULL")
                
            # 3. ngay_cap_nhat (updated_at) - Default NULL
            if 'ngay_cap_nhat' not in columns:
                print(f"Thêm cột 'ngay_cap_nhat' vào bảng {table}")
                cursor.execute(f"ALTER TABLE {table} ADD COLUMN ngay_cap_nhat TEXT DEFAULT NULL")
                
        except Exception as e:
            print(f"Lỗi migration bảng {table}: {e}")

    # Riêng bảng ChiTietHoaDon cần thêm lo_thuoc_id (Batch Tracking)
    try:
        cursor.execute("PRAGMA table_info(ChiTietHoaDon)")
        columns = {row[1] for row in cursor.fetchall()}
        
        if 'lo_thuoc_id' not in columns:
            print("Thêm cột 'lo_thuoc_id' vào bảng ChiTietHoaDon")
            cursor.execute("ALTER TABLE ChiTietHoaDon ADD COLUMN lo_thuoc_id INTEGER REFERENCES LoThuoc(id)")
            
    except Exception as e:
        print(f"Lỗi migration bảng ChiTietHoaDon: {e}")


if __name__ == "__main__":
    create_tables()
