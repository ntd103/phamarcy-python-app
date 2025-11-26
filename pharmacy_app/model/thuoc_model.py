import sqlite3
from model.database import create_connection

class ThuocModel:
    def __init__(self):
        self.conn = create_connection()
        self.cursor = self.conn.cursor()

    def them(self, ten, loai_id, ncc_id, ham_luong, quy_cach, hang_sx, gia_quy_doi, gia_ban, don_vi_ban, so_luong_dv, don_vi_cb, so_luong, han_sd, gia_ban_dv, mo_ta):
        query = '''
        INSERT INTO Thuoc (ten_thuoc, loai_duoc_pham_id, nha_cung_cap_id, ham_luong, quy_cach_dong_goi, hang_san_xuat, gia_quy_doi,
                           gia_ban, don_vi_ban, so_luong_theo_don_vi, don_vi_co_ban, so_luong, han_su_dung, gia_ban_theo_don_vi, mo_ta)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        '''
        self.cursor.execute(query, (ten, loai_id, ncc_id, ham_luong, quy_cach, hang_sx, gia_quy_doi, gia_ban, don_vi_ban,
                                    so_luong_dv, don_vi_cb, so_luong, han_sd, gia_ban_dv, mo_ta))
        self.conn.commit()

    def lay_tat_ca(self):
        self.cursor.execute("SELECT * FROM Thuoc")
        return self.cursor.fetchall()

    def cap_nhat(self, id, *args):
        query = '''
        UPDATE Thuoc SET
        ten_thuoc=?, loai_duoc_pham_id=?, nha_cung_cap_id=?, ham_luong=?, quy_cach_dong_goi=?, hang_san_xuat=?,
        gia_quy_doi=?, gia_ban=?, don_vi_ban=?, so_luong_theo_don_vi=?, don_vi_co_ban=?, so_luong=?, han_su_dung=?,
        gia_ban_theo_don_vi=?, mo_ta=? WHERE id=?
        '''
        self.cursor.execute(query, (*args, id))
        self.conn.commit()

    def xoa(self, id):
        self.cursor.execute("DELETE FROM Thuoc WHERE id=?", (id,))
        self.conn.commit()

    def get_available_drugs_for_chatbot(self):
        """Lấy danh sách thuốc còn hạn và có tồn kho cho chatbot"""
        try:
            query = """
                SELECT t.id, t.ten_thuoc, l.ten_loai_thuoc, 
                       t.ham_luong, t.gia_ban, t.mo_ta,
                       COALESCE(SUM(CASE WHEN b.expiry_date >= date('now') THEN b.quantity ELSE 0 END), 0) as sl_con_han
                FROM Thuoc t
                LEFT JOIN LoaiDuocPham l ON t.loai_duoc_pham_id = l.id
                LEFT JOIN DrugBatches b ON t.id = b.drug_id
                GROUP BY t.id
                HAVING sl_con_han > 0
                ORDER BY t.ten_thuoc
            """
            self.cursor.execute(query)
            return self.cursor.fetchall()
        except Exception as e:
            print(f"Lỗi khi lấy danh sách thuốc cho chatbot: {e}")
            return []
    
    def get_earliest_expiry_date(self, drug_id):
        """Lấy hạn sử dụng sớm nhất của thuốc (chỉ lô còn hạn)"""
        try:
            self.cursor.execute("""
                SELECT MIN(expiry_date)
                FROM DrugBatches
                WHERE drug_id = ? AND expiry_date >= date('now')
                ORDER BY expiry_date
                LIMIT 1
            """, (drug_id,))
            result = self.cursor.fetchone()
            return result[0] if result and result[0] else None
        except Exception as e:
            print(f"Lỗi khi lấy hạn sử dụng: {e}")
            return None
    
    def get_drug_statistics(self):
        """Lấy thống kê tổng số thuốc và số lượng"""
        try:
            self.cursor.execute("""
                SELECT COUNT(*), COALESCE(SUM(so_luong), 0)
                FROM Thuoc
            """)
            result = self.cursor.fetchone()
            return result if result else (0, 0)
        except Exception as e:
            print(f"Lỗi khi lấy thống kê thuốc: {e}")
            return (0, 0)
    
    def get_expiring_drugs_count(self, days=90):
        """Đếm số thuốc sắp hết hạn trong N ngày"""
        try:
            self.cursor.execute("""
                SELECT COUNT(DISTINCT drug_id)
                FROM DrugBatches
                WHERE expiry_date >= date('now')
                  AND expiry_date <= date('now', '+' || ? || ' days')
            """, (days,))
            result = self.cursor.fetchone()
            return result[0] if result else 0
        except Exception as e:
            print(f"Lỗi khi đếm thuốc sắp hết hạn: {e}")
            return 0
