import tkinter as tk
from views.login_view import LoginView
from views.register_view import RegisterView
from main import MainView

class AuthController:
    def __init__(self):
        # Dữ liệu giả lập — sau có thể thay bằng database
        self.users = [
            {"username": "admin", "password": "123", "role": "admin"},
            {"username": "nhanvien", "password": "123", "role": "nhanvien"},
        ]

    def check_login(self, username, password):
        for user in self.users:
            if user["username"] == username and user["password"] == password:
                return user
        return None

    def register_user(self, username, password, role):
        for user in self.users:
            if user["username"] == username:
                return False
        self.users.append({"username": username, "password": password, "role": role})
        return True

    def open_login_view(self):
        root = tk.Tk()
        LoginView(root, self)
        root.mainloop()

    def open_register_view(self):
        root = tk.Tk()
        RegisterView(root, self)
        root.mainloop()

    def open_main_view(self, user):
        app = MainView()
        app.user_role = user["role"]
        app.mainloop()
