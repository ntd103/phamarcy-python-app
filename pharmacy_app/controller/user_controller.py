from model.user_model import UserModel

class UserController:
    def __init__(self):
        self.model = UserModel()

    def login(self, username, password):
        """
        Kiểm tra thông tin đăng nhập.
        Trả về dict chứa thông tin người dùng (không bao gồm mật khẩu) nếu hợp lệ.
        """
        user = self.model.dang_nhap(username, password)
        if user:
            return {
                "id": user[0],
                "username": user[1],
                "role": user[3],
                "nhanvien_id": user[4]
            }
        return None

    def register(self, username, password, role="employee", nhanvien_id=None):
        """
        Đăng ký tài khoản mới.
        Mặc định role là 'employee'.
        """
        return self.model.dang_ky(username, password, role, nhanvien_id)

    def get_all_users(self):
        """
        Lấy danh sách tất cả người dùng.
        """
        return self.model.lay_danh_sach_nguoi_dung()

    def change_password(self, user_id, new_password):
        return self.model.doi_mat_khau(user_id, new_password)

    def update_role(self, user_id, role):
        return self.model.cap_nhat_role(user_id, role)

    def delete_user(self, user_id):
        return self.model.xoa_user(user_id)

    def assign_employee(self, user_id, nhanvien_id):
        return self.model.gan_nhanvien(user_id, nhanvien_id)

    def unassign_employee(self, user_id):
        return self.model.bo_gan_nhanvien(user_id)
