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
            INSERT INTO LoThuoc (thuoc_id, so_lo, so_luong, han_su_dung)
            VALUES (?, ?, ?, ?)
        ''', (drug_id, batch_number, quantity, expiry_date))
        self.conn.commit()
        return self.cursor.lastrowid

    def lay_lo_con_han(self, drug_id):
        """Lấy các lô còn hạn của một thuốc, sắp xếp theo ngày hết hạn (FIFO)"""
        today = datetime.now().strftime('%Y-%m-%d')
        self.cursor.execute('''
            SELECT id, so_lo, so_luong, han_su_dung, ngay_nhap
            FROM LoThuoc
            WHERE thuoc_id = ? AND so_luong > 0 AND han_su_dung >= ?
            ORDER BY han_su_dung ASC, ngay_nhap ASC
        ''', (drug_id, today))
        return self.cursor.fetchall()

    def lay_tong_sl_con_han(self, drug_id):
        """Tính tổng số lượng còn hạn của một thuốc"""
        today = datetime.now().strftime('%Y-%m-%d')
        self.cursor.execute('''
            SELECT COALESCE(SUM(so_luong), 0)
            FROM LoThuoc
            WHERE thuoc_id = ? AND so_luong > 0 AND han_su_dung >= ?
        ''', (drug_id, today))
        return self.cursor.fetchone()[0]

    def lay_tong_sl_het_han(self, drug_id):
        """Tính tổng số lượng đã hết hạn của một thuốc"""
        today = datetime.now().strftime('%Y-%m-%d')
        self.cursor.execute('''
            SELECT COALESCE(SUM(so_luong), 0)
            FROM LoThuoc
            WHERE thuoc_id = ? AND so_luong > 0 AND han_su_dung < ?
        ''', (drug_id, today))
        return self.cursor.fetchone()[0]

    def tru_so_luong(self, batch_id, quantity):
        """Trừ số lượng từ một lô"""
        self.cursor.execute('''
            UPDATE LoThuoc
            SET so_luong = so_luong - ?
            WHERE id = ? AND so_luong >= ?
        ''', (quantity, batch_id, quantity))
        self.conn.commit()
        return self.cursor.rowcount > 0

    def lay_tat_ca_lo(self, drug_id=None):
        """Lấy tất cả các lô, có thể lọc theo drug_id"""
        if drug_id:
            self.cursor.execute('''
                SELECT id, thuoc_id, so_lo, so_luong, han_su_dung, ngay_nhap
                FROM LoThuoc
                WHERE thuoc_id = ?
                ORDER BY han_su_dung ASC
            ''', (drug_id,))
        else:
            self.cursor.execute('''
                SELECT id, thuoc_id, so_lo, so_luong, han_su_dung, ngay_nhap
                FROM LoThuoc
                ORDER BY thuoc_id, han_su_dung ASC
            ''')
        return self.cursor.fetchall()

    def xoa_lo(self, batch_id):
        """Xóa một lô (chỉ khi quantity = 0)"""
        self.cursor.execute('DELETE FROM LoThuoc WHERE id = ? AND so_luong = 0', (batch_id,))
        self.conn.commit()
        return self.cursor.rowcount > 0

    def xoa_lo_het_han(self):
        """Xóa tất cả các lô đã hết hạn"""
        today = datetime.now().strftime('%Y-%m-%d')
        
        # Đếm trước khi xóa để báo cáo
        self.cursor.execute('''
            SELECT COUNT(*), SUM(so_luong)
            FROM LoThuoc
            WHERE han_su_dung < ?
        ''', (today,))
        count, total_qty = self.cursor.fetchone()
        
        if count > 0:
            self.cursor.execute('DELETE FROM LoThuoc WHERE han_su_dung < ?', (today,))
            self.conn.commit()
            
        return count, total_qty

    def lay_lo_sap_het_han(self, days=90):
        """Lấy danh sách các lô sắp hết hạn trong khoảng days ngày (Sử dụng View)"""
        # vw_expiring_batches: batch_id, batch_number, expiry_date, stock_quantity, drug_id, drug_name...
        # Original returns: ten_thuoc, so_lo, so_luong, han_su_dung
        self.cursor.execute("""
            SELECT drug_name, batch_number, stock_quantity, expiry_date
            FROM vw_expiring_batches
            WHERE days_until_expiry <= ?
            ORDER BY expiry_date, drug_name
        """, (days,))
        return self.cursor.fetchall()

    def co_lo_thuoc(self, drug_id):
        """Kiểm tra xem thuốc có lô nào không"""
        self.cursor.execute('SELECT 1 FROM LoThuoc WHERE thuoc_id = ? LIMIT 1', (drug_id,))
        return self.cursor.fetchone() is not None
