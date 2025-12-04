from model.patient_model import PatientModel

class PatientController:
    def __init__(self):
        self.model = PatientModel()

    def them(self, name, dob, gender, phone, address):
        self.model.them(name, dob, gender, phone, address)

    def lay_tat_ca(self):
        return [dict(row) for row in self.model.lay_tat_ca()]

    def cap_nhat(self, id, name, dob, gender, phone, address):
        self.model.cap_nhat(id, name, dob, gender, phone, address)

    def xoa(self, id):
        self.model.xoa(id)

    def tim_kiem_theo_ten(self, keyword):
        return [dict(row) for row in self.model.tim_kiem_theo_ten(keyword)]

    def update_points(self, id, points_change):
        self.model.update_points(id, points_change)
