from services.sales_service import SalesService
from controller.invoice_controller import InvoiceController
from controller.patient_controller import PatientController
from controller.thuoc_controller import ThuocController

class SalesController:
    """
    Controller for Sales operations.
    Acts as an intermediary between SalesView and SalesService.
    Follows Strict MVC: View -> Controller -> Service -> Model
    """
    
    def __init__(self):
        self.sales_service = SalesService()
        self.invoice_ctrl = InvoiceController()
        self.patient_ctrl = PatientController()
        self.thuoc_ctrl = ThuocController()

    def calculate_cart_totals(self, cart_items, discount_percent=0.0, tax_percent=0.0, points_discount=0.0):
        """
        Delegates calculation to SalesService.
        """
        return self.sales_service.calculate_cart_totals(
            cart_items, discount_percent, tax_percent, points_discount
        )

    def calculate_points_discount(self, points_to_use):
        """
        Delegates point discount calculation to SalesService.
        """
        return self.sales_service.calculate_points_discount(points_to_use)

    def validate_points_usage(self, points_to_use, current_points, bill_total):
        """
        Delegates point validation to SalesService.
        """
        return self.sales_service.validate_points_usage(points_to_use, current_points, bill_total)

    def check_stock_availability(self, drug_id, quantity):
        """
        Delegates stock check to SalesService.
        """
        drug = self.thuoc_ctrl.lay_chi_tiet(drug_id)
        if not drug:
            return False, "Không tìm thấy thuốc"
        
        # drug[12] is valid_qty (calculated in controller), drug[1] is name
        available = int(drug[12] or 0)
        name = drug[1]
        
        return self.sales_service.check_stock_availability(quantity, available, name)

    def calculate_points_earned(self, grand_total):
        """
        Delegates points earned calculation to SalesService.
        """
        return self.sales_service.calculate_points_earned(grand_total)
        
    def process_checkout(self, cart_items, patient_id, total_data, payment_data, points_data):
        """
        Orchestrates the checkout process.
        Args:
            cart_items: List of items
            patient_id: ID of patient (or None)
            total_data: dict with subtotal, discount, tax, grand_total
            payment_data: dict with cash, change
            points_data: dict with points_used, points_earned
        Returns:
            invoice_id: The ID of the created invoice
        """
        # 1. Deduct Stock (Using ThuocController)
        for drug_id, _, qty, _ in cart_items:
            self.thuoc_ctrl.tru_so_luong_theo_lo(drug_id, qty)
            
        # 2. Update Patient Points (Using PatientController)
        if patient_id:
            points_used = points_data.get('points_used', 0)
            points_earned = points_data.get('points_earned', 0)
            
            if points_used > 0:
                self.patient_ctrl.update_points(patient_id, -points_used)
            if points_earned > 0:
                self.patient_ctrl.update_points(patient_id, points_earned)
                
        # 3. Create Invoice (Using InvoiceController)
        invoice_id = self.invoice_ctrl.create_invoice(
            total=total_data['grand_total'],
            cashier="Admin", # Should be passed from view context ideally
            patient_id=patient_id,
            subtotal=total_data['subtotal'],
            discount_percent=0, # Simplified, or pass from view
            tax_percent=0,      # Simplified, or pass from view
            grand_total=total_data['grand_total'],
            cash=payment_data['cash'],
            change=payment_data['change']
        )
        
        # 4. Add Invoice Items
        for drug_id, _, qty, price in cart_items:
            self.invoice_ctrl.add_item(invoice_id, drug_id, qty, price)
            
        return invoice_id
