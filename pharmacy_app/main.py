import tkinter as tk
import os
import json
from PIL import Image, ImageTk
from views.home_view import HomeView
from views.manage_view import ManageView
from views.sales_view import SalesView
from views.help_view import HelpView
from views.patient_view import PatientView
from views.login_view import LoginView
from views.employee_view import EmployeeView
from views.supplier_view import SupplierView
from views.category_view import CategoryView
from views.drug_view import DrugView
from views.import_view import ImportView
from views.stats_view import StatsView
from views.chatbot_view import ChatbotView
from model.database import create_tables

class MainView(tk.Tk):
    def __init__(self, user=None):  # ← nhận thông tin người dùng
        super().__init__()
        self.title("Ứng dụng quản lý hiệu thuốc 💊")
        self.state('zoomed')
        self.configure(bg="#f8f9fa")

        self.current_user = user or {}
        self.user_role = self.current_user.get("role", "employee")  # "admin" hoặc "employee"
        self.icons = {}
        self.load_icons()

        self.create_sidebar()

        # Khung nội dung
        self.content_frame = tk.Frame(self, bg="#ecf0f1")
        self.content_frame.grid(row=0, column=1, sticky="nsew")
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        self.show_home()

    def load_icons(self):
        """Tải icon ở 2 kích thước: 24x24 (sidebar) và 48x48 (dashboard tiles)"""
        icons = {
            "home": "home.png",
            "manage": "manament.png",
            "sales": "sell.png",
            "sales2": "sell2.png",
            "help": "phone-call.png",
            "patient": "patient.png", 
            "account": "account.png",
            "employee": "employee.png",
            "supplier": "supplier.png",
            "category": "category.png",
            "drug": "medicine.png",
            "import": "import.png",
            "stats": "sales_report.png",
        }
        base_dir = os.path.join(os.path.dirname(__file__), "assets", "icon")
        for key, filename in icons.items():
            path = os.path.join(base_dir, filename)
            try:
                img24 = Image.open(path).resize((24, 24))
                img48 = Image.open(path).resize((48, 48))
                self.icons[key] = ImageTk.PhotoImage(img24)
                # store large version under key + "_lg"
                self.icons[key + "_lg"] = ImageTk.PhotoImage(img48)
            except Exception as e:
                print(f"Lỗi tải icon {path}: {e}")
                self.icons[key] = None
                self.icons[key + "_lg"] = None

    def create_sidebar(self):
        sidebar = tk.Frame(self, bg="#843c53", width=230)
        sidebar.grid(row=0, column=0, sticky="ns")
        sidebar.grid_propagate(False)

        tk.Label(
            sidebar,
            text="Menu Quản Lý",
            bg="#843c53",
            fg="white",
            font=("Arial", 16, "bold")
        ).pack(pady=20)

        # Danh sách nút cơ bản (mọi vai trò)
        buttons = [
            ("  Trang chủ", self.icons.get("home"), self.show_home),
            ("  Bán hàng", self.icons.get("sales"), self.show_sales),
            ("  Bệnh nhân", self.icons.get("patient"), self.show_patient),
            ("  🤖 Chatbot", None, self.show_chatbot),
            ("  Liên hệ", self.icons.get("help"), self.show_help),
            ("  Đăng xuất", None, self.handle_logout),
        ]

        # Nếu là admin hoặc manager → thêm Quản lý
        if self.user_role in ("admin", "manager"):
            buttons.insert(1, ("  Quản lý", self.icons.get("manage"), self.show_manage))

        # Nhân viên thường chỉ có thể xem thông tin thuốc (qua Bán hàng)

        for text, icon, cmd in buttons:
            b = tk.Button(
                sidebar, text=text, image=icon, compound="left",
                bg="#6b7580", fg="white", font=("Arial", 13),
                activebackground="#1abc9c", activeforeground="white",
                bd=0, relief="flat", anchor="w", padx=10,
                command=cmd
            )
            b.pack(pady=5, fill="x", padx=10)
            b.bind("<Enter>", lambda e, b=b: b.config(bg="#1abc9c"))
            b.bind("<Leave>", lambda e, b=b: b.config(bg="#6b7580"))

    def clear_content(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        self.content_frame.update_idletasks()

    def show_home(self):
        self.clear_content()
        # Truyền thông tin người dùng và icons để HomeView có thể render dashboard admin
        HomeView(self.content_frame, current_user=self.current_user, icons=self.icons)

    # --- Admin helper methods to open specific views ---
    def show_employee(self):
        if self.user_role != "admin":
            tk.messagebox.showwarning("Cảnh báo", "Bạn không có quyền truy cập Nhân viên!")
            return
        self.clear_content()
        EmployeeView(self.content_frame, current_user=self.current_user)

    def show_supplier(self):
        # Admin: full; Manager: xem (các hành động sẽ bị vô hiệu hoá trong view)
        if self.user_role not in ("admin", "manager"):
            tk.messagebox.showwarning("Cảnh báo", "Bạn không có quyền truy cập Nhà cung cấp!")
            return
        self.clear_content()
        SupplierView(self.content_frame, current_user=self.current_user)

    def show_category(self):
        self.clear_content()
        CategoryView(self.content_frame, current_user=self.current_user)

    def show_drug(self):
        self.clear_content()
        DrugView(self.content_frame, current_user=self.current_user)

    def show_import(self):
        # Chỉ admin hoặc inventory mới được phép
        if self.user_role not in ("admin", "manager"):
            tk.messagebox.showwarning("Cảnh báo", "Bạn không có quyền truy cập chức năng này!")
            return
        self.clear_content()
        ImportView(self.content_frame, current_user=self.current_user)

    def show_stats(self):
        self.clear_content()
        StatsView(self.content_frame, current_user=self.current_user)

    def show_manage(self):
        if self.user_role not in ("admin", "manager"):
            tk.messagebox.showwarning("Cảnh báo", "Bạn không có quyền truy cập chức năng này!")
            return
        self.clear_content()
        ManageView(self.content_frame, current_user=self.current_user)

    def show_sales(self):
        self.clear_content()
        SalesView(self.content_frame, current_user=getattr(self, "current_user", None))

    def show_help(self):
        self.clear_content()
        HelpView(self.content_frame)
    
    def show_patient(self):
        self.clear_content()
        PatientView(self.content_frame)
    
    def show_chatbot(self):
        self.clear_content()
        ChatbotView(self.content_frame, current_user=self.current_user)
    
    def handle_logout(self):
            # clear saved session on logout
            try:
                clear_session()
            except Exception:
                pass
            self.destroy()
            open_login()
def save_session(user):
    """Save minimal user info to a session file for 'remember me' functionality."""
    try:
        session_path = os.path.join(os.path.dirname(__file__), "session.json")
        with open(session_path, "w", encoding="utf-8") as f:
            json.dump({"user": user}, f)
    except Exception as e:
        print(f"Không thể lưu session: {e}")


def load_session():
    session_path = os.path.join(os.path.dirname(__file__), "session.json")
    if not os.path.exists(session_path):
        return None
    try:
        with open(session_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data.get("user")
    except Exception as e:
        print(f"Không thể đọc session: {e}")
        return None


def clear_session():
    session_path = os.path.join(os.path.dirname(__file__), "session.json")
    try:
        if os.path.exists(session_path):
            os.remove(session_path)
    except Exception as e:
        print(f"Không thể xóa session: {e}")


def start_main_app(user, remember=False):
    # if remember flag is set, persist the user
    if remember:
        try:
            save_session(user)
        except Exception:
            pass
    app = MainView(user=user)
    app.mainloop()

def open_login():
    # If a session exists, auto-login
    user = load_session()
    if user:
        start_main_app(user, remember=True)
        return

    root = tk.Tk()
    # LoginView will call on_login_success(user, remember)
    LoginView(root, on_login_success=start_main_app)
    root.mainloop()

if __name__ == "__main__":
    create_tables()
    open_login()
