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
        self.cursor.execute(
            """
            INSERT INTO Invoices (
                patient_id, cashier, total, note,
                discount_percent, tax_percent, subtotal, cash, change, grand_total
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                patient_id, cashier, grand_total, note,
                float(discount_percent or 0), float(tax_percent or 0), float(subtotal or 0),
                cash, change, float(grand_total or 0)
            )
        )
        self.conn.commit()
        return self.cursor.lastrowid

    def add_item(self, invoice_id, drug_id, quantity, price):
        self.cursor.execute(
            """
            INSERT INTO InvoiceItems (invoice_id, drug_id, quantity, price)
            VALUES (?, ?, ?, ?)
            """,
            (invoice_id, drug_id, quantity, price)
        )
        self.conn.commit()

    def list_invoices(self):
        self.cursor.execute(
            """
            SELECT id, created_at, total, cashier, patient_id, note
            FROM Invoices
            ORDER BY id DESC
            """
        )
        return self.cursor.fetchall()

    def get_items(self, invoice_id):
        self.cursor.execute(
            """
            SELECT ii.id, ii.drug_id, t.ten_thuoc, ii.quantity, ii.price, (ii.quantity * ii.price) as line_total
            FROM InvoiceItems ii
            LEFT JOIN Thuoc t ON t.id = ii.drug_id
            WHERE ii.invoice_id = ?
            ORDER BY ii.id ASC
            """,
            (invoice_id,)
        )
        return self.cursor.fetchall()
    
    def get_sales_summary(self):
        """Lấy tổng doanh thu và số hóa đơn"""
        try:
            self.cursor.execute("SELECT COUNT(*), COALESCE(SUM(grand_total),0) FROM Invoices")
            result = self.cursor.fetchone()
            return result if result else (0, 0.0)
        except Exception as e:
            print(f"Lỗi khi lấy tổng doanh thu: {e}")
            return (0, 0.0)
    
    def get_revenue_by_day(self):
        """Lấy doanh thu theo ngày"""
        try:
            self.cursor.execute("""
                SELECT substr(created_at,1,10) as d, COUNT(*), SUM(grand_total)
                FROM Invoices
                GROUP BY substr(created_at,1,10)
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
                SELECT id, created_at, grand_total, cashier
                FROM Invoices
                ORDER BY id DESC
                LIMIT ?
            """, (limit,))
            return self.cursor.fetchall()
        except Exception as e:
            print(f"Lỗi khi lấy hóa đơn gần đây: {e}")
            return []
