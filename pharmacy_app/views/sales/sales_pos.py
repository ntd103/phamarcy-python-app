"""POS (Point of Sale) section - Product search, cart, checkout"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk
from datetime import datetime
import copy
import urllib.parse, urllib.request, io
from .sales_base import SalesBase
from .sales_base import SalesBase
from controller.sales_controller import SalesController
from controller.prescription_controller import PrescriptionController
from views.mixins.cart_mixin import CartMixin


class POSSection(SalesBase, CartMixin):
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
        self.use_points_var = tk.BooleanVar(value=False)
        self.current_points_var = tk.StringVar(value="0")
        self._qty_edit_entry = None
        self._qty_edit_target = None
        self._qty_edit_target = None
        self.controller = SalesController()
        self.rx_ctrl = PrescriptionController()

    def build(self, host):
        """Build POS UI"""
        main = ttk.Panedwindow(host, orient="horizontal")
        main.pack(fill="both", expand=True)
        left = tk.Frame(main, width=450, bg="#f6f7f9")
        right = tk.Frame(main, width=700, bg="#f6f7f9")
        left.pack_propagate(False)
        right.pack_propagate(False)
        main.add(left, weight=1)
        main.add(right, weight=1)

        # Left panel: Product search
        top = tk.Frame(left, bg="#f6f7f9")
        top.pack(fill="x", pady=(0, 6))
        tk.Label(top, text="Tìm thuốc:", bg="#f6f7f9").pack(side="left")
        ttk.Entry(top, textvariable=self.search_var, width=28).pack(side="left", padx=6)
        tk.Label(top, text="Loại:", bg="#f6f7f9").pack(side="left", padx=(10, 2))
        self.cbo_cat_pos = ttk.Combobox(
            top,
            textvariable=self.cat_filter_pos,
            width=24,
            state="readonly",
            values=self.cat_values,
        )
        self.cbo_cat_pos.pack(side="left")
        self.cbo_cat_pos.bind("<<ComboboxSelected>>", lambda e: self.load_products())
        btn_search = self._create_button_with_hover(
            top,
            text="🔍 Tìm",
            command=self.load_products,
            bg="#3498db",
            fg="white",
            hover_bg="#2980b9",
            font=("Arial", 9, "bold"),
            relief="flat",
            padx=10,
            pady=5,
        )
        btn_search.pack(side="left", padx=(6, 0))

        # Prescription import
        rx_bar = tk.Frame(left, bg="#f6f7f9")
        rx_bar.pack(fill="x", pady=(6, 6))
        tk.Label(rx_bar, text="Đơn thuốc ID:", bg="#f6f7f9").pack(side="left")
        ttk.Entry(rx_bar, textvariable=self.prescription_id_var, width=10).pack(
            side="left", padx=6
        )
        btn_import = self._create_button_with_hover(
            rx_bar,
            text="📋 Nạp vào giỏ",
            command=self._import_prescription,
            bg="#9b59b6",
            fg="white",
            hover_bg="#8e44ad",
            font=("Arial", 9, "bold"),
            relief="flat",
            padx=10,
            pady=5,
        )
        btn_import.pack(side="left")

        # Product table
        cols = ("id", "ten", "gia", "sl")
        prod_wrap = tk.Frame(left, bg="#f6f7f9")
        prod_wrap.pack(fill="both", expand=True)
        self.tree_prod = ttk.Treeview(prod_wrap, columns=cols, show="headings")
        for c, label, w, anchor in [
            ("id", "ID", 40, "center"),
            ("ten", "Tên thuốc", 220, "w"),
            ("gia", "Giá bán", 90, "e"),
            ("sl", "SL tồn", 70, "e"),
        ]:
            self.tree_prod.heading(c, text=label)
            self.tree_prod.column(c, width=w, anchor=anchor)
        try:
            self.tree_prod.tag_configure("low", background="#fff5f5")
        except Exception:
            pass
        self.tree_prod.pack(side="left", fill="both", expand=True)
        prod_scroll = ttk.Scrollbar(
            prod_wrap, orient="vertical", command=self.tree_prod.yview
        )
        self.tree_prod.configure(yscrollcommand=prod_scroll.set)
        prod_scroll.pack(side="right", fill="y")

        # Add mouse wheel scrolling
        def _on_prod_mousewheel(event):
            self.tree_prod.yview_scroll(int(-1 * (event.delta / 120)), "units")

        self.tree_prod.bind("<MouseWheel>", _on_prod_mousewheel)
        self.tree_prod.bind("<Double-1>", self._quick_add_selected)

        # Add to cart bar
        add_bar = tk.Frame(left, bg="#f6f7f9")
        add_bar.pack(fill="x", pady=6)
        tk.Label(add_bar, text="Số lượng:", bg="#f6f7f9").pack(side="left")
        e_qty = ttk.Entry(add_bar, textvariable=self.qty_var, width=8)
        e_qty.pack(side="left", padx=6)
        e_qty.bind("<Return>", lambda e: self._add_to_cart())
        btn_add = self._create_button_with_hover(
            add_bar,
            text="➕ Thêm vào giỏ",
            command=self._add_to_cart,
            bg="#27ae60",
            fg="white",
            hover_bg="#229954",
            font=("Arial", 10, "bold"),
            relief="flat",
            padx=12,
            pady=5,
        )
        btn_add.pack(side="left", padx=5)

        # Right panel: Cart
        tk.Label(right, text="Giỏ hàng", font=("Arial", 14, "bold"), bg="#f6f7f9").pack(
            anchor="w"
        )
        cols2 = ("id", "ten", "qty", "price", "sum")
        cart_wrap = tk.Frame(right, bg="#f6f7f9")
        cart_wrap.pack(fill="both", expand=True)
        self.tree_cart = ttk.Treeview(cart_wrap, columns=cols2, show="headings")
        for c, label, w, anchor in [
            ("id", "ID", 50, "center"),
            ("ten", "Tên", 200, "w"),
            ("qty", "SL", 60, "e"),
            ("price", "Giá", 90, "e"),
            ("sum", "Tạm tính", 110, "e"),
        ]:
            self.tree_cart.heading(c, text=label)
            self.tree_cart.column(c, width=w, anchor=anchor)
        self.tree_cart.pack(side="left", fill="both", expand=True)
        cart_scroll = ttk.Scrollbar(
            cart_wrap, orient="vertical", command=self.tree_cart.yview
        )
        self.tree_cart.configure(yscrollcommand=cart_scroll.set)
        cart_scroll.pack(side="right", fill="y")

        # Add mouse wheel scrolling
        def _on_cart_mousewheel(event):
            self.tree_cart.yview_scroll(int(-1 * (event.delta / 120)), "units")

        self.tree_cart.bind("<MouseWheel>", _on_cart_mousewheel)
        self.tree_cart.bind("<Double-1>", self._start_cart_qty_edit)
        self.tree_cart.bind("<Delete>", lambda e: self._remove_selected())
        self.tree_cart.bind("<Control-Return>", lambda e: self._checkout())

        # Footer: Patient, totals, buttons
        footer_top = tk.Frame(right, bg="#f6f7f9")
        footer_top.pack(fill="x", pady=4)
        tk.Label(footer_top, text="Tổng:", bg="#f6f7f9").pack(side="left")
        tk.Label(
            footer_top,
            textvariable=self.total_var,
            font=("Arial", 12, "bold"),
            bg="#f6f7f9",
        ).pack(side="left", padx=6)
        tk.Label(footer_top, text="Bệnh nhân:", bg="#f6f7f9").pack(
            side="left", padx=(10, 2)
        )
        self.cbo_patient = ttk.Combobox(
            footer_top,
            textvariable=self.patient_var,
            width=24,
            state="readonly",
            values=self.patient_values,
        )
        self.cbo_patient.pack(side="left")
        self.cbo_patient.bind("<<ComboboxSelected>>", self._on_patient_select)

        btn_refresh = self._create_button_with_hover(
            footer_top,
            text="↻",
            command=self._load_patients_ui,
            bg="#95a5a6",
            fg="white",
            hover_bg="#7f8c8d",
            font=("Arial", 10, "bold"),
            relief="flat",
            width=2,
            pady=4,
        )
        btn_refresh.pack(side="left", padx=(2, 6))

        # Loyalty Points UI
        tk.Checkbutton(
            footer_top,
            text="Dùng điểm",
            variable=self.use_points_var,
            command=self._recalc_total,
            bg="#f6f7f9",
        ).pack(side="left", padx=(10, 2))
        tk.Label(footer_top, text="Có:", bg="#f6f7f9").pack(side="left")
        tk.Label(
            footer_top,
            textvariable=self.current_points_var,
            font=("Arial", 10, "bold"),
            fg="#2980b9",
            bg="#f6f7f9",
        ).pack(side="left", padx=2)
        tk.Label(footer_top, text="điểm", bg="#f6f7f9").pack(side="left")

        # Split footer_bottom into two rows
        footer_inputs = tk.Frame(right, bg="#f6f7f9")
        footer_inputs.pack(fill="x", pady=(4, 2))

        footer_actions = tk.Frame(right, bg="#f6f7f9")
        footer_actions.pack(fill="x", pady=(2, 4))

        # 1. Inputs Row (Top)
        tk.Label(footer_inputs, text="Giảm (%):", bg="#f6f7f9").pack(side="left")
        e_disc = ttk.Entry(footer_inputs, textvariable=self.discount_var, width=5)
        e_disc.pack(side="left", padx=(4, 8))
        e_disc.bind("<KeyRelease>", lambda e: self._recalc_total())
        tk.Label(footer_inputs, text="Thuế (%):", bg="#f6f7f9").pack(side="left")
        e_tax = ttk.Entry(footer_inputs, textvariable=self.tax_var, width=5)
        e_tax.pack(side="left", padx=(4, 8))
        e_tax.bind("<KeyRelease>", lambda e: self._recalc_total())
        tk.Label(footer_inputs, text="Tiền KH trả:", bg="#f6f7f9").pack(side="left")
        e_cash = ttk.Entry(footer_inputs, textvariable=self.cash_var, width=10)
        e_cash.pack(side="left", padx=(4, 8))
        e_cash.bind("<KeyRelease>", lambda e: self._recalc_total())
        tk.Label(footer_inputs, text="Thối lại:", bg="#f6f7f9").pack(side="left")
        tk.Label(
            footer_inputs,
            textvariable=self.change_var,
            font=("Arial", 11, "bold"),
            bg="#f6f7f9",
        ).pack(side="left", padx=(4, 8))

        # 2. Actions Row (Bottom) - Right Aligned
        btn_checkout = self._create_button_with_hover(
            footer_actions,
            text="💰 Thanh toán",
            command=self._checkout,
            bg="#27ae60",
            fg="white",
            hover_bg="#229954",
            font=("Arial", 10, "bold"),
            relief="flat",
            padx=15,
            pady=6,
        )
        btn_checkout.pack(side="right", padx=4)

        btn_qr = self._create_button_with_hover(
            footer_actions,
            text="📱 QR thanh toán",
            command=self._open_payment_qr,
            bg="#3498db",
            fg="white",
            hover_bg="#2980b9",
            font=("Arial", 9, "bold"),
            relief="flat",
            padx=10,
            pady=6,
        )
        btn_qr.pack(side="right", padx=4)

        btn_clear_cart = self._create_button_with_hover(
            footer_actions,
            text="🗑️ Xóa giỏ",
            command=self._clear_cart,
            bg="#e74c3c",
            fg="white",
            hover_bg="#c0392b",
            font=("Arial", 9),
            relief="flat",
            padx=8,
            pady=6,
        )
        btn_clear_cart.pack(side="right", padx=4)

        btn_remove = self._create_button_with_hover(
            footer_actions,
            text="❌ Xóa dòng",
            command=self._remove_selected,
            bg="#e67e22",
            fg="white",
            hover_bg="#d35400",
            font=("Arial", 9),
            relief="flat",
            padx=8,
            pady=6,
        )
        btn_remove.pack(side="right", padx=4)

        btn_inc = self._create_button_with_hover(
            footer_actions,
            text="+",
            command=self._inc_qty,
            bg="#95a5a6",
            fg="white",
            hover_bg="#7f8c8d",
            font=("Arial", 10, "bold"),
            relief="flat",
            width=3,
            pady=6,
        )
        btn_inc.pack(side="right", padx=2)

        btn_dec = self._create_button_with_hover(
            footer_actions,
            text="-",
            command=self._dec_qty,
            bg="#95a5a6",
            fg="white",
            hover_bg="#7f8c8d",
            font=("Arial", 10, "bold"),
            relief="flat",
            width=3,
            pady=6,
        )
        btn_dec.pack(side="right", padx=2)

        btn_recall = self._create_button_with_hover(
            footer_actions,
            text="↩️ Khôi phục",
            command=self._open_recall_cart,
            bg="#9b59b6",
            fg="white",
            hover_bg="#8e44ad",
            font=("Arial", 9),
            relief="flat",
            padx=8,
            pady=6,
        )
        btn_recall.pack(side="right", padx=4)

        btn_hold = self._create_button_with_hover(
            footer_actions,
            text="⏸️ Giữ giỏ",
            command=self._hold_cart,
            bg="#16a085",
            fg="white",
            hover_bg="#138d75",
            font=("Arial", 9),
            relief="flat",
            padx=8,
            pady=6,
        )
        btn_hold.pack(side="right", padx=4)

        # Load data
        self._load_patients_ui()
        self.load_products()

    def _import_prescription(self):
        """Import drugs from a prescription ID"""
        pid_str = self.prescription_id_var.get().strip()
        if not pid_str:
            messagebox.showwarning("Thông báo", "Vui lòng nhập ID đơn thuốc")
            return

        try:
            pid = int(pid_str)
        except ValueError:
            messagebox.showerror("Lỗi", "ID đơn thuốc phải là số")
            return

        # Get prescription details
        details = self.rx_ctrl.get_details(pid)
        if not details:
            messagebox.showwarning(
                "Thông báo", f"Không tìm thấy đơn thuốc ID {pid} hoặc đơn thuốc trống"
            )
            return

        # details: list of (drug_id, drug_name, quantity, usage, unit)
        count = 0
        for item in details:
            drug_id = item[0]
            qty = item[2]

            # Check if drug exists and has stock
            record = None
            record = None
            for r in self.ctrl.lay_tat_ca() or []:
                if r["id"] == drug_id:
                    record = r
                    break

            if not record:
                continue

            # Add to cart (logic similar to _add_to_cart but skipping some UI checks for speed)
            available = int(record["so_luong"] or 0)
            price = float(record["gia_ban"] or 0)

            cart_item = self.cart.get(drug_id)
            current_qty = cart_item["qty"] if cart_item else 0

            if current_qty + qty > available:
                messagebox.showwarning(
                    "Cảnh báo",
                    f"Thuốc {record['ten_thuoc']} không đủ tồn (Cần: {current_qty + qty}, Có: {available}). Đã thêm tối đa có thể.",
                )
                qty = available - current_qty

            if qty > 0:
                if cart_item:
                    self.cart[drug_id]["qty"] += qty
                else:
                    self.cart[drug_id] = {
                        "ten": record["ten_thuoc"],
                        "qty": qty,
                        "price": price,
                    }
                count += 1

        if count > 0:
            self._refresh_cart()
            messagebox.showinfo(
                "Thành công", f"Đã nạp {count} loại thuốc từ đơn thuốc #{pid}"
            )
        else:
            messagebox.showwarning(
                "Thông báo",
                "Không thêm được thuốc nào (có thể do hết hàng hoặc mã thuốc không khớp)",
            )

    def _load_patients_ui(self):
        """Load patients and update UI combobox"""
        self._load_patients()

        def apply_values():
            try:
                if hasattr(self, "cbo_patient") and self.cbo_patient.winfo_exists():
                    self.cbo_patient["values"] = self.patient_values
            except Exception:
                pass

        try:
            self.parent.after(0, apply_values)
        except Exception:
            apply_values()

    def _on_patient_select(self, event=None):
        """Handle patient selection to update points display"""
        pid = self._get_selected_patient_id()
        if pid and hasattr(self, "patient_points_map"):
            points = self.patient_points_map.get(pid, 0)
            self.current_points_var.set(f"{points:,}")
        else:
            self.current_points_var.set("0")
            self.use_points_var.set(False)
        self._recalc_total()

    def load_products(self):
        """Load and display products based on search/filter"""
        for i in (
            getattr(self, "tree_prod", []).get_children()
            if hasattr(self, "tree_prod")
            else []
        ):
            self.tree_prod.delete(i)
        keyword = self.search_var.get().strip().lower()
        sel = self.cat_filter_pos.get().strip()
        cat_id = self.cat_map.get(sel) if sel else None
        rows = self.ctrl.lay_tat_ca() or []
        for r in rows:
            rid, ten = r["id"], r["ten_thuoc"]
            gia = float(r["gia_ban"] or 0)
            sl = int(r["so_luong"] or 0)

            if keyword and keyword not in (ten or "").lower():
                continue
            if cat_id and r["loai_duoc_pham_id"] != cat_id:
                continue
            tags = ("low",) if sl <= 5 else ()
            self.tree_prod.insert(
                "", "end", values=(rid, ten, f"{gia:,.0f}", sl), tags=tags
            )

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

    def _refresh_cart(self):
        for i in (
            getattr(self, "tree_cart", []).get_children()
            if hasattr(self, "tree_cart")
            else []
        ):
            self.tree_cart.delete(i)
        subtotal = 0.0
        for pid, item in self.cart.items():
            line = item["qty"] * item["price"]
            subtotal += line
            self.tree_cart.insert(
                "",
                "end",
                values=(
                    pid,
                    item["ten"],
                    item["qty"],
                    f"{item['price']:,.0f}",
                    f"{line:,.0f}",
                ),
            )
        self._recalc_total(subtotal)

    def _recalc_total(self, subtotal=None):
        """Recalculate cart totals using SalesController."""
        try:
            # Get cart items
            cart_items = [
                (k, v["ten"], v["qty"], v["price"]) for k, v in self.cart.items()
            ]

            # Handle empty cart
            if not cart_items:
                self.total_var.set("0")
                self.change_var.set("0")
                return

            # Get discount and tax
            try:
                disc = float(self.discount_var.get().strip() or 0)
                tax = float(self.tax_var.get().strip() or 0)
                disc = max(0, disc)
                tax = max(0, tax)
            except Exception:
                disc, tax = 0.0, 0.0

            # Calculate points discount
            points_discount = 0.0
            if self.use_points_var.get():
                try:
                    points_available = int(
                        self.current_points_var.get().replace(",", "")
                    )
                    points_discount = self.controller.calculate_points_discount(
                        points_available
                    )
                except Exception:
                    points_discount = 0.0

            # Calculate totals using controller
            totals = self.controller.calculate_cart_totals(
                cart_items=cart_items,
                discount_percent=disc,
                tax_percent=tax,
                points_discount=points_discount,
            )

            grand_total = totals["grand_total"]
            self.total_var.set(f"{grand_total:,.0f}")

            # Calculate change
            try:
                cash = float(self.cash_var.get().strip() or 0)
            except Exception:
                cash = 0.0

            change = max(0, cash - grand_total)
            self.change_var.set(f"{change:,.0f}")

        except Exception as e:
            print(f"Error in _recalc_total: {e}")
            self.total_var.set("0")
            self.change_var.set("0")

    def _checkout(self):
        """Process checkout using SalesController."""
        # Validate cart
        cart_items = [(k, v["ten"], v["qty"], v["price"]) for k, v in self.cart.items()]
        if not cart_items:
            messagebox.showinfo("Thông báo", "Giỏ hàng trống")
            return

        try:
            # Get input values
            try:
                disc = float(self.discount_var.get().strip() or 0)
                tax = float(self.tax_var.get().strip() or 0)
                cash = float(self.cash_var.get().strip() or 0)
            except Exception:
                disc, tax, cash = 0.0, 0.0, 0.0

            # Handle points
            points_to_use = 0
            points_discount = 0.0
            patient_id = self._get_selected_patient_id()

            if self.use_points_var.get():
                if not patient_id:
                    messagebox.showwarning(
                        "Cảnh báo", "Vui lòng chọn bệnh nhân để sử dụng điểm."
                    )
                    return
                try:
                    points_available = int(
                        self.current_points_var.get().replace(",", "")
                    )
                    # Simplified validation
                    subtotal_raw = sum(item[2] * item[3] for item in cart_items)
                    points_to_use = self.controller.validate_points_usage(
                        points_available, points_available, subtotal_raw
                    )
                    points_discount = self.controller.calculate_points_discount(
                        points_to_use
                    )
                except Exception:
                    points_to_use = 0
                    points_discount = 0.0

            # Calculate totals
            totals = self.controller.calculate_cart_totals(
                cart_items=cart_items,
                discount_percent=disc,
                tax_percent=tax,
                points_discount=points_discount,
            )

            # Validate payment
            if cash < totals["grand_total"]:
                messagebox.showwarning(
                    "Thanh toán",
                    f"Khách đưa thiếu tiền! Cần: {totals['grand_total']:,.0f}",
                )
                return

            change = cash - totals["grand_total"]

            # Calculate points earned
            points_earned = self.controller.calculate_points_earned(
                totals["grand_total"]
            )

            # Process Checkout via Controller
            invoice_id = self.controller.process_checkout(
                cart_items,
                patient_id,
                totals,
                {"cash": cash, "change": change},
                {"points_used": points_to_use, "points_earned": points_earned},
            )

            msg_points = (
                f"\n(Đã dùng {points_to_use} điểm, Tích lũy thêm {points_earned} điểm)"
                if patient_id
                else ""
            )
            messagebox.showinfo(
                "Thành công",
                f"Thanh toán thành công!\nMã hóa đơn: {invoice_id}\nTiền thừa: {change:,.0f} VNĐ{msg_points}",
            )

            # Reset UI
            self.cart.clear()
            self._refresh_cart()
            self.load_products()  # Refresh stock
            self.cash_var.set("")
            self.change_var.set("0")
            self.use_points_var.set(False)
            self._load_patients_ui()  # Reload to update points

        except Exception as e:
            messagebox.showerror("Lỗi", f"Lỗi thanh toán: {e}")
            import traceback

            traceback.print_exc()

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
        tk.Label(frm, text="Ngày sinh").grid(
            row=1, column=0, sticky="e", padx=4, pady=4
        )
        tk.Label(frm, text="Giới tính").grid(
            row=2, column=0, sticky="e", padx=4, pady=4
        )
        tk.Label(frm, text="Điện thoại").grid(
            row=3, column=0, sticky="e", padx=4, pady=4
        )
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
            self.patient_ctrl.them(
                name,
                e_dob.get().strip(),
                e_gender.get().strip(),
                e_phone.get().strip(),
                e_addr.get().strip(),
            )
            self._load_patients_ui()
            try:
                self.parent.after(
                    0,
                    lambda: self.patient_var.set(
                        next(
                            (
                                v
                                for v in self.patient_values
                                if v.split(" - ")[1] == name
                            ),
                            "",
                        )
                    ),
                )
            except Exception:
                pass
            win.destroy()

        ttk.Button(frm, text="Lưu", command=do_save).grid(
            row=5, column=0, columnspan=2, pady=6
        )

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
        tk.Label(frm, text="Ngày sinh").grid(
            row=1, column=0, sticky="e", padx=4, pady=4
        )
        tk.Label(frm, text="Giới tính").grid(
            row=2, column=0, sticky="e", padx=4, pady=4
        )
        tk.Label(frm, text="Điện thoại").grid(
            row=3, column=0, sticky="e", padx=4, pady=4
        )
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
            self.patient_ctrl.cap_nhat(
                pid,
                name,
                e_dob.get().strip(),
                e_gender.get().strip(),
                e_phone.get().strip(),
                e_addr.get().strip(),
            )
            self._load_patients_ui()
            try:
                self.parent.after(0, lambda: self.patient_var.set(f"{pid} - {name}"))
            except Exception:
                pass
            win.destroy()

        ttk.Button(frm, text="Cập nhật", command=do_update).grid(
            row=5, column=0, columnspan=2, pady=6
        )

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

    # Helper methods for CartMixin
    def _get_selected_product_id(self):
        """Get ID of selected product in product tree"""
        sel = self.tree_prod.selection()
        if not sel:
            messagebox.showinfo(
                "Thông báo", "Vui lòng chọn thuốc từ danh sách bên trái"
            )
            return None
        return self.tree_prod.item(sel[0])["values"][0]

    def _get_product_by_id(self, pid):
        """Get product record by ID"""
        for r in self.ctrl.lay_tat_ca() or []:
            if r["id"] == pid:
                return r
        return None

    def _start_cart_qty_edit(self, event):
        """Start inline editing of cart quantity"""
        region = self.tree_cart.identify("region", event.x, event.y)
        if region != "cell":
            return

        column = self.tree_cart.identify_column(event.x)
        if column != "#3":  # Only edit quantity column
            return

        item_id = self.tree_cart.identify_row(event.y)
        if not item_id:
            return

        # Get current value
        values = self.tree_cart.item(item_id, "values")
        pid = values[0]
        current_qty = values[2]

        # Create entry widget
        bbox = self.tree_cart.bbox(item_id, column)
        if not bbox:
            return

        entry = ttk.Entry(self.tree_cart, width=10)
        entry.place(x=bbox[0], y=bbox[1], width=bbox[2], height=bbox[3])
        entry.insert(0, str(current_qty))
        entry.select_range(0, tk.END)
        entry.focus()

        self._qty_edit_entry = entry
        self._qty_edit_target = (pid, item_id)

        entry.bind("<Return>", self._end_cart_qty_edit)
        entry.bind("<FocusOut>", lambda e: self._cancel_cart_qty_edit())
        entry.bind("<Escape>", lambda e: self._cancel_cart_qty_edit())

    def _end_cart_qty_edit(self, event=None):
        """Finish inline editing of cart quantity"""
        if not self._qty_edit_entry or not self._qty_edit_target:
            return

        try:
            new_qty_str = self._qty_edit_entry.get().strip()
            new_qty = int(new_qty_str)

            pid, item_id = self._qty_edit_target

            if new_qty <= 0:
                messagebox.showwarning("Thông báo", "Số lượng phải lớn hơn 0")
                self._cancel_cart_qty_edit()
                return

            # Validate stock
            # Use controller to check stock (it fetches details internally)
            is_valid, error_msg = self.controller.check_stock_availability(pid, new_qty)
            if is_valid:
                self.cart[pid]["qty"] = new_qty
                self._refresh_cart()
            else:
                messagebox.showwarning("Không đủ tồn", error_msg)

        except ValueError:
            messagebox.showwarning("Lỗi", "Số lượng không hợp lệ")
        finally:
            self._cancel_cart_qty_edit()

    def _cancel_cart_qty_edit(self):
        """Cancel inline editing"""
        if self._qty_edit_entry:
            self._qty_edit_entry.destroy()
            self._qty_edit_entry = None
        self._qty_edit_target = None

    def _hold_cart(self):
        """Hold current cart"""
        if not self.cart:
            return

        # Simple implementation: save to a dict with timestamp
        import time

        key = f"Cart {datetime.now().strftime('%H:%M:%S')}"
        self.saved_carts[key] = copy.deepcopy(self.cart)
        self.cart.clear()
        self._refresh_cart()
        messagebox.showinfo("Thông báo", f"Đã lưu giỏ hàng: {key}")

    def _open_recall_cart(self):
        """Open dialog to recall held carts"""
        if not self.saved_carts:
            messagebox.showinfo("Thông báo", "Không có giỏ hàng nào đang giữ")
            return

        win = tk.Toplevel(self.parent)
        win.title("Khôi phục giỏ hàng")

        lb = tk.Listbox(win, width=40, height=10)
        lb.pack(padx=10, pady=10)

        for k in self.saved_carts.keys():
            lb.insert(tk.END, k)

        def do_recall():
            sel = lb.curselection()
            if not sel:
                return
            key = lb.get(sel[0])
            if self.cart:
                if not messagebox.askyesno(
                    "Xác nhận", "Giỏ hàng hiện tại sẽ bị xóa. Tiếp tục?"
                ):
                    return

            self.cart = self.saved_carts.pop(key)
            self._refresh_cart()
            win.destroy()

        ttk.Button(win, text="Khôi phục", command=do_recall).pack(pady=5)

    def _open_payment_qr(self):
        """Show QR code for payment"""
        try:
            total = int(self.total_var.get().replace(",", ""))
            if total <= 0:
                messagebox.showinfo("Thông báo", "Giỏ hàng trống hoặc tổng tiền bằng 0")
                return

            # Generate VietQR (example)
            # Format: https://img.vietqr.io/image/<BANK_ID>-<ACCOUNT_NO>-<TEMPLATE>.png?amount=<AMOUNT>&addInfo=<INFO>
            # Using dummy bank info for demo
            bank_id = "MB"
            account_no = "0000000000"
            template = "compact"
            info = urllib.parse.quote("Thanh toan thuoc")

            url = f"https://img.vietqr.io/image/{bank_id}-{account_no}-{template}.png?amount={total}&addInfo={info}"

            # Download and show image
            with urllib.request.urlopen(url) as u:
                raw_data = u.read()

            image = Image.open(io.BytesIO(raw_data))
            image = image.resize((300, 300), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(image)

            win = tk.Toplevel(self.parent)
            win.title("Quét mã thanh toán")
            lbl = tk.Label(win, image=photo)
            lbl.image = photo
            lbl.pack(padx=20, pady=20)
            tk.Label(
                win, text=f"Số tiền: {total:,} VNĐ", font=("Arial", 12, "bold")
            ).pack(pady=(0, 20))

        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể tạo mã QR: {e}")
