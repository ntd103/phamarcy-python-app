import tkinter as tk
from tkinter import ttk
from controller.invoice_controller import InvoiceController


class SalesReportView:
    def __init__(self, parent):
        self.parent = parent
        self.controller = InvoiceController()
        self._build_ui()
        self._load()

    def _build_ui(self):
        ttk.Label(
            self.parent, text="📈 Thống kê bán hàng", font=("Arial", 20, "bold")
        ).pack(pady=10)
        head = tk.Frame(self.parent)
        head.pack(fill="x", padx=10)
        self.total_revenue = tk.StringVar(value="0")
        self.invoice_count = tk.StringVar(value="0")
        ttk.Label(head, text="Tổng doanh thu:").pack(side="left")
        ttk.Label(head, textvariable=self.total_revenue, width=14).pack(
            side="left", padx=(4, 20)
        )
        ttk.Label(head, text="Số hóa đơn:").pack(side="left")
        ttk.Label(head, textvariable=self.invoice_count, width=8).pack(
            side="left", padx=(4, 20)
        )

        body = tk.Frame(self.parent)
        body.pack(fill="both", expand=True, padx=10, pady=10)

        # Doanh thu theo ngày
        ttk.Label(body, text="Doanh thu theo ngày").grid(row=0, column=0, sticky="w")

        day_frame = tk.Frame(body)
        day_frame.grid(row=1, column=0, sticky="nsew", padx=(0, 8))

        cols_day = ("ngay", "so_hd", "doanh_thu")
        self.tree_by_day = ttk.Treeview(
            day_frame, columns=cols_day, show="headings", height=12
        )
        for c, w, a in [
            ("ngay", 140, "w"),
            ("so_hd", 90, "e"),
            ("doanh_thu", 120, "e"),
        ]:
            self.tree_by_day.heading(c, text=c.upper())
            self.tree_by_day.column(c, width=w, anchor=a)
        self.tree_by_day.pack(side="left", fill="both", expand=True)

        day_scroll = ttk.Scrollbar(
            day_frame, orient="vertical", command=self.tree_by_day.yview
        )
        self.tree_by_day.configure(yscrollcommand=day_scroll.set)
        day_scroll.pack(side="right", fill="y")

        def _on_day_mousewheel(event):
            self.tree_by_day.yview_scroll(int(-1 * (event.delta / 120)), "units")

        self.tree_by_day.bind("<MouseWheel>", _on_day_mousewheel)

        # Danh sách hóa đơn mới nhất
        ttk.Label(body, text="Hóa đơn gần đây").grid(row=0, column=1, sticky="w")

        recent_frame = tk.Frame(body)
        recent_frame.grid(row=1, column=1, sticky="nsew", padx=(8, 0))

        cols_inv = ("id", "created", "total", "cashier")
        self.tree_recent = ttk.Treeview(
            recent_frame, columns=cols_inv, show="headings", height=12
        )
        for c, w, a in [
            ("id", 70, "center"),
            ("created", 160, "w"),
            ("total", 110, "e"),
            ("cashier", 120, "w"),
        ]:
            self.tree_recent.heading(c, text=c.upper())
            self.tree_recent.column(c, width=w, anchor=a)
        self.tree_recent.pack(side="left", fill="both", expand=True)

        recent_scroll = ttk.Scrollbar(
            recent_frame, orient="vertical", command=self.tree_recent.yview
        )
        self.tree_recent.configure(yscrollcommand=recent_scroll.set)
        recent_scroll.pack(side="right", fill="y")

        def _on_recent_mousewheel(event):
            self.tree_recent.yview_scroll(int(-1 * (event.delta / 120)), "units")

        self.tree_recent.bind("<MouseWheel>", _on_recent_mousewheel)

        body.grid_columnconfigure(0, weight=1)
        body.grid_columnconfigure(1, weight=1)
        body.grid_rowconfigure(1, weight=1)

    def _load(self):
        # Tổng doanh thu, số hóa đơn
        cnt, rev = self.controller.get_sales_summary()
        self.invoice_count.set(str(cnt))
        self.total_revenue.set(f"{float(rev):,.0f}")

        # Doanh thu theo ngày (YYYY-MM-DD)
        for t in self.tree_by_day.get_children():
            self.tree_by_day.delete(t)
        rows = self.controller.get_revenue_by_day()
        for d, n, s in rows:
            self.tree_by_day.insert("", "end", values=(d, n, f"{float(s or 0):,.0f}"))

        # Recent invoices
        for t in self.tree_recent.get_children():
            self.tree_recent.delete(t)
        recents = self.controller.get_recent_invoices(50)
        for r in recents:
            iid, created, total, cashier = (
                r["id"],
                r["ngay_tao"],
                r["tong_thanh_toan"],
                r["thu_ngan"],
            )
            self.tree_recent.insert(
                "",
                "end",
                values=(iid, created, f"{float(total or 0):,.0f}", cashier or ""),
            )
