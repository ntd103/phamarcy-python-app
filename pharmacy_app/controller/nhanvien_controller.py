from model.nhanvien_model import NhanVienModel

class NhanVienController:
    def __init__(self):
        self.model = NhanVienModel()

    def them_nhanvien(self, data):
        self.model.them_nhanvien(*data)

    def lay_tat_ca(self):
        return self.model.lay_tat_ca()

    def cap_nhat(self, id, data):
        self.model.cap_nhat(id, *data)

    def xoa(self, id):
        self.model.xoa(id)
    def tim_kiem_theo_ten(self, keyword):
        return self.model.tim_kiem_theo_ten(keyword)
