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
        return self.cursor.lastrowid

    def lay_tat_ca(self):
        self.cursor.execute("SELECT * FROM Thuoc")
        return self.cursor.fetchall()

    def lay_chi_tiet(self, id):
        self.cursor.execute("SELECT * FROM Thuoc WHERE id=?", (id,))
        return self.cursor.fetchone()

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
        """Lấy danh sách thuốc còn hạn và có tồn kho cho chatbot (Sử dụng View)"""
        try:
            # Sử dụng vw_drugs_with_stock đã có sẵn logic tính tồn kho và join bảng
            query = """
                SELECT id, name, category_name, strength, selling_price, description, total_stock
                FROM vw_drugs_with_stock
                WHERE total_stock > 0
                ORDER BY name
            """
            self.cursor.execute(query)
            return self.cursor.fetchall()
        except Exception as e:
            print(f"Lỗi khi lấy danh sách thuốc cho chatbot: {e}")
            return []
    
    def get_earliest_expiry_date(self, drug_id):
        """Lấy hạn sử dụng sớm nhất (ưu tiên lô, nếu không có lô thì lấy từ bảng Thuoc)"""
        try:
            # 1. Thử lấy từ View (đã tính toán earliest_expiry cho thuốc có lô)
            self.cursor.execute("SELECT earliest_expiry FROM vw_drugs_with_stock WHERE id = ?", (drug_id,))
            result = self.cursor.fetchone()
            if result and result[0]:
                return result[0]
            
            # 2. Nếu View trả về NULL (do không có lô hoặc lô hết hạn), kiểm tra legacy
            # Logic cũ:
            self.cursor.execute("SELECT COUNT(*) FROM LoThuoc WHERE thuoc_id = ?", (drug_id,))
            count = self.cursor.fetchone()[0]
            
            if count == 0:
                self.cursor.execute("SELECT han_su_dung FROM Thuoc WHERE id = ?", (drug_id,))
                res = self.cursor.fetchone()
                return res[0] if res else None
                
            return None
        except Exception as e:
            print(f"Lỗi khi lấy hạn sử dụng: {e}")
            return None
    
    def get_drug_statistics(self):
        """Lấy thống kê tổng số thuốc và số lượng"""
        try:
            # Có thể dùng View hoặc query trực tiếp bảng Thuoc (nhanh hơn cho count)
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
        """Đếm số thuốc sắp hết hạn trong N ngày (Sử dụng View)"""
        try:
            # Sử dụng vw_expiring_batches
            self.cursor.execute("""
                SELECT COUNT(DISTINCT drug_id)
                FROM vw_expiring_batches
                WHERE days_until_expiry <= ?
            """, (days,))
            result = self.cursor.fetchone()
            return result[0] if result else 0
        except Exception as e:
            print(f"Lỗi khi đếm thuốc sắp hết hạn: {e}")
            return 0

    def tru_so_luong_legacy(self, drug_id, quantity):
        """Trừ số lượng trực tiếp từ bảng Thuoc (cho dữ liệu cũ)"""
        try:
            self.cursor.execute("""
                UPDATE Thuoc
                SET so_luong = so_luong - ?
                WHERE id = ? AND so_luong >= ?
            """, (quantity, drug_id, quantity))
            self.conn.commit()
            return self.cursor.rowcount > 0
        except Exception as e:
            print(f"Lỗi khi trừ số lượng legacy: {e}")
            return False

    def xoa_legacy_het_han(self):
        """Đặt số lượng về 0 cho các thuốc legacy đã hết hạn"""
        try:
            self.cursor.execute("""
                UPDATE Thuoc
                SET so_luong = 0
                WHERE han_su_dung < date('now') AND so_luong > 0
            """)
            self.conn.commit()
            return self.cursor.rowcount
        except Exception as e:
            print(f"Lỗi khi xóa legacy hết hạn: {e}")
            return 0
