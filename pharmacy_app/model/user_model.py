from model.database import create_connection
import sqlite3
import bcrypt

class UserModel:
    def __init__(self):
        self.conn = create_connection()
        self.cursor = self.conn.cursor()

    def dang_nhap(self, username, password):
        try:
            query = "SELECT id, username, password, role, nhanvien_id FROM Users WHERE username=?"
            self.cursor.execute(query, (username,))
            row = self.cursor.fetchone()
            if not row:
                return None
            uid, uname, stored_pw, role, nhanvien_id = row
            if not stored_pw:
                return None
            # Nếu là bcrypt hash
            if stored_pw.startswith("$2a$") or stored_pw.startswith("$2b$") or stored_pw.startswith("$2y$"):
                ok = bcrypt.checkpw(password.encode("utf-8"), stored_pw.encode("utf-8"))
                if not ok:
                    return None
                return (uid, uname, stored_pw, role, nhanvien_id)
            # So sánh plaintext và nâng cấp lên hash nếu đúng
            if stored_pw == password:
                try:
                    new_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
                    self.cursor.execute("UPDATE Users SET password=? WHERE id=?", (new_hash, uid))
                    self.conn.commit()
                    stored_pw = new_hash
                except sqlite3.Error:
                    pass
                return (uid, uname, stored_pw, role, nhanvien_id)
            return None
        except sqlite3.Error as e:
            print("Lỗi đăng nhập:", e)
            return None

    def dang_ky(self, username, password, role="employee", nhanvien_id=None):
        """
        Thêm tài khoản mới (nếu username chưa tồn tại).
        Chỉ cho phép tạo role=employee, admin đã có sẵn trong DB.
        """
        try:
            # Chặn tạo admin; cho phép employee/manager
            if role not in ("employee", "manager"):
                role = "employee"

            # Kiểm tra trùng username
            self.cursor.execute("SELECT id FROM Users WHERE username=?", (username,))
            if self.cursor.fetchone():
                print("Tên đăng nhập đã tồn tại.")
                return False

            password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

            query = '''
                INSERT INTO Users (username, password, role, nhanvien_id)
                VALUES (?, ?, ?, ?)
            '''
            self.cursor.execute(query, (username, password_hash, role, nhanvien_id))
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print("Lỗi khi đăng ký:", e)
            return False

    def lay_danh_sach_nguoi_dung(self):
        """Lấy tất cả tài khoản"""
        try:
            self.cursor.execute("SELECT id, username, role, nhanvien_id FROM Users")
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            print("Lỗi khi truy vấn người dùng:", e)
            return []

    def doi_mat_khau(self, user_id, new_password):
        try:
            password_hash = bcrypt.hashpw(new_password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
            self.cursor.execute("UPDATE Users SET password=? WHERE id=?", (password_hash, user_id))
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print("Lỗi đổi mật khẩu:", e)
            return False

    def cap_nhat_role(self, user_id, role):
        """Cập nhật vai trò user (employee hoặc manager). Không cho phép set admin ở đây."""
        try:
            if role not in ("employee", "manager"):
                role = "employee"
            self.cursor.execute("UPDATE Users SET role=? WHERE id=?", (role, user_id))
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print("Lỗi cập nhật vai trò:", e)
            return False

    def xoa_user(self, user_id):
        try:
            self.cursor.execute("DELETE FROM Users WHERE id=?", (user_id,))
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print("Lỗi xóa người dùng:", e)
            return False

    def gan_nhanvien(self, user_id, nhanvien_id):
        try:
            self.cursor.execute("UPDATE Users SET nhanvien_id=? WHERE id=?", (nhanvien_id, user_id))
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print("Lỗi gán nhân viên:", e)
            return False

    def bo_gan_nhanvien(self, user_id):
        try:
            self.cursor.execute("UPDATE Users SET nhanvien_id=NULL WHERE id=?", (user_id,))
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print("Lỗi bỏ gán nhân viên:", e)
            return False
