"""Refactored Account View using base classes"""
import tkinter as tk
from tkinter import ttk, messagebox
from controller.user_controller import UserController
from controller.nhanvien_controller import NhanVienController
from views.base import BaseTableView


class AccountView(BaseTableView):
    """Account management view - admin only"""
    
    def __init__(self, parent, current_user=None):
        super().__init__(parent, current_user)
        self.user_role = self.current_user.get("role", "employee")
        self.user_controller = UserController()
        self.emp_controller = NhanVienController()
        self.selected_user_id = None
        self.emp_map = {}
        self.search_var = tk.StringVar()
        
        if not self._is_admin():
            self._show_access_denied()
            return
        
        self._build_ui()
    
    def _show_access_denied(self):
        """Show access denied message for non-admin users"""
        tk.Label(
            self.parent,
            text="⛔ Bạn không có quyền truy cập chức năng này!",
            font=("Segoe UI", 16, "bold"),
            fg="#e74c3c",
        ).pack(pady=100)
    
    def _build_ui(self):
        """Build account management UI"""
        # Header with subtitle (parent already cleared by main.py or manage_view)
        self._create_header("👤 Quản lý Tài khoản", bg_color="#2c3e50", show_user=False)
        
        subtitle = tk.Frame(self.parent, bg="#2c3e50")
        subtitle.pack(fill="x", pady=(0, 5))
        tk.Label(
            subtitle,
            text="Quản lý người dùng, vai trò và liên kết nhân viên",
            font=("Segoe UI", 10),
            bg="#2c3e50",
            fg="#bdc3c7",
        ).pack(anchor="w", padx=30)
        
        self._build_toolbar()
        self._build_table()
        self.load_users()
    
    def _build_toolbar(self):
        """Build toolbar with search and actions"""
        toolbar = tk.Frame(self.parent, bg="#ecf0f1", height=75)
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
            command=self.search_users,
            bg="#3498db",
            hover_bg="#2980b9",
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
            ("➕ Thêm", "#27ae60", "#229954", self.open_add_user),
            ("🛡️ Vai trò", "#f39c12", "#e67e22", self.open_change_role),
            ("🔑 Mật khẩu", "#9b59b6", "#8e44ad", self.open_change_password),
            ("🔗 Gán NV", "#3498db", "#2980b9", self.open_assign_employee),
            ("⛓️ Bỏ gán", "#16a085", "#138d75", self.unassign_employee),
            ("🗑️ Xóa", "#e74c3c", "#c0392b", self.delete_user),
            ("🔄 Làm mới", "#95a5a6", "#7f8c8d", self.load_users),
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
                padx=8,
                pady=6
            )
            btn.pack(side="left", padx=2)
    
    def _build_table(self):
        """Build users data table"""
        body = tk.Frame(self.parent, bg="#ecf0f1")
        body.pack(fill="both", expand=True, padx=20, pady=15)
        
        # Configure style
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", font=("Arial", 10), rowheight=28)
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#2c3e50", foreground="white")
        style.map("Treeview", background=[("selected", "#3498db")], foreground=[("selected", "white")])
        
        cols = ("id", "username", "role", "employee_id", "employee_name")
        column_configs = [
            ("id", "ID", 50, "center"),
            ("username", "Tên đăng nhập", 180, "w"),
            ("role", "Vai trò", 120, "center"),
            ("employee_id", "Mã NV", 100, "center"),
            ("employee_name", "Tên nhân viên", 250, "w"),
        ]
        
        self.tree = self._create_treeview(body, cols, column_configs)
        self.tree.config(height=15)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
    
    def _on_select(self, event=None):
        """Handle row selection"""
        item = self._get_selected_item(self.tree)
        if item:
            self.selected_user_id = item["values"][0]
    
    def load_users(self):
        """Load all users"""
        self._clear_tree(self.tree)
        self._load_emp_map()
        
        users = self.user_controller.get_all_users() or []
        for u in users:
            uid, uname, role, empid = u[0], u[1], u[2], u[3]
            emp_name = self.emp_map.get(empid, "") if empid else ""
            self.tree.insert("", "end", values=(uid, uname, role, empid or "", emp_name))
    
    def search_users(self):
        """Search users by keyword"""
        self._clear_tree(self.tree)
        self._load_emp_map()
        
        keyword = self.search_var.get().strip().lower()
        users = self.user_controller.get_all_users() or []
        
        for u in users:
            uid, uname, role, empid = u[0], u[1], u[2], u[3]
            emp_name = self.emp_map.get(empid, "") if empid else ""
            
            if keyword:
                if keyword not in uname.lower() and keyword not in emp_name.lower():
                    continue
            
            self.tree.insert("", "end", values=(uid, uname, role, empid or "", emp_name))
    
    def _load_emp_map(self):
        """Load employee mapping"""
        self.emp_map = {}
        try:
            emps = self.emp_controller.lay_tat_ca() or []
            for e in emps:
                self.emp_map[e['id']] = e['ten']
        except Exception:
            pass
    
    def open_add_user(self):
        """Open dialog to add new user"""
        win = tk.Toplevel(self.parent)
        win.title("➕ Thêm tài khoản mới")
        win.geometry("480x340")
        win.resizable(False, False)
        
        # Header
        header = tk.Frame(win, bg="#2c3e50", height=60)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(
            header,
            text="➕ Tạo tài khoản mới",
            font=("Segoe UI", 14, "bold"),
            bg="#2c3e50",
            fg="white",
        ).pack(pady=15)
        
        # Form
        form = tk.Frame(win, bg="#ecf0f1")
        form.pack(fill="both", expand=True, padx=20, pady=15)
        
        def create_field(label_txt, show=None):
            fr = tk.Frame(form, bg="#ecf0f1")
            fr.pack(fill="x", pady=10)
            tk.Label(fr, text=label_txt, font=("Arial", 10, "bold"), bg="#ecf0f1", 
                    fg="#2c3e50", width=16, anchor="w").pack(side="left")
            ent = ttk.Entry(fr, font=("Arial", 10), width=28)
            if show:
                ent.config(show=show)
            ent.pack(side="left", fill="x", expand=True)
            return ent
        
        e_user = create_field("Tên đăng nhập")
        e_pass = create_field("Mật khẩu", show="•")
        e_pass2 = create_field("Xác nhận mật khẩu", show="•")
        
        fr_role = tk.Frame(form, bg="#ecf0f1")
        fr_role.pack(fill="x", pady=10)
        tk.Label(fr_role, text="Vai trò", font=("Arial", 10, "bold"), bg="#ecf0f1",
                fg="#2c3e50", width=16, anchor="w").pack(side="left")
        role_var = tk.StringVar(value="employee")
        ttk.Combobox(fr_role, textvariable=role_var, values=["employee", "manager"],
                    state="readonly", width=26, font=("Arial", 10)).pack(side="left")
        
        # Buttons
        btns = tk.Frame(win, bg="#ecf0f1")
        btns.pack(fill="x", padx=20, pady=15)
        
        def submit():
            uname = (e_user.get() or "").strip()
            p1, p2 = e_pass.get(), e_pass2.get()
            if not uname or not p1:
                self._show_warning("Vui lòng nhập tên đăng nhập và mật khẩu!")
                return
            if p1 != p2:
                self._show_warning("Xác nhận mật khẩu không khớp!")
                return
            if len(p1) < 6:
                self._show_warning("Mật khẩu phải có ít nhất 6 ký tự!")
                return
            
            if self.user_controller.register(uname, p1, role=role_var.get()):
                self._show_success("✅ Đã tạo tài khoản mới!")
                win.destroy()
                self.load_users()
            else:
                self._show_error("❌ Không thể tạo tài khoản. Tên đăng nhập có thể đã tồn tại.")
        
        self._create_button_with_hover(btns, text="💾 Lưu", command=submit, bg="#27ae60",
                                      hover_bg="#229954", fg="white", font=("Arial", 11, "bold"),
                                      relief="flat", padx=25, pady=8).pack(side="left", padx=5)
        
        self._create_button_with_hover(btns, text="❌ Hủy", command=win.destroy, bg="#95a5a6",
                                      hover_bg="#7f8c8d", fg="white", font=("Arial", 11, "bold"),
                                      relief="flat", padx=25, pady=8).pack(side="left", padx=5)
    
    def open_change_role(self):
        """Change user role"""
        if not self.selected_user_id:
            self._show_info("Vui lòng chọn tài khoản cần đổi vai trò.")
            return
        
        win = tk.Toplevel(self.parent)
        win.title("🛡️ Đổi vai trò")
        win.geometry("400x200")
        
        tk.Label(win, text="Chọn vai trò mới", font=("Arial", 12, "bold")).pack(pady=20)
        
        role_var = tk.StringVar(value="employee")
        ttk.Combobox(win, textvariable=role_var, values=["employee", "manager", "admin"],
                    state="readonly", width=25, font=("Arial", 11)).pack(pady=10)
        
        def submit():
            try:
                self.user_controller.update_role(self.selected_user_id, role_var.get())
                self._show_success("✅ Đã đổi vai trò!")
                win.destroy()
                self.load_users()
            except Exception as e:
                self._show_error(f"Không thể đổi vai trò: {e}")
        
        self._create_button_with_hover(win, text="💾 Lưu", command=submit, bg="#27ae60",
                                      hover_bg="#229954", fg="white", font=("Arial", 10, "bold"),
                                      relief="flat", padx=20, pady=8).pack(pady=20)
    
    def open_change_password(self):
        """Change user password"""
        if not self.selected_user_id:
            self._show_info("Vui lòng chọn tài khoản cần đổi mật khẩu.")
            return
        
        win = tk.Toplevel(self.parent)
        win.title("🔑 Đổi mật khẩu")
        win.geometry("420x250")
        
        tk.Label(win, text="Đổi mật khẩu tài khoản", font=("Arial", 12, "bold")).pack(pady=15)
        
        def create_field(label):
            fr = tk.Frame(win)
            fr.pack(fill="x", padx=40, pady=8)
            tk.Label(fr, text=label, width=15, anchor="w").pack(side="left")
            ent = ttk.Entry(fr, show="•", width=25)
            ent.pack(side="left", fill="x", expand=True)
            return ent
        
        e_pass = create_field("Mật khẩu mới:")
        e_pass2 = create_field("Xác nhận:")
        
        def submit():
            p1, p2 = e_pass.get(), e_pass2.get()
            if not p1:
                self._show_warning("Vui lòng nhập mật khẩu mới!")
                return
            if p1 != p2:
                self._show_warning("Xác nhận mật khẩu không khớp!")
                return
            if len(p1) < 6:
                self._show_warning("Mật khẩu phải có ít nhất 6 ký tự!")
                return
            
            try:
                self.user_controller.change_password(self.selected_user_id, p1)
                self._show_success("✅ Đã đổi mật khẩu!")
                win.destroy()
            except Exception as e:
                self._show_error(f"Không thể đổi mật khẩu: {e}")
        
        self._create_button_with_hover(win, text="💾 Lưu", command=submit, bg="#9b59b6",
                                      hover_bg="#8e44ad", fg="white", font=("Arial", 10, "bold"),
                                      relief="flat", padx=20, pady=8).pack(pady=20)
    
    def open_assign_employee(self):
        """Assign employee to user"""
        if not self.selected_user_id:
            self._show_info("Vui lòng chọn tài khoản cần gán nhân viên.")
            return
        
        win = tk.Toplevel(self.parent)
        win.title("🔗 Gán nhân viên")
        win.geometry("400x200")
        
        tk.Label(win, text="Chọn nhân viên", font=("Arial", 12, "bold")).pack(pady=20)
        
        emps = self.emp_controller.lay_tat_ca() or []
        emp_list = [f"{e['id']} - {e['ten']}" for e in emps]
        emp_var = tk.StringVar()
        ttk.Combobox(win, textvariable=emp_var, values=emp_list, state="readonly",
                    width=30, font=("Arial", 10)).pack(pady=10)
        
        def submit():
            sel = emp_var.get()
            if not sel:
                self._show_warning("Vui lòng chọn nhân viên!")
                return
            empid = int(sel.split(" - ")[0])
            try:
                self.user_controller.assign_employee(self.selected_user_id, empid)
                self._show_success("✅ Đã gán nhân viên!")
                win.destroy()
                self.load_users()
            except Exception as e:
                self._show_error(f"Không thể gán nhân viên: {e}")
        
        self._create_button_with_hover(win, text="💾 Lưu", command=submit, bg="#3498db",
                                      hover_bg="#2980b9", fg="white", font=("Arial", 10, "bold"),
                                      relief="flat", padx=20, pady=8).pack(pady=20)
    
    def unassign_employee(self):
        """Unassign employee from user"""
        if not self.selected_user_id:
            self._show_info("Vui lòng chọn tài khoản cần bỏ gán.")
            return
        
        if not messagebox.askyesno("Xác nhận", "Bỏ gán nhân viên khỏi tài khoản này?"):
            return
        
        try:
            self.user_controller.unassign_employee(self.selected_user_id)
            self._show_success("✅ Đã bỏ gán nhân viên!")
            self.load_users()
        except Exception as e:
            self._show_error(f"Không thể bỏ gán: {e}")
    
    def delete_user(self):
        """Delete selected user"""
        if not self.selected_user_id:
            self._show_info("Vui lòng chọn tài khoản cần xóa.")
            return
        
        if not messagebox.askyesno("Xác nhận", "⚠️ Xóa tài khoản này?\nHành động này không thể hoàn tác!"):
            return
        
        try:
            self.user_controller.delete_user(self.selected_user_id)
            self._show_success("✅ Đã xóa tài khoản!")
            self.selected_user_id = None
            self.load_users()
        except Exception as e:
            self._show_error(f"Không thể xóa: {e}")
