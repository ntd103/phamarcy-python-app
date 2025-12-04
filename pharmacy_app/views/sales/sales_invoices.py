import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from tkcalendar import DateEntry
from controller.invoice_controller import InvoiceController
from controller.report_controller import ReportController


class InvoicesSection:
    def __init__(self, parent, controller=None):
        self.parent = parent
        self.invoice_ctrl = controller or InvoiceController()
        self.report_ctrl = ReportController()
        self.invoice_search_var = tk.StringVar()
        self.inv_from_var = tk.StringVar()
        self.inv_to_var = tk.StringVar()
        self._build_ui()

    def _build_ui(self):
        # Reset treeview style

        main = tk.Frame(self.parent, bg="#f6f7f9")
        main.pack(fill="both", expand=True, padx=10, pady=10)

        left = tk.Frame(main, bg="#f6f7f9")
        left.pack(side="left", fill="both", expand=True, padx=(0, 5))

        # Header
        inv_header = tk.Frame(left, bg="#3498db", height=40)
        inv_header.pack(fill="x", pady=(0, 2))
        inv_header.pack_propagate(False)
        tk.Label(
            inv_header,
            text="📝 Danh sách hóa đơn",
            font=("Arial", 14, "bold"),
            bg="#3498db",
            fg="white",
        ).pack(side="left", padx=10, pady=8)

        # Search
        search_card = tk.Frame(left, bg="white", relief="solid", borderwidth=1)
        search_card.pack(fill="x", padx=2, pady=2)

        flt1 = tk.Frame(search_card, bg="white")
        flt1.pack(fill="x", pady=6, padx=6)
        ttk.Label(flt1, text="🔍 Tìm:", background="white").pack(side="left")
        ttk.Entry(flt1, textvariable=self.invoice_search_var, width=20).pack(
            side="left", padx=4
        )

        tk.Button(
            flt1,
            text="Tìm",
            command=self._load_invoices,
            bg="#3498db",
            fg="white",
            relief="flat",
        ).pack(side="left", padx=4)

        flt2 = tk.Frame(search_card, bg="white")
        flt2.pack(fill="x", pady=(0, 6), padx=6)
        ttk.Label(flt2, text="Từ:", background="white").pack(side="left")
        de_from = DateEntry(
            flt2,
            textvariable=self.inv_from_var,
            width=12,
            background="#3498db",
            foreground="white",
        )
        de_from.pack(side="left", padx=4)
        ttk.Label(flt2, text="Đến:", background="white").pack(side="left", padx=(8, 0))
        de_to = DateEntry(
            flt2,
            textvariable=self.inv_to_var,
            width=12,
            background="#3498db",
            foreground="white",
        )
        de_to.pack(side="left", padx=4)

        tk.Button(
            flt2,
            text="Áp dụng",
            command=self._load_invoices,
            bg="#27ae60",
            fg="white",
            relief="flat",
        ).pack(side="left", padx=4)

        de_from.bind("<<DateEntrySelected>>", lambda e: self._load_invoices())
        de_to.bind("<<DateEntrySelected>>", lambda e: self._load_invoices())

        # List
        inv_card = tk.Frame(left, bg="#ecf0f1", relief="solid", borderwidth=1)
        inv_card.pack(fill="both", expand=True, padx=2, pady=2)

        inv_wrap = tk.Frame(inv_card, bg="white")
        inv_wrap.pack(fill="both", expand=True, padx=4, pady=4)

        cols = ("id", "created", "total", "cashier")
        self.tree_inv = ttk.Treeview(inv_wrap, columns=cols, show="headings")
        for c, label, w, a in [
            ("id", "ID", 70, "center"),
            ("created", "Ngày", 160, "w"),
            ("total", "Tổng", 100, "e"),
            ("cashier", "Thu ngân", 120, "w"),
        ]:
            self.tree_inv.heading(c, text=label)
            self.tree_inv.column(c, width=w, anchor=a)
        self.tree_inv.pack(side="left", fill="both", expand=True)

        scroll = ttk.Scrollbar(inv_wrap, orient="vertical", command=self.tree_inv.yview)
        self.tree_inv.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")

        # Add mouse wheel scrolling
        def _on_mousewheel(event):
            self.tree_inv.yview_scroll(int(-1 * (event.delta / 120)), "units")

        self.tree_inv.bind("<MouseWheel>", _on_mousewheel)
        self.tree_inv.bind("<<TreeviewSelect>>", lambda e: self._load_invoice_items())

        # Buttons
        btn_row = tk.Frame(left, bg="white", relief="solid", borderwidth=1)
        btn_row.pack(fill="x", padx=2, pady=(2, 0))
        btn_frame = tk.Frame(btn_row, bg="white")
        btn_frame.pack(fill="x", pady=6, padx=6)

        tk.Button(
            btn_frame,
            text="📊 Xuất CSV",
            command=self._export_csv,
            bg="#e74c3c",
            fg="white",
            relief="flat",
        ).pack(side="left", padx=2)
        tk.Button(
            btn_frame,
            text="📝 In hóa đơn",
            command=self._print_pdf,
            bg="#3498db",
            fg="white",
            relief="flat",
        ).pack(side="left", padx=2)

        # Details
        right = tk.Frame(main, bg="#f6f7f9")
        right.pack(side="left", fill="both", expand=True, padx=(5, 0))

        det_header = tk.Frame(right, bg="#3498db", height=40)
        det_header.pack(fill="x", pady=(0, 2))
        det_header.pack_propagate(False)
        tk.Label(
            det_header,
            text="📋 Chi tiết",
            font=("Arial", 14, "bold"),
            bg="#3498db",
            fg="white",
        ).pack(side="left", padx=10, pady=8)

        det_card = tk.Frame(right, bg="#ecf0f1", relief="solid", borderwidth=1)
        det_card.pack(fill="both", expand=True, padx=2, pady=2)

        det_wrap = tk.Frame(det_card, bg="white")
        det_wrap.pack(fill="both", expand=True, padx=4, pady=4)

        cols2 = ("drug_id", "ten", "qty", "price", "sum")
        self.tree_inv_items = ttk.Treeview(det_wrap, columns=cols2, show="headings")
        for c, label, w, a in [
            ("drug_id", "Mã", 80, "center"),
            ("ten", "Tên thuốc", 220, "w"),
            ("qty", "SL", 60, "e"),
            ("price", "Giá", 90, "e"),
            ("sum", "Thành tiền", 120, "e"),
        ]:
            self.tree_inv_items.heading(c, text=label)
            self.tree_inv_items.column(c, width=w, anchor=a)
        self.tree_inv_items.pack(side="left", fill="both", expand=True)

        items_scroll = ttk.Scrollbar(
            det_wrap, orient="vertical", command=self.tree_inv_items.yview
        )
        self.tree_inv_items.configure(yscrollcommand=items_scroll.set)
        items_scroll.pack(side="right", fill="y")

        def _on_items_mousewheel(event):
            self.tree_inv_items.yview_scroll(int(-1 * (event.delta / 120)), "units")

        self.tree_inv_items.bind("<MouseWheel>", _on_items_mousewheel)

        self._load_invoices()

    def _load_invoices(self):
        for i in self.tree_inv.get_children():
            self.tree_inv.delete(i)

        term = self.invoice_search_var.get().strip().lower()
        dfrom_raw = self.inv_from_var.get().strip()
        dto_raw = self.inv_to_var.get().strip()

        # Convert dates
        dfrom, dto = "", ""
        try:
            from datetime import datetime

            if dfrom_raw:
                dfrom = datetime.strptime(dfrom_raw, "%m/%d/%y").strftime("%Y-%m-%d")
            if dto_raw:
                dto = datetime.strptime(dto_raw, "%m/%d/%y").strftime("%Y-%m-%d")
        except:
            pass

        rows = self.invoice_ctrl.list_invoices() or []
        for r in rows:
            iid, created, total, cashier = (
                r["id"],
                r["ngay_tao"],
                r["tong_tien"],
                r["thu_ngan"],
            )
            if (
                term
                and term not in str(iid).lower()
                and term not in (cashier or "").lower()
            ):
                continue
            day = str(created)[:10]
            if dfrom and day < dfrom:
                continue
            if dto and day > dto:
                continue

            self.tree_inv.insert(
                "",
                "end",
                values=(iid, created, f"{float(total or 0):,.0f}", cashier or ""),
            )

    def _load_invoice_items(self):
        for i in self.tree_inv_items.get_children():
            self.tree_inv_items.delete(i)
        sel = self.tree_inv.selection()
        if not sel:
            return

        iid = self.tree_inv.item(sel[0])["values"][0]
        items = self.invoice_ctrl.get_items(iid) or []
        for it in items:
            drug_id, ten, qty, price, line = (
                it["thuoc_id"],
                it["ten_thuoc"],
                it["so_luong"],
                it["don_gia"],
                it["line_total"],
            )
            self.tree_inv_items.insert(
                "",
                "end",
                values=(
                    drug_id,
                    ten,
                    qty,
                    f"{float(price):,.0f}",
                    f"{float(line):,.0f}",
                ),
            )

    def _export_csv(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".csv", filetypes=[("CSV", "*.csv")]
        )
        if not path:
            return

        data = []
        for iid in self.tree_inv.get_children():
            data.append(self.tree_inv.item(iid)["values"])

        # Use Controller
        success, msg = self.report_ctrl.export_invoices_csv(data, path)
        if success:
            messagebox.showinfo("Thành công", msg)
        else:
            messagebox.showerror("Lỗi", msg)

    def _print_pdf(self):
        sel = self.tree_inv.selection()
        if not sel:
            messagebox.showinfo("Thông báo", "Chọn hóa đơn để in")
            return

        vals = self.tree_inv.item(sel[0])["values"]
        iid = vals[0]

        items = self.invoice_ctrl.get_items(iid) or []
        if not items:
            messagebox.showwarning("Thông báo", "Hóa đơn trống")
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF", "*.pdf")],
            initialfile=f"HoaDon_{iid}.pdf",
        )
        if not path:
            return

        # Prepare data
        inv_data = {
            "id": iid,
            "created": vals[1],
            "total": float(str(vals[2]).replace(",", "")),
            "cashier": vals[3],
            "patient_name": "",  # Could fetch if needed
            "note": "",
        }

        # Use Controller
        success, msg = self.report_ctrl.export_invoice_pdf(inv_data, path, items)
        if success:
            messagebox.showinfo("Thành công", msg)
        else:
            messagebox.showerror("Lỗi", msg)
