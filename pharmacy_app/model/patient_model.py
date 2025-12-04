from model.database import create_connection
import sqlite3

class PatientModel:
    def __init__(self):
        self.conn = create_connection()
        self.cursor = self.conn.cursor()

    def them(self, name, dob, gender, phone, address):
        self.cursor.execute(
            "INSERT INTO BenhNhan (ten_benh_nhan, ngay_sinh, gioi_tinh, so_dien_thoai, dia_chi) VALUES (?, ?, ?, ?, ?)",
            (name, dob, gender, phone, address)
        )
        self.conn.commit()

    def lay_tat_ca(self):
        self.cursor.execute("SELECT id, ten_benh_nhan, ngay_sinh, gioi_tinh, so_dien_thoai, dia_chi, diem_tich_luy FROM BenhNhan")
        return self.cursor.fetchall()

    def cap_nhat(self, id, name, dob, gender, phone, address):
        self.cursor.execute(
            "UPDATE BenhNhan SET ten_benh_nhan=?, ngay_sinh=?, gioi_tinh=?, so_dien_thoai=?, dia_chi=? WHERE id=?",
            (name, dob, gender, phone, address, id)
        )
        self.conn.commit()

    def xoa(self, id):
        self.cursor.execute("DELETE FROM BenhNhan WHERE id=?", (id,))
        self.conn.commit()

    def tim_kiem_theo_ten(self, keyword):
        self.cursor.execute("SELECT id, ten_benh_nhan, ngay_sinh, gioi_tinh, so_dien_thoai, dia_chi, diem_tich_luy FROM BenhNhan WHERE ten_benh_nhan LIKE ?", (f"%{keyword}%",))
        return self.cursor.fetchall()

    def update_points(self, id, points_change):
        """Cập nhật điểm tích lũy: + thêm hoặc - bớt"""
        self.cursor.execute("UPDATE BenhNhan SET diem_tich_luy = diem_tich_luy + ? WHERE id = ?", (points_change, id))
        self.conn.commit()
