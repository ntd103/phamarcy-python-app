import sqlite3
from model.database import create_connection

class LoaiDuocPhamModel:
    def __init__(self):
        self.conn = create_connection()
        self.cursor = self.conn.cursor()

    def them(self, ten, mo_ta):
        self.cursor.execute("INSERT INTO LoaiDuocPham (ten_loai_thuoc, mo_ta) VALUES (?, ?)", (ten, mo_ta))
        self.conn.commit()

    def lay_tat_ca(self):
        self.cursor.execute("SELECT * FROM LoaiDuocPham")
        return self.cursor.fetchall()

    def cap_nhat(self, id, ten, mo_ta):
        self.cursor.execute("UPDATE LoaiDuocPham SET ten_loai_thuoc=?, mo_ta=? WHERE id=?", (ten, mo_ta, id))
        self.conn.commit()

    def xoa(self, id):
        self.cursor.execute("DELETE FROM LoaiDuocPham WHERE id=?", (id,))
        self.conn.commit()
