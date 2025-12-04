from model.nhanvien_model import NhanVienModel

class NhanVienController:
    def __init__(self):
        self.model = NhanVienModel()

    def them(self, ten, chuc_vu, sdt, email, dia_chi, luong):
        """
        Thêm nhân viên mới (từ EmployeeView)
        Mapping args từ View (6 args) sang Model (9 args)
        """
        # Default values for fields not in View
        gioi_tinh = "Khác"
        ngay_sinh = None
        hinh_anh = None
        self.model.them_nhanvien(ten, gioi_tinh, ngay_sinh, dia_chi, sdt, email, chuc_vu, luong, hinh_anh)

    def them_nhanvien(self, data):
        self.model.them_nhanvien(*data)

    def lay_tat_ca(self):
        return [dict(row) for row in self.model.lay_tat_ca()]

    def cap_nhat(self, id, ten, chuc_vu, sdt, email, dia_chi, luong):
        """
        Cập nhật nhân viên (từ EmployeeView)
        Mapping args từ View (7 args) sang Model (10 args)
        """
        # Default values for fields not in View
        gioi_tinh = "Khác"
        ngay_sinh = None
        hinh_anh = None
        self.model.cap_nhat(id, ten, gioi_tinh, ngay_sinh, dia_chi, sdt, email, chuc_vu, luong, hinh_anh)

    def xoa(self, id):
        self.model.xoa(id)
    def tim_kiem_theo_ten(self, keyword):
        return [dict(row) for row in self.model.tim_kiem_theo_ten(keyword)]
