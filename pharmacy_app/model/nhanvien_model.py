import sqlite3
from model.database import create_connection

class NhanVienModel:
    def __init__(self):
        self.conn = create_connection()
        self.cursor = self.conn.cursor()

    def them_nhanvien(self, ten, gioi_tinh, ngay_sinh, dia_chi, sdt, email, chuc_vu, luong, hinh_anh):
        query = '''
        INSERT INTO NhanVien (ten, gioi_tinh, ngay_sinh, dia_chi, so_dien_thoai, email, chuc_vu, luong, hinh_anh)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        '''
        self.cursor.execute(query, (ten, gioi_tinh, ngay_sinh, dia_chi, sdt, email, chuc_vu, luong, hinh_anh))
        self.conn.commit()

    def lay_tat_ca(self):
        self.cursor.execute("SELECT * FROM NhanVien")
        return self.cursor.fetchall()

    def cap_nhat(self, id, ten, gioi_tinh, ngay_sinh, dia_chi, sdt, email, chuc_vu, luong, hinh_anh):
        query = '''
        UPDATE NhanVien
        SET ten=?, gioi_tinh=?, ngay_sinh=?, dia_chi=?, so_dien_thoai=?, email=?, chuc_vu=?, luong=?, hinh_anh=?
        WHERE id=?
        '''
        self.cursor.execute(query, (ten, gioi_tinh, ngay_sinh, dia_chi, sdt, email, chuc_vu, luong, hinh_anh, id))
        self.conn.commit()

    def xoa(self, id):
        self.cursor.execute("DELETE FROM NhanVien WHERE id=?", (id,))
        self.conn.commit()
    def tim_kiem_theo_ten(self, keyword):
        query = "SELECT * FROM NhanVien WHERE ten LIKE ?"
        self.cursor.execute(query, (f"%{keyword}%",))
        return self.cursor.fetchall()
