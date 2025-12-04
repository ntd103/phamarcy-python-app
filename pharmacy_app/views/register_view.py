import tkinter as tk
from tkinter import ttk, messagebox

class RegisterView:
    def __init__(self, root, controller):
        self.root = root
        self.controller = controller

        self.root.title("Tạo tài khoản mới")
        self.root.geometry("400x370")
        self.root.configure(bg="#ecf0f1")
        self.root.attributes("-alpha", 0.0)

        self.fade_in()

        self.build_ui()

    def fade_in(self):
        """Hiệu ứng mờ dần khi mở cửa sổ"""
        alpha = self.root.attributes("-alpha")
        if alpha < 1.0:
            alpha += 0.05
            self.root.attributes("-alpha", alpha)
            self.root.after(30, self.fade_in)

    def build_ui(self):
        # Tiêu đề
        tk.Label(
            self.root, text="ĐĂNG KÝ TÀI KHOẢN",
            font=("Segoe UI", 15, "bold"),
            bg="#ecf0f1", fg="#2c3e50"
        ).pack(pady=20)

        # Khung chính
        frame = tk.Frame(self.root, bg="white", padx=25, pady=20, bd=1, relief="solid")
        frame.pack(pady=5)

        # Tên đăng nhập
        ttk.Label(frame, text="Tên đăng nhập:", background="white", font=("Segoe UI", 10)).pack(anchor="w")
        self.username_entry = ttk.Entry(frame, width=30)
        self.username_entry.pack(pady=5)
        self.add_focus_effect(self.username_entry)

        # Mật khẩu
        ttk.Label(frame, text="Mật khẩu:", background="white", font=("Segoe UI", 10)).pack(anchor="w")
        self.password_entry = ttk.Entry(frame, show="*", width=30)
        self.password_entry.pack(pady=5)
        self.add_focus_effect(self.password_entry)

        # Vai trò
        ttk.Label(frame, text="Vai trò:", background="white", font=("Segoe UI", 10)).pack(anchor="w")
        self.role_var = tk.StringVar(value="nhanvien")
        role_menu = ttk.OptionMenu(frame, self.role_var, "nhanvien", "admin", "nhanvien")
        role_menu.pack(pady=5)

        # Nút đăng ký
        btn_register = tk.Button(
            frame,
            text="Đăng ký",
            bg="#27ae60",
            fg="white",
            font=("Segoe UI", 11, "bold"),
            relief="flat",
            width=18,
            cursor="hand2",
            command=self.register
        )
        btn_register.pack(pady=15)

        # Hiệu ứng hover và nảy
        self.add_hover_effect(btn_register, "#2ecc71", "#27ae60")
        self.animate_button(btn_register)

        # Nút quay lại
        tk.Button(
            frame, text="← Quay lại đăng nhập",
            bg="white", fg="#3498db",
            font=("Segoe UI", 10, "bold"),
            borderwidth=0, cursor="hand2",
            command=self.back_to_login
        ).pack()

    # ========== Hiệu ứng hỗ trợ ==========
    def add_focus_effect(self, entry):
        """Entry sáng nhẹ khi focus."""
        def on_focus_in(e):
            e.widget.config(background="#f4fef8")

        def on_focus_out(e):
            e.widget.config(background="white")

        entry.bind("<FocusIn>", on_focus_in)
        entry.bind("<FocusOut>", on_focus_out)

    def add_hover_effect(self, button, hover_color, normal_color):
        """Nút đổi màu khi hover."""
        def on_enter(e):
            button.config(bg=hover_color)
        def on_leave(e):
            button.config(bg=normal_color)
        button.bind("<Enter>", on_enter)
        button.bind("<Leave>", on_leave)

    def animate_button(self, button):
        """Hiệu ứng nảy nhẹ cho nút."""
        def bounce(step=0):
            offset = [0, -2, -4, -2, 0]
            if step < len(offset):
                button.place_configure(y=button.winfo_y() + offset[step])
                self.root.after(50, bounce, step + 1)
            else:
                self.root.after(2000, lambda: bounce(0))
        self.root.after(2000, lambda: bounce(0))

    # ========== Chức năng ==========
    def register(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        role = self.role_var.get()

        if not username or not password:
            messagebox.showwarning("Cảnh báo", "Vui lòng nhập đầy đủ thông tin!")
            return
            
        if len(password) < 6:
            messagebox.showwarning("Cảnh báo", "Mật khẩu phải có ít nhất 6 ký tự!")
            return

        from services.auth_service import AuthService
        if AuthService.register(username, password, role):
            messagebox.showinfo("Thành công", "Đăng ký thành công!")
            self.root.destroy()
            self.controller.open_login_view()
        else:
            messagebox.showerror("Lỗi", "Tên đăng nhập đã tồn tại!")

    def back_to_login(self):
        """Quay lại màn hình đăng nhập."""
        self.root.destroy()
        self.controller.open_login_view()
