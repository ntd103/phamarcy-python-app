from model.nhacungcap_model import NhaCungCapModel

class NhaCungCapController:
    def __init__(self):
        self.model = NhaCungCapModel()

    def them(self, ten, loai, mo_ta):
        """Thêm nhà cung cấp mới"""
        self.model.them(ten, loai, mo_ta)

    def lay_tat_ca(self):
        """Lấy danh sách toàn bộ nhà cung cấp"""
        return self.model.lay_tat_ca()

    def cap_nhat(self, id, ten, loai, mo_ta):
        """Cập nhật thông tin nhà cung cấp"""
        self.model.cap_nhat(id, ten, loai, mo_ta)

    def xoa(self, id):
        """Xóa nhà cung cấp theo ID"""
        self.model.xoa(id)
