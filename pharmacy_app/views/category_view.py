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

        ttk.Label(top, text="Loại dược phẩm", font=("Arial", 18, "bold")).pack(side="left")
        
        # Hiển thị role indicator
        role_text = "(Chỉ xem)" if self.user_role != "admin" else "(Quản lý)"
        ttk.Label(top, text=role_text, font=("Arial", 10), foreground="#7f8c8d").pack(side="left", padx=10)

        right = tk.Frame(top, bg="#ecf0f1")
        right.pack(side="right")

        ttk.Entry(right, textvariable=self.search_var, width=25).pack(side="left", padx=5)
        ttk.Button(right, text="Tìm", command=self._search).pack(side="left", padx=2)
        ttk.Button(right, text="Làm mới", command=self._load_data).pack(side="left", padx=2)
        
        # Nút Thêm/Sửa/Xóa - chỉ hiện với admin
        if self.user_role == "admin":
            ttk.Button(right, text="Thêm", command=self._open_add).pack(side="left", padx=2)
            ttk.Button(right, text="Sửa", command=self._open_edit).pack(side="left", padx=2)
            ttk.Button(right, text="Xóa", command=self._delete).pack(side="left", padx=2)

        cols = ("id", "ten", "mo_ta")
        self.tree = ttk.Treeview(self.parent, columns=cols, show="headings")
        self.tree.heading("id", text="ID")
        self.tree.heading("ten", text="Tên loại")
        self.tree.heading("mo_ta", text="Mô tả")
        self.tree.column("id", width=60, anchor="center")
        self.tree.column("ten", width=220)
        self.tree.column("mo_ta", width=400)
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)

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
            messagebox.showwarning("Không có quyền", "Chỉ quản trị viên mới có thể thêm loại!")
            return
        self._open_form()

    def _open_edit(self):
        if self.user_role != "admin":
            messagebox.showwarning("Không có quyền", "Chỉ quản trị viên mới có thể sửa loại!")
            return
        item = self._get_selected()
        if not item:
            return
        self._open_form(item)

    def _open_form(self, item=None):
        win = tk.Toplevel(self.parent)
        win.title("Loại dược phẩm")
        win.geometry("420x220")
        tk.Label(win, text="Tên loại:").pack(anchor="w", padx=12, pady=(12, 4))
        ten_var = tk.StringVar(value=item[1] if item else "")
        ttk.Entry(win, textvariable=ten_var, width=40).pack(padx=12)

        tk.Label(win, text="Mô tả:").pack(anchor="w", padx=12, pady=(12, 4))
        mota_var = tk.StringVar(value=item[2] if item else "")
        ttk.Entry(win, textvariable=mota_var, width=40).pack(padx=12)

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
            except Exception as e:
                messagebox.showerror("Lỗi", f"Không thể lưu: {e}")

        ttk.Button(win, text="Lưu", command=save).pack(pady=12)

    def _delete(self):
        if self.user_role != "admin":
            messagebox.showwarning("Không có quyền", "Chỉ quản trị viên mới có thể xóa loại!")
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
