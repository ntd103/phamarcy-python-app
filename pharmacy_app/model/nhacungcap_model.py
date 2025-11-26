import sqlite3
from model.database import create_connection

class NhaCungCapModel:
    def __init__(self):
        self.conn = create_connection()
        self.cursor = self.conn.cursor()

    def them(self, ten, loai, mo_ta):
        self.cursor.execute("INSERT INTO NhaCungCap (ten_nha_cung_cap, loai_nha_cung_cap, mo_ta) VALUES (?, ?, ?)", (ten, loai, mo_ta))
        self.conn.commit()

    def lay_tat_ca(self):
        self.cursor.execute("SELECT * FROM NhaCungCap")
        return self.cursor.fetchall()

    def cap_nhat(self, id, ten, loai, mo_ta):
        self.cursor.execute("UPDATE NhaCungCap SET ten_nha_cung_cap=?, loai_nha_cung_cap=?, mo_ta=? WHERE id=?", (ten, loai, mo_ta, id))
        self.conn.commit()

    def xoa(self, id):
        self.cursor.execute("DELETE FROM NhaCungCap WHERE id=?", (id,))
        self.conn.commit()
