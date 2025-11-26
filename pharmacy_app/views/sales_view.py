import tkinter as tk
from tkinter import ttk
from tkinter import filedialog
from PIL import Image, ImageTk
import os
import copy
from datetime import datetime, timedelta
from tkinter import messagebox
from controller.thuoc_controller import ThuocController
from controller.loaiduocpham_controller import LoaiDuocPhamController
from controller.nhacungcap_controller import NhaCungCapController
from controller.invoice_controller import InvoiceController
from controller.prescription_controller import PrescriptionController
from controller.patient_controller import PatientController
from controller.user_controller import UserController
from tkcalendar import DateEntry
import subprocess
import urllib.parse
import urllib.request
import io

class SalesView:
    def __init__(self, parent, current_user=None):
        self.parent = parent
        self.current_user = current_user or {}
        self.ctrl = ThuocController()
        self.invoice_ctrl = InvoiceController()
        self.patient_ctrl = PatientController()
        self.search_var = tk.StringVar()
        self.qty_var = tk.StringVar(value="1")
        self.cart = {}
        self.total_var = tk.StringVar(value="0")
        self.info_search = tk.StringVar()
        # Category filter state
        self.cat_values = []
        self.cat_map = {}
        self.cat_filter_pos = tk.StringVar()
        self.cat_filter_info = tk.StringVar()
        self.discount_var = tk.StringVar(value="0")
        self.tax_var = tk.StringVar(value="0")
        self.cash_var = tk.StringVar(value="")
        self.change_var = tk.StringVar(value="0")
        self.prescription_id_var = tk.StringVar()
        self.patient_var = tk.StringVar()
        self.patient_values = []
        self.patient_map = {}
        self.icons = {}
        self.invoice_search_var = tk.StringVar()
        self._qty_edit_entry = None
        self._qty_edit_target = None
        self.saved_carts = {}
        self.inv_from_var = tk.StringVar()
        self.inv_to_var = tk.StringVar()
        self._build_shell()
        self._show_section("pos")

    def _build_shell(self):
        # Parent already cleared by main.py/manage_view
        
        header = tk.Frame(self.parent, bg="#27ae60", height=70)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="💰 Bán Hàng & Thanh Toán",
            font=("Segoe UI", 18, "bold"),
            bg="#27ae60",
            fg="white"
        ).pack(side="left", padx=30, pady=20)
        
        # User info
        user_name = self.current_user.get("username", "User")
        tk.Label(
            header,
            text=f"👤 {user_name}",
            font=("Segoe UI", 10),
            bg="#27ae60",
            fg="white"
        ).pack(side="right", padx=30)
        
        # Toolbar with modern tabs
        toolbar = tk.Frame(self.parent, bg="#ecf0f1", height=60)
        toolbar.pack(fill="x")
        base_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "icon")
        
        # Main tabs (grouped logically)
        main_tabs = [
            ("🛒 Bán thuốc", "sell2.png", lambda: self._show_section("pos"), "#27ae60"),
            ("📝 Đơn thuốc", "medicine.png", lambda: self._show_section("prescription"), "#9b59b6"),
            ("ℹ️ Thông tin thuốc", "info.png", lambda: self._show_section("info"), "#3498db"),
            ("🧾 Hóa đơn", "invoice.png", lambda: self._show_section("invoices"), "#e67e22"),
        ]
        
        # Utility buttons (smaller, on the right)
        util_tabs = [
            ("👤", "account.png", self._open_change_password, "Tài khoản"),
            ("🔓", "logout.png", self._logout_app, "Đăng xuất"),
        ]
        
        if self._is_admin():
            util_tabs.extend([
                ("📄", "word.png", self._open_word, "Word"),
                ("🧮", "calculator.png", self._open_calculator, "Máy tính"),
                ("📝", "notebook.png", self._open_notepad, "NotePad"),
            ])
        
        # Left side - main tabs
        left_frame = tk.Frame(toolbar, bg="#ecf0f1")
        left_frame.pack(side="left", padx=20, pady=10)
        
        for text, icon_name, cmd, color in main_tabs:
            try:
                img = Image.open(os.path.join(base_dir, icon_name)).resize((20, 20))
                self.icons[text] = ImageTk.PhotoImage(img)
            except Exception:
                self.icons[text] = None
            
            btn = tk.Button(
                left_frame,
                text=text,
                image=self.icons[text] if self.icons[text] else None,
                compound="left",
                bg="white",
                fg="#2c3e50",
                font=("Segoe UI", 10, "bold"),
                relief="flat",
                bd=0,
                padx=15,
                pady=8,
                command=cmd,
                cursor="hand2"
            )
            btn.pack(side="left", padx=5)
            
            # Hover effect with specific color
            def make_hover(b, c):
                def on_enter(e):
                    b.config(bg=c, fg="white")
                def on_leave(e):
                    b.config(bg="white", fg="#2c3e50")
                return on_enter, on_leave
            
            on_e, on_l = make_hover(btn, color)
            btn.bind("<Enter>", on_e)
            btn.bind("<Leave>", on_l)
        
        # Right side - utility buttons
        right_frame = tk.Frame(toolbar, bg="#ecf0f1")
        right_frame.pack(side="right", padx=20, pady=10)
        
        for emoji, icon_name, cmd, tooltip in util_tabs:
            try:
                img = Image.open(os.path.join(base_dir, icon_name)).resize((18, 18))
                self.icons[emoji] = ImageTk.PhotoImage(img)
            except Exception:
                self.icons[emoji] = None
            
            btn = tk.Button(
                right_frame,
                text=emoji if not self.icons[emoji] else "",
                image=self.icons[emoji] if self.icons[emoji] else None,
                bg="#95a5a6",
                fg="white",
                font=("Segoe UI", 12),
                relief="flat",
                bd=0,
                width=35,
                height=35,
                command=cmd,
                cursor="hand2"
            )
            btn.pack(side="left", padx=3)
            
            # Tooltip effect (simple version)
            def make_util_hover(b):
                def on_enter(e):
                    b.config(bg="#7f8c8d")
                def on_leave(e):
                    b.config(bg="#95a5a6")
                return on_enter, on_leave
            
            on_e, on_l = make_util_hover(btn)
            btn.bind("<Enter>", on_e)
            btn.bind("<Leave>", on_l)
        
        # Content section
        self.section_frame = tk.Frame(self.parent, bg="#f6f7f9")
        self.section_frame.pack(fill="both", expand=True, padx=10, pady=10)

    def _load_products(self):
        for i in getattr(self, "tree_prod", []).get_children() if hasattr(self, "tree_prod") else []:
            self.tree_prod.delete(i)
        keyword = self.search_var.get().strip().lower()
        sel = (self.cat_filter_pos.get().strip() if hasattr(self, 'cat_filter_pos') else "")
        cat_id = self.cat_map.get(sel) if sel else None
        rows = self.ctrl.lay_tat_ca() or []
        
        for r in rows:
            rid, ten, gia, sl = r[0], r[1], int(float(r[8] or 0)), int(r[12] or 0)
            if keyword and keyword not in (ten or "").lower():
                continue
            if cat_id and r[2] != cat_id:
                continue
            if hasattr(self, "tree_prod"):
                # Số lượng đã được tính từ lô còn hạn, chỉ cần kiểm tra tồn thấp
                tags = ("low",) if sl <= 5 and sl > 0 else ()
                self.tree_prod.insert("", "end", values=(rid, ten, f"{gia:,}", sl), tags=tags)

    def _get_selected_product_id(self):
        sel = self.tree_prod.selection()
        if not sel:
            messagebox.showinfo("Thông báo", "Vui lòng chọn một thuốc trong danh sách.")
            return None
        return self.tree_prod.item(sel[0])["values"][0]

    def _add_to_cart(self):
        pid = self._get_selected_product_id()
        if pid is None:
            return
        try:
            qty = int(float(self.qty_var.get().strip() or "1"))
        except Exception:
            qty = 1
        if qty <= 0:
            messagebox.showwarning("Dữ liệu không hợp lệ", "Số lượng phải > 0.")
            return
        record = None
        for r in self.ctrl.lay_tat_ca() or []:
            if r[0] == pid:
                record = r
                break
        if not record:
            messagebox.showerror("Lỗi", "Không tìm thấy thuốc.")
            return
        
        # Số lượng đã được tính từ lô còn hạn
        available = int(record[12] or 0)
        if qty > available:
            messagebox.showwarning("Không đủ tồn", f"Số lượng còn hạn: {available}")
            return
        price = int(float(record[8] or 0))
        item = self.cart.get(pid)
        if item:
            if item["qty"] + qty > available:
                messagebox.showwarning("Không đủ tồn", f"Tồn kho hiện tại: {available}")
                return
            item["qty"] += qty
        else:
            self.cart[pid] = {"ten": record[1], "qty": qty, "price": price}
        self._refresh_cart()

    def _refresh_cart(self):
        for i in getattr(self, "tree_cart", []).get_children() if hasattr(self, "tree_cart") else []:
            self.tree_cart.delete(i)
        subtotal = 0.0
        for pid, item in self.cart.items():
            line = item["qty"] * item["price"]
            subtotal += line
            if hasattr(self, "tree_cart"):
                self.tree_cart.insert("", "end", values=(pid, item["ten"], item["qty"], f"{item['price']:,}", f"{line:,}"))
        self._recalc_total(subtotal)

    def _recalc_total(self, subtotal=None):
        try:
            if subtotal is None:
                subtotal = 0.0
                for _, it in self.cart.items():
                    subtotal += it["qty"] * it["price"]
            disc = float(self.discount_var.get().strip() or 0)
            tax = float(self.tax_var.get().strip() or 0)
            if disc < 0: disc = 0
            if tax < 0: tax = 0
        except Exception:
            disc, tax = 0.0, 0.0
        discount_amt = subtotal * disc / 100.0
        taxable = max(0.0, subtotal - discount_amt)
        tax_amt = taxable * tax / 100.0
        grand_total = max(0.0, taxable + tax_amt)
        self.total_var.set(f"{grand_total:,.0f}")
        # change
        try:
            cash = float(self.cash_var.get().strip() or 0)
        except Exception:
            cash = 0.0
        change = max(0.0, cash - grand_total)
        self.change_var.set(f"{change:,.0f}")

    def _remove_selected(self):
        sel = self.tree_cart.selection()
        if not sel:
            return
        pid = self.tree_cart.item(sel[0])["values"][0]
        if pid in self.cart:
            del self.cart[pid]
            self._refresh_cart()

    def _clear_cart(self):
        self.cart.clear()
        self._refresh_cart()

    def _checkout(self):
        if not self.cart:
            messagebox.showinfo("Thông báo", "Giỏ hàng đang trống.")
            return
        rows_all = self.ctrl.lay_tat_ca() or []
        updated = 0
        try:
            # Tính tổng hóa đơn
            subtotal = 0.0
            for _, item in self.cart.items():
                subtotal += item["qty"] * item["price"]
            try:
                disc = float(self.discount_var.get().strip() or 0)
                tax = float(self.tax_var.get().strip() or 0)
                cash = float(self.cash_var.get().strip() or 0)
            except Exception:
                disc, tax, cash = 0.0, 0.0, 0.0
            discount_amt = subtotal * max(0.0, disc) / 100.0
            taxable = max(0.0, subtotal - discount_amt)
            tax_amt = taxable * max(0.0, tax) / 100.0
            grand_total = max(0.0, taxable + tax_amt)
            change_val = max(0.0, cash - grand_total)
            # Bệnh nhân
            patient_id = None
            sel_patient = self.patient_var.get().strip()
            if sel_patient and sel_patient in self.patient_map:
                patient_id = self.patient_map.get(sel_patient)
            # Tạo hóa đơn
            cashier = self.current_user.get("username") if isinstance(self.current_user, dict) else None
            invoice_id = self.invoice_ctrl.create_invoice(
                total=grand_total,
                cashier=cashier,
                patient_id=patient_id,
                subtotal=subtotal,
                discount_percent=disc,
                tax_percent=tax,
                grand_total=grand_total,
                cash=cash,
                change=change_val,
            )
            for pid, item in self.cart.items():
                record = None
                for r in rows_all:
                    if r[0] == pid:
                        record = r
                        break
                if not record:
                    raise Exception(f"Không tìm thấy thuốc ID {pid}")
                current = int(record[12] or 0)
                if item["qty"] > current:
                    raise Exception(f"Tồn kho không đủ cho {record[1]}")
                
                # Trừ số lượng theo lô (FIFO)
                if not self.ctrl.tru_so_luong_theo_lo(pid, item["qty"]):
                    raise Exception(f"Không thể trừ số lượng cho {record[1]}")
                
                # Lưu chi tiết hóa đơn
                self.invoice_ctrl.add_item(invoice_id, pid, item["qty"], item["price"])
                updated += 1
            messagebox.showinfo("Thành công", f"Đã thanh toán {updated} mặt hàng. Mã hóa đơn: {invoice_id}")
            self.cart.clear()
            self._refresh_cart()
            self._load_products()
        except Exception as e:
            messagebox.showerror("Lỗi", str(e))

    def _show_section(self, name):
        for w in self.section_frame.winfo_children():
            w.destroy()
        try:
            if name == "pos":
                self._build_pos(self.section_frame)
                self._load_categories()
                self._load_products()
            elif name == "prescription":
                self._build_prescription(self.section_frame)
            elif name == "info":
                self._build_info(self.section_frame)
                self._load_categories()
                self._load_info()
            elif name == "invoices":
                self._build_invoices(self.section_frame)
                self._load_invoices()
        except Exception as e:
            print("SalesView section error:", e)
            messagebox.showerror("Lỗi", f"Không thể hiển thị mục '{name}': {e}")

    def _build_pos(self, host):
        # Reset treeview style to default for SalesView
        style = ttk.Style()
        style.theme_use("default")
        
        main = ttk.Panedwindow(host, orient="horizontal")
        main.pack(fill="both", expand=True)
        left = tk.Frame(main, width=450)
        right = tk.Frame(main, width=700)
        left.pack_propagate(False)
        right.pack_propagate(False)
        main.add(left, weight=1)
        main.add(right, weight=1)
        top = tk.Frame(left)
        top.pack(fill="x", pady=(0,6))
        ttk.Label(top, text="Tìm thuốc:").pack(side="left")
        ttk.Entry(top, textvariable=self.search_var, width=28).pack(side="left", padx=6)
        # Category filter (Loại)
        ttk.Label(top, text="Loại:").pack(side="left", padx=(10,2))
        self.cbo_cat_pos = ttk.Combobox(top, textvariable=self.cat_filter_pos, width=24, state="readonly", values=self.cat_values)
        self.cbo_cat_pos.pack(side="left")
        self.cbo_cat_pos.bind("<<ComboboxSelected>>", lambda e: self._load_products())
        ttk.Button(top, text="Tìm", command=self._load_products).pack(side="left", padx=(6,0))
        # Nhập đơn thuốc ID để nạp vào giỏ
        rx_bar = tk.Frame(left)
        rx_bar.pack(fill="x", pady=(6,6))
        ttk.Label(rx_bar, text="Đơn thuốc ID:").pack(side="left")
        ttk.Entry(rx_bar, textvariable=self.prescription_id_var, width=10).pack(side="left", padx=6)
        ttk.Button(rx_bar, text="Nạp đơn thuốc", command=self._import_prescription).pack(side="left")
        # (Tạo bảng, footer rồi mới nạp danh sách bệnh nhân để có combobox)
        cols = ("id", "ten", "gia", "sl")
        prod_wrap = tk.Frame(left)
        prod_wrap.pack(fill="both", expand=True)
        self.tree_prod = ttk.Treeview(prod_wrap, columns=cols, show="headings")
        for c, label, w, anchor in [("id","ID",40,"center"),("ten","Tên thuốc",220,"w"),("gia","Giá bán",90,"e"),("sl","SL tồn",70,"e")]:
            self.tree_prod.heading(c, text=label)
            self.tree_prod.column(c, width=w, anchor=anchor)
        try:
            self.tree_prod.tag_configure("low", background="#fff5f5")
        except Exception:
            pass
        self.tree_prod.pack(side="left", fill="both", expand=True)
        prod_scroll = ttk.Scrollbar(prod_wrap, orient="vertical", command=self.tree_prod.yview)
        self.tree_prod.configure(yscrollcommand=prod_scroll.set)
        prod_scroll.pack(side="right", fill="y")
        self.tree_prod.bind("<Double-1>", self._quick_add_selected)
        add_bar = tk.Frame(left)
        add_bar.pack(fill="x", pady=6)
        ttk.Label(add_bar, text="Số lượng:").pack(side="left")
        e_qty = ttk.Entry(add_bar, textvariable=self.qty_var, width=8)
        e_qty.pack(side="left", padx=6)
        e_qty.bind("<Return>", lambda e: self._add_to_cart())
        ttk.Button(add_bar, text="Thêm vào giỏ", command=self._add_to_cart).pack(side="left")
        ttk.Label(right, text="Giỏ hàng", font=("Arial", 14, "bold")).pack(anchor="w")
        cols2 = ("id","ten","qty","price","sum")
        cart_wrap = tk.Frame(right)
        cart_wrap.pack(fill="both", expand=True)
        self.tree_cart = ttk.Treeview(cart_wrap, columns=cols2, show="headings")
        for c, label, w, anchor in [("id","ID",50,"center"),("ten","Tên",200,"w"),("qty","SL",60,"e"),("price","Giá",90,"e"),("sum","Tạm tính",110,"e")]:
            self.tree_cart.heading(c, text=label)
            self.tree_cart.column(c, width=w, anchor=anchor)
        self.tree_cart.pack(side="left", fill="both", expand=True)
        cart_scroll = ttk.Scrollbar(cart_wrap, orient="vertical", command=self.tree_cart.yview)
        self.tree_cart.configure(yscrollcommand=cart_scroll.set)
        cart_scroll.pack(side="right", fill="y")
        self.tree_cart.bind("<Double-1>", self._start_cart_qty_edit)
        self.tree_cart.bind("<Delete>", lambda e: self._remove_selected())
        self.tree_cart.bind("<Control-Return>", lambda e: self._checkout())
        footer_top = tk.Frame(right)
        footer_top.pack(fill="x", pady=4)
        ttk.Label(footer_top, text="Tổng:").pack(side="left")
        ttk.Label(footer_top, textvariable=self.total_var, font=("Arial", 12, "bold")).pack(side="left", padx=6)
        ttk.Label(footer_top, text="Bệnh nhân:").pack(side="left", padx=(10,2))
        self.cbo_patient = ttk.Combobox(footer_top, textvariable=self.patient_var, width=24, state="readonly", values=self.patient_values)
        self.cbo_patient.pack(side="left")
        ttk.Button(footer_top, text="↻", width=2, command=self._load_patients).pack(side="left", padx=(2,6))
        ttk.Button(footer_top, text="Thêm BN", command=self._open_patient_add).pack(side="left")
        ttk.Button(footer_top, text="Sửa BN", command=self._open_patient_edit).pack(side="left", padx=(4,0))
        ttk.Button(footer_top, text="Xóa BN", command=self._delete_patient).pack(side="left", padx=(4,0))
        footer_bottom = tk.Frame(right)
        footer_bottom.pack(fill="x", pady=4)
        ttk.Label(footer_bottom, text="Giảm (%):").pack(side="left")
        e_disc = ttk.Entry(footer_bottom, textvariable=self.discount_var, width=5)
        e_disc.pack(side="left", padx=(4,8))
        e_disc.bind("<KeyRelease>", lambda e: self._recalc_total())
        ttk.Label(footer_bottom, text="Thuế (%):").pack(side="left")
        e_tax = ttk.Entry(footer_bottom, textvariable=self.tax_var, width=5)
        e_tax.pack(side="left", padx=(4,8))
        e_tax.bind("<KeyRelease>", lambda e: self._recalc_total())
        ttk.Label(footer_bottom, text="Tiền KH trả:").pack(side="left")
        e_cash = ttk.Entry(footer_bottom, textvariable=self.cash_var, width=10)
        e_cash.pack(side="left", padx=(4,8))
        e_cash.bind("<KeyRelease>", lambda e: self._recalc_total())
        ttk.Label(footer_bottom, text="Thối lại:").pack(side="left")
        ttk.Label(footer_bottom, textvariable=self.change_var, font=("Arial", 11, "bold")).pack(side="left", padx=(4,8))
        ttk.Button(footer_bottom, text="Giữ giỏ", command=self._hold_cart).pack(side="right", padx=4)
        ttk.Button(footer_bottom, text="Khôi phục", command=self._open_recall_cart).pack(side="right", padx=4)
        ttk.Button(footer_bottom, text="-", width=3, command=self._dec_qty).pack(side="right", padx=2)
        ttk.Button(footer_bottom, text="+", width=3, command=self._inc_qty).pack(side="right", padx=2)
        ttk.Button(footer_bottom, text="Xóa dòng", command=self._remove_selected).pack(side="right", padx=4)
        ttk.Button(footer_bottom, text="Xóa giỏ", command=self._clear_cart).pack(side="right", padx=4)
        ttk.Button(footer_bottom, text="QR thanh toán", command=self._open_payment_qr).pack(side="right", padx=4)
        ttk.Button(footer_bottom, text="Thanh toán", command=self._checkout).pack(side="right", padx=4)
        # Nạp danh sách bệnh nhân sau khi combobox đã tạo
        self._load_patients()

    def _hold_cart(self):
        if not self.cart:
            messagebox.showinfo("Thông báo", "Giỏ hàng đang trống.")
            return
        win = tk.Toplevel(self.parent)
        win.title("Giữ giỏ")
        tk.Label(win, text="Tên giỏ:").pack(side="left", padx=6, pady=8)
        name_var = tk.StringVar(value=datetime.now().strftime("Cart-%Y%m%d-%H%M%S"))
        e = ttk.Entry(win, textvariable=name_var, width=28)
        e.pack(side="left", padx=6, pady=8)
        def save():
            name = name_var.get().strip()
            if not name:
                return
            self.saved_carts[name] = {
                "cart": copy.deepcopy(self.cart),
                "disc": self.discount_var.get(),
                "tax": self.tax_var.get(),
                "cash": self.cash_var.get(),
                "patient": self.patient_var.get(),
                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            self._clear_cart()
            self.discount_var.set("0")
            self.tax_var.set("0")
            self.cash_var.set("")
            win.destroy()
            messagebox.showinfo("Thành công", "Đã giữ giỏ hàng.")
        ttk.Button(win, text="Lưu", command=save).pack(side="left", padx=6, pady=8)

    def _open_recall_cart(self):
        if not self.saved_carts:
            messagebox.showinfo("Thông báo", "Không có giỏ đã giữ.")
            return
        win = tk.Toplevel(self.parent)
        win.title("Khôi phục giỏ")
        cols = ("name","time")
        tree = ttk.Treeview(win, columns=cols, show="headings")
        tree.heading("name", text="Tên giỏ")
        tree.heading("time", text="Thời gian")
        tree.column("name", width=220, anchor="w")
        tree.column("time", width=160, anchor="w")
        for k, v in self.saved_carts.items():
            tree.insert("", "end", values=(k, v.get("time")))
        tree.pack(fill="both", expand=True, padx=8, pady=8)
        def load_sel():
            sel = tree.selection()
            if not sel:
                return
            name = tree.item(sel[0])["values"][0]
            data = self.saved_carts.pop(name, None)
            if not data:
                return
            self.cart = copy.deepcopy(data.get("cart", {}))
            self.discount_var.set(data.get("disc", "0"))
            self.tax_var.set(data.get("tax", "0"))
            self.cash_var.set(data.get("cash", ""))
            self.patient_var.set(data.get("patient", ""))
            self._refresh_cart()
            win.destroy()
        ttk.Button(win, text="Nạp", command=load_sel).pack(pady=6)

    def _quick_add_selected(self, event=None):
        try:
            sel = self.tree_prod.selection()
            if not sel:
                return
            self.qty_var.set("1")
            self._add_to_cart()
        except Exception:
            pass

    def _parse_money(self, s):
        """Parse money string to float"""
        from views.utils import parse_money
        return parse_money(s)

    def _open_payment_qr(self):
        win = tk.Toplevel(self.parent)
        win.title("QR thanh toán")
        form = tk.Frame(win)
        form.pack(fill="x", padx=10, pady=10)
        bank_var = tk.StringVar(value="VCB")
        acct_var = tk.StringVar()
        name_var = tk.StringVar()
        amt_var = tk.StringVar(value=str(int(self._parse_money(self.total_var.get() or 0))))
        note_var = tk.StringVar(value=datetime.now().strftime("HD-%Y%m%d-%H%M%S"))
        tk.Label(form, text="Ngân hàng/BIN").grid(row=0, column=0, sticky="e", padx=4, pady=4)
        e_bank = ttk.Entry(form, textvariable=bank_var, width=18)
        e_bank.grid(row=0, column=1, padx=4, pady=4)
        tk.Label(form, text="Số tài khoản").grid(row=0, column=2, sticky="e", padx=4, pady=4)
        e_acct = ttk.Entry(form, textvariable=acct_var, width=22)
        e_acct.grid(row=0, column=3, padx=4, pady=4)
        tk.Label(form, text="Chủ tài khoản").grid(row=1, column=0, sticky="e", padx=4, pady=4)
        e_name = ttk.Entry(form, textvariable=name_var, width=18)
        e_name.grid(row=1, column=1, padx=4, pady=4)
        tk.Label(form, text="Số tiền").grid(row=1, column=2, sticky="e", padx=4, pady=4)
        e_amt = ttk.Entry(form, textvariable=amt_var, width=22)
        e_amt.grid(row=1, column=3, padx=4, pady=4)
        tk.Label(form, text="Nội dung").grid(row=2, column=0, sticky="e", padx=4, pady=4)
        e_note = ttk.Entry(form, textvariable=note_var, width=46)
        e_note.grid(row=2, column=1, columnspan=3, padx=4, pady=4, sticky="we")
        prev = tk.Frame(win)
        prev.pack(fill="both", expand=True, padx=10, pady=(0,10))
        lbl = tk.Label(prev)
        lbl.pack()
        data_holder = {"bytes": None, "url": ""}
        def build_url():
            code = bank_var.get().strip()
            acct = acct_var.get().strip()
            name = name_var.get().strip()
            try:
                amount = int(float(amt_var.get().strip() or 0))
            except Exception:
                amount = 0
            note = note_var.get().strip()
            if not code or not acct:
                return None
            q = {
                "amount": str(amount),
                "addInfo": note,
                "accountName": name,
            }
            return "https://img.vietqr.io/image/{}-{}-qr_only.png?{}".format(
                urllib.parse.quote(code), urllib.parse.quote(acct), urllib.parse.urlencode(q, safe="")
            )
        def refresh():
            url = build_url()
            if not url:
                messagebox.showinfo("Thông báo", "Nhập ngân hàng và số tài khoản")
                return
            try:
                with urllib.request.urlopen(url, timeout=15) as r:
                    b = r.read()
                data_holder["bytes"] = b
                data_holder["url"] = url
                im = Image.open(io.BytesIO(b))
                im = im.resize((280, 280))
                ph = ImageTk.PhotoImage(im)
                lbl.config(image=ph)
                lbl.image = ph
            except Exception as e:
                messagebox.showerror("Lỗi", str(e))
        def save_img():
            b = data_holder.get("bytes")
            if not b:
                return
            path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG", "*.png")])
            if not path:
                return
            try:
                with open(path, "wb") as f:
                    f.write(b)
                messagebox.showinfo("Thành công", "Đã lưu QR")
            except Exception as e:
                messagebox.showerror("Lỗi", str(e))
        btns = tk.Frame(win)
        btns.pack(pady=6)
        ttk.Button(btns, text="Tạo mã", command=refresh).pack(side="left", padx=6)
        ttk.Button(btns, text="Lưu ảnh", command=save_img).pack(side="left", padx=6)

    def _get_stock_for(self, pid):
        try:
            for r in self.ctrl.lay_tat_ca() or []:
                if r[0] == pid:
                    return int(r[12] or 0)
        except Exception:
            pass
        return 0

    def _start_cart_qty_edit(self, event):
        try:
            col = self.tree_cart.identify_column(event.x)
            if col != "#3":  # qty column
                return
            rowid = self.tree_cart.identify_row(event.y)
            if not rowid:
                return
            bbox = self.tree_cart.bbox(rowid, col)
            if not bbox:
                return
            x, y, w, h = bbox
            vals = self.tree_cart.item(rowid)["values"]
            pid, cur_qty = vals[0], vals[2]
            if self._qty_edit_entry and self._qty_edit_entry.winfo_exists():
                try:
                    self._qty_edit_entry.destroy()
                except Exception:
                    pass
            e = ttk.Entry(self.tree_cart, width=max(4, int(w/8)))
            e.insert(0, str(cur_qty))
            e.place(x=x, y=y, width=w, height=h)
            e.focus_set()
            e.select_range(0, 'end')
            e.bind("<Return>", lambda ev: self._commit_cart_qty_edit(True))
            e.bind("<Escape>", lambda ev: self._commit_cart_qty_edit(False))
            e.bind("<FocusOut>", lambda ev: self._commit_cart_qty_edit(True))
            self._qty_edit_entry = e
            self._qty_edit_target = {"row": rowid, "pid": pid}
        except Exception:
            pass

    def _commit_cart_qty_edit(self, accept=True):
        try:
            if not self._qty_edit_entry or not self._qty_edit_entry.winfo_exists():
                return
            e = self._qty_edit_entry
            target = self._qty_edit_target or {}
            pid = target.get("pid")
            if accept and pid in self.cart:
                try:
                    new_qty = int(float(e.get().strip()))
                except Exception:
                    new_qty = self.cart[pid]["qty"]
                if new_qty <= 0:
                    messagebox.showwarning("Dữ liệu không hợp lệ", "Số lượng phải > 0.")
                else:
                    stock = self._get_stock_for(pid)
                    if new_qty > stock:
                        messagebox.showwarning("Không đủ tồn", f"Tồn kho hiện tại: {stock}")
                    else:
                        self.cart[pid]["qty"] = new_qty
                        self._refresh_cart()
        finally:
            try:
                self._qty_edit_entry.destroy()
            except Exception:
                pass
            self._qty_edit_entry = None
            self._qty_edit_target = None

    def _inc_qty(self):
        try:
            sel = self.tree_cart.selection()
            if not sel:
                return
            pid = self.tree_cart.item(sel[0])["values"][0]
            if pid not in self.cart:
                return
            stock = self._get_stock_for(pid)
            new_qty = self.cart[pid]["qty"] + 1
            if new_qty > stock:
                messagebox.showwarning("Không đủ tồn", f"Tồn kho hiện tại: {stock}")
                return
            self.cart[pid]["qty"] = new_qty
            self._refresh_cart()
        except Exception:
            pass

    def _dec_qty(self):
        try:
            sel = self.tree_cart.selection()
            if not sel:
                return
            pid = self.tree_cart.item(sel[0])["values"][0]
            if pid not in self.cart:
                return
            new_qty = max(1, self.cart[pid]["qty"] - 1)
            self.cart[pid]["qty"] = new_qty
            self._refresh_cart()
        except Exception:
            pass

    def _load_patients(self):
        try:
            rows = self.patient_ctrl.lay_tat_ca() or []
        except Exception:
            rows = []
        vals = []
        mapping = {}
        for r in rows:
            pid, name = r[0], r[1]
            label = f"{pid} - {name}"
            vals.append(label)
            mapping[label] = pid
        self.patient_values = vals
        self.patient_map = mapping
        # Đặt giá trị cho combobox an toàn sau vòng lặp Tk để tránh lỗi invalid command name
        def apply_values():
            try:
                if hasattr(self, 'cbo_patient') and self.cbo_patient.winfo_exists():
                    self.cbo_patient['values'] = self.patient_values
            except Exception:
                pass
        try:
            self.parent.after(0, apply_values)
        except Exception:
            apply_values()

    def _open_patient_add(self):
        win = tk.Toplevel(self.parent)
        win.title("Bệnh nhân")
        frm = tk.Frame(win)
        frm.pack(padx=10, pady=10)
        tk.Label(frm, text="Họ tên").grid(row=0, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="Ngày sinh").grid(row=1, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="Giới tính").grid(row=2, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="Điện thoại").grid(row=3, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="Địa chỉ").grid(row=4, column=0, sticky="e", padx=4, pady=4)
        e_name = ttk.Entry(frm, width=28)
        e_dob = ttk.Entry(frm, width=28)
        e_gender = ttk.Entry(frm, width=28)
        e_phone = ttk.Entry(frm, width=28)
        e_addr = ttk.Entry(frm, width=28)
        e_name.grid(row=0, column=1, padx=4, pady=4)
        e_dob.grid(row=1, column=1, padx=4, pady=4)
        e_gender.grid(row=2, column=1, padx=4, pady=4)
        e_phone.grid(row=3, column=1, padx=4, pady=4)
        e_addr.grid(row=4, column=1, padx=4, pady=4)
        def do_save():
            name = e_name.get().strip()
            if not name:
                messagebox.showwarning("Thông báo", "Nhập họ tên")
                return
            self.patient_ctrl.them(name, e_dob.get().strip(), e_gender.get().strip(), e_phone.get().strip(), e_addr.get().strip())
            self._load_patients()
            try:
                self.parent.after(0, lambda: self.patient_var.set(next((v for v in self.patient_values if v.split(" - ")[1]==name), "")))
            except Exception:
                pass
            win.destroy()
        ttk.Button(frm, text="Lưu", command=do_save).grid(row=5, column=0, columnspan=2, pady=6)

    def _get_selected_patient_id(self):
        s = self.patient_var.get().strip()
        if not s:
            return None
        try:
            return int(s.split(" - ")[0])
        except Exception:
            return None

    def _open_patient_edit(self):
        pid = self._get_selected_patient_id()
        if not pid:
            messagebox.showinfo("Thông báo", "Chọn bệnh nhân để sửa")
            return
        rows = self.patient_ctrl.lay_tat_ca() or []
        rec = None
        for r in rows:
            if r[0] == pid:
                rec = r
                break
        if not rec:
            return
        win = tk.Toplevel(self.parent)
        win.title("Bệnh nhân")
        frm = tk.Frame(win)
        frm.pack(padx=10, pady=10)
        tk.Label(frm, text="Họ tên").grid(row=0, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="Ngày sinh").grid(row=1, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="Giới tính").grid(row=2, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="Điện thoại").grid(row=3, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="Địa chỉ").grid(row=4, column=0, sticky="e", padx=4, pady=4)
        e_name = ttk.Entry(frm, width=28)
        e_dob = ttk.Entry(frm, width=28)
        e_gender = ttk.Entry(frm, width=28)
        e_phone = ttk.Entry(frm, width=28)
        e_addr = ttk.Entry(frm, width=28)
        e_name.grid(row=0, column=1, padx=4, pady=4)
        e_dob.grid(row=1, column=1, padx=4, pady=4)
        e_gender.grid(row=2, column=1, padx=4, pady=4)
        e_phone.grid(row=3, column=1, padx=4, pady=4)
        e_addr.grid(row=4, column=1, padx=4, pady=4)
        e_name.insert(0, rec[1] or "")
        e_dob.insert(0, rec[2] or "")
        e_gender.insert(0, rec[3] or "")
        e_phone.insert(0, rec[4] or "")
        e_addr.insert(0, rec[5] or "")
        def do_update():
            name = e_name.get().strip()
            if not name:
                messagebox.showwarning("Thông báo", "Nhập họ tên")
                return
            self.patient_ctrl.cap_nhat(pid, name, e_dob.get().strip(), e_gender.get().strip(), e_phone.get().strip(), e_addr.get().strip())
            self._load_patients()
            try:
                self.parent.after(0, lambda: self.patient_var.set(f"{pid} - {name}"))
            except Exception:
                pass
            win.destroy()
        ttk.Button(frm, text="Cập nhật", command=do_update).grid(row=5, column=0, columnspan=2, pady=6)

    def _delete_patient(self):
        pid = self._get_selected_patient_id()
        if not pid:
            messagebox.showinfo("Thông báo", "Chọn bệnh nhân để xóa")
            return
        if not messagebox.askyesno("Xác nhận", "Xóa bệnh nhân này?"):
            return
        self.patient_ctrl.xoa(pid)
        self.patient_var.set("")
        self._load_patients()

    def _is_admin(self):
        """Check if current user is admin"""
        return self.current_user.get("role", "").lower() == "admin"

    def _import_prescription(self):
        pid_str = self.prescription_id_var.get().strip()
        if not pid_str:
            messagebox.showinfo("Thông báo", "Nhập ID đơn thuốc để nạp vào giỏ.")
            return
        try:
            rx_id = int(float(pid_str))
        except Exception:
            messagebox.showwarning("Dữ liệu không hợp lệ", "ID đơn thuốc phải là số.")
            return
        rx_items = PrescriptionController().danh_sach_dong(rx_id) or []
        if not rx_items:
            messagebox.showinfo("Thông báo", "Không có dòng thuốc trong đơn hoặc không tìm thấy đơn.")
            return
        # Tạo map thuốc hiện tại
        all_rows = self.ctrl.lay_tat_ca() or []
        rec_map = {r[0]: r for r in all_rows}
        added = 0
        warnings = []
        
        for it in rx_items:
            _rid, drug_id, ten, _dosage, qty, _inst = it
            rec = rec_map.get(drug_id)
            if not rec:
                warnings.append(f"Không tìm thấy thuốc ID {drug_id}")
                continue
            
            # Số lượng đã được tính từ lô còn hạn
            available = int(rec[12] or 0)
            current_in_cart = self.cart.get(drug_id, {"qty": 0}).get("qty", 0)
            can_add = max(0, available - current_in_cart)
            add_qty = min(int(qty or 0), can_add)
            if add_qty <= 0:
                warnings.append(f"Không đủ tồn cho {ten}")
                continue
            price = float(rec[8] or 0)
            if drug_id in self.cart:
                self.cart[drug_id]["qty"] += add_qty
            else:
                self.cart[drug_id] = {"ten": rec[1], "qty": add_qty, "price": price}
            added += 1
        self._refresh_cart()
        self._load_products()
        if warnings:
            messagebox.showwarning("Cảnh báo", "\n".join(warnings))
        if added:
            messagebox.showinfo("Thành công", f"Đã nạp {added} dòng từ đơn thuốc {rx_id}.")

    def _build_info(self, host):
        # Reset treeview style to default
        style = ttk.Style()
        style.theme_use("default")
        
        box = tk.Frame(host)
        box.pack(fill="both", expand=True)
        top = tk.Frame(box)
        top.pack(fill="x", pady=(0,6))
        ttk.Label(top, text="Tìm thuốc:").pack(side="left")
        ttk.Entry(top, textvariable=self.info_search, width=28).pack(side="left", padx=6)
        ttk.Label(top, text="Loại:").pack(side="left", padx=(10,2))
        self.cbo_cat_info = ttk.Combobox(top, textvariable=self.cat_filter_info, width=24, state="readonly", values=self.cat_values)
        self.cbo_cat_info.pack(side="left")
        self.cbo_cat_info.bind("<<ComboboxSelected>>", lambda e: self._load_info())
        ttk.Button(top, text="Tìm", command=self._load_info).pack(side="left")
        btns = tk.Frame(box)
        btns.pack(fill="x", pady=(0,6))
        if self._is_admin():
            ttk.Button(btns, text="Thêm", command=self._open_drug_add).pack(side="left")
            ttk.Button(btns, text="Sửa", command=self._open_drug_edit).pack(side="left", padx=(6,0))
            ttk.Button(btns, text="Xóa", command=self._delete_drug).pack(side="left", padx=(6,0))
        ttk.Button(btns, text="Tải lại", command=self._load_info).pack(side="left", padx=(6,0))
        cols = ("id","ten","loai","ncc","gia","sl","hsd")
        self.tree_info = ttk.Treeview(box, columns=cols, show="headings")
        for c, label, w, a in [("id","ID",60,"center"),("ten","Tên",220,"w"),("loai","Loại",150,"w"),("ncc","NCC",160,"w"),("gia","Giá",100,"e"),("sl","SL",80,"e"),("hsd","HSD",120,"w")]:
            self.tree_info.heading(c, text=label)
            self.tree_info.column(c, width=w, anchor=a)
        try:
            self.tree_info.tag_configure("expired", background="#ffecec")
            self.tree_info.tag_configure("exp_soon", background="#fff7e6")
        except Exception:
            pass
        self.tree_info.pack(fill="both", expand=True)

    def _load_categories(self):
        try:
            cats = LoaiDuocPhamController().lay_tat_ca() or []
        except Exception:
            cats = []
        vals = []
        mapping = {}
        for c in cats:
            cid, name = c[0], c[1]
            label = f"{cid} - {name}"
            vals.append(label)
            mapping[label] = cid
        # First option: 'Tất cả'
        self.cat_values = ["Tất cả"] + vals
        mapping["Tất cả"] = None
        self.cat_map = mapping
        def apply_values():
            try:
                if hasattr(self, 'cbo_cat_pos') and self.cbo_cat_pos.winfo_exists():
                    self.cbo_cat_pos['values'] = self.cat_values
                    if not (self.cat_filter_pos.get() or "").strip():
                        self.cat_filter_pos.set("Tất cả")
                if hasattr(self, 'cbo_cat_info') and self.cbo_cat_info.winfo_exists():
                    self.cbo_cat_info['values'] = self.cat_values
                    if not (self.cat_filter_info.get() or "").strip():
                        self.cat_filter_info.set("Tất cả")
            except Exception:
                pass
        try:
            self.parent.after(0, apply_values)
        except Exception:
            apply_values()

    def _load_info(self):
        for i in getattr(self, "tree_info", []).get_children() if hasattr(self, "tree_info") else []:
            self.tree_info.delete(i)
        kw = self.info_search.get().strip().lower()
        rows = self.ctrl.lay_tat_ca() or []
        cat = LoaiDuocPhamController().lay_tat_ca() or []
        sup = NhaCungCapController().lay_tat_ca() or []
        cat_map = {c[0]: c[1] for c in cat}
        sup_map = {s[0]: s[1] for s in sup}
        # current selected category filter
        sel = (self.cat_filter_info.get().strip() if hasattr(self, 'cat_filter_info') else "")
        sel_id = self.cat_map.get(sel) if sel else None
        
        for r in rows:
            rid = r[0]
            ten = r[1]
            if kw and kw not in (ten or "").lower():
                continue
            if sel_id and r[2] != sel_id:
                continue
            loai = cat_map.get(r[2], "")
            ncc = sup_map.get(r[3], "")
            gia = float(r[8] or 0)
            sl = int(r[12] or 0)  # Số lượng còn hạn từ lô
            
            # Lấy hạn gần nhất từ các lô còn hạn
            batches = self.ctrl.lay_lo_thuoc(rid)
            hsd = ""
            if batches:
                # Lấy lô có hạn gần nhất
                valid_batches = [b for b in batches if b[3] > 0]  # b[3] = quantity
                if valid_batches:
                    # Sắp xếp theo expiry_date
                    valid_batches.sort(key=lambda x: x[4])  # x[4] = expiry_date
                    hsd = valid_batches[0][4] if valid_batches else ""
            
            tag = ()
            try:
                if hsd:
                    d = datetime.strptime(str(hsd)[:10], "%Y-%m-%d")
                    today = datetime.today().date()
                    if d.date() < today:
                        tag = ("expired",)
                    elif (d.date() - today).days <= 30:
                        tag = ("exp_soon",)
            except Exception:
                tag = ()
            
            self.tree_info.insert("", "end", values=(rid, ten, loai, ncc, f"{gia:,.0f}", sl, hsd), tags=tag)

    def _select_info_id(self):
        sel = getattr(self, "tree_info", None).selection() if hasattr(self, "tree_info") else []
        if not sel:
            return None
        return self.tree_info.item(sel[0])["values"][0]

    def _find_drug_by_id(self, did):
        for r in self.ctrl.lay_tat_ca() or []:
            if r[0] == did:
                return r
        return None

    def _open_drug_add(self):
        if self.current_user.get("role", "employee") != "admin":
            messagebox.showwarning("Không có quyền", "Chỉ quản trị viên mới có thể thêm thuốc!")
            return
        win = tk.Toplevel(self.parent)
        win.title("Thuốc")
        frm = tk.Frame(win)
        frm.pack(padx=10, pady=10)
        tk.Label(frm, text="Tên").grid(row=0, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="Loại").grid(row=1, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="NCC").grid(row=2, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="Giá bán").grid(row=3, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="Số lượng").grid(row=4, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="HSD").grid(row=5, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="Hàm lượng").grid(row=6, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="Quy cách").grid(row=7, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="Hãng SX").grid(row=8, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="Giá quy đổi").grid(row=9, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="Đơn vị bán").grid(row=10, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="SL theo đơn vị").grid(row=11, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="Đơn vị cơ bản").grid(row=12, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="Giá bán/đv").grid(row=13, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="Mô tả").grid(row=14, column=0, sticky="e", padx=4, pady=4)
        e_name = ttk.Entry(frm, width=28)
        cats = LoaiDuocPhamController().lay_tat_ca() or []
        sups = NhaCungCapController().lay_tat_ca() or []
        cbo_cat = ttk.Combobox(frm, state="readonly", values=[f"{c[0]} - {c[1]}" for c in cats], width=26)
        cbo_sup = ttk.Combobox(frm, state="readonly", values=[f"{s[0]} - {s[1]}" for s in sups], width=26)
        e_price = ttk.Entry(frm, width=28)
        e_qty = ttk.Entry(frm, width=28)
        e_hsd = ttk.Entry(frm, width=28)
        e_hl = ttk.Entry(frm, width=28)
        e_qc = ttk.Entry(frm, width=28)
        e_hsx = ttk.Entry(frm, width=28)
        e_gqd = ttk.Entry(frm, width=28)
        e_dvb = ttk.Entry(frm, width=28)
        e_sldv = ttk.Entry(frm, width=28)
        e_dvcb = ttk.Entry(frm, width=28)
        e_gbdv = ttk.Entry(frm, width=28)
        e_desc = ttk.Entry(frm, width=28)
        e_name.grid(row=0, column=1, padx=4, pady=4)
        cbo_cat.grid(row=1, column=1, padx=4, pady=4)
        cbo_sup.grid(row=2, column=1, padx=4, pady=4)
        e_price.grid(row=3, column=1, padx=4, pady=4)
        e_qty.grid(row=4, column=1, padx=4, pady=4)
        e_hsd.grid(row=5, column=1, padx=4, pady=4)
        e_hl.grid(row=6, column=1, padx=4, pady=4)
        e_qc.grid(row=7, column=1, padx=4, pady=4)
        e_hsx.grid(row=8, column=1, padx=4, pady=4)
        e_gqd.grid(row=9, column=1, padx=4, pady=4)
        e_dvb.grid(row=10, column=1, padx=4, pady=4)
        e_sldv.grid(row=11, column=1, padx=4, pady=4)
        e_dvcb.grid(row=12, column=1, padx=4, pady=4)
        e_gbdv.grid(row=13, column=1, padx=4, pady=4)
        e_desc.grid(row=14, column=1, padx=4, pady=4)
        def parse_pair(s):
            try:
                return int(str(s).split(" - ")[0])
            except Exception:
                return None
        def do_save():
            name = e_name.get().strip()
            if not name:
                messagebox.showwarning("Thông báo", "Nhập tên thuốc")
                return
            loai_id = parse_pair(cbo_cat.get()) or 0
            ncc_id = parse_pair(cbo_sup.get()) or 0
            def fnum(x, dv=0.0):
                try:
                    return float(x)
                except Exception:
                    return dv
            def inum(x, dv=0):
                try:
                    return int(float(x))
                except Exception:
                    return dv
            args = [
                name,
                loai_id,
                ncc_id,
                e_hl.get().strip(),
                e_qc.get().strip(),
                e_hsx.get().strip(),
                fnum(e_gqd.get().strip(), 0.0),
                fnum(e_price.get().strip(), 0.0),
                e_dvb.get().strip(),
                inum(e_sldv.get().strip(), 0),
                e_dvcb.get().strip(),
                inum(e_qty.get().strip(), 0),
                e_hsd.get().strip(),
                fnum(e_gbdv.get().strip(), 0.0),
                e_desc.get().strip(),
            ]
            self.ctrl.them(*args)
            self._load_info()
            win.destroy()
        ttk.Button(frm, text="Lưu", command=do_save).grid(row=15, column=0, columnspan=2, pady=6)

    def _open_drug_edit(self):
        if self.current_user.get("role", "employee") != "admin":
            messagebox.showwarning("Không có quyền", "Chỉ quản trị viên mới có thể sửa thuốc!")
            return
        did = self._select_info_id()
        if not did:
            messagebox.showinfo("Thông báo", "Chọn thuốc để sửa")
            return
        rec = self._find_drug_by_id(did)
        if not rec:
            return
        win = tk.Toplevel(self.parent)
        win.title("Thuốc")
        frm = tk.Frame(win)
        frm.pack(padx=10, pady=10)
        tk.Label(frm, text="Tên").grid(row=0, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="Loại").grid(row=1, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="NCC").grid(row=2, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="Giá bán").grid(row=3, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="Số lượng").grid(row=4, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="HSD").grid(row=5, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="Hàm lượng").grid(row=6, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="Quy cách").grid(row=7, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="Hãng SX").grid(row=8, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="Giá quy đổi").grid(row=9, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="Đơn vị bán").grid(row=10, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="SL theo đơn vị").grid(row=11, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="Đơn vị cơ bản").grid(row=12, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="Giá bán/đv").grid(row=13, column=0, sticky="e", padx=4, pady=4)
        tk.Label(frm, text="Mô tả").grid(row=14, column=0, sticky="e", padx=4, pady=4)
        e_name = ttk.Entry(frm, width=28)
        cats = LoaiDuocPhamController().lay_tat_ca() or []
        sups = NhaCungCapController().lay_tat_ca() or []
        cbo_cat = ttk.Combobox(frm, state="readonly", values=[f"{c[0]} - {c[1]}" for c in cats], width=26)
        cbo_sup = ttk.Combobox(frm, state="readonly", values=[f"{s[0]} - {s[1]}" for s in sups], width=26)
        e_price = ttk.Entry(frm, width=28)
        e_qty = ttk.Entry(frm, width=28)
        e_hsd = ttk.Entry(frm, width=28)
        e_hl = ttk.Entry(frm, width=28)
        e_qc = ttk.Entry(frm, width=28)
        e_hsx = ttk.Entry(frm, width=28)
        e_gqd = ttk.Entry(frm, width=28)
        e_dvb = ttk.Entry(frm, width=28)
        e_sldv = ttk.Entry(frm, width=28)
        e_dvcb = ttk.Entry(frm, width=28)
        e_gbdv = ttk.Entry(frm, width=28)
        e_desc = ttk.Entry(frm, width=28)
        e_name.grid(row=0, column=1, padx=4, pady=4)
        cbo_cat.grid(row=1, column=1, padx=4, pady=4)
        cbo_sup.grid(row=2, column=1, padx=4, pady=4)
        e_price.grid(row=3, column=1, padx=4, pady=4)
        e_qty.grid(row=4, column=1, padx=4, pady=4)
        e_hsd.grid(row=5, column=1, padx=4, pady=4)
        e_hl.grid(row=6, column=1, padx=4, pady=4)
        e_qc.grid(row=7, column=1, padx=4, pady=4)
        e_hsx.grid(row=8, column=1, padx=4, pady=4)
        e_gqd.grid(row=9, column=1, padx=4, pady=4)
        e_dvb.grid(row=10, column=1, padx=4, pady=4)
        e_sldv.grid(row=11, column=1, padx=4, pady=4)
        e_dvcb.grid(row=12, column=1, padx=4, pady=4)
        e_gbdv.grid(row=13, column=1, padx=4, pady=4)
        e_desc.grid(row=14, column=1, padx=4, pady=4)
        e_name.insert(0, rec[1] or "")
        try:
            cbo_cat.set(next((f"{c[0]} - {c[1]}" for c in cats if c[0]==rec[2]), ""))
        except Exception:
            pass
        try:
            cbo_sup.set(next((f"{s[0]} - {s[1]}" for s in sups if s[0]==rec[3]), ""))
        except Exception:
            pass
        e_price.insert(0, str(rec[8] or ""))
        e_qty.insert(0, str(rec[12] or ""))
        e_hsd.insert(0, rec[13] or "")
        e_hl.insert(0, rec[4] or "")
        e_qc.insert(0, rec[5] or "")
        e_hsx.insert(0, rec[6] or "")
        e_gqd.insert(0, str(rec[7] or ""))
        e_dvb.insert(0, rec[9] or "")
        e_sldv.insert(0, str(rec[10] or ""))
        e_dvcb.insert(0, rec[11] or "")
        e_gbdv.insert(0, str(rec[14] or ""))
        e_desc.insert(0, (rec[15] if len(rec)>15 else ""))
        def parse_pair(s):
            try:
                return int(str(s).split(" - ")[0])
            except Exception:
                return None
        def do_update():
            loai_id = parse_pair(cbo_cat.get()) or 0
            ncc_id = parse_pair(cbo_sup.get()) or 0
            def fnum(x, dv=0.0):
                try:
                    return float(x)
                except Exception:
                    return dv
            def inum(x, dv=0):
                try:
                    return int(float(x))
                except Exception:
                    return dv
            args = [
                e_name.get().strip(),
                loai_id,
                ncc_id,
                e_hl.get().strip(),
                e_qc.get().strip(),
                e_hsx.get().strip(),
                fnum(e_gqd.get().strip(), 0.0),
                fnum(e_price.get().strip(), 0.0),
                e_dvb.get().strip(),
                inum(e_sldv.get().strip(), 0),
                e_dvcb.get().strip(),
                inum(e_qty.get().strip(), 0),
                e_hsd.get().strip(),
                fnum(e_gbdv.get().strip(), 0.0),
                e_desc.get().strip(),
            ]
            self.ctrl.cap_nhat(did, *args)
            self._load_info()
            win.destroy()
        ttk.Button(frm, text="Cập nhật", command=do_update).grid(row=15, column=0, columnspan=2, pady=6)

    def _delete_drug(self):
        if self.current_user.get("role", "employee") != "admin":
            messagebox.showwarning("Không có quyền", "Chỉ quản trị viên mới có thể xóa thuốc!")
            return
        did = self._select_info_id()
        if not did:
            messagebox.showinfo("Thông báo", "Chọn thuốc để xóa")
            return
        if not messagebox.askyesno("Xác nhận", "Xóa thuốc này?"):
            return
        self.ctrl.xoa(did)
        self._load_info()

    def _build_prescription(self, host):
        """Hiển thị PrescriptionView trong section"""
        from views.prescription_view import PrescriptionView
        PrescriptionView(host)

    def _build_invoices(self, host):
        # Reset treeview style to default
        style = ttk.Style()
        style.theme_use("default")
        
        main = tk.Frame(host)
        main.pack(fill="both", expand=True)
        left = tk.Frame(main)
        left.pack(side="left", fill="both", expand=True)
        ttk.Label(left, text="Danh sách hóa đơn", font=("Arial", 14, "bold")).pack(anchor="w")
        flt = tk.Frame(left)
        flt.pack(fill="x", pady=4)
        ttk.Label(flt, text="Tìm:").pack(side="left")
        e_inv = ttk.Entry(flt, textvariable=self.invoice_search_var, width=24)
        e_inv.pack(side="left", padx=6)
        ttk.Button(flt, text="Lọc", command=self._load_invoices).pack(side="left")
        e_inv.bind("<KeyRelease>", lambda e: self._load_invoices())
        flt2 = tk.Frame(left)
        flt2.pack(fill="x", pady=2)
        ttk.Label(flt2, text="Từ ngày:").pack(side="left")
        de_from = DateEntry(flt2, textvariable=self.inv_from_var, width=12, date_pattern="yyyy-mm-dd")
        de_from.pack(side="left", padx=(4,10))
        ttk.Label(flt2, text="Đến:").pack(side="left")
        de_to = DateEntry(flt2, textvariable=self.inv_to_var, width=12, date_pattern="yyyy-mm-dd")
        de_to.pack(side="left", padx=(4,10))
        ttk.Button(flt2, text="Áp dụng", command=self._load_invoices).pack(side="left")
        de_from.bind("<<DateEntrySelected>>", lambda e: self._load_invoices())
        de_to.bind("<<DateEntrySelected>>", lambda e: self._load_invoices())
        cols = ("id", "created", "total", "cashier")
        self.tree_inv = ttk.Treeview(left, columns=cols, show="headings")
        for c, label, w, a in [("id","ID",70,"center"),("created","Ngày",160,"w"),("total","Tổng",100,"e"),("cashier","Thu ngân",120,"w")]:
            self.tree_inv.heading(c, text=label)
            self.tree_inv.column(c, width=w, anchor=a)
        self.tree_inv.pack(fill="both", expand=True)
        btn_row = tk.Frame(left)
        btn_row.pack(fill="x", pady=6)
        ttk.Button(btn_row, text="Xuất PDF", command=self._export_invoices_pdf).pack(side="left")
        self.tree_inv.bind("<<TreeviewSelect>>", lambda e: self._load_invoice_items())

        right = tk.Frame(main)
        right.pack(side="left", fill="both", expand=True, padx=(10,0))
        ttk.Label(right, text="Chi tiết hóa đơn", font=("Arial", 14, "bold")).pack(anchor="w")
        cols2 = ("drug_id", "ten", "qty", "price", "sum")
        self.tree_inv_items = ttk.Treeview(right, columns=cols2, show="headings")
        for c, label, w, a in [("drug_id","Mã thuốc",80,"center"),("ten","Tên thuốc",220,"w"),("qty","SL",60,"e"),("price","Giá",90,"e"),("sum","Thành tiền",120,"e")]:
            self.tree_inv_items.heading(c, text=label)
            self.tree_inv_items.column(c, width=w, anchor=a)
        self.tree_inv_items.pack(fill="both", expand=True)

    def _load_invoices(self):
        for i in getattr(self, "tree_inv", []).get_children() if hasattr(self, "tree_inv") else []:
            self.tree_inv.delete(i)
        term = (self.invoice_search_var.get().strip().lower() if hasattr(self, "invoice_search_var") else "")
        dfrom = (self.inv_from_var.get().strip() or "") if hasattr(self, "inv_from_var") else ""
        dto = (self.inv_to_var.get().strip() or "") if hasattr(self, "inv_to_var") else ""
        rows = self.invoice_ctrl.list_invoices() or []
        for r in rows:
            iid, created, total, cashier, patient_id, note = r
            if term:
                if term not in str(iid).lower() and term not in (cashier or "").lower() and term not in (created or "").lower():
                    continue
            day = str(created)[:10]
            if dfrom and day < dfrom:
                continue
            if dto and day > dto:
                continue
            self.tree_inv.insert("", "end", values=(iid, created, f"{float(total or 0):,.0f}", cashier or ""))

    def _load_invoice_items(self):
        for i in getattr(self, "tree_inv_items", []).get_children() if hasattr(self, "tree_inv_items") else []:
            self.tree_inv_items.delete(i)
        sel = getattr(self, "tree_inv", None).selection() if hasattr(self, "tree_inv") else []
        if not sel:
            return
        invoice_id = self.tree_inv.item(sel[0])['values'][0]
        items = self.invoice_ctrl.get_items(invoice_id) or []
        for it in items:
            _, drug_id, ten, qty, price, line = it
            self.tree_inv_items.insert("", "end", values=(drug_id, ten, qty, f"{float(price or 0):,.0f}", f"{float(line or 0):,.0f}"))

    def _export_invoices_csv(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")], title="Lưu danh sách hóa đơn")
        if not path:
            return
        rows = self.invoice_ctrl.list_invoices() or []
        try:
            import csv
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["ID", "Ngày", "Tổng", "Thu ngân", "Bệnh nhân", "Ghi chú"]) 
                for r in rows:
                    iid, created, total, cashier, patient_id, note = r
                    w.writerow([iid, created, total, cashier or "", patient_id or "", note or ""])          
            messagebox.showinfo("Thành công", f"Đã xuất {len(rows)} hóa đơn ra CSV")
        except Exception as e:
            messagebox.showerror("Lỗi", str(e))

    def _export_invoices_pdf(self):
        # Export currently displayed (filtered) invoices in the Treeview to a simple PDF table
        path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            title="Lưu danh sách hóa đơn (PDF)"
        )
        if not path:
            return
        # Collect currently visible rows from the tree
        data = []
        try:
            for iid in self.tree_inv.get_children():
                vals = self.tree_inv.item(iid)["values"]
                # values: (id, created, total, cashier)
                data.append(vals)
        except Exception:
            data = []
        if not data:
            messagebox.showinfo("Thông báo", "Không có dữ liệu để xuất.")
            return
        # Try to use reportlab for PDF generation
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.pdfgen import canvas
            from reportlab.lib.units import mm
        except Exception:
            messagebox.showerror(
                "Thiếu thư viện",
                "Không tìm thấy reportlab. Vui lòng cài đặt: pip install reportlab"
            )
            return

        try:
            c = canvas.Canvas(path, pagesize=A4)
            width, height = A4
            margin = 15 * mm
            y = height - margin
            # Title
            c.setFont("Helvetica-Bold", 14)
            c.drawString(margin, y, "Danh sách hóa đơn")
            y -= 10 * mm
            # Filters summary
            c.setFont("Helvetica", 9)
            try:
                term = self.invoice_search_var.get().strip()
            except Exception:
                term = ""
            try:
                dfrom = self.inv_from_var.get().strip()
            except Exception:
                dfrom = ""
            try:
                dto = self.inv_to_var.get().strip()
            except Exception:
                dto = ""
            c.drawString(margin, y, f"Tìm: {term or '-'}   Từ: {dfrom or '-'}   Đến: {dto or '-'}")
            y -= 8 * mm
            # Header row
            headers = ["ID", "Ngày", "Tổng", "Thu ngân"]
            col_widths = [25*mm, 50*mm, 30*mm, 60*mm]
            c.setFont("Helvetica-Bold", 10)
            x = margin
            for h, wmm in zip(headers, col_widths):
                c.drawString(x, y, str(h))
                x += wmm
            y -= 6 * mm
            c.setFont("Helvetica", 10)
            # Rows
            for row in data:
                if y < margin + 15*mm:
                    c.showPage()
                    y = height - margin
                    c.setFont("Helvetica-Bold", 10)
                    x = margin
                    for h, wmm in zip(headers, col_widths):
                        c.drawString(x, y, str(h))
                        x += wmm
                    y -= 6 * mm
                    c.setFont("Helvetica", 10)
                x = margin
                vals = [row[0], str(row[1])[:19], row[2], row[3]]
                for v, wmm in zip(vals, col_widths):
                    c.drawString(x, y, str(v))
                    x += wmm
                y -= 6 * mm
            c.showPage()
            c.save()
            messagebox.showinfo("Thành công", f"Đã xuất {len(data)} dòng hóa đơn ra PDF")
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể tạo PDF: {e}")

    def _open_change_password(self):
        user = self.current_user if isinstance(self.current_user, dict) else {}
        uid = user.get("id")
        if not uid:
            messagebox.showwarning("Thông báo", "Không xác định được người dùng hiện tại.")
            return
        win = tk.Toplevel(self.parent)
        win.title("Đổi mật khẩu")
        frm = tk.Frame(win)
        frm.pack(padx=12, pady=12)
        tk.Label(frm, text="Mật khẩu mới:").grid(row=0, column=0, sticky="e", padx=4, pady=4)
        e1 = ttk.Entry(frm, show="*")
        e1.grid(row=0, column=1, padx=4, pady=4)
        tk.Label(frm, text="Xác nhận:").grid(row=1, column=0, sticky="e", padx=4, pady=4)
        e2 = ttk.Entry(frm, show="*")
        e2.grid(row=1, column=1, padx=4, pady=4)
        def do_change():
            p1 = e1.get().strip()
            p2 = e2.get().strip()
            if not p1 or not p2:
                messagebox.showwarning("Cảnh báo", "Vui lòng nhập đủ thông tin")
                return
            if p1 != p2:
                messagebox.showerror("Lỗi", "Mật khẩu không khớp")
                return
            ok = UserController().change_password(uid, p1)
            if ok:
                messagebox.showinfo("Thành công", "Đổi mật khẩu thành công!")
                win.destroy()
            else:
                messagebox.showerror("Lỗi", "Đổi mật khẩu thất bại!")
        ttk.Button(frm, text="Cập nhật", command=do_change).grid(row=2, column=0, columnspan=2, pady=8)

    def _logout_app(self):
        root = self.parent.winfo_toplevel()
        if hasattr(root, "handle_logout"):
            root.handle_logout()
        else:
            messagebox.showinfo("Thông báo", "Không thể đăng xuất từ đây. Hãy dùng nút Đăng xuất ở menu.")

    def _open_calculator(self):
        """Open Windows calculator"""
        from views.utils import open_calculator
        open_calculator()

    def _open_notepad(self):
        """Open Windows notepad"""
        from views.utils import open_notepad
        open_notepad()

    def _open_word(self):
        """Open Microsoft Word"""
        from views.utils import open_word
        open_word()
