import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import os

class ManageView:
    def __init__(self, parent, current_user=None):
        self.parent = parent
        self.current_user = current_user or {}
        self.user_role = self.current_user.get("role", "employee")
        self.icons = {}
        self.build_ui()

    def build_ui(self):
        # Header
        header = tk.Frame(self.parent, bg="#2c3e50", height=80)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="⚙️ Quản lý hệ thống",
            font=("Segoe UI", 20, "bold"),
            bg="#2c3e50",
            fg="white"
        ).pack(side="left", padx=30, pady=20)
        
        tk.Label(
            header,
            text="Quản lý nhân viên, thuốc và các thông tin hệ thống",
            font=("Segoe UI", 11),
            bg="#2c3e50",
            fg="#ecf0f1"
        ).pack(side="left", padx=(0, 30))

        # Main content
        content = tk.Frame(self.parent, bg="#ecf0f1")
        content.pack(fill="both", expand=True, padx=40, pady=30)

        # Grid layout cho các tiles - phân quyền theo role
        if self.user_role == "admin":
            # Admin có full quyền
            manage_items = [
                ("👤 Tài khoản", "account.png", "Quản lý tài khoản người dùng"),
                ("👥 Nhân viên", "employee.png", "Quản lý thông tin nhân viên"),
                ("🏥 Nhà cung cấp", "supplier.png", "Quản lý nhà cung cấp thuốc"),
                ("📋 Loại dược phẩm", "category.png", "Phân loại dược phẩm"),
                ("💊 Thuốc", "medicine.png", "Quản lý kho thuốc"),
                ("📦 Nhập thuốc", "import.png", "Nhập thuốc vào kho"),
                ("📊 Thống kê", "import_report.png", "Báo cáo thống kê"),
            ]
        elif self.user_role == "manager":
            # Manager: gần như admin, ẩn Nhân viên; NCC hiển thị (view-only trong SupplierView)
            manage_items = [
                ("🏥 Nhà cung cấp", "supplier.png", "Xem nhà cung cấp"),
                ("📋 Loại dược phẩm", "category.png", "Phân loại dược phẩm"),
                ("💊 Thuốc", "medicine.png", "Quản lý kho thuốc"),
                ("📦 Nhập thuốc", "import.png", "Nhập thuốc vào kho"),
                ("📊 Thống kê", "import_report.png", "Báo cáo thống kê"),
            ]
        else:
            # Nhân viên: tối giản
            manage_items = [
                ("📋 Loại dược phẩm", "category.png", "Xem phân loại dược phẩm"),
                ("💊 Thuốc", "medicine.png", "Xem thông tin thuốc"),
                ("📊 Thống kê", "import_report.png", "Xem báo cáo thống kê"),
            ]

        base_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "icon")
        
        # Load icons 48x48 for better display
        for text, icon_name, _ in manage_items:
            try:
                img = Image.open(os.path.join(base_dir, icon_name)).resize((48, 48))
                self.icons[text] = ImageTk.PhotoImage(img)
            except Exception as e:
                print(f"Lỗi tải {icon_name}: {e}")
                self.icons[text] = None

        # Display tiles in 3 columns
        cols = 3
        for idx, (text, icon_name, desc) in enumerate(manage_items):
            row = idx // cols
            col = idx % cols
            
            # Card container
            container = tk.Frame(content, bg="#ecf0f1")
            container.grid(row=row, column=col, padx=15, pady=15, sticky="nsew")
            
            # Card
            card = tk.Frame(container, width=200, height=160, bg="white", bd=0, relief="flat")
            card.pack(fill="both", expand=True)
            card.pack_propagate(False)
            card.config(highlightbackground="#e0e0e0", highlightthickness=1)
            
            # Content
            content_frame = tk.Frame(card, bg="white")
            content_frame.pack(expand=True, pady=15)
            
            # Icon
            if self.icons.get(text):
                icon_label = tk.Label(content_frame, image=self.icons[text], bg="white")
                icon_label.pack(pady=(5, 10))
            
            # Title
            title_label = tk.Label(
                content_frame,
                text=text,
                font=("Segoe UI", 12, "bold"),
                bg="white",
                fg="#2c3e50"
            )
            title_label.pack()
            
            # Description
            desc_label = tk.Label(
                content_frame,
                text=desc,
                font=("Segoe UI", 9),
                bg="white",
                fg="#7f8c8d",
                wraplength=180
            )
            desc_label.pack(pady=(5, 0))
            
            # Modern hover effect
            def create_handlers(card_w, content_w, icon_w, title_w, desc_w, name):
                def on_enter(e):
                    card_w.config(bg="#f8fafb", highlightbackground="#3498db", highlightthickness=2)
                    content_w.config(bg="#f8fafb")
                    if icon_w:
                        icon_w.config(bg="#f8fafb")
                    title_w.config(bg="#f8fafb", fg="#3498db")
                    desc_w.config(bg="#f8fafb")
                
                def on_leave(e):
                    card_w.config(bg="white", highlightbackground="#e0e0e0", highlightthickness=1)
                    content_w.config(bg="white")
                    if icon_w:
                        icon_w.config(bg="white")
                    title_w.config(bg="white", fg="#2c3e50")
                    desc_w.config(bg="white")
                
                def on_click(e):
                    self.show_detail(name)
                
                return on_enter, on_leave, on_click
            
            # Extract clean name for routing
            clean_name = text.split(" ", 1)[1] if " " in text else text
            
            on_enter, on_leave, on_click = create_handlers(
                card, content_frame,
                icon_label if self.icons.get(text) else None,
                title_label, desc_label, clean_name
            )
            
            # Bind events
            for widget in [card, content_frame, title_label, desc_label]:
                widget.bind("<Enter>", on_enter)
                widget.bind("<Leave>", on_leave)
                widget.bind("<Button-1>", on_click)
                widget.config(cursor="hand2")
            
            if self.icons.get(text):
                icon_label.bind("<Enter>", on_enter)
                icon_label.bind("<Leave>", on_leave)
                icon_label.bind("<Button-1>", on_click)
                icon_label.config(cursor="hand2")
        
        # Make columns expand equally
        for c in range(cols):
            content.grid_columnconfigure(c, weight=1)

    def show_detail(self, name):
        # Xóa toàn bộ widget cũ
        for w in self.parent.winfo_children():
            w.destroy()

        # Điều hướng theo tên sạch - truyền current_user cho tất cả views
        if name == "Tài khoản":
            from views.account_view import AccountView
            AccountView(self.parent, current_user=self.current_user)
        elif name == "Nhân viên":
            from views.employee_view import EmployeeView
            EmployeeView(self.parent, current_user=self.current_user)
        elif name == "Loại dược phẩm":
            from views.category_view import CategoryView
            CategoryView(self.parent, current_user=self.current_user)
        elif name == "Nhà cung cấp":
            from views.supplier_view import SupplierView
            SupplierView(self.parent, current_user=self.current_user)
        elif name == "Thuốc":
            from views.drug_view import DrugView
            DrugView(self.parent, current_user=self.current_user)
        elif name == "Nhập thuốc":
            from views.import_view import ImportView
            ImportView(self.parent, current_user=self.current_user)
        elif name == "Thống kê":
            from views.stats_view import StatsView
            StatsView(self.parent, current_user=self.current_user)
        else:
            # Nếu chưa có view
            ttk.Label(
                self.parent,
                text=f"🔹 {name}",
                font=("Arial", 22, "bold")
            ).pack(pady=40)
            ttk.Label(
                self.parent,
                text=f"Đây là khu vực quản lý {name.lower()}."
            ).pack()

