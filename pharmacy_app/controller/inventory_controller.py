from services.inventory_service import InventoryService

class InventoryController:
    def __init__(self):
        pass

    def validate_expiry_date(self, date_str):
        """Validate expiry date format and logic"""
        return InventoryService.validate_expiry_date(date_str)

    def import_batch(self, drug_id, quantity, expiry_date):
        """Import a new batch of drugs"""
        return InventoryService.import_batch(drug_id, quantity, expiry_date)
