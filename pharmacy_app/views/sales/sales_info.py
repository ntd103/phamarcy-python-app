"""Info section - Drug information lookup and management"""
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from .sales_base import SalesBase
from controller.loaiduocpham_controller import LoaiDuocPhamController
from controller.nhacungcap_controller import NhaCungCapController


class InfoSection(SalesBase):
    """Drug information display and management"""
    
    def __init__(self, parent, current_user=None):
        super().__init__(parent, current_user)
        self.info_search = tk.StringVar()
        self.cat_filter_info = tk.StringVar()
        
    def build(self, host):
        """Build info UI"""
        box = tk.Frame(host)
        box.pack(fill="both", expand=True)
        
        # Search bar
        top = tk.Frame(box)
        top.pack(fill="x", pady=(0,6))
        ttk.Label(top, text="Tìm thuốc:").pack(side="left")
        ttk.Entry(top, textvariable=self.info_search, width=28).pack(side="left", padx=6)
        ttk.Label(top, text="Loại:").pack(side="left", padx=(10,2))
        self.cbo_cat_info = ttk.Combobox(top, textvariable=self.cat_filter_info, width=24, state="readonly", values=self.cat_values)
        self.cbo_cat_info.pack(side="left")
        self.cbo_cat_info.bind("<<ComboboxSelected>>", lambda e: self.load_info())
        btn_search = self._create_button_with_hover(
            top, text="🔍 Tìm", command=self.load_info,
            bg="#3498db", fg="white", hover_bg="#2980b9",
            font=("Arial", 9, "bold"), relief="flat", padx=10, pady=5
        )
        btn_search.pack(side="left")
        
        # Action buttons
        btns = tk.Frame(box)
        btns.pack(fill="x", pady=(0,6))
        if self._is_admin():
            btn_add = self._create_button_with_hover(
                btns, text="➕ Thêm", command=self._open_drug_add,
                bg="#27ae60", fg="white", hover_bg="#229954",
                font=("Arial", 9, "bold"), relief="flat", padx=10, pady=5
            )
            btn_add.pack(side="left")
            
            btn_edit = self._create_button_with_hover(
                btns, text="✏️ Sửa", command=self._open_drug_edit,
                bg="#3498db", fg="white", hover_bg="#2980b9",
                font=("Arial", 9, "bold"), relief="flat", padx=10, pady=5
            )
            btn_edit.pack(side="left", padx=(6,0))
            
            btn_del = self._create_button_with_hover(
                btns, text="🗑️ Xóa", command=self._delete_drug,
                bg="#e74c3c", fg="white", hover_bg="#c0392b",
                font=("Arial", 9, "bold"), relief="flat", padx=10, pady=5
            )
            btn_del.pack(side="left", padx=(6,0))
        
        btn_reload = self._create_button_with_hover(
            btns, text="↻ Tải lại", command=self.load_info,
            bg="#95a5a6", fg="white", hover_bg="#7f8c8d",
            font=("Arial", 9, "bold"), relief="flat", padx=10, pady=5
        )
        btn_reload.pack(side="left", padx=(6,0))
        
        # Info table
        cols = ("id","ten","loai","ncc","gia","sl","hsd")
        self.tree_info = ttk.Treeview(box, columns=cols, show="headings")
        for c, label, w, a in [("id","ID",60,"center"),("ten","Tên",220,"w"),("loai","Loại",150,"w"),("ncc","NCC",160,"w"),("gia","Giá",100,"e"),("sl","SL",80,"e"),("hsd","HSD",120,"w")]:
            self.tree_info.heading(c, text=label)
            self.tree_info.column(c, width=w, anchor=a)
        try:
            self.tree_info.tag_configure("expired", background="#ffecec")
            self.tree_info.tag_configure("exp_soon", background="#fff7e6")
        except Exception:
            pass
        self.tree_info.pack(fill="both", expand=True)
        
    def load_info(self):
        """Load and display drug information"""
        for i in getattr(self, "tree_info", []).get_children() if hasattr(self, "tree_info") else []:
            self.tree_info.delete(i)
        kw = self.info_search.get().strip().lower()
        rows = self.ctrl.lay_tat_ca() or []
        cat = LoaiDuocPhamController().lay_tat_ca() or []
        sup = NhaCungCapController().lay_tat_ca() or []
        cat_map = {c[0]: c[1] for c in cat}
        sup_map = {s[0]: s[1] for s in sup}
        sel = self.cat_filter_info.get().strip()
        sel_id = self.cat_map.get(sel) if sel else None
        for r in rows:
            rid = r[0]
            ten = r[1]
            if kw and kw not in (ten or "").lower():
                continue
            if sel_id and r[2] != sel_id:
                continue
            loai = cat_map.get(r[2], "")
            ncc = sup_map.get(r[3], "")
            gia = float(r[8] or 0)
            sl = int(r[12] or 0)
            hsd = r[13] or ""
            tag = ()
            try:
                if hsd:
                    d = datetime.strptime(str(hsd)[:10], "%Y-%m-%d")
                    today = datetime.today().date()
                    if d.date() < today:
                        tag = ("expired",)
                    elif (d.date() - today).days <= 30:
                        tag = ("exp_soon",)
            except Exception:
                tag = ()
            self.tree_info.insert("", "end", values=(rid, ten, loai, ncc, f"{gia:,.0f}", sl, hsd), tags=tag)
    
    def _select_info_id(self):
        sel = getattr(self, "tree_info", None).selection() if hasattr(self, "tree_info") else []
        if not sel:
            return None
        return self.tree_info.item(sel[0])["values"][0]
    
    def _find_drug_by_id(self, did):
        for r in self.ctrl.lay_tat_ca() or []:
            if r[0] == did:
                return r
        return None
    
    def _open_drug_add(self):
        if not self._is_admin():
            messagebox.showwarning("Không có quyền", "Chỉ quản trị viên mới có thể thêm thuốc!")
            return
        win = tk.Toplevel(self.parent)
        win.title("Thuốc")
        frm = tk.Frame(win)
        frm.pack(padx=10, pady=10)
        labels = ["Tên", "Loại", "NCC", "Giá bán", "Số lượng", "HSD", "Hàm lượng", "Quy cách", "Hãng SX", "Giá quy đổi", "Đơn vị bán", "SL theo đơn vị", "Đơn vị cơ bản", "Giá bán/đv", "Mô tả"]
        for i, lbl in enumerate(labels):
            tk.Label(frm, text=lbl).grid(row=i, column=0, sticky="e", padx=4, pady=4)
        e_name = ttk.Entry(frm, width=28)
        cats = LoaiDuocPhamController().lay_tat_ca() or []
        sups = NhaCungCapController().lay_tat_ca() or []
        cbo_cat = ttk.Combobox(frm, state="readonly", values=[f"{c[0]} - {c[1]}" for c in cats], width=26)
        cbo_sup = ttk.Combobox(frm, state="readonly", values=[f"{s[0]} - {s[1]}" for s in sups], width=26)
        entries = [e_name, cbo_cat, cbo_sup] + [ttk.Entry(frm, width=28) for _ in range(12)]
        for i, e in enumerate(entries):
            e.grid(row=i, column=1, padx=4, pady=4)
        def parse_pair(s):
            try:
                return int(str(s).split(" - ")[0])
            except Exception:
                return None
        def do_save():
            name = entries[0].get().strip()
            if not name:
                messagebox.showwarning("Thông báo", "Nhập tên thuốc")
                return
            loai_id = parse_pair(entries[1].get()) or 0
            ncc_id = parse_pair(entries[2].get()) or 0
            def fnum(x, dv=0.0):
                try:
                    return float(x)
                except Exception:
                    return dv
            def inum(x, dv=0):
                try:
                    return int(float(x))
                except Exception:
                    return dv
            args = [
                name, loai_id, ncc_id,
                entries[6].get().strip(), entries[7].get().strip(), entries[8].get().strip(),
                fnum(entries[9].get().strip()), fnum(entries[3].get().strip()),
                entries[10].get().strip(), inum(entries[11].get().strip()),
                entries[12].get().strip(), inum(entries[4].get().strip()),
                entries[5].get().strip(), fnum(entries[13].get().strip()),
                entries[14].get().strip()
            ]
            self.ctrl.them(*args)
            self.load_info()
            win.destroy()
        ttk.Button(frm, text="Lưu", command=do_save).grid(row=15, column=0, columnspan=2, pady=6)
    
    def _open_drug_edit(self):
        if not self._is_admin():
            messagebox.showwarning("Không có quyền", "Chỉ quản trị viên mới có thể sửa thuốc!")
            return
        did = self._select_info_id()
        if not did:
            messagebox.showinfo("Thông báo", "Chọn thuốc để sửa")
            return
        rec = self._find_drug_by_id(did)
        if not rec:
            return
        win = tk.Toplevel(self.parent)
        win.title("Thuốc")
        frm = tk.Frame(win)
        frm.pack(padx=10, pady=10)
        labels = ["Tên", "Loại", "NCC", "Giá bán", "Số lượng", "HSD", "Hàm lượng", "Quy cách", "Hãng SX", "Giá quy đổi", "Đơn vị bán", "SL theo đơn vị", "Đơn vị cơ bản", "Giá bán/đv", "Mô tả"]
        for i, lbl in enumerate(labels):
            tk.Label(frm, text=lbl).grid(row=i, column=0, sticky="e", padx=4, pady=4)
        e_name = ttk.Entry(frm, width=28)
        cats = LoaiDuocPhamController().lay_tat_ca() or []
        sups = NhaCungCapController().lay_tat_ca() or []
        cbo_cat = ttk.Combobox(frm, state="readonly", values=[f"{c[0]} - {c[1]}" for c in cats], width=26)
        cbo_sup = ttk.Combobox(frm, state="readonly", values=[f"{s[0]} - {s[1]}" for s in sups], width=26)
        entries = [e_name, cbo_cat, cbo_sup] + [ttk.Entry(frm, width=28) for _ in range(12)]
        for i, e in enumerate(entries):
            e.grid(row=i, column=1, padx=4, pady=4)
        entries[0].insert(0, rec[1] or "")
        try:
            entries[1].set(next((f"{c[0]} - {c[1]}" for c in cats if c[0]==rec[2]), ""))
        except Exception:
            pass
        try:
            entries[2].set(next((f"{s[0]} - {s[1]}" for s in sups if s[0]==rec[3]), ""))
        except Exception:
            pass
        entries[3].insert(0, str(rec[8] or ""))
        entries[4].insert(0, str(rec[12] or ""))
        entries[5].insert(0, rec[13] or "")
        entries[6].insert(0, rec[4] or "")
        entries[7].insert(0, rec[5] or "")
        entries[8].insert(0, rec[6] or "")
        entries[9].insert(0, str(rec[7] or ""))
        entries[10].insert(0, rec[9] or "")
        entries[11].insert(0, str(rec[10] or ""))
        entries[12].insert(0, rec[11] or "")
        entries[13].insert(0, str(rec[14] or ""))
        entries[14].insert(0, (rec[15] if len(rec)>15 else ""))
        def parse_pair(s):
            try:
                return int(str(s).split(" - ")[0])
            except Exception:
                return None
        def do_update():
            loai_id = parse_pair(entries[1].get()) or 0
            ncc_id = parse_pair(entries[2].get()) or 0
            def fnum(x, dv=0.0):
                try:
                    return float(x)
                except Exception:
                    return dv
            def inum(x, dv=0):
                try:
                    return int(float(x))
                except Exception:
                    return dv
            args = [
                entries[0].get().strip(), loai_id, ncc_id,
                entries[6].get().strip(), entries[7].get().strip(), entries[8].get().strip(),
                fnum(entries[9].get().strip()), fnum(entries[3].get().strip()),
                entries[10].get().strip(), inum(entries[11].get().strip()),
                entries[12].get().strip(), inum(entries[4].get().strip()),
                entries[5].get().strip(), fnum(entries[13].get().strip()),
                entries[14].get().strip()
            ]
            self.ctrl.cap_nhat(did, *args)
            self.load_info()
            win.destroy()
        ttk.Button(frm, text="Cập nhật", command=do_update).grid(row=15, column=0, columnspan=2, pady=6)
    
    def _delete_drug(self):
        if not self._is_admin():
            messagebox.showwarning("Không có quyền", "Chỉ quản trị viên mới có thể xóa thuốc!")
            return
        did = self._select_info_id()
        if not did:
            messagebox.showinfo("Thông báo", "Chọn thuốc để xóa")
            return
        if not messagebox.askyesno("Xác nhận", "Xóa thuốc này?"):
            return
        self.ctrl.xoa(did)
        self.load_info()
