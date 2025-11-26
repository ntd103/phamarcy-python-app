from model.loaiduocpham_model import LoaiDuocPhamModel

class LoaiDuocPhamController:
    def __init__(self):
        self.model = LoaiDuocPhamModel()

    def them(self, ten, mo_ta):
        """Thêm loại dược phẩm"""
        self.model.them(ten, mo_ta)

    def lay_tat_ca(self):
        """Lấy toàn bộ danh sách loại dược phẩm"""
        return self.model.lay_tat_ca()

    def cap_nhat(self, id, ten, mo_ta):
        """Cập nhật loại dược phẩm"""
        self.model.cap_nhat(id, ten, mo_ta)

    def xoa(self, id):
        """Xóa loại dược phẩm"""
        self.model.xoa(id)
