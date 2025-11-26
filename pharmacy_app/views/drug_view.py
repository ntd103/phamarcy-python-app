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

        ttk.Label(top, text="Thuốc", font=("Arial", 18, "bold")).pack(side="left")
        
        # Hiển thị role indicator
        role_text = "(Chỉ xem)" if self.user_role != "admin" else "(Quản lý)"
        ttk.Label(top, text=role_text, font=("Arial", 10), foreground="#7f8c8d").pack(side="left", padx=10)
        
        right = tk.Frame(top, bg="#ecf0f1")
        right.pack(side="right")

        ttk.Entry(right, textvariable=self.search_var, width=28).pack(side="left", padx=5)
        ttk.Button(right, text="Tìm", command=self._search).pack(side="left", padx=2)
        ttk.Button(right, text="Làm mới", command=self._reload_all).pack(side="left", padx=2)
        ttk.Button(right, text="⚠️ Sắp hết hạn", command=self._show_expiring).pack(side="left", padx=2)
        
        # Nút Thêm/Sửa/Xóa - chỉ hiện với admin
        if self.user_role == "admin":
            ttk.Button(right, text="Thêm", command=self._open_add).pack(side="left", padx=2)
            ttk.Button(right, text="🗑️ Xóa lô hết hạn", command=self._delete_expired_batches).pack(side="left", padx=2)
            ttk.Button(right, text="Sửa", command=self._open_edit).pack(side="left", padx=2)
            ttk.Button(right, text="Xóa", command=self._delete).pack(side="left", padx=2)

        cols = ("id", "ten", "loai", "ncc", "gia_ban", "so_luong", "han_sd")
        self.tree = ttk.Treeview(self.parent, columns=cols, show="headings")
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
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)

    def _reload_all(self):
        self._load_refs()
        self._load_data()

    def _load_data(self):
        import sqlite3
        from datetime import datetime
        
        for i in self.tree.get_children():
            self.tree.delete(i)
        rows = self.controller.lay_tat_ca() or []
        keyword = self.search_var.get().strip().lower()
        
        for r in rows:
            # r mapping: id, ten, loai_id, ncc_id, ham_luong, quy_cach, hang_sx,
            # gia_quy_doi, gia_ban, don_vi_ban, so_luong_dv, don_vi_cb, so_luong, han_sd, gia_ban_dv, mo_ta
            rid = r[0]
            ten = r[1]
            loai_name = self.cat_id_to_name.get(r[2], "")
            ncc_name = self.sup_id_to_name.get(r[3], "")
            gia_ban = int(float(r[8] or 0))
            so_luong = r[12]
            
            # Lấy hạn sử dụng sớm nhất từ Controller
            han_sd = self.controller.get_earliest_expiry_date(rid) or ""
            
            if keyword and keyword not in (ten or "").lower():
                continue
            
            # Đánh dấu thuốc hết hạn hoặc sắp hết hạn
            tags = ()
            if han_sd:
                try:
                    exp_date = datetime.strptime(han_sd, '%Y-%m-%d')
                    days_left = (exp_date - datetime.now()).days
                    if days_left <= 30:
                        tags = ("critical",)
                    elif days_left <= 90:
                        tags = ("warning",)
                except:
                    pass
            elif so_luong > 0:
                # Có tồn nhưng không có hạn = có lô hết hạn
                tags = ("expired",)
            
            self.tree.insert("", "end", values=(rid, ten, loai_name, ncc_name, gia_ban, so_luong, han_sd or "HẾT HẠN"), tags=tags)
        
        conn.close()
        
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
            messagebox.showwarning("Không có quyền", "Chỉ quản trị viên mới có thể thêm thuốc!")
            return
        self._open_form()

    def _open_edit(self):
        if self.user_role != "admin":
            messagebox.showwarning("Không có quyền", "Chỉ quản trị viên mới có thể sửa thuốc!")
            return
        item = self._get_selected()
        if not item:
            return
        rid = item[0]
        rows = self.controller.lay_tat_ca() or []
        record = None
        for r in rows:
            if r[0] == rid:
                record = r
                break
        if not record:
            messagebox.showerror("Lỗi", "Không tìm thấy bản ghi.")
            return
        self._open_form(record)

    def _open_form(self, record=None):
        win = tk.Toplevel(self.parent)
        win.title("Thuốc")
        win.geometry("700x620")

        fields = [
            ("Tên thuốc", tk.StringVar(value=record[1] if record else "")),
            ("Loại", tk.StringVar(value=self.cat_id_to_name.get(record[2], "") if record else "")),
            ("Nhà cung cấp", tk.StringVar(value=self.sup_id_to_name.get(record[3], "") if record else "")),
            ("Hàm lượng", tk.StringVar(value=record[4] if record else "")),
            ("Quy cách đóng gói", tk.StringVar(value=record[5] if record else "")),
            ("Hãng sản xuất", tk.StringVar(value=record[6] if record else "")),
            ("Giá quy đổi", tk.StringVar(value=str(record[7]) if record else "")),
            ("Giá bán", tk.StringVar(value=str(record[8]) if record else "")),
            ("Đơn vị bán", tk.StringVar(value=record[9] if record else "")),
            ("Số lượng theo đơn vị", tk.StringVar(value=str(record[10]) if record else "")),
            ("Đơn vị cơ bản", tk.StringVar(value=record[11] if record else "")),
            ("Số lượng tồn", tk.StringVar(value=str(record[12]) if record else "")),
            ("Hạn sử dụng", tk.StringVar(value=record[13] if record else "")),
            ("Giá bán theo đơn vị", tk.StringVar(value=str(record[14]) if record else "")),
            ("Mô tả", tk.StringVar(value=record[15] if record and len(record) > 15 else "")),
        ]

        frame = tk.Frame(win)
        frame.pack(fill="both", expand=True, padx=14, pady=10)

        widgets = {}
        for i, (label, var) in enumerate(fields):
            row = tk.Frame(frame)
            row.grid(row=i, column=0, sticky="ew", pady=4)
            tk.Label(row, text=label + ": ", width=22, anchor="w").pack(side="left")
            if label == "Loại":
                cb = ttk.Combobox(row, textvariable=var, values=self.cat_names, state="readonly", width=35)
                cb.pack(side="left", fill="x", expand=True)
                widgets[label] = cb
            elif label == "Nhà cung cấp":
                cb = ttk.Combobox(row, textvariable=var, values=self.sup_names, state="readonly", width=35)
                cb.pack(side="left", fill="x", expand=True)
                widgets[label] = cb
            elif label == "Hạn sử dụng":
                de = DateEntry(row, textvariable=var, date_pattern="yyyy-mm-dd", width=32)
                de.pack(side="left", fill="x", expand=True)
                widgets[label] = de
            else:
                ent = ttk.Entry(row, textvariable=var, width=38)
                ent.pack(side="left", fill="x", expand=True)
                widgets[label] = ent

        def to_int(s, default=0):
            try:
                return int(float(s))
            except Exception:
                return default

        def to_float(s, default=0.0):
            try:
                return float(s)
            except Exception:
                return default

        def gather():
            data = {label: var.get().strip() for label, var in fields}
            ten = data["Tên thuốc"]
            loai_id = self.cat_name_to_id.get(data["Loại"])
            ncc_id = self.sup_name_to_id.get(data["Nhà cung cấp"])
            if not ten or not loai_id or not ncc_id:
                messagebox.showwarning("Thiếu dữ liệu", "Vui lòng nhập Tên thuốc, Loại và Nhà cung cấp.")
                return None

            ham_luong = data["Hàm lượng"]
            quy_cach = data["Quy cách đóng gói"]
            hang_sx = data["Hãng sản xuất"]
            gia_quy_doi = to_float(data["Giá quy đổi"], 0.0)
            gia_ban = to_float(data["Giá bán"], 0.0)
            don_vi_ban = data["Đơn vị bán"]
            so_luong_dv = to_int(data["Số lượng theo đơn vị"], 0)
            don_vi_cb = data["Đơn vị cơ bản"]
            so_luong = to_int(data["Số lượng tồn"], 0)
            han_sd = data["Hạn sử dụng"]
            gia_ban_dv = to_float(data["Giá bán theo đơn vị"], 0.0)
            mo_ta = data["Mô tả"]

            return (ten, loai_id, ncc_id, ham_luong, quy_cach, hang_sx, gia_quy_doi,
                    gia_ban, don_vi_ban, so_luong_dv, don_vi_cb, so_luong, han_sd, gia_ban_dv, mo_ta)

        def save():
            values = gather()
            if values is None:
                return
            try:
                if record:
                    self.controller.cap_nhat(record[0], *values)
                else:
                    self.controller.them(*values)
                self._reload_all()
                win.destroy()
            except Exception as e:
                messagebox.showerror("Lỗi", f"Không thể lưu: {e}")

        ttk.Button(win, text="Lưu", command=save).pack(pady=10)

    def _delete_expired_batches(self):
        """Xóa tất cả lô hết hạn"""
        import sqlite3
        
        if self.user_role != "admin":
            messagebox.showwarning("Không có quyền", "Chỉ quản trị viên mới có thể xóa lô hết hạn!")
            return
        
        try:
            conn = sqlite3.connect('pharmacy.db')
            c = conn.cursor()
            
            # Đếm số lô hết hạn
            c.execute("""
                SELECT COUNT(*), SUM(quantity)
                FROM DrugBatches
                WHERE expiry_date < date('now')
            """)
            count, total_qty = c.fetchone()
            
            if count == 0:
                messagebox.showinfo("Thông báo", "Không có lô hết hạn nào để xóa!")
                conn.close()
                return
            
            # Xác nhận
            if not messagebox.askyesno("⚠️ Xác nhận xóa", 
                f"Tìm thấy {count} lô hết hạn (Tổng: {total_qty or 0} đơn vị)\n\n"
                "Bạn có chắc muốn XÓA VĨNH VIỄN các lô này không?\n\n"
                "⚠️ Hành động này KHÔNG THỂ HOÀN TÁC!"):
                conn.close()
                return
            
            # Xóa
            c.execute("DELETE FROM DrugBatches WHERE expiry_date < date('now')")
            deleted = c.rowcount
            conn.commit()
            conn.close()
            
            messagebox.showinfo("Thành công", 
                f"Đã xóa {deleted} lô hết hạn!\n\n"
                "Tồn kho đã được cập nhật.")
            self._reload_all()
            
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể xóa lô hết hạn: {e}")
    
    def _show_expiring(self):
        """Hiển thị danh sách thuốc có lô sắp hết hạn (90 ngày)"""
        import sqlite3
        from datetime import datetime
        
        win = tk.Toplevel(self.parent)
        win.title("⚠️ Thuốc Sắp Hết Hạn")
        win.geometry("900x600")
        
        tk.Label(win, text="Thuốc có lô sắp hết hạn (trong 90 ngày)", 
                font=("Arial", 14, "bold")).pack(pady=10)
        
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
        
        # Load data
        try:
            conn = sqlite3.connect('pharmacy.db')
            c = conn.cursor()
            c.execute("""
                SELECT t.ten_thuoc, b.batch_number, b.quantity, b.expiry_date
                FROM DrugBatches b
                JOIN Thuoc t ON b.drug_id = t.id
                WHERE b.expiry_date >= date('now')
                  AND b.expiry_date <= date('now', '+90 days')
                ORDER BY b.expiry_date, t.ten_thuoc
            """)
            
            rows = c.fetchall()
            conn.close()
            
            for row in rows:
                ten, batch, qty, exp = row
                days_left = (datetime.strptime(exp, '%Y-%m-%d') - datetime.now()).days
                
                # Color coding
                tag = ""
                if days_left <= 30:
                    tag = "critical"
                elif days_left <= 60:
                    tag = "warning"
                
                tree.insert("", "end", values=(ten, batch, qty, exp, f"{days_left} ngày"), tags=(tag,))
            
            tree.tag_configure("critical", background="#ffcccc")
            tree.tag_configure("warning", background="#fff4cc")
            
            tk.Label(win, text=f"📊 Tổng: {len(rows)} lô | 🔴 ≤30 ngày | 🟡 ≤60 ngày | ⚪ ≤90 ngày",
                    font=("Arial", 10)).pack(pady=5)
                    
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể tải dữ liệu: {e}")
        
        ttk.Button(win, text="Đóng", command=win.destroy).pack(pady=10)

    def _delete(self):
        if self.user_role != "admin":
            messagebox.showwarning("Không có quyền", "Chỉ quản trị viên mới có thể xóa thuốc!")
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
