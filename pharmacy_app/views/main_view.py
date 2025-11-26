import tkinter as tk
from tkinter import messagebox

class MainView:
    def __init__(self, user_role):
        self.root = tk.Tk()
        self.root.title("Pharmacy Management System")
        self.root.geometry("600x400")
        self.user_role = user_role

        self.create_widgets()

        self.root.mainloop()

    def create_widgets(self):
        # Tiêu đề
        tk.Label(self.root, text="Pharmacy Management Dashboard", font=("Arial", 16, "bold")).pack(pady=20)

        # Hiển thị quyền đăng nhập
        tk.Label(self.root, text=f"Role: {self.user_role}", font=("Arial", 12)).pack(pady=10)

        # Khu vực nút chức năng
        frame = tk.Frame(self.root)
        frame.pack(pady=30)

        # Các nút chức năng chính
        btn_quan_ly_thuoc = tk.Button(frame, text="Quản lý thuốc", width=20, height=2, command=self.quan_ly_thuoc)
        btn_quan_ly_thuoc.grid(row=0, column=0, padx=10, pady=10)

        btn_quan_ly_hoa_don = tk.Button(frame, text="Quản lý hóa đơn", width=20, height=2, command=self.quan_ly_hoa_don)
        btn_quan_ly_hoa_don.grid(row=0, column=1, padx=10, pady=10)

        btn_bao_cao = tk.Button(frame, text="Báo cáo doanh thu", width=20, height=2, command=self.bao_cao)
        btn_bao_cao.grid(row=1, column=0, padx=10, pady=10)

        # Nút quản lý người dùng – chỉ admin được dùng
        btn_quan_ly_nguoi_dung = tk.Button(frame, text="Quản lý người dùng", width=20, height=2, command=self.quan_ly_nguoi_dung)
        btn_quan_ly_nguoi_dung.grid(row=1, column=1, padx=10, pady=10)

        if self.user_role != "admin":
            btn_quan_ly_nguoi_dung.config(state="disabled")

        # Nút đăng xuất
        tk.Button(self.root, text="Đăng xuất", bg="red", fg="white", width=15, command=self.dang_xuat).pack(pady=20)

    # ---- Các hành động của nút ----
    def quan_ly_thuoc(self):
        messagebox.showinfo("Thông báo", "Chức năng Quản lý thuốc đang được phát triển!")

    def quan_ly_hoa_don(self):
        messagebox.showinfo("Thông báo", "Chức năng Quản lý hóa đơn đang được phát triển!")

    def bao_cao(self):
        messagebox.showinfo("Thông báo", "Chức năng Báo cáo đang được phát triển!")

    def quan_ly_nguoi_dung(self):
        messagebox.showinfo("Thông báo", "Trang quản lý người dùng (chỉ dành cho Admin).")

    def dang_xuat(self):
        self.root.destroy()
        from views.login_view import LoginView
        LoginView()

