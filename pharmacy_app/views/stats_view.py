import tkinter as tk
from tkinter import ttk
from datetime import datetime, timedelta
from tkcalendar import DateEntry
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from controller.thuoc_controller import ThuocController
from controller.invoice_controller import InvoiceController
from controller.statistics_controller import StatisticsController


class StatsView:
    def __init__(self, parent, current_user=None):
        self.parent = parent
        self.current_user = current_user or {}
        self.user_role = self.current_user.get("role", "employee")
        self.ctrl = ThuocController()
        self.invoice_ctrl = InvoiceController()
        self.stats_ctrl = StatisticsController()
        self.from_var = tk.StringVar()
        self.to_var = tk.StringVar()
        today = datetime.today().date()
        self.from_var.set(str(today - timedelta(days=30)))
        self.to_var.set(str(today))
        self._build_ui()
        self._load()

    def _build_ui(self):
        tk.Label(
            self.parent,
            text="Thống kê",
            font=("Arial", 20, "bold"),
            bg="#ecf0f1",
            fg="#2c3e50",
        ).pack(pady=10)
        filt = tk.Frame(self.parent, bg="#ecf0f1")
        filt.pack(fill="x", padx=10, pady=(0, 8))
        tk.Label(filt, text="Từ ngày:", bg="#ecf0f1").pack(side="left")
        de_from = DateEntry(
            filt, textvariable=self.from_var, date_pattern="yyyy-mm-dd", width=12
        )
        de_from.pack(side="left", padx=(4, 12))
        tk.Label(filt, text="Đến:", bg="#ecf0f1").pack(side="left")
        de_to = DateEntry(
            filt, textvariable=self.to_var, date_pattern="yyyy-mm-dd", width=12
        )
        de_to.pack(side="left", padx=(4, 12))
        ttk.Button(filt, text="Áp dụng", command=self._load).pack(side="left")
        self.summary_frame = tk.Frame(self.parent, bg="#ecf0f1")
        self.summary_frame.pack(fill="x", padx=10)
        self.sum_total_val = tk.StringVar(value="0")
        self.sum_items = tk.StringVar(value="0")
        self.sum_low = tk.StringVar(value="0")
        self.sum_exp = tk.StringVar(value="0")
        self.sum_inv = tk.StringVar(value="0")
        self.sum_rev = tk.StringVar(value="0")
        self.sum_avg = tk.StringVar(value="0")

        row = tk.Frame(self.summary_frame, bg="#ecf0f1")
        row.pack(fill="x")
        tk.Label(row, text="Số mặt hàng:", bg="#ecf0f1").pack(side="left")
        tk.Label(
            row,
            textvariable=self.sum_items,
            width=8,
            bg="#ecf0f1",
            font=("Segoe UI", 9, "bold"),
        ).pack(side="left", padx=(4, 20))
        tk.Label(row, text="Giá trị tồn (ước tính):", bg="#ecf0f1").pack(side="left")
        tk.Label(
            row,
            textvariable=self.sum_total_val,
            width=14,
            bg="#ecf0f1",
            font=("Segoe UI", 9, "bold"),
        ).pack(side="left", padx=(4, 20))
        tk.Label(row, text="Sắp hết hàng:", bg="#ecf0f1").pack(side="left")
        tk.Label(
            row,
            textvariable=self.sum_low,
            width=8,
            bg="#ecf0f1",
            font=("Segoe UI", 9, "bold"),
            fg="#e74c3c",
        ).pack(side="left", padx=(4, 20))
        tk.Label(row, text="Sắp hết hạn:", bg="#ecf0f1").pack(side="left")
        tk.Label(
            row,
            textvariable=self.sum_exp,
            width=8,
            bg="#ecf0f1",
            font=("Segoe UI", 9, "bold"),
            fg="#f39c12",
        ).pack(side="left", padx=(4, 20))
        tk.Label(row, text="Hóa đơn:", bg="#ecf0f1").pack(side="left")
        tk.Label(
            row,
            textvariable=self.sum_inv,
            width=8,
            bg="#ecf0f1",
            font=("Segoe UI", 9, "bold"),
        ).pack(side="left", padx=(4, 20))
        tk.Label(row, text="Doanh thu:", bg="#ecf0f1").pack(side="left")
        tk.Label(
            row,
            textvariable=self.sum_rev,
            width=14,
            bg="#ecf0f1",
            font=("Segoe UI", 9, "bold"),
            fg="#27ae60",
        ).pack(side="left", padx=(4, 20))
        tk.Label(row, text="TB/đơn:", bg="#ecf0f1").pack(side="left")
        tk.Label(
            row,
            textvariable=self.sum_avg,
            width=14,
            bg="#ecf0f1",
            font=("Segoe UI", 9, "bold"),
        ).pack(side="left", padx=(4, 20))

        # Create Tabs
        self.notebook = ttk.Notebook(self.parent)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        self.tab_details = tk.Frame(self.notebook, bg="#ecf0f1")
        self.tab_charts = tk.Frame(self.notebook, bg="#ecf0f1")

        self.notebook.add(self.tab_details, text="📋 Chi tiết")
        self.notebook.add(self.tab_charts, text="📊 Biểu đồ")

        self._build_details_tab()
        self._build_charts_tab()

    def _build_details_tab(self):
        body = tk.Frame(self.tab_details, bg="#ecf0f1")
        body.pack(fill="both", expand=True, padx=10, pady=10)

        tk.Label(
            body, text="Hàng sắp hết", bg="#ecf0f1", font=("Segoe UI", 10, "bold")
        ).grid(row=0, column=0, sticky="w", pady=(0, 5))
        tk.Label(
            body, text="Hàng sắp hết hạn", bg="#ecf0f1", font=("Segoe UI", 10, "bold")
        ).grid(row=0, column=1, sticky="w", pady=(0, 5))

        low_frame = tk.Frame(body, bg="#ecf0f1")
        low_frame.grid(row=1, column=0, sticky="nsew", padx=(0, 8))

        cols1 = ("id", "ten", "sl")
        self.tree_low = ttk.Treeview(
            low_frame, columns=cols1, show="headings", height=12
        )
        for c, w in [("id", 60), ("ten", 280), ("sl", 80)]:
            self.tree_low.heading(c, text=c.upper())
            self.tree_low.column(c, width=w, anchor="w")
        self.tree_low.pack(side="left", fill="both", expand=True)

        low_scroll = ttk.Scrollbar(
            low_frame, orient="vertical", command=self.tree_low.yview
        )
        self.tree_low.configure(yscrollcommand=low_scroll.set)
        low_scroll.pack(side="right", fill="y")

        def _on_low_mousewheel(event):
            self.tree_low.yview_scroll(int(-1 * (event.delta / 120)), "units")

        self.tree_low.bind("<MouseWheel>", _on_low_mousewheel)

        exp_frame = tk.Frame(body, bg="#ecf0f1")
        exp_frame.grid(row=1, column=1, sticky="nsew", padx=(8, 0))

        cols2 = ("id", "ten", "hsd")
        self.tree_exp = ttk.Treeview(
            exp_frame, columns=cols2, show="headings", height=12
        )
        for c, w in [("id", 60), ("ten", 280), ("hsd", 120)]:
            self.tree_exp.heading(c, text=c.upper())
            self.tree_exp.column(c, width=w, anchor="w")
        self.tree_exp.pack(side="left", fill="both", expand=True)

        exp_scroll = ttk.Scrollbar(
            exp_frame, orient="vertical", command=self.tree_exp.yview
        )
        self.tree_exp.configure(yscrollcommand=exp_scroll.set)
        exp_scroll.pack(side="right", fill="y")

        def _on_exp_mousewheel(event):
            self.tree_exp.yview_scroll(int(-1 * (event.delta / 120)), "units")

        self.tree_exp.bind("<MouseWheel>", _on_exp_mousewheel)

        body.grid_columnconfigure(0, weight=1)
        body.grid_columnconfigure(1, weight=1)
        body.grid_rowconfigure(1, weight=1)

        body2 = tk.Frame(self.tab_details, bg="#ecf0f1")
        body2.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        tk.Label(
            body2, text="Bán chạy", bg="#ecf0f1", font=("Segoe UI", 10, "bold")
        ).grid(row=0, column=0, sticky="w", pady=(0, 5))

        top_frame = tk.Frame(body2, bg="#ecf0f1")
        top_frame.grid(row=1, column=0, sticky="nsew")

        cols3 = ("drug_id", "ten", "qty", "revenue")
        self.tree_top = ttk.Treeview(
            top_frame, columns=cols3, show="headings", height=10
        )
        for c, w, anc in [
            ("drug_id", 80, "center"),
            ("ten", 320, "w"),
            ("qty", 80, "e"),
            ("revenue", 120, "e"),
        ]:
            self.tree_top.heading(c, text=c.upper())
            self.tree_top.column(c, width=w, anchor=anc)
        self.tree_top.pack(side="left", fill="both", expand=True)

        top_scroll = ttk.Scrollbar(
            top_frame, orient="vertical", command=self.tree_top.yview
        )
        self.tree_top.configure(yscrollcommand=top_scroll.set)
        top_scroll.pack(side="right", fill="y")

        def _on_top_mousewheel(event):
            self.tree_top.yview_scroll(int(-1 * (event.delta / 120)), "units")

        self.tree_top.bind("<MouseWheel>", _on_top_mousewheel)

        body2.grid_columnconfigure(0, weight=1)
        body2.grid_rowconfigure(1, weight=1)

    def _build_charts_tab(self):
        # Frame for charts
        self.chart_frame = tk.Frame(self.tab_charts, bg="white")
        self.chart_frame.pack(fill="both", expand=True)

        # Configure grid for 3 charts
        self.chart_frame.columnconfigure(0, weight=1)
        self.chart_frame.columnconfigure(1, weight=1)
        self.chart_frame.rowconfigure(0, weight=1)
        self.chart_frame.rowconfigure(1, weight=1)

        # Placeholders for charts
        self.fig_rev = None
        self.canvas_rev = None

        self.fig_top = None
        self.canvas_top = None

        self.fig_inv = None
        self.canvas_inv = None

    def _parse_date(self, s):
        try:
            return datetime.strptime(s, "%Y-%m-%d")
        except Exception:
            return None

    def _load(self):
        # Use Controller
        try:
            start_date = self.from_var.get().strip()
            end_date = self.to_var.get().strip()
        except Exception:
            start_date = ""
            end_date = ""

        rev_data = self.stats_ctrl.get_revenue_and_inventory_summary(
            start_date, end_date
        )

        self.sum_items.set(f"{rev_data['total_items']:,}")
        self.sum_total_val.set(f"{rev_data['total_value']:,.0f}")
        self.sum_low.set(f"{rev_data['low_stock_count']:,}")
        self.sum_exp.set(f"{rev_data['expiring_count']:,}")
        self.sum_inv.set(f"{rev_data['invoice_count']:,}")
        self.sum_rev.set(f"{rev_data['total_revenue']:,.0f}")
        self.sum_avg.set(f"{rev_data['avg_order_value']:,.0f}")

        # Details
        inv_stats = self.stats_ctrl.get_inventory_details()

        # Clear trees
        for i in self.tree_low.get_children():
            self.tree_low.delete(i)
        for i in self.tree_exp.get_children():
            self.tree_exp.delete(i)

        for item in inv_stats["low_stock_items"]:
            # item: dict {id, ten_thuoc, total_stock}
            self.tree_low.insert(
                "", "end", values=(item["id"], item["ten_thuoc"], item["total_stock"])
            )

        for item in inv_stats["expiring_items"]:
            # item: dict {id, ten_thuoc, expiry_date}
            self.tree_exp.insert(
                "", "end", values=(item["id"], item["ten_thuoc"], item["expiry_date"])
            )

        # 3. Top Selling
        top_list = self.stats_ctrl.get_top_selling_products(
            start_date, end_date, limit=10
        )
        for t in self.tree_top.get_children():
            self.tree_top.delete(t)
        for row in top_list:
            # row: dict {id, ten_thuoc, total_qty, total_revenue}
            self.tree_top.insert(
                "",
                "end",
                values=(
                    row["id"],
                    row["ten_thuoc"],
                    row["total_qty"],
                    f"{int(row['total_revenue']):,}",
                ),
            )

        # 4. Update Charts
        self._update_charts()

    def _update_charts(self):
        from services.statistics_service import StatisticsService

        # Clear old charts
        if self.canvas_rev:
            self.canvas_rev.get_tk_widget().destroy()
        if self.canvas_top:
            self.canvas_top.get_tk_widget().destroy()
        if self.canvas_inv:
            self.canvas_inv.get_tk_widget().destroy()

        # Close all existing figures to prevent memory leak
        plt.close("all")

        # 1. Revenue Chart (Line)
        rev_data = StatisticsService.get_revenue_trend(30)
        fig1, ax1 = plt.subplots(figsize=(5, 4), dpi=80)
        ax1.plot(rev_data["dates"], rev_data["revenues"], marker="o", color="#3498db")
        ax1.set_title("Doanh thu 30 ngày qua", fontsize=10)
        ax1.tick_params(axis="x", rotation=45, labelsize=8)
        ax1.grid(True, linestyle="--", alpha=0.7)
        fig1.tight_layout()

        self.canvas_rev = FigureCanvasTkAgg(fig1, master=self.chart_frame)
        self.canvas_rev.draw()
        self.canvas_rev.get_tk_widget().grid(
            row=0, column=0, sticky="nsew", padx=5, pady=5
        )

        # 2. Top Products Chart (Bar)
        top_data = StatisticsService.get_top_products_chart_data(10)
        fig2, ax2 = plt.subplots(figsize=(5, 4), dpi=80)
        y_pos = range(len(top_data["names"]))
        ax2.barh(y_pos, top_data["quantities"], color="#2ecc71")
        ax2.set_yticks(y_pos)
        ax2.set_yticklabels(top_data["names"], fontsize=8)
        ax2.set_title("Top 10 Sản phẩm bán chạy", fontsize=10)
        fig2.tight_layout()

        self.canvas_top = FigureCanvasTkAgg(fig2, master=self.chart_frame)
        self.canvas_top.draw()
        self.canvas_top.get_tk_widget().grid(
            row=0, column=1, sticky="nsew", padx=5, pady=5
        )

        # 3. Inventory Chart (Pie)
        inv_data = StatisticsService.get_inventory_chart_data()
        fig3, ax3 = plt.subplots(figsize=(5, 4), dpi=80)
        # Filter out zero values to avoid messy chart
        labels = []
        sizes = []
        colors = []
        for l, s, c in zip(inv_data["labels"], inv_data["sizes"], inv_data["colors"]):
            if s > 0:
                labels.append(l)
                sizes.append(s)
                colors.append(c)

        if sizes:
            ax3.pie(
                sizes, labels=labels, colors=colors, autopct="%1.1f%%", startangle=90
            )
            ax3.set_title("Tình trạng kho hàng", fontsize=10)
        else:
            ax3.text(0.5, 0.5, "Không có dữ liệu", ha="center")

        fig3.tight_layout()

        self.canvas_inv = FigureCanvasTkAgg(fig3, master=self.chart_frame)
        self.canvas_inv.draw()
        self.canvas_inv.get_tk_widget().grid(
            row=1, column=0, columnspan=2, sticky="nsew", padx=5, pady=5
        )
