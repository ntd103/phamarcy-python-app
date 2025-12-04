"""Refactored Employee View using base classes"""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from controller.nhanvien_controller import NhanVienController
try:
    from tkcalendar import DateEntry
except Exception:
    DateEntry = None
from views.base import BaseTableView


class EmployeeView(BaseTableView):
    """Employee management view - admin only"""
    
    def __init__(self, parent, current_user=None):
        super().__init__(parent, current_user)
        self.user_role = self.current_user.get("role", "employee")
        self.controller = NhanVienController()
        self.selected_employee_id = None
        self.search_var = tk.StringVar()
        
        if not self._is_admin():
            self._show_access_denied()
            return
        
        self._build_ui()
    
    def _show_access_denied(self):
        """Show access denied message"""
        tk.Label(
            self.parent,
            text="⛔ Bạn không có quyền truy cập chức năng này!",
            font=("Segoe UI", 16, "bold"),
            fg="#e74c3c"
        ).pack(pady=100)
    
    def _build_ui(self):
        """Build employee management UI"""
        # Header (parent already cleared by manage_view)
        self._create_header("👥 Quản lý Nhân viên", bg_color="#2c3e50", show_user=False)
        
        self._build_toolbar()
        self._build_table()
        self.load_employees()
    
    def _build_toolbar(self):
        """Build toolbar with search and actions"""
        toolbar = tk.Frame(self.parent, bg="#ecf0f1", height=70)
        toolbar.pack(fill="x", padx=20, pady=(10, 0))
        toolbar.pack_propagate(False)
        
        # Search section
        search_frame = tk.Frame(toolbar, bg="#ecf0f1")
        search_frame.pack(side="left", padx=10, pady=10)
        
        tk.Label(search_frame, text="🔍", font=("Arial", 14), bg="#ecf0f1").pack(side="left")
        ttk.Entry(search_frame, textvariable=self.search_var, width=30, font=("Arial", 11)).pack(side="left", padx=5)
        
        btn_search = self._create_button_with_hover(
            search_frame,
            text="Tìm kiếm",
            command=self.search_employee,
            bg="#3498db",
            hover_bg="#2980b9",
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            padx=15,
            pady=5
        )
        btn_search.pack(side="left", padx=5)
        
        # Action buttons
        btn_frame = tk.Frame(toolbar, bg="#ecf0f1")
        btn_frame.pack(side="right", padx=10)
        
        actions = [
            ("➕ Thêm", "#27ae60", "#229954", self.open_add_employee),
            ("✏️ Sửa", "#f39c12", "#e67e22", self.open_edit_employee),
            ("🗑️ Xóa", "#e74c3c", "#c0392b", self.delete_employee),
            ("🔄 Làm mới", "#95a5a6", "#7f8c8d", self.load_employees),
        ]
        
        for text, normal, hover, cmd in actions:
            btn = self._create_button_with_hover(
                btn_frame,
                text=text,
                command=cmd,
                bg=normal,
                hover_bg=hover,
                fg="white",
                font=("Arial", 9, "bold"),
                relief="flat",
                padx=10,
                pady=6
            )
            btn.pack(side="left", padx=3)
    
    def _build_table(self):
        """Build employee data table"""
        body = tk.Frame(self.parent, bg="#ecf0f1")
        body.pack(fill="both", expand=True, padx=20, pady=15)
        
        # Configure style
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", font=("Arial", 10), rowheight=28)
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#2c3e50", foreground="white")
        style.map("Treeview", background=[("selected", "#3498db")], foreground=[("selected", "white")])
        
        cols = ("id", "name", "position", "phone", "email", "address", "salary")
        column_configs = [
            ("id", "ID", 50, "center"),
            ("name", "Họ tên", 160, "w"),
            ("position", "Chức vụ", 120, "w"),
            ("phone", "Điện thoại", 110, "w"),
            ("email", "Email", 180, "w"),
            ("address", "Địa chỉ", 200, "w"),
            ("salary", "Lương", 100, "e"),
        ]
        
        self.tree = self._create_treeview(body, cols, column_configs)
        self.tree.config(height=15)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
    
    def _on_select(self, event=None):
        """Handle row selection"""
        item = self._get_selected_item(self.tree)
        if item:
            self.selected_employee_id = item["values"][0]
    
    def load_employees(self):
        """Load all employees"""
        self._clear_tree(self.tree)
        
        try:
            employees = self.controller.lay_tat_ca() or []
            for emp in employees:
                # emp is now a dict
                eid = emp['id']
                name = emp['ten'] or ""
                position = emp['chuc_vu'] or ""
                phone = emp['so_dien_thoai'] or ""
                email = emp['email'] or ""
                address = emp['dia_chi'] or ""
                salary = f"{float(emp['luong']):,.0f}" if emp['luong'] else "0"
                
                self.tree.insert("", "end", values=(eid, name, position, phone, email, address, salary))
        except Exception as e:
            self._show_error(f"Không thể tải danh sách nhân viên: {e}")
    
    def search_employee(self):
        """Search employees by keyword"""
        self._clear_tree(self.tree)
        keyword = self.search_var.get().strip().lower()
        
        try:
            employees = self.controller.lay_tat_ca() or []
            for emp in employees:
                eid = emp['id']
                name = (emp['ten'] or "").lower()
                position = (emp['chuc_vu'] or "").lower()
                phone = (emp['so_dien_thoai'] or "").lower()
                
                if keyword and keyword not in name and keyword not in position and keyword not in phone:
                    continue
                
                display_name = emp['ten'] or ""
                display_pos = emp['chuc_vu'] or ""
                display_phone = emp['so_dien_thoai'] or ""
                display_email = emp['email'] or ""
                display_addr = emp['dia_chi'] or ""
                display_salary = f"{float(emp['luong']):,.0f}" if emp['luong'] else "0"
                
                self.tree.insert("", "end", values=(eid, display_name, display_pos, 
                                                   display_phone, display_email, display_addr, display_salary))
        except Exception as e:
            self._show_error(f"Lỗi tìm kiếm: {e}")
    
    def open_add_employee(self):
        """Open dialog to add new employee"""
        win = tk.Toplevel(self.parent)
        win.title("➕ Thêm nhân viên mới")
        win.geometry("500x450")
        win.resizable(False, False)
        
        # Header
        header = tk.Frame(win, bg="#2c3e50", height=60)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(
            header,
            text="➕ Thêm nhân viên mới",
            font=("Segoe UI", 14, "bold"),
            bg="#2c3e50",
            fg="white",
        ).pack(pady=15)
        
        # Form
        form = tk.Frame(win, bg="#ecf0f1")
        form.pack(fill="both", expand=True, padx=20, pady=15)
        
        vars_dict = {}
        
        def create_field(label_txt, key):
            fr = tk.Frame(form, bg="#ecf0f1")
            fr.pack(fill="x", pady=6)
            tk.Label(fr, text=label_txt, font=("Arial", 9, "bold"), bg="#ecf0f1",
                    fg="#2c3e50", width=15, anchor="w").pack(side="left")
            var = tk.StringVar()
            ent = ttk.Entry(fr, textvariable=var, font=("Arial", 10), width=30)
            ent.pack(side="left", fill="x", expand=True)
            vars_dict[key] = var
            return var
        
        create_field("Họ tên:", "name")
        create_field("Chức vụ:", "position")
        create_field("Điện thoại:", "phone")
        create_field("Email:", "email")
        create_field("Địa chỉ:", "address")
        create_field("Lương:", "salary")
        
        # Buttons
        btns = tk.Frame(win, bg="#ecf0f1")
        btns.pack(fill="x", padx=20, pady=15)
        
        def submit():
            name = vars_dict["name"].get().strip()
            if not name:
                self._show_warning("Vui lòng nhập họ tên!")
                return
            
            # Validate inputs
            try:
                salary = float(vars_dict["salary"].get().strip() or 0)
                if salary < 0:
                    self._show_warning("Lương không được âm!")
                    return
            except ValueError:
                self._show_warning("Lương phải là số!")
                return
            
            phone = vars_dict["phone"].get().strip()
            if phone and not phone.isdigit():
                self._show_warning("Số điện thoại phải là số!")
                return
                
            email = vars_dict["email"].get().strip()
            if email and "@" not in email:
                self._show_warning("Email không hợp lệ!")
                return
            
            try:
                self.controller.them(
                    name,
                    vars_dict["position"].get().strip(),
                    phone,
                    email,
                    vars_dict["address"].get().strip(),
                    salary
                )
                self._show_success("✅ Đã thêm nhân viên mới!")
                win.destroy()
                self.load_employees()
            except Exception as e:
                self._show_error(f"Không thể thêm: {e}")
        
        self._create_button_with_hover(btns, text="💾 Lưu", command=submit, bg="#27ae60",
                                      hover_bg="#229954", fg="white", font=("Arial", 10, "bold"),
                                      relief="flat", padx=20, pady=8).pack(side="left", padx=5)
        
        self._create_button_with_hover(btns, text="❌ Hủy", command=win.destroy, bg="#95a5a6",
                                      hover_bg="#7f8c8d", fg="white", font=("Arial", 10, "bold"),
                                      relief="flat", padx=20, pady=8).pack(side="left", padx=5)
    
    def open_edit_employee(self):
        """Open dialog to edit selected employee"""
        if not self.selected_employee_id:
            self._show_info("Vui lòng chọn nhân viên cần sửa.")
            return
        
        # Get employee data
        try:
            employees = self.controller.lay_tat_ca() or []
            emp_data = None
            for emp in employees:
                if emp['id'] == self.selected_employee_id:
                    emp_data = emp
                    break
            
            if not emp_data:
                self._show_error("Không tìm thấy nhân viên.")
                return
        except Exception as e:
            self._show_error(f"Không thể lấy thông tin: {e}")
            return
        
        win = tk.Toplevel(self.parent)
        win.title("✏️ Sửa thông tin nhân viên")
        win.geometry("500x450")
        
        # Header
        header = tk.Frame(win, bg="#2c3e50", height=60)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="✏️ Sửa thông tin nhân viên", font=("Segoe UI", 14, "bold"),
                bg="#2c3e50", fg="white").pack(pady=15)
        
        # Form
        form = tk.Frame(win, bg="#ecf0f1")
        form.pack(fill="both", expand=True, padx=20, pady=15)
        
        vars_dict = {}
        fields = [
            ("Họ tên:", "name", emp_data['ten'] or ""),
            ("Chức vụ:", "position", emp_data['chuc_vu'] or ""),
            ("Điện thoại:", "phone", emp_data['so_dien_thoai'] or ""),
            ("Email:", "email", emp_data['email'] or ""),
            ("Địa chỉ:", "address", emp_data['dia_chi'] or ""),
            ("Lương:", "salary", str(emp_data['luong']) if emp_data['luong'] else "0"),
        ]
        
        for label_txt, key, default_val in fields:
            fr = tk.Frame(form, bg="#ecf0f1")
            fr.pack(fill="x", pady=6)
            tk.Label(fr, text=label_txt, font=("Arial", 9, "bold"), bg="#ecf0f1",
                    fg="#2c3e50", width=15, anchor="w").pack(side="left")
            var = tk.StringVar(value=default_val)
            ttk.Entry(fr, textvariable=var, font=("Arial", 10), width=30).pack(side="left", fill="x", expand=True)
            vars_dict[key] = var
        
        # Buttons
        btns = tk.Frame(win, bg="#ecf0f1")
        btns.pack(fill="x", padx=20, pady=15)
        
        def submit():
            name = vars_dict["name"].get().strip()
            if not name:
                self._show_warning("Vui lòng nhập họ tên!")
                return
            
            try:
                salary = float(vars_dict["salary"].get().strip() or 0)
            except:
                salary = 0
            
            try:
                self.controller.cap_nhat(
                    self.selected_employee_id,
                    name,
                    vars_dict["position"].get().strip(),
                    vars_dict["phone"].get().strip(),
                    vars_dict["email"].get().strip(),
                    vars_dict["address"].get().strip(),
                    salary
                )
                self._show_success("✅ Đã cập nhật thông tin!")
                win.destroy()
                self.load_employees()
            except Exception as e:
                self._show_error(f"Không thể cập nhật: {e}")
        
        self._create_button_with_hover(btns, text="💾 Lưu", command=submit, bg="#f39c12",
                                      hover_bg="#e67e22", fg="white", font=("Arial", 10, "bold"),
                                      relief="flat", padx=20, pady=8).pack(side="left", padx=5)
        
        self._create_button_with_hover(btns, text="❌ Hủy", command=win.destroy, bg="#95a5a6",
                                      hover_bg="#7f8c8d", fg="white", font=("Arial", 10, "bold"),
                                      relief="flat", padx=20, pady=8).pack(side="left", padx=5)
    
    def delete_employee(self):
        """Delete selected employee"""
        if not self.selected_employee_id:
            self._show_info("Vui lòng chọn nhân viên cần xóa.")
            return
        
        if not messagebox.askyesno("Xác nhận", "⚠️ Xóa nhân viên này?\nHành động không thể hoàn tác!"):
            return
        
        try:
            self.controller.xoa(self.selected_employee_id)
            self._show_success("✅ Đã xóa nhân viên!")
            self.selected_employee_id = None
            self.load_employees()
        except Exception as e:
            self._show_error(f"Không thể xóa: {e}")
