import tkinter as tk
from tkinter import ttk, messagebox
from controller.prescription_controller import PrescriptionController
from controller.patient_controller import PatientController
from controller.thuoc_controller import ThuocController


class PrescriptionView:
    def __init__(self, parent):
        self.parent = parent
        self.rx = PrescriptionController()
        self.pat = PatientController()
        self.drug = ThuocController()
        self.local_items = []
        self._build_ui()
        self._load_rx_list()

    def _build_ui(self):
        # Main container
        container = tk.Frame(self.parent, bg="#ecf0f1")
        container.pack(fill="both", expand=True, padx=20, pady=20)

        # Header Title
        header = tk.Frame(container, bg="#2c3e50", height=60)
        header.pack(fill="x", pady=(0, 20))
        header.pack_propagate(False)
        tk.Label(
            header,
            text="QUẢN LÝ ĐƠN THUỐC",
            font=("Segoe UI", 18, "bold"),
            bg="#2c3e50",
            fg="white",
        ).pack(side="left", padx=20)

        # Toolbar
        toolbar = tk.Frame(container, bg="#ecf0f1")
        toolbar.pack(fill="x", pady=(0, 15))

        self._create_button(
            toolbar, "➕ Tạo đơn mới", self._open_create_dialog, "#27ae60", width=18
        ).pack(side="left")

        # Main Content: List + Details
        content = tk.Frame(container, bg="#ecf0f1")
        content.pack(fill="both", expand=True)

        # List Prescriptions
        list_frame = tk.Frame(content, bg="white", relief="solid", bd=1)
        list_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))

        tk.Label(
            list_frame,
            text="Danh sách đơn thuốc",
            font=("Segoe UI", 12, "bold"),
            bg="#3498db",
            fg="white",
            pady=10,
        ).pack(fill="x")

        cols3 = ("id", "patient", "doctor", "diag", "created")
        self.tree_rx = ttk.Treeview(list_frame, columns=cols3, show="headings")
        for c, label, w, a in [
            ("id", "ID", 60, "center"),
            ("patient", "Bệnh nhân", 150, "w"),
            ("doctor", "Bác sĩ", 100, "w"),
            ("diag", "Chẩn đoán", 150, "w"),
            ("created", "Ngày tạo", 120, "w"),
        ]:
            self.tree_rx.heading(c, text=label)
            self.tree_rx.column(c, width=w, anchor=a)
        rx_scroll = ttk.Scrollbar(
            list_frame, orient="vertical", command=self.tree_rx.yview
        )
        self.tree_rx.configure(yscrollcommand=rx_scroll.set)
        self.tree_rx.pack(side="left", fill="both", expand=True)
        rx_scroll.pack(side="right", fill="y")

        # Add mouse wheel scrolling
        def _on_rx_mousewheel(event):
            self.tree_rx.yview_scroll(int(-1 * (event.delta / 120)), "units")

        self.tree_rx.bind("<MouseWheel>", _on_rx_mousewheel)
        self.tree_rx.bind(
            "<<TreeviewSelect>>", lambda e: self._load_items_of_selected()
        )

        # Details Panel
        detail_frame = tk.Frame(content, bg="white", relief="solid", bd=1, width=450)
        detail_frame.pack(side="right", fill="y", padx=(10, 0))
        detail_frame.pack_propagate(False)

        tk.Label(
            detail_frame,
            text="Chi tiết đơn thuốc",
            font=("Segoe UI", 12, "bold"),
            bg="#2980b9",
            fg="white",
            pady=10,
        ).pack(fill="x")

        # Container for Treeview to ensure proper layout below label
        tree_container = tk.Frame(detail_frame, bg="white")
        tree_container.pack(fill="both", expand=True)

        cols4 = ("id", "ten", "dosage", "qty")
        self.tree_rx_items = ttk.Treeview(
            tree_container, columns=cols4, show="headings"
        )
        for c, label, w, a in [
            ("id", "ID", 50, "center"),
            ("ten", "Thuốc", 180, "w"),
            ("dosage", "Liều", 100, "w"),
            ("qty", "SL", 60, "e"),
        ]:
            self.tree_rx_items.heading(c, text=label)
            self.tree_rx_items.column(c, width=w, anchor=a)
        detail_scroll = ttk.Scrollbar(
            tree_container, orient="vertical", command=self.tree_rx_items.yview
        )
        self.tree_rx_items.configure(yscrollcommand=detail_scroll.set)
        self.tree_rx_items.pack(side="left", fill="both", expand=True)
        detail_scroll.pack(side="right", fill="y")

        # Add mouse wheel scrolling
        def _on_detail_mousewheel(event):
            self.tree_rx_items.yview_scroll(int(-1 * (event.delta / 120)), "units")

        self.tree_rx_items.bind("<MouseWheel>", _on_detail_mousewheel)

        # Actions for selected prescription
        actions = tk.Frame(detail_frame, bg="white", pady=10)
        actions.pack(fill="x")
        self._create_button(actions, "🗑 Xóa đơn này", self._delete_rx, "#e74c3c").pack(
            anchor="center"
        )

    def _open_create_dialog(self):
        self.create_window = tk.Toplevel(self.parent)
        self.create_window.title("Tạo đơn thuốc mới")
        self.create_window.geometry("900x650")
        # Removed zoomed state for smaller window
        self.create_window.resizable(True, True)

        self.local_items = []

        # Variables
        self.patient_var = tk.StringVar()
        self.doctor_var = tk.StringVar()
        self.diagnosis_var = tk.StringVar()
        self.note_var = tk.StringVar()
        self.search_var = tk.StringVar()
        self.dosage_var = tk.StringVar()
        self.qty_var = tk.StringVar(value="1")

        # Layout: Top (Form) + Bottom (Drugs & Items)
        main_frame = tk.Frame(self.create_window, bg="#ecf0f1", padx=20, pady=20)
        main_frame.pack(fill="both", expand=True)

        # 1. Form Section
        form_frame = tk.LabelFrame(
            main_frame,
            text="Thông tin chung",
            bg="white",
            font=("Segoe UI", 10, "bold"),
        )
        form_frame.pack(fill="x", pady=(0, 15), ipady=5)

        f_grid = tk.Frame(form_frame, bg="white")
        f_grid.pack(fill="x", padx=10, pady=5)

        tk.Label(f_grid, text="Bệnh nhân:", bg="white").grid(
            row=0, column=0, sticky="w", padx=5, pady=5
        )
        self.cb_patient = ttk.Combobox(
            f_grid, textvariable=self.patient_var, state="readonly", width=30
        )
        self.cb_patient.grid(row=0, column=1, sticky="w", padx=5, pady=5)

        tk.Label(f_grid, text="Bác sĩ:", bg="white").grid(
            row=0, column=2, sticky="w", padx=5, pady=5
        )
        ttk.Entry(f_grid, textvariable=self.doctor_var, width=30).grid(
            row=0, column=3, sticky="w", padx=5, pady=5
        )

        tk.Label(f_grid, text="Chẩn đoán:", bg="white").grid(
            row=1, column=0, sticky="w", padx=5, pady=5
        )
        ttk.Entry(f_grid, textvariable=self.diagnosis_var, width=80).grid(
            row=1, column=1, columnspan=3, sticky="ew", padx=5, pady=5
        )

        tk.Label(f_grid, text="Ghi chú:", bg="white").grid(
            row=2, column=0, sticky="w", padx=5, pady=5
        )
        ttk.Entry(f_grid, textvariable=self.note_var, width=80).grid(
            row=2, column=1, columnspan=3, sticky="ew", padx=5, pady=5
        )

        # Bottom: Confirm Action - Pack BEFORE content to ensure visibility
        bottom = tk.Frame(main_frame, bg="#ecf0f1", pady=15)
        bottom.pack(side="bottom", fill="x")
        self._create_button(
            bottom,
            "✅ XÁC NHẬN TẠO ĐƠN",
            self._create_rx,
            "#2980b9",
            width=20,
            font_size=10,
            pady=5,
        ).pack(side="right")

        # 2. Drugs & Items Section (Side by Side)
        content_frame = tk.Frame(main_frame, bg="#ecf0f1")
        content_frame.pack(fill="both", expand=True)

        # Left: Drug Search
        left = tk.LabelFrame(
            content_frame,
            text="Danh mục thuốc",
            bg="white",
            font=("Segoe UI", 10, "bold"),
        )
        left.pack(side="left", fill="both", expand=True, padx=(0, 10))

        # Search Box (Top)
        search_box = tk.Frame(left, bg="white")
        search_box.pack(side="top", fill="x", padx=5, pady=5)
        ttk.Entry(search_box, textvariable=self.search_var).pack(
            side="left", fill="x", expand=True
        )
        self._create_button(
            search_box, "Tìm", self._load_drugs, "#3498db", width=8, font_size=9
        ).pack(side="left", padx=5)

        # Add Box (Bottom) - Pack FIRST to ensure space
        add_box = tk.Frame(left, bg="white", pady=5)
        add_box.pack(side="bottom", fill="x", padx=5, pady=(0, 5))
        tk.Label(add_box, text="Liều:", bg="white").pack(side="left")
        ttk.Entry(add_box, textvariable=self.dosage_var, width=15).pack(
            side="left", padx=5
        )
        tk.Label(add_box, text="SL:", bg="white").pack(side="left")
        ttk.Entry(add_box, textvariable=self.qty_var, width=5).pack(side="left", padx=5)
        self._create_button(
            add_box, "⬇ Thêm", self._add_item_local, "#27ae60", font_size=9, pady=5
        ).pack(side="left", padx=10)

        # Tree Drug (Fill Rest)
        drug_frame = tk.Frame(left, bg="white")
        drug_frame.pack(side="left", fill="both", expand=True, padx=5, pady=5)

        cols = ("id", "ten", "gia", "sl")
        self.tree_drug = ttk.Treeview(drug_frame, columns=cols, show="headings")
        for c, label, w in [
            ("id", "ID", 50),
            ("ten", "Tên thuốc", 200),
            ("gia", "Giá", 80),
            ("sl", "SL", 50),
        ]:
            self.tree_drug.heading(c, text=label)
            self.tree_drug.column(c, width=w)
        self.tree_drug.pack(side="left", fill="both", expand=True)

        drug_scroll = ttk.Scrollbar(
            drug_frame, orient="vertical", command=self.tree_drug.yview
        )
        self.tree_drug.configure(yscrollcommand=drug_scroll.set)
        drug_scroll.pack(side="right", fill="y")

        def _on_drug_mousewheel(event):
            self.tree_drug.yview_scroll(int(-1 * (event.delta / 120)), "units")

        self.tree_drug.bind("<MouseWheel>", _on_drug_mousewheel)
        self.tree_drug.bind("<Double-1>", lambda e: self._add_item_local())

        # Right: Selected Items
        right = tk.LabelFrame(
            content_frame,
            text="Thuốc đã chọn",
            bg="white",
            font=("Segoe UI", 10, "bold"),
        )
        right.pack(side="right", fill="both", expand=True)

        # Button Box (Bottom) - Pack FIRST
        btn_box = tk.Frame(right, bg="white", pady=5)
        btn_box.pack(side="bottom", fill="x", padx=5, pady=(0, 5))
        self._create_button(
            btn_box,
            "❌ Xóa dòng",
            self._remove_item_local,
            "#e74c3c",
            width=8,
            font_size=9,
            pady=5,
        ).pack(side="left")
        self._create_button(
            btn_box,
            "🗑 Xóa hết",
            self._clear_items_local,
            "#c0392b",
            width=8,
            font_size=9,
            pady=5,
        ).pack(side="left", padx=10)

        # Tree Items (Fill Rest)
        items_frame = tk.Frame(right, bg="white")
        items_frame.pack(side="left", fill="both", expand=True, padx=5, pady=5)

        cols2 = ("drug_id", "ten", "dosage", "qty")
        self.tree_items = ttk.Treeview(items_frame, columns=cols2, show="headings")
        for c, label, w in [
            ("drug_id", "ID", 50),
            ("ten", "Tên thuốc", 200),
            ("dosage", "Liều", 100),
            ("qty", "SL", 50),
        ]:
            self.tree_items.heading(c, text=label)
            self.tree_items.column(c, width=w)
        self.tree_items.pack(side="left", fill="both", expand=True)

        items_scroll = ttk.Scrollbar(
            items_frame, orient="vertical", command=self.tree_items.yview
        )
        self.tree_items.configure(yscrollcommand=items_scroll.set)
        items_scroll.pack(side="right", fill="y")

        def _on_items_mousewheel(event):
            self.tree_items.yview_scroll(int(-1 * (event.delta / 120)), "units")

        self.tree_items.bind("<MouseWheel>", _on_items_mousewheel)

        # Load initial data
        self._load_patients()
        self._load_drugs()

    def _create_button(
        self, parent, text, command, color, width=None, font_size=9, pady=5
    ):
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            bg=color,
            fg="white",
            font=("Segoe UI", font_size, "bold"),
            relief="flat",
            cursor="hand2",
            padx=10,
            pady=pady,
        )
        if width:
            btn.config(width=width)
        return btn

    def _load_patients(self):
        rows = self.pat.lay_tat_ca() or []
        names = [f"{r['id']} - {r['ten_benh_nhan']}" for r in rows]
        if hasattr(self, "cb_patient"):
            self.cb_patient["values"] = names
            if names:
                self.cb_patient.current(0)

    def _load_drugs(self):
        for i in self.tree_drug.get_children():
            self.tree_drug.delete(i)
        keyword = self.search_var.get().strip().lower()
        for r in self.drug.lay_tat_ca() or []:
            if int(r["so_luong"] or 0) <= 0:
                continue
            if keyword and keyword not in (r["ten_thuoc"] or "").lower():
                continue
            self.tree_drug.insert(
                "",
                "end",
                values=(
                    r["id"],
                    r["ten_thuoc"],
                    f"{int(r['gia_ban']):,}",
                    r["so_luong"],
                ),
            )

    def _add_item_local(self):
        sel = self.tree_drug.selection()
        if not sel:
            return
        values = self.tree_drug.item(sel[0])["values"]
        drug_id, ten, sl_avail = int(values[0]), values[1], int(values[3])
        try:
            qty = int(float(self.qty_var.get().strip() or "1"))
        except:
            qty = 1
        # Check if item already exists
        found_idx = -1
        for i, item in enumerate(self.local_items):
            if item[0] == drug_id:
                found_idx = i
                break

        if found_idx != -1:
            # Update existing item
            old_item = self.local_items[found_idx]
            new_total_qty = old_item[3] + qty

            if new_total_qty > sl_avail:
                messagebox.showwarning(
                    "Lỗi",
                    f"Tổng số lượng ({new_total_qty}) vượt quá tồn kho ({sl_avail}).",
                )
                return

            # Update tuple (immutable, so create new)
            self.local_items[found_idx] = (
                drug_id,
                ten,
                self.dosage_var.get().strip() or old_item[2],
                new_total_qty,
            )
        else:
            # Add new item
            if qty > sl_avail:
                messagebox.showwarning(
                    "Lỗi", "Số lượng không hợp lệ hoặc không đủ hàng."
                )
                return
            self.local_items.append((drug_id, ten, self.dosage_var.get().strip(), qty))

        self._refresh_local_items()

    def _refresh_local_items(self):
        for i in self.tree_items.get_children():
            self.tree_items.delete(i)
        for d in self.local_items:
            self.tree_items.insert("", "end", values=d)

    def _remove_item_local(self):
        sel = self.tree_items.selection()
        if sel:
            idx = self.tree_items.index(sel[0])
            self.local_items.pop(idx)
            self._refresh_local_items()

    def _clear_items_local(self):
        self.local_items.clear()
        self._refresh_local_items()

    def _create_rx(self):
        val = self.patient_var.get().strip()
        if not val or "-" not in val:
            messagebox.showwarning("Thiếu dữ liệu", "Chọn bệnh nhân.")
            return
        if not self.local_items:
            messagebox.showwarning("Thiếu dữ liệu", "Chưa có thuốc nào.")
            return

        pid = int(val.split("-")[0])
        try:
            rid = self.rx.tao_don(
                pid,
                self.doctor_var.get(),
                self.diagnosis_var.get(),
                self.note_var.get(),
            )
            for item in self.local_items:
                self.rx.them_dong(rid, item[0], item[2], item[3], "")

            messagebox.showinfo("Thành công", "Đã tạo đơn thuốc!")
            self.create_window.destroy()
            self._load_rx_list()
        except Exception as e:
            messagebox.showerror("Lỗi", str(e))

    def _load_rx_list(self):
        for i in self.tree_rx.get_children():
            self.tree_rx.delete(i)
        for r in self.rx.danh_sach() or []:
            self.tree_rx.insert(
                "",
                "end",
                values=(
                    r["id"],
                    r["patient_name"],
                    r["bac_si"],
                    r["chan_doan"],
                    r["ngay_tao"],
                ),
            )

    def _load_items_of_selected(self):
        sel = self.tree_rx.selection()
        if not sel:
            return
        rid = self.tree_rx.item(sel[0])["values"][0]
        for i in self.tree_rx_items.get_children():
            self.tree_rx_items.delete(i)
        for it in self.rx.danh_sach_dong(rid) or []:
            self.tree_rx_items.insert(
                "",
                "end",
                values=(it["id"], it["ten_thuoc"], it["lieu_luong"], it["so_luong"]),
            )

    def _delete_rx(self):
        sel = self.tree_rx.selection()
        if not sel:
            return
        rid = self.tree_rx.item(sel[0])["values"][0]
        if messagebox.askyesno("Xác nhận", "Xóa đơn này?"):
            self.rx.xoa_don(rid)
            self._load_rx_list()
            for i in self.tree_rx_items.get_children():
                self.tree_rx_items.delete(i)
