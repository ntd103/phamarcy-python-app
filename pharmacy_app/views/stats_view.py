import tkinter as tk
from tkinter import ttk
from datetime import datetime, timedelta
from tkcalendar import DateEntry
from controller.thuoc_controller import ThuocController
from controller.invoice_controller import InvoiceController

class StatsView:
    def __init__(self, parent, current_user=None):
        self.parent = parent
        self.current_user = current_user or {}
        self.user_role = self.current_user.get("role", "employee")
        self.ctrl = ThuocController()
        self.invoice_ctrl = InvoiceController()
        self.from_var = tk.StringVar()
        self.to_var = tk.StringVar()
        today = datetime.today().date()
        self.from_var.set(str(today - timedelta(days=30)))
        self.to_var.set(str(today))
        self._build_ui()
        self._load()

    def _build_ui(self):
        ttk.Label(self.parent, text="Thống kê", font=("Arial", 20, "bold")).pack(pady=10)
        filt = tk.Frame(self.parent)
        filt.pack(fill="x", padx=10, pady=(0,8))
        ttk.Label(filt, text="Từ ngày:").pack(side="left")
        de_from = DateEntry(filt, textvariable=self.from_var, date_pattern="yyyy-mm-dd", width=12)
        de_from.pack(side="left", padx=(4,12))
        ttk.Label(filt, text="Đến:").pack(side="left")
        de_to = DateEntry(filt, textvariable=self.to_var, date_pattern="yyyy-mm-dd", width=12)
        de_to.pack(side="left", padx=(4,12))
        ttk.Button(filt, text="Áp dụng", command=self._load).pack(side="left")
        self.summary_frame = tk.Frame(self.parent)
        self.summary_frame.pack(fill="x", padx=10)
        self.sum_total_val = tk.StringVar(value="0")
        self.sum_items = tk.StringVar(value="0")
        self.sum_low = tk.StringVar(value="0")
        self.sum_exp = tk.StringVar(value="0")
        self.sum_inv = tk.StringVar(value="0")
        self.sum_rev = tk.StringVar(value="0")
        self.sum_avg = tk.StringVar(value="0")

        row = tk.Frame(self.summary_frame)
        row.pack(fill="x")
        ttk.Label(row, text="Số mặt hàng:").pack(side="left")
        ttk.Label(row, textvariable=self.sum_items, width=8).pack(side="left", padx=(4,20))
        ttk.Label(row, text="Giá trị tồn (ước tính):").pack(side="left")
        ttk.Label(row, textvariable=self.sum_total_val, width=14).pack(side="left", padx=(4,20))
        ttk.Label(row, text="Sắp hết hàng:").pack(side="left")
        ttk.Label(row, textvariable=self.sum_low, width=8).pack(side="left", padx=(4,20))
        ttk.Label(row, text="Sắp hết hạn:").pack(side="left")
        ttk.Label(row, textvariable=self.sum_exp, width=8).pack(side="left", padx=(4,20))
        ttk.Label(row, text="Hóa đơn:").pack(side="left")
        ttk.Label(row, textvariable=self.sum_inv, width=8).pack(side="left", padx=(4,20))
        ttk.Label(row, text="Doanh thu:").pack(side="left")
        ttk.Label(row, textvariable=self.sum_rev, width=14).pack(side="left", padx=(4,20))
        ttk.Label(row, text="TB/đơn:").pack(side="left")
        ttk.Label(row, textvariable=self.sum_avg, width=14).pack(side="left", padx=(4,20))

        body = tk.Frame(self.parent)
        body.pack(fill="both", expand=True, padx=10, pady=10)

        tk.Label(body, text="Hàng sắp hết").grid(row=0, column=0, sticky="w")
        tk.Label(body, text="Hàng sắp hết hạn").grid(row=0, column=1, sticky="w")

        cols1 = ("id","ten","sl")
        self.tree_low = ttk.Treeview(body, columns=cols1, show="headings", height=12)
        for c,w in [("id",60),("ten",280),("sl",80)]:
            self.tree_low.heading(c, text=c.upper())
            self.tree_low.column(c, width=w, anchor="w")
        self.tree_low.grid(row=1, column=0, sticky="nsew", padx=(0,8))

        cols2 = ("id","ten","hsd")
        self.tree_exp = ttk.Treeview(body, columns=cols2, show="headings", height=12)
        for c,w in [("id",60),("ten",280),("hsd",120)]:
            self.tree_exp.heading(c, text=c.upper())
            self.tree_exp.column(c, width=w, anchor="w")
        self.tree_exp.grid(row=1, column=1, sticky="nsew", padx=(8,0))

        body.grid_columnconfigure(0, weight=1)
        body.grid_columnconfigure(1, weight=1)
        body.grid_rowconfigure(1, weight=1)

        body2 = tk.Frame(self.parent)
        body2.pack(fill="both", expand=True, padx=10, pady=(0,10))
        tk.Label(body2, text="Bán chạy").grid(row=0, column=0, sticky="w")
        cols3 = ("drug_id","ten","qty","revenue")
        self.tree_top = ttk.Treeview(body2, columns=cols3, show="headings", height=10)
        for c,w,anc in [("drug_id",80,"center"),("ten",320,"w"),("qty",80,"e"),("revenue",120,"e")]:
            self.tree_top.heading(c, text=c.upper())
            self.tree_top.column(c, width=w, anchor=anc)
        self.tree_top.grid(row=1, column=0, sticky="nsew")
        body2.grid_columnconfigure(0, weight=1)
        body2.grid_rowconfigure(1, weight=1)

    def _parse_date(self, s):
        try:
            return datetime.strptime(s, "%Y-%m-%d")
        except Exception:
            return None

    def _load(self):
        rows = self.ctrl.lay_tat_ca() or []
        total_items = len(rows)
        total_value = 0.0
        low = []
        exp = []
        today = datetime.today().date()
        soon = today + timedelta(days=30)
        for r in rows:
            qty = int(r[12] or 0)
            price = int(float(r[8] or 0))
            total_value += qty * price
            if qty <= 10:
                low.append((r[0], r[1], qty))
            hsd = r[13]
            if hsd:
                dt = self._parse_date(hsd)
                if dt and today <= dt.date() <= soon:
                    exp.append((r[0], r[1], hsd))
        self.sum_items.set(str(total_items))
        self.sum_total_val.set(f"{int(total_value):,}")
        self.sum_low.set(str(len(low)))
        self.sum_exp.set(str(len(exp)))

        for t in self.tree_low.get_children():
            self.tree_low.delete(t)
        for it in low:
            self.tree_low.insert("", "end", values=it)

        for t in self.tree_exp.get_children():
            self.tree_exp.delete(t)
        for it in exp:
            self.tree_exp.insert("", "end", values=it)

        try:
            dfrom = self.from_var.get().strip()
            dto = self.to_var.get().strip()
        except Exception:
            dfrom = ""
            dto = ""
        inv_rows = self.invoice_ctrl.list_invoices() or []
        inv_filtered = []
        for r in inv_rows:
            iid, created, total, cashier, patient_id, note = r
            day = str(created)[:10]
            if dfrom and day < dfrom:
                continue
            if dto and day > dto:
                continue
            inv_filtered.append(r)
        inv_count = len(inv_filtered)
        revenue = 0.0
        for r in inv_filtered:
            revenue += float(r[2] or 0)
        avg = revenue / inv_count if inv_count else 0.0
        self.sum_inv.set(str(inv_count))
        self.sum_rev.set(f"{int(revenue):,}")
        self.sum_avg.set(f"{int(avg):,}")

        top_map = {}
        for r in inv_filtered:
            iid = r[0]
            items = self.invoice_ctrl.get_items(iid) or []
            for it in items:
                _, drug_id, ten, qty, price, line = it
                acc = top_map.get(drug_id)
                if not acc:
                    acc = {"ten": ten, "qty": 0, "rev": 0.0}
                    top_map[drug_id] = acc
                acc["qty"] += int(qty or 0)
                acc["rev"] += float(line or 0)
        top_list = sorted([(did, v["ten"], v["qty"], v["rev"]) for did, v in top_map.items()], key=lambda x: (-x[2], -x[3]))[:10]
        for t in self.tree_top.get_children():
            self.tree_top.delete(t)
        for row in top_list:
            self.tree_top.insert("", "end", values=(row[0], row[1], row[2], f"{int(row[3]):,}"))
