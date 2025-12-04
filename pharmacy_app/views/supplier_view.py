import tkinter as tk
from tkinter import ttk, messagebox
from controller.nhacungcap_controller import NhaCungCapController


class SupplierView:
    def __init__(self, parent, current_user=None):
        self.parent = parent
        self.current_user = current_user or {}
        self.user_role = self.current_user.get("role", "employee")
        self.controller = NhaCungCapController()
        self.search_var = tk.StringVar()
        self._build_ui()
        self._load_data()

    def _build_ui(self):
        top = tk.Frame(self.parent, bg="#ecf0f1")
        top.pack(fill="x", padx=10, pady=10)

        tk.Label(
            top,
            text="Nhà cung cấp",
            font=("Arial", 18, "bold"),
            bg="#ecf0f1",
            fg="#2c3e50",
        ).pack(side="left")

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

        cols = ("id", "ten", "loai", "mo_ta")
        self.tree = ttk.Treeview(tree_frame, columns=cols, show="headings")
        for c, label, w in [
            ("id", "ID", 60),
            ("ten", "Tên NCC", 220),
            ("loai", "Loại NCC", 160),
            ("mo_ta", "Mô tả", 340),
        ]:
            self.tree.heading(c, text=label)
            self.tree.column(c, width=w, anchor="w")
        self.tree.column("id", anchor="center")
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
            rid = r[0]
            ten = r[1]
            loai = r[2] if len(r) > 2 else ""
            mo_ta = r[3] if len(r) > 3 else ""
            if keyword and keyword not in (ten or "").lower():
                continue
            self.tree.insert("", "end", values=(rid, ten, loai, mo_ta))

    def _search(self):
        self._load_data()

    def _get_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Thông báo", "Vui lòng chọn một dòng.")
            return None
        return self.tree.item(sel[0])["values"]  # [id, ten, loai, mo_ta]

    def _open_add(self):
        if self.user_role != "admin":
            messagebox.showwarning(
                "Không có quyền", "Chỉ quản trị viên mới có thể thêm nhà cung cấp!"
            )
            return
        self._open_form()

    def _open_edit(self):
        if self.user_role != "admin":
            messagebox.showwarning(
                "Không có quyền", "Chỉ quản trị viên mới có thể sửa nhà cung cấp!"
            )
            return
        item = self._get_selected()
        if not item:
            return
        self._open_form(item)

    def _open_form(self, item=None):
        win = tk.Toplevel(self.parent)
        title_text = "✏️ Sửa Nhà cung cấp" if item else "➕ Thêm Nhà cung cấp"
        win.title(title_text)
        win.geometry("560x340")
        win.resizable(False, False)

        # Header
        header = tk.Frame(win, bg="#2c3e50", height=60)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(
            header,
            text=title_text,
            font=("Segoe UI", 14, "bold"),
            bg="#2c3e50",
            fg="white",
        ).pack(pady=15)

        # Form container
        form = tk.Frame(win, bg="#ecf0f1")
        form.pack(fill="both", expand=True, padx=18, pady=14)

        def field_row(label_text):
            row = tk.Frame(form, bg="#ecf0f1")
            row.pack(fill="x", pady=8)
            tk.Label(
                row,
                text=label_text,
                font=("Arial", 10, "bold"),
                bg="#ecf0f1",
                fg="#2c3e50",
                width=14,
                anchor="w",
            ).pack(side="left")
            return row

        # Tên NCC
        fr_ten = field_row("Tên NCC")
        ten_var = tk.StringVar(value=item[1] if item else "")
        ttk.Entry(fr_ten, textvariable=ten_var, width=42).pack(
            side="left", fill="x", expand=True
        )

        # Loại NCC - combobox với các lựa chọn gợi ý
        fr_loai = field_row("Loại NCC")
        default_types = ["Nhà sản xuất", "Nhà phân phối", "Đại lý", "Bệnh viện", "Khác"]
        current_type = (item[2] if item and len(item) > 2 else "") or ""
        if current_type and current_type not in default_types:
            default_types = [current_type] + default_types
        loai_var = tk.StringVar(value=current_type)
        cb_loai = ttk.Combobox(
            fr_loai,
            textvariable=loai_var,
            values=default_types,
            state="readonly",
            width=40,
        )
        cb_loai.pack(side="left", fill="x", expand=True)

        # Mô tả
        fr_mota = field_row("Mô tả")
        mota_var = tk.StringVar(value=item[3] if item and len(item) > 3 else "")
        ttk.Entry(fr_mota, textvariable=mota_var, width=42).pack(
            side="left", fill="x", expand=True
        )

        # Buttons
        btns = tk.Frame(win, bg="#ecf0f1")
        btns.pack(fill="x", padx=18, pady=10)

        def save():
            ten = ten_var.get().strip()
            loai = loai_var.get().strip()
            mo_ta = mota_var.get().strip()
            if not ten:
                messagebox.showwarning("Thiếu dữ liệu", "Vui lòng nhập tên NCC.")
                return
            try:
                if item:
                    self.controller.cap_nhat(item[0], ten, loai, mo_ta)
                else:
                    self.controller.them(ten, loai, mo_ta)
                self._load_data()
                win.destroy()
            except Exception as e:
                messagebox.showerror("Lỗi", f"Không thể lưu: {e}")

        def hover(b, normal, over):
            b.bind("<Enter>", lambda e: b.config(bg=over))
            b.bind("<Leave>", lambda e: b.config(bg=normal))

        btn_save = tk.Button(
            btns,
            text="💾 Lưu",
            bg="#27ae60",
            fg="white",
            font=("Arial", 11, "bold"),
            relief="flat",
            padx=22,
            pady=8,
            cursor="hand2",
            command=save,
        )
        btn_save.pack(side="left", padx=5)
        hover(btn_save, "#27ae60", "#229954")

        btn_cancel = tk.Button(
            btns,
            text="❌ Hủy",
            bg="#95a5a6",
            fg="white",
            font=("Arial", 11, "bold"),
            relief="flat",
            padx=22,
            pady=8,
            cursor="hand2",
            command=win.destroy,
        )
        btn_cancel.pack(side="left", padx=5)
        hover(btn_cancel, "#95a5a6", "#7f8c8d")

    def _delete(self):
        if self.user_role != "admin":
            messagebox.showwarning(
                "Không có quyền", "Chỉ quản trị viên mới có thể xóa nhà cung cấp!"
            )
            return
        item = self._get_selected()
        if not item:
            return
        if not messagebox.askyesno("Xác nhận", "Xóa nhà cung cấp đã chọn?"):
            return
        try:
            self.controller.xoa(item[0])
            self._load_data()
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể xóa: {e}")
