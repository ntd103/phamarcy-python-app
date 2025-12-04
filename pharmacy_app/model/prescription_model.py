from model.database import create_connection
import sqlite3

class PrescriptionModel:
    def __init__(self):
        self.conn = create_connection()
        self.cursor = self.conn.cursor()

    # Header
    def tao_don(self, patient_id, doctor, diagnosis, note):
        self.cursor.execute(
            "INSERT INTO DonThuoc (benh_nhan_id, bac_si, chan_doan, ghi_chu) VALUES (?, ?, ?, ?)",
            (patient_id, doctor, diagnosis, note)
        )
        self.conn.commit()
        return self.cursor.lastrowid

    def danh_sach(self):
        self.cursor.execute(
            """
            SELECT p.id, pt.ten_benh_nhan as patient_name, p.bac_si, p.chan_doan, p.ghi_chu, p.ngay_tao
            FROM DonThuoc p
            LEFT JOIN BenhNhan pt ON pt.id = p.benh_nhan_id
            ORDER BY p.id DESC
            """
        )
        return self.cursor.fetchall()

    def danh_sach_theo_benh_nhan(self, patient_id):
        self.cursor.execute(
            """
            SELECT p.id, pt.ten_benh_nhan as patient_name, p.bac_si, p.chan_doan, p.ghi_chu, p.ngay_tao
            FROM DonThuoc p
            LEFT JOIN BenhNhan pt ON pt.id = p.benh_nhan_id
            WHERE p.benh_nhan_id=?
            ORDER BY p.id DESC
            """,
            (patient_id,)
        )
        return self.cursor.fetchall()

    def xoa_don(self, id):
        self.cursor.execute("DELETE FROM ChiTietDonThuoc WHERE don_thuoc_id=?", (id,))
        self.cursor.execute("DELETE FROM DonThuoc WHERE id=?", (id,))
        self.conn.commit()

    # Items
    def them_dong(self, prescription_id, drug_id, dosage, quantity, instruction):
        self.cursor.execute(
            "INSERT INTO ChiTietDonThuoc (don_thuoc_id, thuoc_id, lieu_luong, so_luong, huong_dan) VALUES (?, ?, ?, ?, ?)",
            (prescription_id, drug_id, dosage, quantity, instruction)
        )
        self.conn.commit()

    def danh_sach_dong(self, prescription_id):
        self.cursor.execute(
            """
            SELECT it.id, it.thuoc_id, t.ten_thuoc, it.lieu_luong, it.so_luong, it.huong_dan
            FROM ChiTietDonThuoc it
            LEFT JOIN Thuoc t ON t.id = it.thuoc_id
            WHERE it.don_thuoc_id=?
            ORDER BY it.id ASC
            """,
            (prescription_id,)
        )
        return self.cursor.fetchall()

    def xoa_dong(self, id):
        self.cursor.execute("DELETE FROM ChiTietDonThuoc WHERE id=?", (id,))
        self.conn.commit()
