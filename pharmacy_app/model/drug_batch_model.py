import sqlite3
from model.database import create_connection
from datetime import datetime

class DrugBatchModel:
    def __init__(self):
        self.conn = create_connection()
        self.cursor = self.conn.cursor()

    def them_lo(self, drug_id, batch_number, quantity, expiry_date):
        """Thêm lô thuốc mới"""
        self.cursor.execute('''
            INSERT INTO DrugBatches (drug_id, batch_number, quantity, expiry_date)
            VALUES (?, ?, ?, ?)
        ''', (drug_id, batch_number, quantity, expiry_date))
        self.conn.commit()
        return self.cursor.lastrowid

    def lay_lo_con_han(self, drug_id):
        """Lấy các lô còn hạn của một thuốc, sắp xếp theo ngày hết hạn (FIFO)"""
        today = datetime.now().strftime('%Y-%m-%d')
        self.cursor.execute('''
            SELECT id, batch_number, quantity, expiry_date, import_date
            FROM DrugBatches
            WHERE drug_id = ? AND quantity > 0 AND expiry_date >= ?
            ORDER BY expiry_date ASC, import_date ASC
        ''', (drug_id, today))
        return self.cursor.fetchall()

    def lay_tong_sl_con_han(self, drug_id):
        """Tính tổng số lượng còn hạn của một thuốc"""
        today = datetime.now().strftime('%Y-%m-%d')
        self.cursor.execute('''
            SELECT COALESCE(SUM(quantity), 0)
            FROM DrugBatches
            WHERE drug_id = ? AND quantity > 0 AND expiry_date >= ?
        ''', (drug_id, today))
        return self.cursor.fetchone()[0]

    def tru_so_luong(self, batch_id, quantity):
        """Trừ số lượng từ một lô"""
        self.cursor.execute('''
            UPDATE DrugBatches
            SET quantity = quantity - ?
            WHERE id = ? AND quantity >= ?
        ''', (quantity, batch_id, quantity))
        self.conn.commit()
        return self.cursor.rowcount > 0

    def lay_tat_ca_lo(self, drug_id=None):
        """Lấy tất cả các lô, có thể lọc theo drug_id"""
        if drug_id:
            self.cursor.execute('''
                SELECT id, drug_id, batch_number, quantity, expiry_date, import_date
                FROM DrugBatches
                WHERE drug_id = ?
                ORDER BY expiry_date ASC
            ''', (drug_id,))
        else:
            self.cursor.execute('''
                SELECT id, drug_id, batch_number, quantity, expiry_date, import_date
                FROM DrugBatches
                ORDER BY drug_id, expiry_date ASC
            ''')
        return self.cursor.fetchall()

    def xoa_lo(self, batch_id):
        """Xóa một lô (chỉ khi quantity = 0)"""
        self.cursor.execute('DELETE FROM DrugBatches WHERE id = ? AND quantity = 0', (batch_id,))
        self.conn.commit()
        return self.cursor.rowcount > 0
