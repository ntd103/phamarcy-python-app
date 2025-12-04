"""Sales UI Builder - tách các method build UI ra khỏi SalesView"""

import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import os


class SalesUIBuilder:
    """Helper class để build UI components cho Sales View"""

    @staticmethod
    def create_header(parent, current_user):
        """Create sales header"""
        header = tk.Frame(parent, bg="#27ae60", height=70)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="💰 Bán Hàng & Thanh Toán",
            font=("Segoe UI", 18, "bold"),
            bg="#27ae60",
            fg="white",
        ).pack(side="left", padx=30, pady=20)

        user_name = current_user.get("username", "User")
        tk.Label(
            header,
            text=f"👤 {user_name}",
            font=("Segoe UI", 10),
            bg="#27ae60",
            fg="white",
        ).pack(side="right", padx=30)

        return header

    @staticmethod
    def create_toolbar(parent, icons, main_tabs, util_tabs):
        """Create toolbar with tabs"""
        toolbar = tk.Frame(parent, bg="#ecf0f1", height=60)
        toolbar.pack(fill="x")

        base_dir = os.path.join(
            os.path.dirname(os.path.dirname(__file__)), "assets", "icon"
        )

        # Left side - main tabs
        left_frame = tk.Frame(toolbar, bg="#ecf0f1")
        left_frame.pack(side="left", padx=20, pady=10)

        for text, icon_name, cmd, color in main_tabs:
            try:
                img = Image.open(os.path.join(base_dir, icon_name)).resize((20, 20))
                icons[text] = ImageTk.PhotoImage(img)
            except Exception:
                icons[text] = None

            btn = tk.Button(
                left_frame,
                text=text,
                image=icons[text] if icons[text] else None,
                compound="left",
                bg="white",
                fg="#2c3e50",
                font=("Segoe UI", 10, "bold"),
                relief="flat",
                bd=0,
                padx=15,
                pady=8,
                command=cmd,
                cursor="hand2",
            )
            btn.pack(side="left", padx=5)

            # Hover effect
            btn.bind("<Enter>", lambda e, b=btn, c=color: b.config(bg=c, fg="white"))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg="white", fg="#2c3e50"))

        # Right side - utility buttons
        right_frame = tk.Frame(toolbar, bg="#ecf0f1")
        right_frame.pack(side="right", padx=20, pady=10)

        for emoji, icon_name, cmd, tooltip in util_tabs:
            try:
                img = Image.open(os.path.join(base_dir, icon_name)).resize((18, 18))
                icons[emoji] = ImageTk.PhotoImage(img)
            except Exception:
                icons[emoji] = None

            btn = tk.Button(
                right_frame,
                text=emoji if not icons[emoji] else "",
                image=icons[emoji] if icons[emoji] else None,
                bg="#95a5a6",
                fg="white",
                font=("Segoe UI", 12),
                relief="flat",
                bd=0,
                width=35,
                height=35,
                command=cmd,
                cursor="hand2",
            )
            btn.pack(side="left", padx=3)

            # Hover effect
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg="#7f8c8d"))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg="#95a5a6"))

        return toolbar

    @staticmethod
    def create_product_table(parent, search_var, cat_filter, cat_values, search_cmd):
        """Create product search and table"""
        # Search bar
        top = tk.Frame(parent)
        top.pack(fill="x", pady=(0, 6))
        ttk.Label(top, text="Tìm thuốc:").pack(side="left")
        ttk.Entry(top, textvariable=search_var, width=28).pack(side="left", padx=6)

        ttk.Label(top, text="Loại:").pack(side="left", padx=(10, 2))
        cbo_cat = ttk.Combobox(
            top, textvariable=cat_filter, width=24, state="readonly", values=cat_values
        )
        cbo_cat.pack(side="left")
        cbo_cat.bind("<<ComboboxSelected>>", lambda e: search_cmd())

        ttk.Button(top, text="Tìm", command=search_cmd).pack(side="left", padx=(6, 0))

        # Product table
        cols = ("id", "ten", "gia", "sl")
        prod_wrap = tk.Frame(parent)
        prod_wrap.pack(fill="both", expand=True)

        tree = ttk.Treeview(prod_wrap, columns=cols, show="headings")
        for c, label, w, anchor in [
            ("id", "ID", 40, "center"),
            ("ten", "Tên thuốc", 220, "w"),
            ("gia", "Giá bán", 90, "e"),
            ("sl", "SL tồn", 70, "e"),
        ]:
            tree.heading(c, text=label)
            tree.column(c, width=w, anchor=anchor)

        try:
            tree.tag_configure("low", background="#fff5f5")
        except Exception:
            pass

        tree.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(prod_wrap, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        # Add mouse wheel scrolling
        def _on_mousewheel(event):
            tree.yview_scroll(int(-1 * (event.delta / 120)), "units")

        tree.bind("<MouseWheel>", _on_mousewheel)

        return tree, cbo_cat

    @staticmethod
    def create_cart_table(parent):
        """Create cart table"""
        ttk.Label(parent, text="Giỏ hàng", font=("Arial", 14, "bold")).pack(anchor="w")

        cols = ("id", "ten", "qty", "price", "sum")
        cart_wrap = tk.Frame(parent)
        cart_wrap.pack(fill="both", expand=True)

        tree = ttk.Treeview(cart_wrap, columns=cols, show="headings")
        for c, label, w, anchor in [
            ("id", "ID", 50, "center"),
            ("ten", "Tên", 200, "w"),
            ("qty", "SL", 60, "e"),
            ("price", "Giá", 90, "e"),
            ("sum", "Tạm tính", 110, "e"),
        ]:
            tree.heading(c, text=label)
            tree.column(c, width=w, anchor=anchor)

        tree.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(cart_wrap, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        # Add mouse wheel scrolling
        def _on_mousewheel(event):
            tree.yview_scroll(int(-1 * (event.delta / 120)), "units")

        tree.bind("<MouseWheel>", _on_mousewheel)

        return tree
