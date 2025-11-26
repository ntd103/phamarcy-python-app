import tkinter as tk
from tkinter import ttk, messagebox
try:
    from controller.nhanvien_controller import NhanVienController
    from controller.nhacungcap_controller import NhaCungCapController
    from controller.loaiduocpham_controller import LoaiDuocPhamController
    from controller.thuoc_controller import ThuocController
except Exception:
    # if controllers aren't available during static analysis, ignore — counts will be omitted
    NhanVienController = None
    NhaCungCapController = None
    LoaiDuocPhamController = None
    ThuocController = None


class HomeView(tk.Frame):
    def __init__(self, parent, current_user=None, icons=None):
        super().__init__(parent, bg="#ecf0f1")
        self.pack(fill="both", expand=True)
        self.parent = parent
        # main view instance (MainView) is the master of parent's frame
        self.main = getattr(parent, "master", None)
        self.current_user = current_user or {}
        self.role = self.current_user.get("role", "employee")
        self.icons = icons or {}

        self.build_ui()

    def build_ui(self):
        for w in self.parent.winfo_children():
            w.destroy()

        # Hero section with gradient background simulation
        hero = tk.Frame(self.parent, bg="#2c3e50", height=180)
        hero.pack(fill="x")
        hero.pack_propagate(False)
        
        tk.Label(
            hero,
            text="💊 Hệ Thống Quản Lý Hiệu Thuốc",
            font=("Segoe UI", 28, "bold"),
            bg="#2c3e50",
            fg="white"
        ).pack(pady=(40, 10))
        
        tk.Label(
            hero,
            text="Giải pháp quản lý toàn diện cho nhà thuốc hiện đại",
            font=("Segoe UI", 12),
            bg="#2c3e50",
            fg="#ecf0f1"
        ).pack()

        # Main content
        content = tk.Frame(self.parent, bg="#ecf0f1")
        content.pack(fill="both", expand=True, padx=60, pady=40)

        # Store info section
        info_frame = tk.Frame(content, bg="white", bd=0, relief="flat")
        info_frame.pack(fill="both", expand=True)
        info_frame.config(highlightbackground="#e0e0e0", highlightthickness=1)
        
        # Padding
        inner = tk.Frame(info_frame, bg="white")
        inner.pack(fill="both", expand=True, padx=40, pady=30)
        
        # Welcome message based on role
        user_name = self.current_user.get("username", "User")
        role_text = "Quản trị viên" if self.role == "admin" else "Nhân viên"
        
        tk.Label(
            inner,
            text=f"👋 Chào mừng, {user_name}!",
            font=("Segoe UI", 20, "bold"),
            bg="white",
            fg="#2c3e50"
        ).pack(anchor="w", pady=(0, 5))
        
        tk.Label(
            inner,
            text=f"Vai trò: {role_text}",
            font=("Segoe UI", 11),
            bg="white",
            fg="#7f8c8d"
        ).pack(anchor="w", pady=(0, 30))
        
        # Divider
        tk.Frame(inner, height=1, bg="#e0e0e0").pack(fill="x", pady=20)
        
        # Store information
        tk.Label(
            inner,
            text="📍 Thông Tin Cửa Hàng",
            font=("Segoe UI", 16, "bold"),
            bg="white",
            fg="#2c3e50"
        ).pack(anchor="w", pady=(0, 20))
        
        store_info = [
            ("🏪 Tên cửa hàng:", "Nhà Thuốc ABC"),
            ("📞 Điện thoại:", "0123-456-789"),
            ("📧 Email:", "contact@nhathuocabc.com"),
            ("🌐 Website:", "www.nhathuocabc.com"),
            ("📍 Địa chỉ:", "123 Đường ABC, Phường XYZ, Quận 1, TP.HCM"),
            ("⏰ Giờ mở cửa:", "8:00 - 22:00 (Thứ 2 - Chủ nhật)"),
        ]
        
        for label, value in store_info:
            row = tk.Frame(inner, bg="white")
            row.pack(fill="x", pady=8)
            
            tk.Label(
                row,
                text=label,
                font=("Segoe UI", 11, "bold"),
                bg="white",
                fg="#7f8c8d",
                width=20,
                anchor="w"
            ).pack(side="left")
            
            tk.Label(
                row,
                text=value,
                font=("Segoe UI", 11),
                bg="white",
                fg="#34495e",
                anchor="w"
            ).pack(side="left", fill="x", expand=True)
        
        # Divider
        tk.Frame(inner, height=1, bg="#e0e0e0").pack(fill="x", pady=20)
        
        # Quick stats section
        tk.Label(
            inner,
            text="📊 Thống Kê Nhanh",
            font=("Segoe UI", 16, "bold"),
            bg="white",
            fg="#2c3e50"
        ).pack(anchor="w", pady=(0, 20))
        
        # Stats grid
        stats_frame = tk.Frame(inner, bg="white")
        stats_frame.pack(fill="x")
        
        try:
            from controller.thuoc_controller import ThuocController
            from controller.nhanvien_controller import NhanVienController
            from model.drug_batch_model import DrugBatchModel
            
            thuoc_ctrl = ThuocController()
            nv_ctrl = NhanVienController()
            batch_model = DrugBatchModel()
            
            thuoc_count = len(thuoc_ctrl.lay_tat_ca() or [])
            nv_count = len(nv_ctrl.lay_tat_ca() or [])
            
            # Calculate low stock
            low_stock = 0
            for thuoc in (thuoc_ctrl.lay_tat_ca() or []):
                if int(thuoc[12] or 0) <= 10:
                    low_stock += 1
            
            # Calculate expiring batches (within 90 days)
            expiring_count = thuoc_ctrl.get_expiring_drugs_count(90)
        except Exception:
            thuoc_count = 0
            nv_count = 0
            low_stock = 0
            expiring_count = 0
        
        stats = [
            ("💊", "Tổng số thuốc", f"{thuoc_count} loại", "#3498db"),
            ("👥", "Nhân viên", f"{nv_count} người", "#27ae60"),
            ("⚠️", "Thuốc sắp hết", f"{low_stock} loại", "#e74c3c"),
            ("📅", "Sắp hết hạn", f"{expiring_count} loại", "#f39c12"),
        ]
        
        for idx, (icon, label, value, color) in enumerate(stats):
            stat_card = tk.Frame(stats_frame, bg="#f8f9fa", width=200, height=100, bd=0, relief="flat")
            stat_card.grid(row=0, column=idx, padx=10, sticky="nsew")
            stat_card.pack_propagate(False)
            stat_card.config(highlightbackground=color, highlightthickness=2)
            
            tk.Label(
                stat_card,
                text=icon,
                font=("Segoe UI", 24),
                bg="#f8f9fa"
            ).pack(pady=(10, 5))
            
            tk.Label(
                stat_card,
                text=label,
                font=("Segoe UI", 10),
                bg="#f8f9fa",
                fg="#7f8c8d"
            ).pack()
            
            tk.Label(
                stat_card,
                text=value,
                font=("Segoe UI", 13, "bold"),
                bg="#f8f9fa",
                fg=color
            ).pack(pady=(5, 10))
        
        for c in range(4):
            stats_frame.grid_columnconfigure(c, weight=1)
        
        # Footer note
        tk.Label(
            inner,
            text="💡 Sử dụng menu bên trái để truy cập các chức năng",
            font=("Segoe UI", 10, "italic"),
            bg="white",
            fg="#95a5a6"
        ).pack(pady=(30, 0))

    def build_admin_tiles_old(self):
        # Create a grid layout with 2 rows, tiles are smaller and centered
        outer = tk.Frame(self.parent, bg="#ecf0f1")
        outer.pack(fill="both", expand=True, padx=40, pady=20)

        # Tiles: (Label, icon_key, mainview_callback_name)
        tiles = [
            ("Nhân viên", "employee", "show_employee"),
            ("Nhà cung cấp", "supplier", "show_supplier"),
            ("Loại dược phẩm", "category", "show_category"),
            ("Thuốc", "drug", "show_drug"),
            ("Nhập thuốc", "import", "show_import"),
            ("Thống kê nhập", "stats", "show_stats"),
            ("Thống kê bán", "sales2", "show_sales"),
        ]

        # Grid layout: 4 columns, 2 rows (modern card style)
        cols = 4
        for idx, (label, icon_key, cb_name) in enumerate(tiles):
            row = idx // cols
            col = idx % cols
            
            # Outer container for shadow effect simulation
            container = tk.Frame(outer, bg="#ecf0f1")
            container.grid(row=row, column=col, padx=12, pady=12, sticky="nsew")
            
            # Card frame with modern styling: 150x110
            card = tk.Frame(container, width=150, height=110, bg="white", bd=0, relief="flat")
            card.pack(fill="both", expand=True)
            card.pack_propagate(False)
            
            # Add subtle shadow border
            card.config(highlightbackground="#e0e0e0", highlightthickness=1)

            # Icon and label frame
            content_frame = tk.Frame(card, bg="white")
            content_frame.pack(expand=True)

            # Icon
            icon = None
            if icon_key:
                icon_lg = self.icons.get(icon_key + "_lg")
                if icon_lg:
                    icon = icon_lg
                else:
                    icon = self.icons.get(icon_key)

            if icon:
                icon_label = tk.Label(content_frame, image=icon, bg="white")
                icon_label.pack(pady=(10, 5))
            
            # Label
            text_label = tk.Label(
                content_frame,
                text=label,
                font=("Segoe UI", 10, "bold"),
                bg="white",
                fg="#2c3e50"
            )
            text_label.pack(pady=(0, 10))

            # Modern hover effect with smooth transition and lift
            def create_hover_handlers(card_widget, content_widget, icon_widget, text_widget):
                def on_enter(e):
                    # Lift effect: change to lighter shadow with blue accent
                    card_widget.config(
                        bg="#f8fafb",
                        highlightbackground="#2196F3",
                        highlightthickness=2
                    )
                    content_widget.config(bg="#f8fafb")
                    if icon_widget:
                        icon_widget.config(bg="#f8fafb")
                    text_widget.config(bg="#f8fafb", fg="#2196F3")
                    
                def on_leave(e):
                    # Return to normal
                    card_widget.config(
                        bg="white",
                        highlightbackground="#e0e0e0",
                        highlightthickness=1
                    )
                    content_widget.config(bg="white")
                    if icon_widget:
                        icon_widget.config(bg="white")
                    text_widget.config(bg="white", fg="#2c3e50")
                
                return on_enter, on_leave

            on_enter, on_leave = create_hover_handlers(
                card, content_frame,
                icon_label if icon else None,
                text_label
            )
            
            # Bind hover to all elements
            for widget in [card, content_frame, text_label]:
                widget.bind("<Enter>", on_enter)
                widget.bind("<Leave>", on_leave)
            if icon:
                icon_label.bind("<Enter>", on_enter)
                icon_label.bind("<Leave>", on_leave)
            
            # Click handler
            def on_click(e, handler=self.make_handler(cb_name)):
                handler()
            
            for widget in [card, content_frame, text_label]:
                widget.bind("<Button-1>", on_click)
                widget.config(cursor="hand2")
            if icon:
                icon_label.bind("<Button-1>", on_click)
                icon_label.config(cursor="hand2")

        # Make grid columns expand equally
        for c in range(cols):
            outer.grid_columnconfigure(c, weight=1)
        

    def make_handler(self, cb_name):
        def handler():
            if not cb_name:
                messagebox.showinfo("Thông báo", "Chức năng chưa được cấu hình")
                return
            # call the method on main view if available
            if self.main and hasattr(self.main, cb_name):
                getattr(self.main, cb_name)()
            else:
                # try parent.master.master (in case of extra wrapper)
                mm = getattr(self.parent, "master", None)
                if mm and hasattr(mm, cb_name):
                    getattr(mm, cb_name)()
                else:
                    messagebox.showinfo("Chức năng", f"Đi tới: {cb_name} (chưa triển khai)")
        return handler

