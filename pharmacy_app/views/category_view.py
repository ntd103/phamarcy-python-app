import tkinter as tk
from tkinter import ttk, messagebox
from controller.loaiduocpham_controller import LoaiDuocPhamController


class CategoryView:
    def __init__(self, parent, current_user=None):
        self.parent = parent
        self.current_user = current_user or {}
        self.user_role = self.current_user.get("role", "employee")
        self.controller = LoaiDuocPhamController()
        self.search_var = tk.StringVar()
        self._build_ui()
        self._load_data()

    def _build_ui(self):
        top = tk.Frame(self.parent, bg="#ecf0f1")
        top.pack(fill="x", padx=10, pady=10)

        tk.Label(
            top,
            text="Loại dược phẩm",
            font=("Arial", 18, "bold"),
            bg="#ecf0f1",
            fg="#2c3e50",
        ).pack(side="left")

        # Hiển thị role indicator
        role_text = "(Chỉ xem)" if self.user_role != "admin" else "(Quản lý)"
        tk.Label(
            top, text=role_text, font=("Arial", 10), fg="#7f8c8d", bg="#ecf0f1"
        ).pack(side="left", padx=10)

        right = tk.Frame(top, bg="#ecf0f1")
        right.pack(side="right")

        ttk.Entry(right, textvariable=self.search_var, width=25).pack(
            side="left", padx=5
        )
        ttk.Button(right, text="Tìm", command=self._search).pack(side="left", padx=2)
        ttk.Button(right, text="Làm mới", command=self._load_data).pack(
            side="left", padx=2
        )

        # Nút Thêm/Sửa/Xóa - chỉ hiện với admin
        if self.user_role == "admin":
            ttk.Button(right, text="Thêm", command=self._open_add).pack(
                side="left", padx=2
            )
            ttk.Button(right, text="Sửa", command=self._open_edit).pack(
                side="left", padx=2
            )
            ttk.Button(right, text="Xóa", command=self._delete).pack(
                side="left", padx=2
            )

        # Table with scrollbar
        tree_frame = tk.Frame(self.parent)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=10)

        cols = ("id", "ten", "mo_ta")
        self.tree = ttk.Treeview(tree_frame, columns=cols, show="headings")
        self.tree.heading("id", text="ID")
        self.tree.heading("ten", text="Tên loại")
        self.tree.heading("mo_ta", text="Mô tả")
        self.tree.column("id", width=60, anchor="center")
        self.tree.column("ten", width=220)
        self.tree.column("mo_ta", width=400)
        self.tree.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(
            tree_frame, orient="vertical", command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

    def _load_data(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        rows = self.controller.lay_tat_ca() or []
        keyword = self.search_var.get().strip().lower()
        for r in rows:
            rid, ten, mo_ta = r[0], r[1], r[2] if len(r) > 2 else ""
            if keyword and keyword not in (ten or "").lower():
                continue
            self.tree.insert("", "end", values=(rid, ten, mo_ta))

    def _search(self):
        self._load_data()

    def _get_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Thông báo", "Vui lòng chọn một dòng.")
            return None
        return self.tree.item(sel[0])["values"]

    def _open_add(self):
        if self.user_role != "admin":
            messagebox.showwarning(
                "Không có quyền", "Chỉ quản trị viên mới có thể thêm loại!"
            )
            return
        self._open_form()

    def _open_edit(self):
        if self.user_role != "admin":
            messagebox.showwarning(
                "Không có quyền", "Chỉ quản trị viên mới có thể sửa loại!"
            )
            return
        item = self._get_selected()
        if not item:
            return
        self._open_form(item)

    def _open_form(self, item=None):
        win = tk.Toplevel(self.parent)
        win.title("Loại dược phẩm")
        win.geometry("450x300")
        win.resizable(False, False)
        win.configure(bg="#ecf0f1")

        # Header
        header_bg = "#2c3e50"
        header_fg = "white"
        header = tk.Frame(win, bg=header_bg)
        header.pack(fill="x")
        lbl_title = "✏️ Cập nhật loại thuốc" if item else "➕ Thêm loại thuốc mới"
        tk.Label(
            header,
            text=lbl_title,
            font=("Segoe UI", 14, "bold"),
            bg=header_bg,
            fg=header_fg,
        ).pack(pady=15)

        # Content
        content = tk.Frame(win, bg="#ecf0f1")
        content.pack(fill="both", expand=True, padx=25, pady=20)

        # Tên loại
        tk.Label(
            content,
            text="Tên loại:",
            font=("Arial", 10, "bold"),
            bg="#ecf0f1",
            fg="#2c3e50",
        ).pack(anchor="w", pady=(0, 5))
        ten_var = tk.StringVar(value=item[1] if item else "")
        e_ten = ttk.Entry(content, textvariable=ten_var, font=("Arial", 10))
        e_ten.pack(fill="x", pady=(0, 15), ipady=3)

        # Mô tả
        tk.Label(
            content,
            text="Mô tả:",
            font=("Arial", 10, "bold"),
            bg="#ecf0f1",
            fg="#2c3e50",
        ).pack(anchor="w", pady=(0, 5))
        mota_var = tk.StringVar(value=item[2] if item else "")
        e_mota = ttk.Entry(content, textvariable=mota_var, font=("Arial", 10))
        e_mota.pack(fill="x", pady=(0, 15), ipady=3)

        def save():
            ten = ten_var.get().strip()
            mo_ta = mota_var.get().strip()
            if not ten:
                messagebox.showwarning("Thiếu dữ liệu", "Vui lòng nhập tên loại.")
                return
            try:
                if item:
                    self.controller.cap_nhat(item[0], ten, mo_ta)
                else:
                    self.controller.them(ten, mo_ta)
                self._load_data()
                win.destroy()
                messagebox.showinfo("Thành công", "Đã lưu thông tin loại dược phẩm.")
            except Exception as e:
                messagebox.showerror("Lỗi", f"Không thể lưu: {e}")

        # Buttons
        btn_frame = tk.Frame(win, bg="#ecf0f1")
        btn_frame.pack(fill="x", padx=25, pady=(0, 25))

        btn_save = tk.Button(
            btn_frame,
            text="💾 Lưu lại",
            command=save,
            bg="#27ae60",
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            padx=20,
            pady=8,
            cursor="hand2",
        )
        btn_save.pack(side="right")

        btn_cancel = tk.Button(
            btn_frame,
            text="❌ Hủy bỏ",
            command=win.destroy,
            bg="#95a5a6",
            fg="white",
            font=("Arial", 10),
            relief="flat",
            padx=15,
            pady=8,
            cursor="hand2",
        )
        btn_cancel.pack(side="right", padx=10)

        # Focus name field
        e_ten.focus()

    def _delete(self):
        if self.user_role != "admin":
            messagebox.showwarning(
                "Không có quyền", "Chỉ quản trị viên mới có thể xóa loại!"
            )
            return
        item = self._get_selected()
        if not item:
            return
        if not messagebox.askyesno("Xác nhận", "Xóa loại đã chọn?"):
            return
        try:
            self.controller.xoa(item[0])
            self._load_data()
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể xóa: {e}")
