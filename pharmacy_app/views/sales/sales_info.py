import tkinter as tk
from tkinter import ttk, messagebox
from controller.thuoc_controller import ThuocController
from controller.loaiduocpham_controller import LoaiDuocPhamController
from controller.nhacungcap_controller import NhaCungCapController
from datetime import datetime
from tkcalendar import DateEntry


class InfoSection:
    def __init__(self, parent, current_user=None):
        self.parent = parent
        self.current_user = current_user or {}
        self.ctrl = ThuocController()
        self.search_var = tk.StringVar()
        self.cat_filter = tk.StringVar()
        self.cat_values = []
        self.cat_map = {}
        self._build_ui()
        self._load_categories()
        self._load_data()

    def _build_ui(self):

        main = tk.Frame(self.parent, bg="#f6f7f9")
        main.pack(fill="both", expand=True, padx=10, pady=10)

        # Header
        header = tk.Frame(main, bg="#3498db", height=40)
        header.pack(fill="x", pady=(0, 2))
        header.pack_propagate(False)
        tk.Label(
            header,
            text="📊 Thông tin thuốc",
            font=("Arial", 14, "bold"),
            bg="#3498db",
            fg="white",
        ).pack(side="left", padx=10, pady=8)

        # Search
        search_card = tk.Frame(main, bg="white", relief="solid", borderwidth=1)
        search_card.pack(fill="x", padx=2, pady=2)

        top = tk.Frame(search_card, bg="white")
        top.pack(fill="x", pady=6, padx=6)
        ttk.Label(top, text="🔍 Tìm:", background="white").pack(side="left")
        ttk.Entry(top, textvariable=self.search_var, width=24).pack(side="left", padx=4)

        ttk.Label(top, text="Loại:", background="white").pack(side="left", padx=(8, 2))
        self.cbo_cat = ttk.Combobox(
            top, textvariable=self.cat_filter, width=20, state="readonly"
        )
        self.cbo_cat.pack(side="left")
        self.cbo_cat.bind("<<ComboboxSelected>>", lambda e: self._load_data())

        tk.Button(
            top,
            text="Tìm",
            command=self._load_data,
            bg="#3498db",
            fg="white",
            relief="flat",
        ).pack(side="left", padx=4)

        # Actions
        btns = tk.Frame(search_card, bg="white")
        btns.pack(fill="x", pady=(0, 6), padx=6)

        if self._is_admin():
            tk.Button(
                btns,
                text="➕ Thêm",
                command=self._open_add,
                bg="#27ae60",
                fg="white",
                relief="flat",
            ).pack(side="left", padx=2)
            tk.Button(
                btns,
                text="✏️ Sửa",
                command=self._open_edit,
                bg="#f39c12",
                fg="white",
                relief="flat",
            ).pack(side="left", padx=2)
            tk.Button(
                btns,
                text="🗑️ Xóa",
                command=self._delete,
                bg="#e74c3c",
                fg="white",
                relief="flat",
            ).pack(side="left", padx=2)

        tk.Button(
            btns,
            text="🔄 Tải lại",
            command=self._load_data,
            bg="#95a5a6",
            fg="white",
            relief="flat",
        ).pack(side="left", padx=2)

        # Data
        data_card = tk.Frame(main, bg="#ecf0f1", relief="solid", borderwidth=1)
        data_card.pack(fill="both", expand=True, padx=2, pady=2)

        wrap = tk.Frame(data_card, bg="white")
        wrap.pack(fill="both", expand=True, padx=4, pady=4)

        cols = ("id", "ten", "loai", "ncc", "gia", "sl", "hsd")
        self.tree = ttk.Treeview(wrap, columns=cols, show="headings")
        for c, label, w, a in [
            ("id", "ID", 60, "center"),
            ("ten", "Tên", 220, "w"),
            ("loai", "Loại", 150, "w"),
            ("ncc", "NCC", 160, "w"),
            ("gia", "Giá", 100, "e"),
            ("sl", "SL", 80, "e"),
            ("hsd", "HSD", 120, "w"),
        ]:
            self.tree.heading(c, text=label)
            self.tree.column(c, width=w, anchor=a)

        self.tree.tag_configure("expired", background="#ffecec")
        self.tree.tag_configure("exp_soon", background="#fff7e6")

        self.tree.pack(side="left", fill="both", expand=True)
        scroll = ttk.Scrollbar(wrap, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")

        # Add mouse wheel scrolling
        def _on_mousewheel(event):
            self.tree.yview_scroll(int(-1 * (event.delta / 120)), "units")

        self.tree.bind("<MouseWheel>", _on_mousewheel)

    def _is_admin(self):
        return self.current_user.get("role", "").lower() == "admin"

    def _load_categories(self):
        cats = LoaiDuocPhamController().lay_tat_ca() or []
        vals = [f"{c[0]} - {c[1]}" for c in cats]
        self.cat_values = ["Tất cả"] + vals
        self.cat_map = {v: int(v.split(" - ")[0]) for v in vals}
        self.cat_map["Tất cả"] = None
        self.cbo_cat["values"] = self.cat_values
        self.cat_filter.set("Tất cả")

    def _load_data(self):
        for i in self.tree.get_children():
            self.tree.delete(i)

        kw = self.search_var.get().strip().lower()
        sel = self.cat_filter.get()
        cat_id = self.cat_map.get(sel)

        rows = self.ctrl.lay_tat_ca() or []
        # Maps for display
        cats = {c[0]: c[1] for c in LoaiDuocPhamController().lay_tat_ca() or []}
        sups = {s[0]: s[1] for s in NhaCungCapController().lay_tat_ca() or []}

        for r in rows:
            if kw and kw not in (r["ten_thuoc"] or "").lower():
                continue
            if cat_id and r["loai_duoc_pham_id"] != cat_id:
                continue

            # Check expiry
            hsd = r.get("han_su_dung")  # Default HSD
            tag = ()
            if hsd:
                try:
                    d = datetime.strptime(str(hsd)[:10], "%Y-%m-%d").date()
                    today = datetime.today().date()
                    if d < today:
                        tag = ("expired",)
                    elif (d - today).days <= 30:
                        tag = ("exp_soon",)
                except:
                    pass

            self.tree.insert(
                "",
                "end",
                values=(
                    r["id"],
                    r["ten_thuoc"],
                    cats.get(r["loai_duoc_pham_id"], ""),
                    sups.get(r["nha_cung_cap_id"], ""),
                    f"{float(r['gia_ban'] or 0):,.0f}",
                    int(r["so_luong"] or 0),
                    hsd,
                ),
                tags=tag,
            )

    def _get_sel_id(self):
        sel = self.tree.selection()
        if not sel:
            return None
        return self.tree.item(sel[0])["values"][0]

    def _open_add(self):
        if not self._is_admin():
            messagebox.showwarning(
                "Không có quyền", "Chỉ quản trị viên mới có thể thêm thuốc!"
            )
            return
        self._open_form()

    def _open_edit(self):
        if not self._is_admin():
            messagebox.showwarning(
                "Không có quyền", "Chỉ quản trị viên mới có thể sửa thuốc!"
            )
            return
        did = self._get_sel_id()
        if not did:
            messagebox.showinfo("Thông báo", "Vui lòng chọn thuốc để sửa.")
            return

        rows = self.ctrl.lay_tat_ca() or []
        record = None
        for r in rows:
            if r["id"] == did:
                record = r
                break
        if not record:
            messagebox.showerror("Lỗi", "Không tìm thấy bản ghi.")
            return
        self._open_form(record)

    def _delete(self):
        if not self._is_admin():
            messagebox.showwarning(
                "Không có quyền", "Chỉ quản trị viên mới có thể xóa thuốc!"
            )
            return
        did = self._get_sel_id()
        if not did:
            messagebox.showinfo("Thông báo", "Vui lòng chọn thuốc để xóa.")
            return
        if messagebox.askyesno("Xác nhận", "Xóa thuốc này?"):
            try:
                self.ctrl.xoa(did)
                self._load_data()
                messagebox.showinfo("Thành công", "Đã xóa thuốc.")
            except Exception as e:
                messagebox.showerror("Lỗi", f"Không thể xóa: {e}")

    def _open_form(self, record=None):
        win = tk.Toplevel(self.parent)
        win.title("Thông tin thuốc")
        win.geometry("700x620")

        # Load refs for comboboxes
        cats = LoaiDuocPhamController().lay_tat_ca() or []
        sups = NhaCungCapController().lay_tat_ca() or []
        cat_names = [c[1] for c in cats]
        sup_names = [s[1] for s in sups]
        cat_map = {c[1]: c[0] for c in cats}
        sup_map = {s[1]: s[0] for s in sups}

        # Helper to get name from ID
        def get_name(mapping, target_id):
            for name, mid in mapping.items():
                if mid == target_id:
                    return name
            return ""

        fields = [
            ("Tên thuốc", tk.StringVar(value=record["ten_thuoc"] if record else "")),
            (
                "Loại",
                tk.StringVar(
                    value=(
                        get_name(cat_map, record["loai_duoc_pham_id"]) if record else ""
                    )
                ),
            ),
            (
                "Nhà cung cấp",
                tk.StringVar(
                    value=get_name(sup_map, record["nha_cung_cap_id"]) if record else ""
                ),
            ),
            ("Hàm lượng", tk.StringVar(value=record["ham_luong"] if record else "")),
            (
                "Quy cách đóng gói",
                tk.StringVar(value=record["quy_cach_dong_goi"] if record else ""),
            ),
            (
                "Hãng sản xuất",
                tk.StringVar(value=record["hang_san_xuat"] if record else ""),
            ),
            (
                "Giá quy đổi",
                tk.StringVar(value=str(record["gia_quy_doi"]) if record else ""),
            ),
            ("Giá bán", tk.StringVar(value=str(record["gia_ban"]) if record else "")),
            ("Đơn vị bán", tk.StringVar(value=record["don_vi_ban"] if record else "")),
            (
                "Số lượng theo đơn vị",
                tk.StringVar(
                    value=str(record["so_luong_theo_don_vi"]) if record else ""
                ),
            ),
            (
                "Đơn vị cơ bản",
                tk.StringVar(value=record["don_vi_co_ban"] if record else ""),
            ),
            (
                "Số lượng tồn",
                tk.StringVar(value=str(record["so_luong"]) if record else ""),
            ),
            (
                "Hạn sử dụng",
                tk.StringVar(value=record.get("han_su_dung", "") if record else ""),
            ),
            (
                "Giá bán theo đơn vị",
                tk.StringVar(
                    value=str(record["gia_ban_theo_don_vi"]) if record else ""
                ),
            ),
            ("Mô tả", tk.StringVar(value=record["mo_ta"] if record else "")),
        ]

        frame = tk.Frame(win)
        frame.pack(fill="both", expand=True, padx=14, pady=10)

        widgets = {}
        for i, (label, var) in enumerate(fields):
            row = tk.Frame(frame)
            row.grid(row=i, column=0, sticky="ew", pady=4)
            tk.Label(row, text=label + ": ", width=22, anchor="w").pack(side="left")

            if label == "Loại":
                cb = ttk.Combobox(
                    row, textvariable=var, values=cat_names, state="readonly", width=35
                )
                cb.pack(side="left", fill="x", expand=True)
                widgets[label] = cb
            elif label == "Nhà cung cấp":
                cb = ttk.Combobox(
                    row, textvariable=var, values=sup_names, state="readonly", width=35
                )
                cb.pack(side="left", fill="x", expand=True)
                widgets[label] = cb
            elif label == "Hạn sử dụng":
                de = DateEntry(
                    row, textvariable=var, date_pattern="yyyy-mm-dd", width=32
                )
                de.pack(side="left", fill="x", expand=True)
                widgets[label] = de
            else:
                ent = ttk.Entry(row, textvariable=var, width=38)
                ent.pack(side="left", fill="x", expand=True)
                widgets[label] = ent

        def to_int(s, default=0):
            try:
                return int(float(s))
            except:
                return default

        def to_float(s, default=0.0):
            try:
                return float(s)
            except:
                return default

        def save():
            data = {label: var.get().strip() for label, var in fields}
            ten = data["Tên thuốc"]
            loai_id = cat_map.get(data["Loại"])
            ncc_id = sup_map.get(data["Nhà cung cấp"])

            if not ten or not loai_id or not ncc_id:
                messagebox.showwarning(
                    "Thiếu dữ liệu", "Vui lòng nhập Tên thuốc, Loại và Nhà cung cấp."
                )
                return

            # Validate numbers
            try:
                gia_qd = float(data["Giá quy đổi"] or 0)
                gia_ban = float(data["Giá bán"] or 0)
                sl_dv = int(float(data["Số lượng theo đơn vị"] or 0))
                sl_ton = int(float(data["Số lượng tồn"] or 0))
                gia_ban_dv = float(data["Giá bán theo đơn vị"] or 0)

                if (
                    gia_qd < 0
                    or gia_ban < 0
                    or sl_dv < 0
                    or sl_ton < 0
                    or gia_ban_dv < 0
                ):
                    messagebox.showwarning(
                        "Lỗi định dạng", "Giá và số lượng không được âm."
                    )
                    return
            except ValueError:
                messagebox.showwarning(
                    "Lỗi định dạng", "Vui lòng nhập số hợp lệ cho Giá và Số lượng."
                )
                return

            values = (
                ten,
                loai_id,
                ncc_id,
                data["Hàm lượng"],
                data["Quy cách đóng gói"],
                data["Hãng sản xuất"],
                gia_qd,
                gia_ban,
                data["Đơn vị bán"],
                sl_dv,
                data["Đơn vị cơ bản"],
                sl_ton,
                data["Hạn sử dụng"],
                gia_ban_dv,
                data["Mô tả"],
            )

            try:
                if record:
                    self.ctrl.cap_nhat(record["id"], *values)
                else:
                    self.ctrl.them(*values)
                self._load_data()
                win.destroy()
                messagebox.showinfo("Thành công", "Đã lưu thông tin thuốc.")
            except Exception as e:
                messagebox.showerror("Lỗi", f"Không thể lưu: {e}")

        ttk.Button(win, text="Lưu", command=save).pack(pady=10)
