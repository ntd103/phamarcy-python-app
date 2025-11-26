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
        self._build_ui()
        self._load_patients()
        self._load_rx_list()

    def _build_ui(self):
        container = tk.Frame(self.parent, bg="#ecf0f1")
        container.pack(fill="both", expand=True)

        # Left: create/edit prescription
        left = tk.Frame(container, bg="#ecf0f1")
        left.pack(side="left", fill="both", expand=True, padx=20, pady=20)
        
        # Form header
        form_header = tk.Frame(left, bg="#2c3e50", height=50)
        form_header.pack(fill="x", pady=(0,10))
        form_header.pack_propagate(False)
        tk.Label(form_header, text="Tạo đơn thuốc", font=("Segoe UI", 14, "bold"), 
                bg="#2c3e50", fg="white").pack(anchor="w", padx=15, pady=10)

        # Form container with white background
        form_container = tk.Frame(left, bg="white", relief="solid", bd=1)
        form_container.pack(fill="x", pady=(0,15))
        
        form = tk.Frame(form_container, bg="white")
        form.pack(fill="both", padx=15, pady=15)

        self.patient_var = tk.StringVar()
        self.doctor_var = tk.StringVar()
        self.diagnosis_var = tk.StringVar()
        self.note_var = tk.StringVar()

        # Sử dụng grid layout để align đều
        labels = ["Bệnh nhân:", "Bác sĩ:", "Chẩn đoán:", "Ghi chú:"]
        
        style = ttk.Style()
        style.configure("Custom.TCombobox", padding=5)
        style.configure("Custom.TEntry", padding=5)
        
        # Row 0: Bệnh nhân
        tk.Label(form, text="Bệnh nhân:", bg="white", font=("Segoe UI", 10), anchor="w").grid(row=0, column=0, sticky="w", pady=8, padx=(0,10))
        self.cb_patient = ttk.Combobox(form, textvariable=self.patient_var, state="readonly", 
                                      style="Custom.TCombobox", font=("Segoe UI", 10))
        self.cb_patient.grid(row=0, column=1, sticky="ew", pady=8)
        
        # Row 1: Bác sĩ
        tk.Label(form, text="Bác sĩ:", bg="white", font=("Segoe UI", 10), anchor="w").grid(row=1, column=0, sticky="w", pady=8, padx=(0,10))
        ttk.Entry(form, textvariable=self.doctor_var, font=("Segoe UI", 10)).grid(row=1, column=1, sticky="ew", pady=8)
        
        # Row 2: Chẩn đoán
        tk.Label(form, text="Chẩn đoán:", bg="white", font=("Segoe UI", 10), anchor="w").grid(row=2, column=0, sticky="w", pady=8, padx=(0,10))
        ttk.Entry(form, textvariable=self.diagnosis_var, font=("Segoe UI", 10)).grid(row=2, column=1, sticky="ew", pady=8)
        
        # Row 3: Ghi chú
        tk.Label(form, text="Ghi chú:", bg="white", font=("Segoe UI", 10), anchor="w").grid(row=3, column=0, sticky="w", pady=8, padx=(0,10))
        ttk.Entry(form, textvariable=self.note_var, font=("Segoe UI", 10)).grid(row=3, column=1, sticky="ew", pady=8)
        
        # Cấu hình grid để column 1 expand
        form.grid_columnconfigure(1, weight=1)

        # Items adding area with modern styling
        items_header = tk.Frame(left, bg="#34495e", height=40)
        items_header.pack(fill="x", pady=(0,0))
        items_header.pack_propagate(False)
        tk.Label(items_header, text="Thêm thuốc vào đơn", font=("Segoe UI", 12, "bold"), 
                bg="#34495e", fg="white").pack(anchor="w", padx=15, pady=8)
        
        items = tk.Frame(left, bg="white", relief="solid", bd=1)
        items.pack(fill="both", expand=True)

        top = tk.Frame(items, bg="white")
        top.pack(fill="x", pady=10, padx=15)
        self.search_var = tk.StringVar()
        tk.Label(top, text="Tìm thuốc:", bg="white", font=("Segoe UI", 10)).pack(side="left")
        search_entry = ttk.Entry(top, textvariable=self.search_var, width=28, font=("Segoe UI", 10))
        search_entry.pack(side="left", padx=8)
        self._create_button(top, "🔍 Tìm", self._load_drugs, "#3498db").pack(side="left")

        cols = ("id","ten","gia","sl")
        drug_frame = tk.Frame(items, bg="white")
        drug_frame.pack(fill="x", padx=15, pady=(0,10))
        self.tree_drug = ttk.Treeview(drug_frame, columns=cols, show="headings", height=6)
        for c, label, w, a in [("id","ID",60,"center"),("ten","Tên",220,"w"),("gia","Giá",90,"e"),("sl","SL",70,"e")]:
            self.tree_drug.heading(c, text=label)
            self.tree_drug.column(c, width=w, anchor=a)
        drug_scroll = ttk.Scrollbar(drug_frame, orient="vertical", command=self.tree_drug.yview)
        self.tree_drug.configure(yscrollcommand=drug_scroll.set)
        self.tree_drug.pack(side="left", fill="both", expand=True)
        drug_scroll.pack(side="right", fill="y")

        edit = tk.Frame(items, bg="white")
        edit.pack(fill="x", pady=(0,10), padx=15)
        self.dosage_var = tk.StringVar()
        self.qty_var = tk.StringVar(value="1")
        tk.Label(edit, text="Liều dùng:", bg="white", font=("Segoe UI", 10)).pack(side="left")
        ttk.Entry(edit, textvariable=self.dosage_var, width=18, font=("Segoe UI", 10)).pack(side="left", padx=8)
        tk.Label(edit, text="Số lượng:", bg="white", font=("Segoe UI", 10)).pack(side="left", padx=(10,0))
        ttk.Entry(edit, textvariable=self.qty_var, width=8, font=("Segoe UI", 10)).pack(side="left", padx=8)
        self._create_button(edit, "➕ Thêm dòng", self._add_item_local, "#27ae60").pack(side="left")

        cols2 = ("drug_id","ten","dosage","qty")
        items_frame = tk.Frame(items, bg="white")
        items_frame.pack(fill="both", expand=True, padx=15, pady=(0,15))
        self.tree_items = ttk.Treeview(items_frame, columns=cols2, show="headings", height=6)
        for c, label, w, a in [("drug_id","ID",60,"center"),("ten","Tên",220,"w"),("dosage","Liều",120,"w"),("qty","SL",60,"e")]:
            self.tree_items.heading(c, text=label)
            self.tree_items.column(c, width=w, anchor=a)
        items_scroll = ttk.Scrollbar(items_frame, orient="vertical", command=self.tree_items.yview)
        self.tree_items.configure(yscrollcommand=items_scroll.set)
        self.tree_items.pack(side="left", fill="both", expand=True)
        items_scroll.pack(side="right", fill="y")

        actions = tk.Frame(left, bg="#ecf0f1")
        actions.pack(fill="x", pady=(10,0))
        self._create_button(actions, "✅ Tạo đơn", self._create_rx, "#27ae60", width=12).pack(side="left", padx=(0,8))
        self._create_button(actions, "🗑 Xóa dòng", self._remove_item_local, "#e74c3c", width=12).pack(side="left", padx=(0,8))
        self._create_button(actions, "🗑 Xóa danh sách", self._clear_items_local, "#c0392b", width=15).pack(side="left")

        # Right: list prescriptions + items
        right = tk.Frame(container, bg="#ecf0f1")
        right.pack(side="left", fill="both", expand=True, padx=(0,20), pady=20)
        
        # List header
        list_header = tk.Frame(right, bg="#2c3e50", height=50)
        list_header.pack(fill="x", pady=(0,10))
        list_header.pack_propagate(False)
        tk.Label(list_header, text="Danh sách đơn thuốc", font=("Segoe UI", 14, "bold"), 
                bg="#2c3e50", fg="white").pack(anchor="w", padx=15, pady=10)

        # Prescription list container
        rx_container = tk.Frame(right, bg="white", relief="solid", bd=1)
        rx_container.pack(fill="x", pady=(0,15))
        
        cols3 = ("id","patient","doctor","diag","created")
        rx_frame = tk.Frame(rx_container, bg="white")
        rx_frame.pack(fill="x", padx=10, pady=10)
        self.tree_rx = ttk.Treeview(rx_frame, columns=cols3, show="headings", height=8)
        for c, label, w, a in [("id","ID",60,"center"),("patient","Bệnh nhân",180,"w"),("doctor","Bác sĩ",120,"w"),("diag","Chẩn đoán",200,"w"),("created","Ngày tạo",120,"w")]:
            self.tree_rx.heading(c, text=label)
            self.tree_rx.column(c, width=w, anchor=a)
        rx_scroll = ttk.Scrollbar(rx_frame, orient="vertical", command=self.tree_rx.yview)
        self.tree_rx.configure(yscrollcommand=rx_scroll.set)
        self.tree_rx.pack(side="left", fill="both", expand=True)
        rx_scroll.pack(side="right", fill="y")

        rx_actions = tk.Frame(right, bg="#ecf0f1")
        rx_actions.pack(fill="x", pady=(0,15))
        self._create_button(rx_actions, "👁 Xem chi tiết", self._load_items_of_selected, "#3498db", width=15).pack(side="left", padx=(0,8))
        self._create_button(rx_actions, "🗑 Xóa đơn", self._delete_rx, "#e74c3c", width=12).pack(side="left")

        # Items detail container
        detail_header = tk.Frame(right, bg="#34495e", height=40)
        detail_header.pack(fill="x", pady=(0,0))
        detail_header.pack_propagate(False)
        tk.Label(detail_header, text="Chi tiết đơn thuốc", font=("Segoe UI", 12, "bold"), 
                bg="#34495e", fg="white").pack(anchor="w", padx=15, pady=8)
        
        detail_container = tk.Frame(right, bg="white", relief="solid", bd=1)
        detail_container.pack(fill="both", expand=True)
        
        cols4 = ("id","ten","dosage","qty")
        detail_frame = tk.Frame(detail_container, bg="white")
        detail_frame.pack(fill="both", expand=True, padx=10, pady=10)
        self.tree_rx_items = ttk.Treeview(detail_frame, columns=cols4, show="headings")
        for c, label, w, a in [("id","ID",60,"center"),("ten","Thuốc",200,"w"),("dosage","Liều",150,"w"),("qty","SL",80,"e")]:
            self.tree_rx_items.heading(c, text=label)
            self.tree_rx_items.column(c, width=w, anchor=a)
        detail_scroll = ttk.Scrollbar(detail_frame, orient="vertical", command=self.tree_rx_items.yview)
        self.tree_rx_items.configure(yscrollcommand=detail_scroll.set)
        self.tree_rx_items.pack(side="left", fill="both", expand=True)
        detail_scroll.pack(side="right", fill="y")

        self.local_items = []  # tạm thời trước khi tạo đơn

    def _create_button(self, parent, text, command, color, width=None):
        """Tạo button với hover effect"""
        btn = tk.Button(
            parent, text=text, command=command,
            bg=color, fg="white", font=("Segoe UI", 10, "bold"),
            relief="flat", cursor="hand2", bd=0, padx=15, pady=8
        )
        if width:
            btn.config(width=width)
        
        # Hover effect
        def on_enter(e):
            btn.config(bg=self._darken_color(color))
        def on_leave(e):
            btn.config(bg=color)
        
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        return btn
    
    def _darken_color(self, hex_color):
        """Làm tối màu cho hover effect"""
        hex_color = hex_color.lstrip('#')
        r, g, b = int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
        r, g, b = max(0, r-30), max(0, g-30), max(0, b-30)
        return f'#{r:02x}{g:02x}{b:02x}'

    def _load_patients(self):
        rows = self.pat.lay_tat_ca() or []
        names = [f"{r[0]} - {r[1]}" for r in rows]
        self.cb_patient["values"] = names
        if names:
            self.cb_patient.current(0)

    def _load_drugs(self):
        for i in self.tree_drug.get_children():
            self.tree_drug.delete(i)
        keyword = self.search_var.get().strip().lower()
        for r in self.drug.lay_tat_ca() or []:
            rid, ten, gia, sl = r[0], r[1], int(float(r[8] or 0)), int(r[12] or 0)
            # Chỉ hiển thị thuốc còn hạn (sl > 0 từ batch còn hạn)
            if sl <= 0:
                continue
            if keyword and keyword not in (ten or "").lower():
                continue
            self.tree_drug.insert("", "end", values=(rid, ten, f"{gia:,}", sl))

    def _add_item_local(self):
        sel = self.tree_drug.selection()
        if not sel:
            messagebox.showinfo("Thông báo", "Chọn thuốc cần thêm.")
            return
        values = self.tree_drug.item(sel[0])["values"]
        drug_id, ten, gia_str, sl_available = values[0], values[1], values[2], values[3]
        
        try:
            qty = int(float(self.qty_var.get().strip() or "1"))
        except Exception:
            qty = 1
        if qty <= 0:
            messagebox.showwarning("Lỗi dữ liệu", "Số lượng phải > 0.")
            return
        
        # Kiểm tra tồn kho còn hạn
        if sl_available <= 0:
            messagebox.showerror("Hết hàng", 
                f"Thuốc '{ten}' hiện KHÔNG CÒN hàng có hạn sử dụng hợp lệ.\n\n"
                "Không thể thêm vào đơn thuốc.")
            return
        
        if qty > sl_available:
            messagebox.showwarning("Không đủ hàng", 
                f"Thuốc '{ten}' chỉ còn {sl_available} đơn vị có hạn sử dụng hợp lệ.\n\n"
                f"Bạn đang yêu cầu {qty} đơn vị.")
            return
        
        dosage = self.dosage_var.get().strip()
        self.local_items.append((drug_id, ten, dosage, qty))
        self._refresh_local_items()

    def _remove_item_local(self):
        sel = self.tree_items.selection()
        if not sel:
            return
        idx = self.tree_items.index(sel[0])
        if 0 <= idx < len(self.local_items):
            self.local_items.pop(idx)
            self._refresh_local_items()

    def _clear_items_local(self):
        self.local_items.clear()
        self._refresh_local_items()

    def _refresh_local_items(self):
        for i in self.tree_items.get_children():
            self.tree_items.delete(i)
        for d in self.local_items:
            self.tree_items.insert("", "end", values=d)

    def _parse_patient_id(self):
        val = self.patient_var.get().strip()
        if not val or "-" not in val:
            return None
        try:
            return int(val.split("-", 1)[0].strip())
        except Exception:
            return None

    def _create_rx(self):
        patient_id = self._parse_patient_id()
        if not patient_id:
            messagebox.showwarning("Thiếu dữ liệu", "Vui lòng chọn bệnh nhân.")
            return
        if not self.local_items:
            messagebox.showwarning("Thiếu dữ liệu", "Vui lòng thêm ít nhất 1 dòng thuốc.")
            return
        rx_id = self.rx.tao_don(patient_id, self.doctor_var.get().strip(), self.diagnosis_var.get().strip(), self.note_var.get().strip())
        try:
            for (drug_id, _ten, dosage, qty) in self.local_items:
                self.rx.them_dong(rx_id, drug_id, dosage, qty, "")
            messagebox.showinfo("Thành công", f"Đã tạo đơn #{rx_id}")
            self.local_items.clear()
            self._refresh_local_items()
            self._load_rx_list()
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể tạo đơn: {e}")

    def _load_rx_list(self):
        for i in self.tree_rx.get_children():
            self.tree_rx.delete(i)
        for r in self.rx.danh_sach() or []:
            # r: id, patient_name, doctor, diagnosis, note, created_at
            self.tree_rx.insert("", "end", values=(r[0], r[1], r[2], r[3], r[5]))

    def _get_selected_rx_id(self):
        sel = self.tree_rx.selection()
        if not sel:
            messagebox.showinfo("Thông báo", "Chọn đơn thuốc.")
            return None
        return self.tree_rx.item(sel[0])["values"][0]

    def _load_items_of_selected(self):
        rx_id = self._get_selected_rx_id()
        if not rx_id:
            return
        for i in self.tree_rx_items.get_children():
            self.tree_rx_items.delete(i)
        for it in self.rx.danh_sach_dong(rx_id) or []:
            # it: id, drug_id, ten_thuoc, dosage, quantity, instruction
            self.tree_rx_items.insert("", "end", values=(it[0], it[2], it[3], it[4]))

    def _delete_rx(self):
        rx_id = self._get_selected_rx_id()
        if not rx_id:
            return
        if not messagebox.askyesno("Xác nhận", f"Xóa đơn #{rx_id}?"):
            return
        self.rx.xoa_don(rx_id)
        self._load_rx_list()
        for i in self.tree_rx_items.get_children():
            self.tree_rx_items.delete(i)
