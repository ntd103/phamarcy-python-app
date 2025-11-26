import sqlite3
import bcrypt

def create_connection():
    """Kết nối hoặc tạo file database"""
    conn = sqlite3.connect("pharmacy.db")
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

    # ===== BẢNG BỆNH NHÂN =====
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            dob TEXT,
            gender TEXT,
            phone TEXT,
            address TEXT
        )
    ''')

    # ===== BẢNG ĐƠN THUỐC =====
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Prescriptions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER,
            doctor TEXT,
            diagnosis TEXT,
            note TEXT,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY(patient_id) REFERENCES Patients(id)
        )
    ''')

    # ===== BẢNG CHI TIẾT ĐƠN THUỐC =====
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS PrescriptionItems (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            prescription_id INTEGER NOT NULL,
            drug_id INTEGER NOT NULL,
            dosage TEXT,
            quantity INTEGER NOT NULL,
            instruction TEXT,
            FOREIGN KEY(prescription_id) REFERENCES Prescriptions(id),
            FOREIGN KEY(drug_id) REFERENCES Thuoc(id)
        )
    ''')

    # ===== BẢNG LÔ THUỐC (DRUG BATCHES) =====
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS DrugBatches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            drug_id INTEGER NOT NULL,
            batch_number TEXT,
            quantity INTEGER NOT NULL DEFAULT 0,
            expiry_date TEXT NOT NULL,
            import_date TEXT DEFAULT (datetime('now')),
            FOREIGN KEY(drug_id) REFERENCES Thuoc(id)
        )
    ''')

    # ===== BẢNG HÓA ĐƠN BÁN HÀNG =====
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER,
            cashier TEXT,
            total REAL NOT NULL,
            note TEXT,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY(patient_id) REFERENCES Patients(id)
        )
    ''')

    # ===== BẢNG CHI TIẾT HÓA ĐƠN =====
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS InvoiceItems (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_id INTEGER NOT NULL,
            drug_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            FOREIGN KEY(invoice_id) REFERENCES Invoices(id),
            FOREIGN KEY(drug_id) REFERENCES Thuoc(id)
        )
    ''')

    # ===== MIGRATION: Bổ sung cột cho bảng Invoices nếu thiếu =====
    try:
        cursor.execute("PRAGMA table_info('Invoices')")
        cols = {row[1] for row in cursor.fetchall()}  # row[1] = name
        add_cols = []
        if 'discount_percent' not in cols:
            add_cols.append("ALTER TABLE Invoices ADD COLUMN discount_percent REAL DEFAULT 0")
        if 'tax_percent' not in cols:
            add_cols.append("ALTER TABLE Invoices ADD COLUMN tax_percent REAL DEFAULT 0")
        if 'subtotal' not in cols:
            add_cols.append("ALTER TABLE Invoices ADD COLUMN subtotal REAL DEFAULT 0")
        if 'cash' not in cols:
            add_cols.append("ALTER TABLE Invoices ADD COLUMN cash REAL")
        if 'change' not in cols:
            add_cols.append("ALTER TABLE Invoices ADD COLUMN change REAL")
        if 'grand_total' not in cols:
            add_cols.append("ALTER TABLE Invoices ADD COLUMN grand_total REAL")
        for sql in add_cols:
            cursor.execute(sql)
    except Exception:
        pass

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

    # Bệnh nhân
    try:
        cursor.execute("SELECT COUNT(*) FROM Patients")
        if (cursor.fetchone() or [0])[0] == 0:
            patients = [
                ("Nguyễn Văn A", "1990-01-01", "Nam", "0901234567", "Hà Nội"),
                ("Trần Thị B", "1995-05-12", "Nữ", "0912345678", "TP.HCM"),
            ]
            cursor.executemany(
                "INSERT INTO Patients (name, dob, gender, phone, address) VALUES (?, ?, ?, ?, ?)",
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

    conn.commit()
    conn.close()
    print("Database và các bảng đã được tạo thành công!")
    
    


if __name__ == "__main__":
    create_tables()
