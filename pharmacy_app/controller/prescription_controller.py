from model.prescription_model import PrescriptionModel

class PrescriptionController:
    def __init__(self):
        self.model = PrescriptionModel()

    def tao_don(self, patient_id, doctor, diagnosis, note):
        return self.model.tao_don(patient_id, doctor, diagnosis, note)

    def danh_sach(self):
        return self.model.danh_sach()

    def danh_sach_theo_benh_nhan(self, patient_id):
        return self.model.danh_sach_theo_benh_nhan(patient_id)

    def xoa_don(self, id):
        self.model.xoa_don(id)

    def them_dong(self, prescription_id, drug_id, dosage, quantity, instruction):
        self.model.them_dong(prescription_id, drug_id, dosage, quantity, instruction)

    def danh_sach_dong(self, prescription_id):
        return self.model.danh_sach_dong(prescription_id)

    def xoa_dong(self, id):
        self.model.xoa_dong(id)

    def get_details(self, pid):
        """Get prescription details for POS import"""
        rows = self.model.danh_sach_dong(pid)
        # Map to (drug_id, drug_name, quantity, usage, unit)
        # Model returns: id, thuoc_id, ten_thuoc, lieu_luong, so_luong, huong_dan
        # We need: drug_id (1), drug_name (2), quantity (4), usage (5), unit (3)
        return [(r[1], r[2], r[4], r[5], r[3]) for r in rows]
