import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import os
from controller.user_controller import UserController
from views.sales.sales_pos import POSSection
from views.sales.sales_info import InfoSection
from views.sales.sales_invoices import InvoicesSection
from views.prescription_view import PrescriptionView

class SalesView:
    def __init__(self, parent, current_user=None):
        self.parent = parent
        self.current_user = current_user or {}
        self.icons = {}
        self.section_frame = None
        self._build_shell()
        self._show_section("pos")

    def _build_shell(self):
        # Header
        header = tk.Frame(self.parent, bg="#27ae60", height=70)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        tk.Label(header, text="💰 Bán Hàng & Thanh Toán", font=("Segoe UI", 18, "bold"),
                bg="#27ae60", fg="white").pack(side="left", padx=30, pady=20)
        
        user_name = self.current_user.get("username", "User")
        tk.Label(header, text=f"👤 {user_name}", font=("Segoe UI", 10),
                bg="#27ae60", fg="white").pack(side="right", padx=30)
        
        # Toolbar
        toolbar = tk.Frame(self.parent, bg="#ecf0f1", height=60)
        toolbar.pack(fill="x")
        
        # Tabs
        main_tabs = [
            ("🛒 Bán thuốc", "sell2.png", lambda: self._show_section("pos"), "#27ae60"),
            ("📝 Đơn thuốc", "medicine.png", lambda: self._show_section("prescription"), "#9b59b6"),
            ("ℹ️ Thông tin thuốc", "info.png", lambda: self._show_section("info"), "#3498db"),
            ("🧾 Hóa đơn", "invoice.png", lambda: self._show_section("invoices"), "#e67e22"),
        ]
        
        left_frame = tk.Frame(toolbar, bg="#ecf0f1")
        left_frame.pack(side="left", padx=20, pady=10)
        
        base_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "icon")
        
        for text, icon_name, cmd, color in main_tabs:
            try:
                img = Image.open(os.path.join(base_dir, icon_name)).resize((20, 20))
                self.icons[text] = ImageTk.PhotoImage(img)
            except: self.icons[text] = None
            
            btn = tk.Button(left_frame, text=text, image=self.icons[text], compound="left",
                           bg="white", fg="#2c3e50", font=("Segoe UI", 10, "bold"),
                           relief="flat", padx=15, pady=8, command=cmd, cursor="hand2")
            btn.pack(side="left", padx=5)
            
            # Hover
            def on_e(e, b=btn, c=color): b.config(bg=c, fg="white")
            def on_l(e, b=btn): b.config(bg="white", fg="#2c3e50")
            btn.bind("<Enter>", on_e)
            btn.bind("<Leave>", on_l)

        # Utilities
        right_frame = tk.Frame(toolbar, bg="#ecf0f1")
        right_frame.pack(side="right", padx=20, pady=10)
        
        util_tabs = [
            ("👤", "account.png", self._open_change_password),
            ("🔓", "logout.png", self._logout_app),
        ]
        if self._is_admin():
            util_tabs.extend([
                ("📄", "word.png", self._open_word),
                ("🧮", "calculator.png", self._open_calculator),
                ("📝", "notebook.png", self._open_notepad),
            ])
            
        for emoji, icon_name, cmd in util_tabs:
            try:
                img = Image.open(os.path.join(base_dir, icon_name)).resize((18, 18))
                self.icons[emoji] = ImageTk.PhotoImage(img)
            except: self.icons[emoji] = None
            
            btn = tk.Button(right_frame, text=emoji if not self.icons[emoji] else "",
                           image=self.icons[emoji], bg="#95a5a6", fg="white",
                           relief="flat", width=35, height=35, command=cmd, cursor="hand2")
            btn.pack(side="left", padx=3)

        # Content Area
        self.section_frame = tk.Frame(self.parent, bg="#f6f7f9")
        self.section_frame.pack(fill="both", expand=True, padx=10, pady=10)

    def _show_section(self, name):
        for w in self.section_frame.winfo_children():
            w.destroy()
            
        try:
            if name == "pos":
                POSSection(self.section_frame, self.current_user).build(self.section_frame)
            elif name == "prescription":
                PrescriptionView(self.section_frame)
            elif name == "info":
                InfoSection(self.section_frame, self.current_user)
            elif name == "invoices":
                InvoicesSection(self.section_frame)
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể tải mục '{name}': {e}")

    def _is_admin(self):
        return self.current_user.get("role", "").lower() == "admin"

    def _open_change_password(self):
        uid = self.current_user.get("id")
        if not uid: return
        win = tk.Toplevel(self.parent)
        win.title("Đổi mật khẩu")
        frm = tk.Frame(win, padx=20, pady=20)
        frm.pack()
        tk.Label(frm, text="Mật khẩu mới:").grid(row=0, column=0)
        e1 = ttk.Entry(frm, show="*")
        e1.grid(row=0, column=1)
        tk.Label(frm, text="Xác nhận:").grid(row=1, column=0)
        e2 = ttk.Entry(frm, show="*")
        e2.grid(row=1, column=1)
        
        def save():
            p1, p2 = e1.get().strip(), e2.get().strip()
            if not p1 or p1 != p2:
                messagebox.showerror("Lỗi", "Mật khẩu không khớp hoặc trống")
                return
            if UserController().change_password(uid, p1):
                messagebox.showinfo("OK", "Đổi mật khẩu thành công")
                win.destroy()
            else: messagebox.showerror("Lỗi", "Thất bại")
            
        ttk.Button(frm, text="Lưu", command=save).grid(row=2, column=0, columnspan=2, pady=10)

    def _logout_app(self):
        root = self.parent.winfo_toplevel()
        if hasattr(root, "handle_logout"): root.handle_logout()

    def _open_calculator(self):
        from views.utils import open_calculator
        open_calculator()

    def _open_notepad(self):
        from views.utils import open_notepad
        open_notepad()

    def _open_word(self):
        from views.utils import open_word
        open_word()
