from model.invoice_model import InvoiceModel

class InvoiceController:
    def __init__(self):
        self.model = InvoiceModel()

    def create_invoice(self, total, cashier=None, patient_id=None, note=None,
                       subtotal=None, discount_percent=0.0, tax_percent=0.0,
                       grand_total=None, cash=None, change=None,
                       points_used=0, points_earned=0):
        # Tạo hóa đơn
        invoice_id = self.model.create_invoice(
            total, cashier, patient_id, note,
            subtotal, discount_percent, tax_percent, grand_total, cash, change
        )
        
        # Cập nhật điểm cho bệnh nhân nếu có
        if patient_id:
            from controller.patient_controller import PatientController
            p_ctrl = PatientController()
            # Trừ điểm đã dùng
            if points_used > 0:
                p_ctrl.update_points(patient_id, -points_used)
            # Cộng điểm tích lũy
            if points_earned > 0:
                p_ctrl.update_points(patient_id, points_earned)
                
        return invoice_id

    def add_item(self, invoice_id, drug_id, quantity, price):
        self.model.add_item(invoice_id, drug_id, quantity, price)

    def list_invoices(self):
        return [dict(row) for row in self.model.list_invoices()]

    def get_items(self, invoice_id):
        return [dict(row) for row in self.model.get_items(invoice_id)]
    
    def get_sales_summary(self):
        """Lấy tổng doanh thu và số hóa đơn"""
        return self.model.get_sales_summary()
    
    def get_revenue_by_day(self):
        """Lấy doanh thu theo ngày"""
        return self.model.get_revenue_by_day()
    
    def get_recent_invoices(self, limit=50):
        """Lấy danh sách hóa đơn gần đây"""
        return [dict(row) for row in self.model.get_recent_invoices(limit)]

    def get_top_selling_products(self, limit=10):
        """Lấy danh sách sản phẩm bán chạy"""
        return [dict(row) for row in self.model.get_top_selling_products_sql(limit)]
