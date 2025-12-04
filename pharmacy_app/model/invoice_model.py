from model.database import create_connection
import sqlite3

class InvoiceModel:
    def __init__(self):
        self.conn = create_connection()
        self.cursor = self.conn.cursor()

    def create_invoice(self, total, cashier=None, patient_id=None, note=None,
                       subtotal=None, discount_percent=0.0, tax_percent=0.0,
                       grand_total=None, cash=None, change=None):
        # Mặc định: total sẽ lưu theo grand_total để tương thích hiển thị cũ
        if grand_total is None:
            grand_total = total
        if subtotal is None:
            subtotal = total
        
        # Tạo timestamp với múi giờ Việt Nam (UTC+7)
        from datetime import datetime, timedelta
        vietnam_time = datetime.utcnow() + timedelta(hours=7)
        created_at = vietnam_time.strftime('%Y-%m-%d %H:%M:%S')
        
        self.cursor.execute(
            """
            INSERT INTO HoaDon (
                benh_nhan_id, thu_ngan, tong_tien, ghi_chu,
                giam_gia_percent, thue_percent, thanh_tien, tien_khach_dua, tien_thua, tong_thanh_toan,
                ngay_tao
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                patient_id, cashier, grand_total, note,
                float(discount_percent or 0), float(tax_percent or 0), float(subtotal or 0),
                cash, change, float(grand_total or 0),
                created_at
            )
        )
        self.conn.commit()
        return self.cursor.lastrowid

    def add_item(self, invoice_id, drug_id, quantity, price):
        self.cursor.execute(
            """
            INSERT INTO ChiTietHoaDon (hoa_don_id, thuoc_id, so_luong, don_gia)
            VALUES (?, ?, ?, ?)
            """,
            (invoice_id, drug_id, quantity, price)
        )
        self.conn.commit()

    def list_invoices(self):
        self.cursor.execute(
            """
            SELECT id, ngay_tao, tong_tien, thu_ngan, benh_nhan_id, ghi_chu
            FROM HoaDon
            ORDER BY id DESC
            """
        )
        return self.cursor.fetchall()

    def get_items(self, invoice_id):
        self.cursor.execute(
            """
            SELECT ii.id, ii.thuoc_id, t.ten_thuoc, ii.so_luong, ii.don_gia, (ii.so_luong * ii.don_gia) as line_total
            FROM ChiTietHoaDon ii
            LEFT JOIN Thuoc t ON t.id = ii.thuoc_id
            WHERE ii.hoa_don_id = ?
            ORDER BY ii.id ASC
            """,
            (invoice_id,)
        )
        return self.cursor.fetchall()
    
    def get_sales_summary(self):
        """Lấy tổng doanh thu và số hóa đơn"""
        try:
            self.cursor.execute("SELECT COUNT(*), COALESCE(SUM(tong_thanh_toan),0) FROM HoaDon")
            result = self.cursor.fetchone()
            return result if result else (0, 0.0)
        except Exception as e:
            print(f"Lỗi khi lấy tổng doanh thu: {e}")
            return (0, 0.0)
    
    def get_revenue_by_day(self):
        """Lấy doanh thu theo ngày"""
        try:
            self.cursor.execute("""
                SELECT substr(ngay_tao,1,10) as d, COUNT(*), SUM(tong_thanh_toan)
                FROM HoaDon
                GROUP BY substr(ngay_tao,1,10)
                ORDER BY d DESC
            """)
            return self.cursor.fetchall()
        except Exception as e:
            print(f"Lỗi khi lấy doanh thu theo ngày: {e}")
            return []
    
    def get_recent_invoices(self, limit=50):
        """Lấy danh sách hóa đơn gần đây"""
        try:
            self.cursor.execute("""
                SELECT id, ngay_tao, tong_thanh_toan, thu_ngan
                FROM HoaDon
                ORDER BY id DESC
                LIMIT ?
            """, (limit,))
            return self.cursor.fetchall()
        except Exception as e:
            print(f"Lỗi khi lấy hóa đơn gần đây: {e}")
            return []

    def get_top_selling_products_sql(self, limit=10):
        """Lấy danh sách sản phẩm bán chạy bằng 1 câu query tối ưu"""
        try:
            self.cursor.execute("""
                SELECT 
                    t.id, 
                    t.ten_thuoc, 
                    SUM(ii.so_luong) as total_qty, 
                    SUM(ii.so_luong * ii.don_gia) as total_revenue
                FROM ChiTietHoaDon ii
                JOIN Thuoc t ON t.id = ii.thuoc_id
                GROUP BY t.id, t.ten_thuoc
                ORDER BY total_qty DESC, total_revenue DESC
                LIMIT ?
            """, (limit,))
            return self.cursor.fetchall()
        except Exception as e:
            print(f"Lỗi khi lấy top sản phẩm: {e}")
            return []
