"""POS (Point of Sale) section - Product search, cart, checkout"""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk
from datetime import datetime
import copy
import urllib.parse, urllib.request, io
from .sales_base import SalesBase
from controller.prescription_controller import PrescriptionController


class POSSection(SalesBase):
    """POS interface with product list, cart, and checkout"""
    
    def __init__(self, parent, current_user=None):
        super().__init__(parent, current_user)
        self.search_var = tk.StringVar()
        self.qty_var = tk.StringVar(value="1")
        self.total_var = tk.StringVar(value="0")
        self.cat_filter_pos = tk.StringVar()
        self.discount_var = tk.StringVar(value="0")
        self.tax_var = tk.StringVar(value="0")
        self.cash_var = tk.StringVar(value="")
        self.change_var = tk.StringVar(value="0")
        self.prescription_id_var = tk.StringVar()
        self.patient_var = tk.StringVar()
        self._qty_edit_entry = None
        self._qty_edit_target = None
        
    def build(self, host):
        """Build POS UI"""
        main = ttk.Panedwindow(host, orient="horizontal")
        main.pack(fill="both", expand=True)
        left = tk.Frame(main, width=450)
        right = tk.Frame(main, width=700)
        left.pack_propagate(False)
        right.pack_propagate(False)
        main.add(left, weight=1)
        main.add(right, weight=1)
        
        # Left panel: Product search
        top = tk.Frame(left)
        top.pack(fill="x", pady=(0,6))
        ttk.Label(top, text="Tìm thuốc:").pack(side="left")
        ttk.Entry(top, textvariable=self.search_var, width=28).pack(side="left", padx=6)
        ttk.Label(top, text="Loại:").pack(side="left", padx=(10,2))
        self.cbo_cat_pos = ttk.Combobox(top, textvariable=self.cat_filter_pos, width=24, state="readonly", values=self.cat_values)
        self.cbo_cat_pos.pack(side="left")
        self.cbo_cat_pos.bind("<<ComboboxSelected>>", lambda e: self.load_products())
        btn_search = self._create_button_with_hover(
            top, text="🔍 Tìm", command=self.load_products,
            bg="#3498db", fg="white", hover_bg="#2980b9",
            font=("Arial", 9, "bold"), relief="flat", padx=10, pady=5
        )
        btn_search.pack(side="left", padx=(6,0))
        
        # Prescription import
        rx_bar = tk.Frame(left)
        rx_bar.pack(fill="x", pady=(6,6))
        ttk.Label(rx_bar, text="Đơn thuốc ID:").pack(side="left")
        ttk.Entry(rx_bar, textvariable=self.prescription_id_var, width=10).pack(side="left", padx=6)
        btn_import = self._create_button_with_hover(
            rx_bar, text="📋 Nạp vào giỏ", command=self._import_prescription,
            bg="#9b59b6", fg="white", hover_bg="#8e44ad",
            font=("Arial", 9, "bold"), relief="flat", padx=10, pady=5
        )
        btn_import.pack(side="left")
        
        # Product table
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
        
        # Add to cart bar
        add_bar = tk.Frame(left)
        add_bar.pack(fill="x", pady=6)
        ttk.Label(add_bar, text="Số lượng:").pack(side="left")
        e_qty = ttk.Entry(add_bar, textvariable=self.qty_var, width=8)
        e_qty.pack(side="left", padx=6)
        e_qty.bind("<Return>", lambda e: self._add_to_cart())
        btn_add = self._create_button_with_hover(
            add_bar, text="➕ Thêm vào giỏ", command=self._add_to_cart,
            bg="#27ae60", fg="white", hover_bg="#229954",
            font=("Arial", 10, "bold"), relief="flat", padx=12, pady=5
        )
        btn_add.pack(side="left", padx=5)
        
        # Right panel: Cart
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
        
        # Footer: Patient, totals, buttons
        footer_top = tk.Frame(right)
        footer_top.pack(fill="x", pady=4)
        ttk.Label(footer_top, text="Tổng:").pack(side="left")
        ttk.Label(footer_top, textvariable=self.total_var, font=("Arial", 12, "bold")).pack(side="left", padx=6)
        ttk.Label(footer_top, text="Bệnh nhân:").pack(side="left", padx=(10,2))
        self.cbo_patient = ttk.Combobox(footer_top, textvariable=self.patient_var, width=24, state="readonly", values=self.patient_values)
        self.cbo_patient.pack(side="left")
        
        btn_refresh = self._create_button_with_hover(
            footer_top, text="↻", command=self._load_patients_ui,
            bg="#95a5a6", fg="white", hover_bg="#7f8c8d",
            font=("Arial", 10, "bold"), relief="flat", width=2, pady=4
        )
        btn_refresh.pack(side="left", padx=(2,6))
        
        btn_add_patient = self._create_button_with_hover(
            footer_top, text="➕ Thêm BN", command=self._open_patient_add,
            bg="#27ae60", fg="white", hover_bg="#229954",
            font=("Arial", 9), relief="flat", padx=8, pady=4
        )
        btn_add_patient.pack(side="left")
        
        btn_edit_patient = self._create_button_with_hover(
            footer_top, text="✏️ Sửa BN", command=self._open_patient_edit,
            bg="#3498db", fg="white", hover_bg="#2980b9",
            font=("Arial", 9), relief="flat", padx=8, pady=4
        )
        btn_edit_patient.pack(side="left", padx=(4,0))
        
        btn_del_patient = self._create_button_with_hover(
            footer_top, text="🗑️ Xóa BN", command=self._delete_patient,
            bg="#e74c3c", fg="white", hover_bg="#c0392b",
            font=("Arial", 9), relief="flat", padx=8, pady=4
        )
        btn_del_patient.pack(side="left", padx=(4,0))
        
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
        
        # Buttons with hover effects
        btn_checkout = self._create_button_with_hover(
            footer_bottom, text="💰 Thanh toán", command=self._checkout,
            bg="#27ae60", fg="white", hover_bg="#229954",
            font=("Arial", 10, "bold"), relief="flat", padx=15, pady=6
        )
        btn_checkout.pack(side="right", padx=4)
        
        btn_qr = self._create_button_with_hover(
            footer_bottom, text="📱 QR thanh toán", command=self._open_payment_qr,
            bg="#3498db", fg="white", hover_bg="#2980b9",
            font=("Arial", 9, "bold"), relief="flat", padx=10, pady=6
        )
        btn_qr.pack(side="right", padx=4)
        
        btn_clear_cart = self._create_button_with_hover(
            footer_bottom, text="🗑️ Xóa giỏ", command=self._clear_cart,
            bg="#e74c3c", fg="white", hover_bg="#c0392b",
            font=("Arial", 9), relief="flat", padx=8, pady=6
        )
        btn_clear_cart.pack(side="right", padx=4)
        
        btn_remove = self._create_button_with_hover(
            footer_bottom, text="❌ Xóa dòng", command=self._remove_selected,
            bg="#e67e22", fg="white", hover_bg="#d35400",
            font=("Arial", 9), relief="flat", padx=8, pady=6
        )
        btn_remove.pack(side="right", padx=4)
        
        btn_inc = self._create_button_with_hover(
            footer_bottom, text="+", command=self._inc_qty,
            bg="#95a5a6", fg="white", hover_bg="#7f8c8d",
            font=("Arial", 10, "bold"), relief="flat", width=3, pady=6
        )
        btn_inc.pack(side="right", padx=2)
        
        btn_dec = self._create_button_with_hover(
            footer_bottom, text="-", command=self._dec_qty,
            bg="#95a5a6", fg="white", hover_bg="#7f8c8d",
            font=("Arial", 10, "bold"), relief="flat", width=3, pady=6
        )
        btn_dec.pack(side="right", padx=2)
        
        btn_recall = self._create_button_with_hover(
            footer_bottom, text="↩️ Khôi phục", command=self._open_recall_cart,
            bg="#9b59b6", fg="white", hover_bg="#8e44ad",
            font=("Arial", 9), relief="flat", padx=8, pady=6
        )
        btn_recall.pack(side="right", padx=4)
        
        btn_hold = self._create_button_with_hover(
            footer_bottom, text="⏸️ Giữ giỏ", command=self._hold_cart,
            bg="#16a085", fg="white", hover_bg="#138d75",
            font=("Arial", 9), relief="flat", padx=8, pady=6
        )
        btn_hold.pack(side="right", padx=4)
        
        # Load data
        self._load_patients_ui()
        
    def _load_patients_ui(self):
        """Load patients and update UI combobox"""
        self._load_patients()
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
    
    def load_products(self):
        """Load and display products based on search/filter"""
        for i in getattr(self, "tree_prod", []).get_children() if hasattr(self, "tree_prod") else []:
            self.tree_prod.delete(i)
        keyword = self.search_var.get().strip().lower()
        sel = self.cat_filter_pos.get().strip()
        cat_id = self.cat_map.get(sel) if sel else None
        rows = self.ctrl.lay_tat_ca() or []
        for r in rows:
            rid, ten, gia, sl = r[0], r[1], float(r[8] or 0), int(r[12] or 0)
            if keyword and keyword not in (ten or "").lower():
                continue
            if cat_id and r[2] != cat_id:
                continue
            tags = ("low",) if sl <= 5 else ()
            self.tree_prod.insert("", "end", values=(rid, ten, f"{gia:,.0f}", sl), tags=tags)
    
    def _get_selected_product_id(self):
        sel = self.tree_prod.selection()
        if not sel:
            messagebox.showinfo("Thông báo", "Vui lòng chọn một thuốc trong danh sách.")
            return None
        return self.tree_prod.item(sel[0])["values"][0]
    
    def _quick_add_selected(self, event=None):
        try:
            sel = self.tree_prod.selection()
            if not sel:
                return
            self.qty_var.set("1")
            self._add_to_cart()
        except Exception:
            pass
    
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
        available = int(record[12] or 0)
        if qty > available:
            messagebox.showwarning("Không đủ tồn", f"Tồn kho hiện tại: {available}")
            return
        price = float(record[8] or 0)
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
            self.tree_cart.insert("", "end", values=(pid, item["ten"], item["qty"], f"{item['price']:,.0f}", f"{line:,.0f}"))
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
    
    def _start_cart_qty_edit(self, event):
        try:
            col = self.tree_cart.identify_column(event.x)
            if col != "#3":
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
        self.load_products()
        if warnings:
            messagebox.showwarning("Cảnh báo", "\n".join(warnings))
        if added:
            messagebox.showinfo("Thành công", f"Đã nạp {added} dòng từ đơn thuốc {rx_id}.")
    
    def _checkout(self):
        if not self.cart:
            messagebox.showinfo("Thông báo", "Giỏ hàng đang trống.")
            return
        rows_all = self.ctrl.lay_tat_ca() or []
        updated = 0
        try:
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
            patient_id = None
            sel_patient = self.patient_var.get().strip()
            if sel_patient and sel_patient in self.patient_map:
                patient_id = self.patient_map.get(sel_patient)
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
                new_qty = current - item["qty"]
                args = [
                    record[1], record[2], record[3], record[4], record[5], record[6],
                    record[7], record[8], record[9], record[10], record[11], new_qty,
                    record[13], record[14], record[15] if len(record) > 15 else ""
                ]
                self.ctrl.cap_nhat(pid, *args)
                self.invoice_ctrl.add_item(invoice_id, pid, item["qty"], item["price"])
                updated += 1
            messagebox.showinfo("Thành công", f"Đã thanh toán {updated} mặt hàng. Mã hóa đơn: {invoice_id}")
            self.cart.clear()
            self._refresh_cart()
            self.load_products()
        except Exception as e:
            messagebox.showerror("Lỗi", str(e))
    
    def _get_selected_patient_id(self):
        s = self.patient_var.get().strip()
        if not s:
            return None
        try:
            return int(s.split(" - ")[0])
        except Exception:
            return None
    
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
            self._load_patients_ui()
            try:
                self.parent.after(0, lambda: self.patient_var.set(next((v for v in self.patient_values if v.split(" - ")[1]==name), "")))
            except Exception:
                pass
            win.destroy()
        ttk.Button(frm, text="Lưu", command=do_save).grid(row=5, column=0, columnspan=2, pady=6)
    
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
            self._load_patients_ui()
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
        self._load_patients_ui()
