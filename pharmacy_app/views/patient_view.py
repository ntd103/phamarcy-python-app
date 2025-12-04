"""Refactored Patient View using base classes"""
import tkinter as tk
from tkinter import ttk, messagebox
try:
    from tkcalendar import DateEntry
except ImportError:
    DateEntry = None
from controller.patient_controller import PatientController
from views.base import BaseTableView


class PatientView(BaseTableView):
    """Patient management view - refactored version"""
    
    def __init__(self, parent):
        super().__init__(parent)
        self.ctrl = PatientController()
        self.search_var = tk.StringVar()
        self.main = getattr(parent, "master", None)
        self.current_id = None
        
        # Form variables
        self.name_var = tk.StringVar()
        self.dob_var = tk.StringVar()
        self.gender_var = tk.StringVar()
        self.phone_var = tk.StringVar()
        self.addr_var = tk.StringVar()
        
        self._build_ui()
        self._load()
    
    def _build_ui(self):
        """Build patient management UI"""
        # Header (parent already cleared by main.py's clear_content)
        self._create_header("👥 Quản lý Bệnh nhân", bg_color="#2c3e50", show_user=False)
        
        # Subtitle
        subtitle = tk.Frame(self.parent, bg="#2c3e50")
        subtitle.pack(fill="x", pady=(0, 5))
        tk.Label(
            subtitle,
            text="Quản lý thông tin bệnh nhân và lịch sử khám",
            font=("Segoe UI", 10),
            bg="#2c3e50",
            fg="#bdc3c7",
        ).pack(anchor="w", padx=30)
        
        # Toolbar
        self._build_toolbar()
        
        # Form panel
        self._build_form()
        
        # Data table
        self._build_table()
    
    def _build_toolbar(self):
        """Build toolbar with search and action buttons"""
        toolbar = tk.Frame(self.parent, bg="#ecf0f1", height=70)
        toolbar.pack(fill="x", padx=20, pady=(10, 0))
        toolbar.pack_propagate(False)
        
        # Search section
        search_frame = tk.Frame(toolbar, bg="#ecf0f1")
        search_frame.pack(side="left", padx=10, pady=12)
        
        tk.Label(search_frame, text="🔍", font=("Arial", 14), bg="#ecf0f1").pack(side="left", padx=(0, 3))
        ttk.Entry(search_frame, textvariable=self.search_var, width=28, font=("Arial", 10)).pack(side="left", padx=5)
        
        btn_search = self._create_button_with_hover(
            search_frame,
            text="Tìm kiếm",
            command=self._load,
            bg="#3498db",
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            padx=12,
            pady=5
        )
        btn_search.pack(side="left", padx=5)
        
        # Action buttons
        btn_frame = tk.Frame(toolbar, bg="#ecf0f1")
        btn_frame.pack(side="right", padx=10, pady=8)
        
        actions = [
            ("➕ Thêm", "#27ae60", "#229954", self._reset_form),
            ("✏️ Sửa", "#f39c12", "#e67e22", self._open_edit),
            ("🗑️ Xóa", "#e74c3c", "#c0392b", self._delete),
            ("🔄 Làm mới", "#95a5a6", "#7f8c8d", self._load),
        ]
        
        self.action_buttons = {}
        for text, normal, hover, cmd in actions:
            btn = self._create_button_with_hover(
                btn_frame,
                text=text,
                command=cmd,
                bg=normal,
                fg="white",
                hover_bg=hover,
                font=("Arial", 9, "bold"),
                relief="flat",
                padx=8,
                pady=6
            )
            btn.pack(side="left", padx=2)
            self.action_buttons[text] = btn
    
    def _build_form(self):
        """Build patient form"""
        form_panel = tk.Frame(self.parent, bg="#ecf0f1")
        form_panel.pack(fill="x", padx=20, pady=(0, 10))
        
        # Form header
        form_header = tk.Frame(form_panel, bg="#3498db")
        form_header.pack(fill="x")
        tk.Label(
            form_header,
            text="📋 Thông tin bệnh nhân",
            font=("Segoe UI", 12, "bold"),
            bg="#3498db",
            fg="white",
        ).pack(pady=10)
        
        # Form content
        form = tk.Frame(form_panel, bg="white", bd=1, relief="solid")
        form.pack(fill="x")
        
        # Helper function for form fields
        def create_field(label_txt, var, width=35, is_combo=False, values=None):
            row = tk.Frame(form, bg="white")
            row.pack(fill="x", padx=12, pady=8)
            tk.Label(
                row,
                text=label_txt,
                font=("Arial", 9, "bold"),
                bg="white",
                fg="#2c3e50",
                width=12,
                anchor="w",
            ).pack(side="left")
            if is_combo:
                cb = ttk.Combobox(row, textvariable=var, values=values or [], state="readonly", width=32, font=("Arial", 9))
                cb.pack(side="left", fill="x", expand=True)
                return cb
            else:
                ent = ttk.Entry(row, textvariable=var, width=width, font=("Arial", 9))
                ent.pack(side="left", fill="x", expand=True)
                return ent
        
        # Form fields
        create_field("Họ tên", self.name_var)
        
        # Date of birth with DateEntry if available
        row_dob = tk.Frame(form, bg="white")
        row_dob.pack(fill="x", padx=12, pady=8)
        tk.Label(row_dob, text="Ngày sinh", font=("Arial", 9, "bold"), bg="white", fg="#2c3e50", width=12, anchor="w").pack(side="left")
        if DateEntry:
            DateEntry(row_dob, textvariable=self.dob_var, date_pattern="yyyy-mm-dd", width=18, font=("Arial", 9)).pack(side="left", padx=(0, 5))
        else:
            ttk.Entry(row_dob, textvariable=self.dob_var, width=20, font=("Arial", 9)).pack(side="left", fill="x", expand=True)
        
        create_field("Giới tính", self.gender_var, is_combo=True, values=["Nam", "Nữ", "Khác"])
        create_field("Điện thoại", self.phone_var)
        create_field("Địa chỉ", self.addr_var)
        
        # Form action buttons
        btns = tk.Frame(form, bg="white")
        btns.pack(fill="x", padx=12, pady=10)
        
        btn_new = self._create_button_with_hover(
            btns,
            text="➕ Mới",
            command=self._reset_form,
            bg="#95a5a6",
            hover_bg="#7f8c8d",
            fg="white",
            font=("Arial", 9, "bold"),
            relief="flat",
            padx=12,
            pady=6
        )
        btn_new.pack(side="left", padx=3)
        
        btn_save = self._create_button_with_hover(
            btns,
            text="💾 Lưu",
            command=self._save_form,
            bg="#27ae60",
            hover_bg="#229954",
            fg="white",
            font=("Arial", 9, "bold"),
            relief="flat",
            padx=12,
            pady=6
        )
        btn_save.pack(side="left", padx=3)
    
    def _build_table(self):
        """Build patient data table"""
        body = tk.Frame(self.parent, bg="#ecf0f1")
        body.pack(fill="both", expand=True, padx=20, pady=(0, 15))
        
        # Configure treeview style
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", font=("Arial", 10), rowheight=28, background="#ffffff", fieldbackground="#ffffff")
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#2c3e50", foreground="white")
        style.map("Treeview", background=[("selected", "#3498db")], foreground=[("selected", "white")])
        
        # Create treeview
        cols = ("id", "name", "dob", "gender", "phone", "address", "points")
        column_configs = [
            ("id", "ID", 50, "center"),
            ("name", "Họ tên", 180, "w"),
            ("dob", "Ngày sinh", 100, "w"),
            ("gender", "Giới tính", 80, "center"),
            ("phone", "Điện thoại", 120, "w"),
            ("phone", "Điện thoại", 120, "w"),
            ("address", "Địa chỉ", 250, "w"),
            ("points", "Điểm", 60, "center"),
        ]
        
        self.tree = self._create_treeview(body, cols, column_configs)
        self.tree.config(height=10)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
    
    def _on_select(self, event=None):
        """Handle row selection"""
        item = self._get_selected_item(self.tree)
        if item:
            self._populate_form(item["values"])
            # Enable edit/delete buttons
            if hasattr(self, 'action_buttons'):
                self.action_buttons["✏️ Sửa"].config(state="normal")
                self.action_buttons["🗑️ Xóa"].config(state="normal")
        else:
            # Disable buttons
            if hasattr(self, 'action_buttons'):
                self.action_buttons["✏️ Sửa"].config(state="disabled")
                self.action_buttons["🗑️ Xóa"].config(state="disabled")
    
    def _load(self):
        """Load patients from database"""
        self._clear_tree(self.tree)
        rows = self.ctrl.lay_tat_ca() or []
        keyword = self.search_var.get().strip().lower()
        
        for r in rows:
            if keyword and keyword not in (r['ten_benh_nhan'] or "").lower():
                continue
            # Extract values in order for Treeview
            values = (
                r['id'], 
                r['ten_benh_nhan'], 
                r['ngay_sinh'], 
                r['gioi_tinh'], 
                r['so_dien_thoai'], 
                r['dia_chi'], 
                r['diem_tich_luy']
            )
            self.tree.insert("", "end", values=values)
    
    def _open_edit(self):
        """Open edit mode"""
        values = self._get_selected_value(self.tree, None)
        if values:
            item = self._get_selected_item(self.tree)
            self._populate_form(item["values"])
        else:
            self._show_info("Vui lòng chọn bệnh nhân.")
    
    def _populate_form(self, item):
        """Populate form with patient data"""
        self.current_id = item[0]
        self.name_var.set(item[1] or "")
        self.dob_var.set(item[2] or "")
        self.gender_var.set(item[3] or "")
        self.phone_var.set(item[4] or "")
        self.addr_var.set(item[5] or "")
    
    def _reset_form(self):
        """Reset form to empty state"""
        self.current_id = None
        self.name_var.set("")
        self.dob_var.set("")
        self.gender_var.set("")
        self.phone_var.set("")
        self.addr_var.set("")
        
        # Disable edit/delete buttons
        if hasattr(self, 'action_buttons'):
            self.action_buttons["✏️ Sửa"].config(state="disabled")
            self.action_buttons["🗑️ Xóa"].config(state="disabled")
    
    def _save_form(self):
        """Save patient data"""
        name = self.name_var.get().strip()
        if not name:
            self._show_warning("Vui lòng nhập họ tên.")
            return
            
        phone = self.phone_var.get().strip()
        if phone and not phone.isdigit():
            self._show_warning("Số điện thoại phải là số!")
            return
            
        dob = self.dob_var.get().strip()
        if dob:
            try:
                from datetime import datetime
                datetime.strptime(dob, "%Y-%m-%d")
            except ValueError:
                self._show_warning("Ngày sinh không hợp lệ (YYYY-MM-DD)!")
                return
        
        try:
            if self.current_id:
                self.ctrl.cap_nhat(
                    self.current_id,
                    name,
                    self.dob_var.get().strip(),
                    self.gender_var.get().strip(),
                    self.phone_var.get().strip(),
                    self.addr_var.get().strip()
                )
                self._show_success("✅ Đã cập nhật thông tin bệnh nhân!")
            else:
                self.ctrl.them(
                    name,
                    self.dob_var.get().strip(),
                    self.gender_var.get().strip(),
                    self.phone_var.get().strip(),
                    self.addr_var.get().strip()
                )
                self._show_success("✅ Đã thêm bệnh nhân mới!")
                self._reset_form()
            
            self._load()
        except Exception as e:
            self._show_error(f"❌ Không thể lưu: {e}")
    
    def _delete(self):
        """Delete selected patient"""
        patient_id = self._get_selected_value(self.tree, 0)
        if not patient_id:
            self._show_info("Vui lòng chọn bệnh nhân.")
            return
        
        if not messagebox.askyesno("Xác nhận", "Xóa bệnh nhân đã chọn?"):
            return
        
        try:
            self.ctrl.xoa(patient_id)
            self._show_success("Đã xóa bệnh nhân.")
            self._load()
            self._reset_form()
        except Exception as e:
            self._show_error(f"Không thể xóa: {e}")
