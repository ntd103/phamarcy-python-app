from model.invoice_model import InvoiceModel

class InvoiceController:
    def __init__(self):
        self.model = InvoiceModel()

    def create_invoice(self, total, cashier=None, patient_id=None, note=None,
                       subtotal=None, discount_percent=0.0, tax_percent=0.0,
                       grand_total=None, cash=None, change=None):
        return self.model.create_invoice(
            total, cashier, patient_id, note,
            subtotal, discount_percent, tax_percent, grand_total, cash, change
        )

    def add_item(self, invoice_id, drug_id, quantity, price):
        self.model.add_item(invoice_id, drug_id, quantity, price)

    def list_invoices(self):
        return self.model.list_invoices()

    def get_items(self, invoice_id):
        return self.model.get_items(invoice_id)
    
    def get_sales_summary(self):
        """Lấy tổng doanh thu và số hóa đơn"""
        return self.model.get_sales_summary()
    
    def get_revenue_by_day(self):
        """Lấy doanh thu theo ngày"""
        return self.model.get_revenue_by_day()
    
    def get_recent_invoices(self, limit=50):
        """Lấy danh sách hóa đơn gần đây"""
        return self.model.get_recent_invoices(limit)
    
    def get_sales_summary(self):
        """Lấy tổng doanh thu và số hóa đơn"""
        return self.model.get_sales_summary()
    
    def get_revenue_by_day(self):
        """Lấy doanh thu theo ngày"""
        return self.model.get_revenue_by_day()
    
    def get_recent_invoices(self, limit=50):
        """Lấy danh sách hóa đơn gần đây"""
        return self.model.get_recent_invoices(limit)
