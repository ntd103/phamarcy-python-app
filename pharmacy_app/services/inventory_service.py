from datetime import datetime, timedelta
from controller.thuoc_controller import ThuocController

class InventoryService:
    """Service for inventory management and stock operations"""
    
    STATUS_OK = "ok"
    STATUS_WARNING_SOON = "warning_soon"
    STATUS_EXPIRED = "expired"
    STATUS_INVALID = "invalid"

    @staticmethod
    def validate_expiry_date(date_str):
        """
        Validate expiry date string and check its status.
        Args:
            date_str (str): Date string in YYYY-MM-DD format
        Returns:
            tuple: (status_code, message, days_remaining)
        """
        try:
            expiry_date = datetime.strptime(date_str, '%Y-%m-%d')
            now = datetime.now()
            days_remaining = (expiry_date - now).days
            
            if expiry_date < now:
                return (InventoryService.STATUS_EXPIRED, 
                        f"Hạn sử dụng {date_str} đã QUÁ HẠN!", 
                        days_remaining)
            
            elif days_remaining <= 90:
                return (InventoryService.STATUS_WARNING_SOON, 
                        f"Hạn sử dụng {date_str} chỉ còn {days_remaining} ngày!", 
                        days_remaining)
                
            return (InventoryService.STATUS_OK, "Hạn sử dụng hợp lệ", days_remaining)
            
        except ValueError:
            return (InventoryService.STATUS_INVALID, "Định dạng ngày không hợp lệ (YYYY-MM-DD)", 0)

    @staticmethod
    def import_batch(drug_id, quantity, expiry_date):
        """
        Import a new batch of drugs.
        Args:
            drug_id (int): Drug ID
            quantity (int): Quantity to import
            expiry_date (str): Expiry date YYYY-MM-DD
        Returns:
            int: New batch ID
        Raises:
            ValueError: If inputs are invalid
            Exception: If database error occurs
        """
        if quantity <= 0:
            raise ValueError("Số lượng nhập phải lớn hơn 0")
            
        from model.drug_batch_model import DrugBatchModel
        model = DrugBatchModel()
        
        # Generate batch number (logic moved from ThuocController)
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        batch_number = f'BATCH-{drug_id}-{timestamp}'
        
        return model.them_lo(drug_id, batch_number, quantity, expiry_date)
