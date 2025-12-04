import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from controller.thuoc_controller import ThuocController
from controller.loaiduocpham_controller import LoaiDuocPhamController
from controller.nhacungcap_controller import NhaCungCapController


class DrugView:
    def __init__(self, parent, current_user=None):
        self.parent = parent
        self.current_user = current_user or {}
        self.user_role = self.current_user.get("role", "employee")
        self.controller = ThuocController()
        self.cat_ctrl = LoaiDuocPhamController()
        self.sup_ctrl = NhaCungCapController()
        self.search_var = tk.StringVar()
        self._load_refs()
        self._build_ui()
        self._load_data()

    def _load_refs(self):
        cats = self.cat_ctrl.lay_tat_ca() or []
        sups = self.sup_ctrl.lay_tat_ca() or []
        self.cat_id_to_name = {c[0]: c[1] for c in cats}
        self.cat_name_to_id = {c[1]: c[0] for c in cats}
        self.sup_id_to_name = {s[0]: s[1] for s in sups}
        self.sup_name_to_id = {s[1]: s[0] for s in sups}
        self.cat_names = list(self.cat_name_to_id.keys())
        self.sup_names = list(self.sup_name_to_id.keys())

    def _build_ui(self):
        top = tk.Frame(self.parent, bg="#ecf0f1")
        top.pack(fill="x", padx=10, pady=10)

        tk.Label(
            top, text="Thuốc", font=("Arial", 18, "bold"), bg="#ecf0f1", fg="#2c3e50"
        ).pack(side="left")

        # Hiển thị role indicator
        role_text = "(Chỉ xem)" if self.user_role != "admin" else "(Quản lý)"
        tk.Label(
            top, text=role_text, font=("Arial", 10), fg="#7f8c8d", bg="#ecf0f1"
        ).pack(side="left", padx=10)

        right = tk.Frame(top, bg="#ecf0f1")
        right.pack(side="right")

        ttk.Entry(right, textvariable=self.search_var, width=28).pack(
            side="left", padx=5
        )
        ttk.Button(right, text="Tìm", command=self._search).pack(side="left", padx=2)
        ttk.Button(right, text="Làm mới", command=self._reload_all).pack(
            side="left", padx=2
        )
        ttk.Button(right, text="⚠️ Sắp hết hạn", command=self._show_expiring).pack(
            side="left", padx=2
        )

        # Nút Thêm/Sửa/Xóa - chỉ hiện với admin
        if self.user_role == "admin":
            ttk.Button(right, text="Thêm", command=self._open_add).pack(
                side="left", padx=2
            )
            ttk.Button(
                right, text="🗑️ Xóa lô hết hạn", command=self._delete_expired_batches
            ).pack(side="left", padx=2)
            ttk.Button(right, text="Sửa", command=self._open_edit).pack(
                side="left", padx=2
            )
            ttk.Button(right, text="Xóa", command=self._delete).pack(
                side="left", padx=2
            )

        # Table with scrollbar
        tree_frame = tk.Frame(self.parent)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=10)

        cols = ("id", "ten", "loai", "ncc", "gia_ban", "so_luong", "han_sd")
        self.tree = ttk.Treeview(tree_frame, columns=cols, show="headings")
        headers = {
            "id": ("ID", 60),
            "ten": ("Tên thuốc", 220),
            "loai": ("Loại", 140),
            "ncc": ("Nhà cung cấp", 180),
            "gia_ban": ("Giá bán", 110),
            "so_luong": ("SL tồn", 90),
            "han_sd": ("Hạn SD", 120),
        }
        for c, (label, w) in headers.items():
            self.tree.heading(c, text=label)
            self.tree.column(c, width=w, anchor="w")
        self.tree.column("id", anchor="center")
        self.tree.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(
            tree_frame, orient="vertical", command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

    def _reload_all(self):
        self._load_refs()
        self._load_data()

    def _load_data(self):
        from datetime import datetime

        for i in self.tree.get_children():
            self.tree.delete(i)
        rows = self.controller.lay_tat_ca() or []
        keyword = self.search_var.get().strip().lower()

        for r in rows:
            # r is now a dict
            rid = r["id"]
            ten = r["ten_thuoc"]
            loai_name = self.cat_id_to_name.get(r["loai_duoc_pham_id"], "")
            ncc_name = self.sup_id_to_name.get(r["nha_cung_cap_id"], "")
            gia_ban = int(float(r["gia_ban"] or 0))
            so_luong = r["so_luong"]

            # Lấy hạn sử dụng sớm nhất từ Controller (đã có trong dict hoặc gọi lại)
            # Controller logic already updates 'han_su_dung' in the dict if needed
            han_sd = r.get("han_su_dung") or ""

            if keyword and keyword not in (ten or "").lower():
                continue

            # Lấy số lượng hết hạn
            expired_qty = r.get("expired_qty", 0)

            display_qty = f"{so_luong}"
            if expired_qty > 0:
                display_qty = f"{so_luong} (+{expired_qty} hết hạn)"

            # Xử lý hiển thị hạn sử dụng và màu sắc
            tags = ()
            if so_luong == 0 and expired_qty > 0:
                tags = ("expired",)

            if han_sd:
                try:
                    exp_date = datetime.strptime(han_sd, "%Y-%m-%d")
                    days_left = (exp_date - datetime.now()).days
                    if days_left < 0:
                        tags = ("expired",)
                    elif days_left <= 30:
                        tags = ("critical",)
                    elif days_left <= 60:
                        tags = ("warning",)
                except:
                    pass

            self.tree.insert(
                "",
                "end",
                values=(
                    rid,
                    ten,
                    loai_name,
                    ncc_name,
                    gia_ban,
                    display_qty,
                    han_sd or "HẾT HẠN",
                ),
                tags=tags,
            )

        # conn.close() - Removed as no connection is opened here

        # Cấu hình màu
        self.tree.tag_configure("expired", background="#ffcccc", foreground="#c0392b")
        self.tree.tag_configure("critical", background="#ffdddd")
        self.tree.tag_configure("warning", background="#fff9e6")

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
                "Không có quyền", "Chỉ quản trị viên mới có thể thêm thuốc!"
            )
            return
        self._open_form()

    def _open_edit(self):
        if self.user_role != "admin":
            messagebox.showwarning(
                "Không có quyền", "Chỉ quản trị viên mới có thể sửa thuốc!"
            )
            return
        item = self._get_selected()
        if not item:
            return
        rid = item[0]
        rows = self.controller.lay_tat_ca() or []
        record = None
        for r in rows:
            if r["id"] == rid:
                record = r
                break
        if not record:
            messagebox.showerror("Lỗi", "Không tìm thấy bản ghi.")
            return
        self._open_form(record)

    def _open_form(self, record=None):
        win = tk.Toplevel(self.parent)
        win.title("Thuốc")
        win.geometry("800x650")
        win.resizable(False, False)
        win.configure(bg="#ecf0f1")

        # Header
        header = tk.Frame(win, bg="#2c3e50", height=60)
        header.pack(fill="x")
        header.pack_propagate(False)
        title_text = "✏️ Cập nhật thuốc" if record else "➕ Thêm thuốc mới"
        tk.Label(
            header,
            text=title_text,
            font=("Segoe UI", 14, "bold"),
            bg="#2c3e50",
            fg="white",
        ).pack(pady=15)

        # Main Scrollable Frame (in case screen is small)
        container = tk.Frame(win, bg="#ecf0f1")
        container.pack(fill="both", expand=True, padx=20, pady=15)

        # Use a canvas for scrolling if needed, but 650px height usually fits.
        # For simplicity and aesthetics, let's use a 2-column grid in a standard frame.

        fields_config = [
            ("Tên thuốc", "text", record["ten_thuoc"] if record else ""),
            (
                "Loại",
                "combo",
                (
                    self.cat_id_to_name.get(record["loai_duoc_pham_id"], "")
                    if record
                    else ""
                ),
                self.cat_names,
            ),
            (
                "Nhà cung cấp",
                "combo",
                (
                    self.sup_id_to_name.get(record["nha_cung_cap_id"], "")
                    if record
                    else ""
                ),
                self.sup_names,
            ),
            ("Hàm lượng", "text", record["ham_luong"] if record else ""),
            ("Quy cách", "text", record["quy_cach_dong_goi"] if record else ""),
            ("Hãng SX", "text", record["hang_san_xuat"] if record else ""),
            ("Giá quy đổi", "number", str(record["gia_quy_doi"]) if record else ""),
            ("Giá bán", "number", str(record["gia_ban"]) if record else ""),
            ("Đơn vị bán", "text", record["don_vi_ban"] if record else ""),
            (
                "SL theo ĐV",
                "number",
                str(record["so_luong_theo_don_vi"]) if record else "",
            ),
            ("Đơn vị CB", "text", record["don_vi_co_ban"] if record else ""),
            ("Số lượng tồn", "number", str(record["so_luong"]) if record else ""),
            ("Hạn sử dụng", "date", record.get("han_su_dung", "") if record else ""),
            (
                "Giá bán theo ĐV",
                "number",
                str(record["gia_ban_theo_don_vi"]) if record else "",
            ),
            ("Mô tả", "text", record["mo_ta"] if record else ""),
        ]

        vars_dict = {}
        widgets = {}

        # Create 2 columns
        left_frame = tk.Frame(container, bg="#ecf0f1")
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        right_frame = tk.Frame(container, bg="#ecf0f1")
        right_frame.pack(side="right", fill="both", expand=True, padx=(10, 0))

        for i, (label, ftype, val, *extras) in enumerate(fields_config):
            parent = left_frame if i < 8 else right_frame

            fr = tk.Frame(parent, bg="#ecf0f1")
            fr.pack(fill="x", pady=5)

            tk.Label(
                fr,
                text=label + ":",
                font=("Arial", 9, "bold"),
                bg="#ecf0f1",
                fg="#2c3e50",
                width=15,
                anchor="w",
            ).pack(side="left")

            var = tk.StringVar(value=val)
            vars_dict[label] = var

            if ftype == "combo":
                cb = ttk.Combobox(
                    fr,
                    textvariable=var,
                    values=extras[0],
                    state="readonly",
                    font=("Arial", 10),
                )
                cb.pack(side="left", fill="x", expand=True)
                widgets[label] = cb
            elif ftype == "date":
                try:
                    de = DateEntry(
                        fr,
                        textvariable=var,
                        date_pattern="yyyy-mm-dd",
                        font=("Arial", 10),
                        width=18,
                    )
                    de.pack(side="left", fill="x", expand=True)
                    widgets[label] = de
                except Exception:
                    ent = ttk.Entry(fr, textvariable=var, font=("Arial", 10))
                    ent.pack(side="left", fill="x", expand=True)
                    widgets[label] = ent
            else:
                ent = ttk.Entry(fr, textvariable=var, font=("Arial", 10))
                ent.pack(side="left", fill="x", expand=True)
                widgets[label] = ent

        def gather():
            # Map back to original keys expected by logic
            # Original keys: "Tên thuốc", "Loại", "Nhà cung cấp", "Hàm lượng", "Quy cách đóng gói", "Hãng sản xuất", ...
            # My keys: "Tên thuốc", "Loại", "Nhà cung cấp", "Hàm lượng", "Quy cách", "Hãng SX", ...
            # Need to map carefully or just use the same keys.
            # Let's map manually to be safe.

            ten = vars_dict["Tên thuốc"].get().strip()
            loai_name = vars_dict["Loại"].get()
            ncc_name = vars_dict["Nhà cung cấp"].get()

            loai_id = self.cat_name_to_id.get(loai_name)
            ncc_id = self.sup_name_to_id.get(ncc_name)

            if not ten or not loai_id or not ncc_id:
                messagebox.showwarning(
                    "Thiếu dữ liệu", "Vui lòng nhập Tên thuốc, Loại và Nhà cung cấp."
                )
                return None

            try:
                gia_quy_doi = float(vars_dict["Giá quy đổi"].get() or 0)
                gia_ban = float(vars_dict["Giá bán"].get() or 0)
                so_luong_dv = int(float(vars_dict["SL theo ĐV"].get() or 0))
                so_luong = int(float(vars_dict["Số lượng tồn"].get() or 0))
                gia_ban_dv = float(vars_dict["Giá bán theo ĐV"].get() or 0)

                if (
                    gia_quy_doi < 0
                    or gia_ban < 0
                    or so_luong_dv < 0
                    or so_luong < 0
                    or gia_ban_dv < 0
                ):
                    messagebox.showwarning(
                        "Lỗi định dạng", "Giá và số lượng không được âm."
                    )
                    return None
            except ValueError:
                messagebox.showwarning("Lỗi định dạng", "Vui lòng nhập số hợp lệ.")
                return None

            return (
                ten,
                loai_id,
                ncc_id,
                vars_dict["Hàm lượng"].get(),
                vars_dict["Quy cách"].get(),
                vars_dict["Hãng SX"].get(),
                gia_quy_doi,
                gia_ban,
                vars_dict["Đơn vị bán"].get(),
                so_luong_dv,
                vars_dict["Đơn vị CB"].get(),
                so_luong,
                vars_dict["Hạn sử dụng"].get(),
                gia_ban_dv,
                vars_dict["Mô tả"].get(),
            )

        def save():
            values = gather()
            if values is None:
                return
            try:
                if record:
                    self.controller.cap_nhat(record["id"], *values)
                else:
                    self.controller.them(*values)
                self._reload_all()
                win.destroy()
                messagebox.showinfo("Thành công", "Đã lưu thông tin thuốc.")
            except Exception as e:
                messagebox.showerror("Lỗi", f"Không thể lưu: {e}")

        # Buttons
        btns = tk.Frame(win, bg="#ecf0f1")
        btns.pack(fill="x", padx=20, pady=15)

        # Helper for styled button since DrugView doesn't inherit BaseView
        def create_btn(parent, text, cmd, bg, hover_bg):
            btn = tk.Button(
                parent,
                text=text,
                command=cmd,
                bg=bg,
                fg="white",
                font=("Arial", 10, "bold"),
                relief="flat",
                padx=20,
                pady=8,
                cursor="hand2",
            )
            btn.bind("<Enter>", lambda e: btn.config(background=hover_bg))
            btn.bind("<Leave>", lambda e: btn.config(background=bg))
            return btn

        btn_save = create_btn(btns, "💾 Lưu", save, "#27ae60", "#229954")
        btn_save.pack(side="right", padx=5)

        btn_cancel = create_btn(btns, "❌ Hủy", win.destroy, "#95a5a6", "#7f8c8d")
        btn_cancel.pack(side="right", padx=5)

    def _delete_expired_batches(self):
        """Xóa tất cả lô hết hạn"""

        if self.user_role != "admin":
            messagebox.showwarning(
                "Không có quyền", "Chỉ quản trị viên mới có thể xóa lô hết hạn!"
            )
            return

        try:
            # Check logic moved to controller/model to avoid double query if possible,
            # but controller returns count and total_qty AFTER deletion?
            # Wait, ThuocController.delete_expired_batches calls DrugBatchModel.xoa_lo_het_han
            # which does the check and delete.
            # However, the UI asks for confirmation with counts FIRST.
            # So I should probably split the check and delete or just trust the user confirmation without exact numbers first?
            # Or better, let's just ask "Are you sure?" and then report result.
            # Or if I want to keep the exact behavior, I need a method to get expired stats first.
            # For now, let's simplify to ask confirmation then delete and report.

            if not messagebox.askyesno(
                "⚠️ Xác nhận xóa",
                "Bạn có chắc muốn XÓA VĨNH VIỄN tất cả các lô thuốc đã hết hạn?\n\n"
                "⚠️ Hành động này KHÔNG THỂ HOÀN TÁC!",
            ):
                return

            count, total_qty = self.controller.delete_expired_batches()

            if count == 0:
                messagebox.showinfo("Thông báo", "Không có lô hết hạn nào để xóa!")
            else:
                messagebox.showinfo(
                    "Thành công",
                    f"Đã xóa {count} lô hết hạn (Tổng: {total_qty or 0} đơn vị)!\n\n"
                    "Tồn kho đã được cập nhật.",
                )
                self._reload_all()

        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể xóa lô hết hạn: {e}")

    def _show_expiring(self):
        """Hiển thị danh sách thuốc có lô sắp hết hạn (90 ngày)"""
        from datetime import datetime

        win = tk.Toplevel(self.parent)
        win.title("⚠️ Thuốc Sắp Hết Hạn")
        win.geometry("900x600")

        tk.Label(
            win,
            text="Thuốc có lô sắp hết hạn (trong 90 ngày)",
            font=("Arial", 14, "bold"),
        ).pack(pady=10)

        # Treeview
        frame = tk.Frame(win)
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        cols = ("ten_thuoc", "ma_lo", "sl", "han_sd", "con_lai")
        tree = ttk.Treeview(frame, columns=cols, show="headings", height=20)

        tree.heading("ten_thuoc", text="Tên thuốc")
        tree.heading("ma_lo", text="Mã lô")
        tree.heading("sl", text="SL")
        tree.heading("han_sd", text="Hạn sử dụng")
        tree.heading("con_lai", text="Còn lại (ngày)")

        tree.column("ten_thuoc", width=300)
        tree.column("ma_lo", width=200)
        tree.column("sl", width=80, anchor="center")
        tree.column("han_sd", width=120, anchor="center")
        tree.column("con_lai", width=120, anchor="center")

        tree.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        scrollbar.pack(side="right", fill="y")
        tree.configure(yscrollcommand=scrollbar.set)

        # Add mouse wheel scrolling
        def _on_mousewheel(event):
            tree.yview_scroll(int(-1 * (event.delta / 120)), "units")

        tree.bind("<MouseWheel>", _on_mousewheel)

        # Load data
        try:
            rows = self.controller.get_expiring_batches(90)

            for row in rows:
                ten, batch, qty, exp = row
                days_left = (datetime.strptime(exp, "%Y-%m-%d") - datetime.now()).days

                # Color coding
                tag = ""
                if days_left <= 30:
                    tag = "critical"
                elif days_left <= 60:
                    tag = "warning"

                tree.insert(
                    "",
                    "end",
                    values=(ten, batch, qty, exp, f"{days_left} ngày"),
                    tags=(tag,),
                )

            tree.tag_configure("critical", background="#ffcccc")
            tree.tag_configure("warning", background="#fff4cc")

            tk.Label(
                win,
                text=f"📊 Tổng: {len(rows)} lô | 🔴 ≤30 ngày | 🟡 ≤60 ngày | ⚪ ≤90 ngày",
                font=("Arial", 10),
            ).pack(pady=5)

        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể tải dữ liệu: {e}")

        ttk.Button(win, text="Đóng", command=win.destroy).pack(pady=10)

    def _delete(self):
        if self.user_role != "admin":
            messagebox.showwarning(
                "Không có quyền", "Chỉ quản trị viên mới có thể xóa thuốc!"
            )
            return
        item = self._get_selected()
        if not item:
            return
        if not messagebox.askyesno("Xác nhận", "Xóa thuốc đã chọn?"):
            return
        try:
            self.controller.xoa(item[0])
            self._load_data()
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể xóa: {e}")
