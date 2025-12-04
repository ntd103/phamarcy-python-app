import tkinter as tk
from tkinter import ttk, messagebox
from controller.user_controller import UserController

class LoginView:
    def __init__(self, root, on_login_success):
        self.root = root
        self.controller = UserController()
        self.on_login_success = on_login_success

        self.root.title("Đăng nhập hệ thống")
        self.root.geometry("400x360")
        self.root.configure(bg="#e8ecf1")
        self.root.attributes("-alpha", 0.0)  # ẩn ban đầu để làm hiệu ứng fade-in

        self.fade_in()  # gọi hiệu ứng mờ dần khi mở app
        self.build_ui()

    def fade_in(self):
        alpha = self.root.attributes("-alpha")
        if alpha < 1.0:
            alpha += 0.05
            self.root.attributes("-alpha", alpha)
            self.root.after(30, self.fade_in)

    def build_ui(self):
        ttk.Label(
            self.root,
            text="💊 HỆ THỐNG QUẢN LÝ HIỆU THUỐC 💊",
            font=("Segoe UI", 14, "bold"),
            background="#e8ecf1",
            foreground="#34495e"
        ).pack(pady=20)

        frame = tk.Frame(self.root, bg="white", bd=1, relief="solid", padx=20, pady=20)
        frame.pack(pady=10)

        style = ttk.Style()
        style.configure("TEntry", padding=5)
        style.configure("TButton", font=("Segoe UI", 10, "bold"))

        # --- Tên đăng nhập ---
        ttk.Label(frame, text="Tên đăng nhập:", background="white").pack(anchor="w")
        self.username = ttk.Entry(frame, width=30)
        self.username.pack(pady=5)
        self.add_focus_effect(self.username)

        # --- Mật khẩu ---
        ttk.Label(frame, text="Mật khẩu:", background="white").pack(anchor="w")
        self.password = ttk.Entry(frame, show="*", width=30)
        self.password.pack(pady=5)
        self.add_focus_effect(self.password)

        # --- Nút đăng nhập ---
        btn_login = tk.Button(
            frame, text="Đăng nhập",
            bg="#F71E01", fg="white",
            font=("Segoe UI", 11, "bold"),
            relief="flat", width=20,
            command=self.handle_login,
            cursor="hand2"
        )
        btn_login.pack(pady=10)
        self.add_hover_effect(btn_login, "#43a047", "#F71E01")

        # --- Remember me ---
        self.remember_var = tk.BooleanVar(value=False)
        chk = ttk.Checkbutton(frame, text="Ghi nhớ đăng nhập", variable=self.remember_var)
        chk.pack()

        # --- Đăng ký ---
        tk.Label(frame, text="Chưa có tài khoản?", bg="white").pack()
        btn_register = tk.Button(
            frame, text="Đăng ký ngay", bg="white", fg="#3498db",
            font=("Segoe UI", 10, "bold"), borderwidth=0,
            cursor="hand2", activeforeground="#1abc9c",
            command=self.open_register_window
        )
        btn_register.pack()

        #self.animate_button(btn_login)  # hiệu ứng nảy nhẹ

    def add_focus_effect(self, entry):
        """Hiệu ứng viền đổi màu khi focus."""
        def on_focus_in(e):
            e.widget.configure(style="Focus.TEntry")
            e.widget.config(background="#f8fdfc")

        def on_focus_out(e):
            e.widget.config(background="white")

        style = ttk.Style()
        style.configure("Focus.TEntry", fieldbackground="#eafaf1")
        entry.bind("<FocusIn>", on_focus_in)
        entry.bind("<FocusOut>", on_focus_out)

    def add_hover_effect(self, button, hover_color, normal_color):
        """Hiệu ứng đổi màu khi hover."""
        def on_enter(e):
            button.config(bg=hover_color)

        def on_leave(e):
            button.config(bg=normal_color)

        button.bind("<Enter>", on_enter)
        button.bind("<Leave>", on_leave)

    def animate_button(self, button):
        """Hiệu ứng nhấp nhô nhẹ cho nút đăng nhập."""
        def bounce(step=0):
            offset = [0, -2, -4, -2, 0]
            if step < len(offset):
                button.place_configure(y=button.winfo_y() + offset[step])
                self.root.after(50, bounce, step + 1)
            else:
                self.root.after(2000, lambda: bounce(0))
        self.root.after(2000, lambda: bounce(0))

    def handle_login(self):
        username = self.username.get().strip()
        password = self.password.get().strip()

        from services.auth_service import AuthService
        user = AuthService.login(username, password)
        
        if not user:
            messagebox.showerror("Lỗi", "Tên đăng nhập hoặc mật khẩu không đúng!")
            return

        # return remember flag with user info via the callback
        remember = bool(self.remember_var.get())
        messagebox.showinfo("Thành công", f"Xin chào {username} ({user['role']})!")
        self.root.destroy()
        # on_login_success should accept (user, remember)
        try:
            self.on_login_success(user, remember)
        except TypeError:
            # fallback for existing callers that expect only user
            self.on_login_success(user)

    def open_register_window(self):
        win = tk.Toplevel(self.root)
        win.title("Đăng ký tài khoản")
        win.geometry("350x320")
        win.configure(bg="#f5f6fa")

        ttk.Label(win, text="Tạo tài khoản mới", font=("Segoe UI", 13, "bold")).pack(pady=10)

        ttk.Label(win, text="Tên đăng nhập:", background="#f5f6fa").pack()
        entry_user = ttk.Entry(win, width=30)
        entry_user.pack(pady=5)

        ttk.Label(win, text="Mật khẩu:", background="#f5f6fa").pack()
        entry_pass = ttk.Entry(win, show="*", width=30)
        entry_pass.pack(pady=5)

        ttk.Label(win, text="Xác nhận mật khẩu:", background="#f5f6fa").pack()
        entry_pass2 = ttk.Entry(win, show="*", width=30)
        entry_pass2.pack(pady=5)

        def do_register():
            u = entry_user.get().strip()
            p = entry_pass.get().strip()
            p2 = entry_pass2.get().strip()

            if not u or not p:
                messagebox.showwarning("Cảnh báo", "Vui lòng nhập đủ thông tin!")
                return
            if p != p2:
                messagebox.showerror("Lỗi", "Mật khẩu không khớp!")
                return

            ok = self.controller.register(u, p)
            if ok:
                messagebox.showinfo("Thành công", "Đăng ký tài khoản thành công!")
                win.destroy()
            else:
                messagebox.showerror("Lỗi", "Tên đăng nhập đã tồn tại!")

        btn = ttk.Button(win, text="Đăng ký", command=do_register)
        btn.pack(pady=15)
