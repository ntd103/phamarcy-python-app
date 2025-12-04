import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from controller.thuoc_controller import ThuocController
from controller.inventory_controller import InventoryController


class ImportView:
    def __init__(self, parent, current_user=None):
        self.parent = parent
        self.current_user = current_user or {}
        self.user_role = self.current_user.get("role", "employee")
        self.ctrl = ThuocController()
        self.inv_ctrl = InventoryController()
        self.search_var = tk.StringVar()
        self.qty_var = tk.StringVar(value="0")
        self.hsd_var = tk.StringVar(value="")

        # Kiểm tra quyền truy cập
        if self.user_role not in ("admin", "manager"):
            for w in parent.winfo_children():
                w.destroy()
            tk.Label(
                parent,
                text="⛔ Chỉ quản trị viên mới có quyền nhập thuốc!",
                font=("Segoe UI", 16, "bold"),
                fg="#e74c3c",
            ).pack(pady=100)
            return

        self._build_ui()
        self._load_data()

    def _build_ui(self):
        top = tk.Frame(self.parent, bg="#ecf0f1")
        top.pack(fill="x", padx=10, pady=10)

        tk.Label(
            top,
            text="Nhập thuốc",
            font=("Arial", 18, "bold"),
            bg="#ecf0f1",
            fg="#2c3e50",
        ).pack(side="left")

        right = tk.Frame(top, bg="#ecf0f1")
        right.pack(side="right")
        ttk.Entry(right, textvariable=self.search_var, width=28).pack(
            side="left", padx=5
        )
        ttk.Button(right, text="Tìm", command=self._search).pack(side="left", padx=2)
        ttk.Button(right, text="Làm mới", command=self._load_data).pack(
            side="left", padx=2
        )

        # Form nhập kho - đặt phía trên
        form = tk.Frame(self.parent, bg="#ecf0f1")
        form.pack(fill="x", padx=10, pady=(0, 10))

        tk.Label(form, text="Số lượng nhập:", bg="#ecf0f1", font=("Segoe UI", 10)).grid(
            row=0, column=0, sticky="w", pady=5
        )
        qty_entry = ttk.Entry(
            form, textvariable=self.qty_var, width=15, font=("Segoe UI", 10)
        )
        qty_entry.grid(row=0, column=1, padx=10, pady=5)

        tk.Label(form, text="Cập nhật HSD:", bg="#ecf0f1", font=("Segoe UI", 10)).grid(
            row=0, column=2, sticky="w", padx=(20, 0), pady=5
        )
        self.hsd_picker = DateEntry(
            form,
            textvariable=self.hsd_var,
            date_pattern="yyyy-mm-dd",
            width=16,
            font=("Segoe UI", 10),
        )
        self.hsd_picker.grid(row=0, column=3, padx=10, pady=5)

        ttk.Button(form, text="✅ Nhập kho", command=self._import_stock).grid(
            row=0, column=4, padx=20, pady=5
        )

        # Bảng danh sách thuốc with scrollbar
        tree_frame = tk.Frame(self.parent)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        cols = ("id", "ten", "so_luong", "han_sd")
        self.tree = ttk.Treeview(tree_frame, columns=cols, show="headings")
        self.tree.heading("id", text="ID")
        self.tree.heading("ten", text="Tên thuốc")
        self.tree.heading("so_luong", text="SL tồn")
        self.tree.heading("han_sd", text="Hạn SD")
        self.tree.column("id", width=70, anchor="center")
        self.tree.column("ten", width=300)
        self.tree.column("so_luong", width=100, anchor="e")
        self.tree.column("han_sd", width=150)
        self.tree.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(
            tree_frame, orient="vertical", command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

    def _load_data(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        rows = self.ctrl.lay_tat_ca() or []
        keyword = self.search_var.get().strip().lower()
        for r in rows:
            rid, ten, so_luong, han_sd = (
                r["id"],
                r["ten_thuoc"],
                r["so_luong"],
                r.get("han_su_dung"),
            )
            if keyword and keyword not in (ten or "").lower():
                continue
            self.tree.insert("", "end", values=(rid, ten, so_luong, han_sd or ""))

    def _search(self):
        self._load_data()

    def _get_selected_record(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Thông báo", "Vui lòng chọn một thuốc trong danh sách.")
            return None
        rid = self.tree.item(sel[0])["values"][0]
        # lấy full record
        for r in self.ctrl.lay_tat_ca() or []:
            if r["id"] == rid:
                return r
        messagebox.showerror("Lỗi", "Không tìm thấy bản ghi thuốc.")
        return None

    def _import_stock(self):
        from services.inventory_service import InventoryService

        record = self._get_selected_record()
        if not record:
            return

        # 1. Validate Quantity
        try:
            qty = int(float(self.qty_var.get().strip() or "0"))
        except Exception:
            qty = 0

        if qty <= 0:
            messagebox.showwarning("Dữ liệu không hợp lệ", "Số lượng nhập phải > 0.")
            return

        # 2. Validate Expiry Date
        hsd_new = self.hsd_var.get().strip()
        if not hsd_new:
            messagebox.showwarning(
                "Thiếu thông tin", "Vui lòng nhập hạn sử dụng cho lô thuốc mới."
            )
            return

        # Use Controller
        status, msg, days = self.inv_ctrl.validate_expiry_date(hsd_new)

        # We need to import constants or define them in controller?
        # Ideally controller returns a simple status or raises exception, but service returns codes.
        # For now, let's assume controller returns same as service.
        from services.inventory_service import (
            InventoryService,
        )  # Still need for constants if we don't wrap them

        if status == InventoryService.STATUS_INVALID:
            messagebox.showerror("Lỗi", msg)
            return

        elif status == InventoryService.STATUS_EXPIRED:
            if not messagebox.askyesno(
                "⚠️ Cảnh báo",
                f"{msg}\n\nLô này sẽ bị đánh dấu HẾT HẠN và KHÔNG thể bán.\n\nBạn có chắc muốn nhập lô thuốc này không?",
            ):
                return

        elif status == InventoryService.STATUS_WARNING_SOON:
            if not messagebox.askyesno(
                "⚠️ Lưu ý", f"{msg}\n\nLô này SẮP HẾT HẠN. Bạn có muốn tiếp tục?"
            ):
                return

        # 3. Perform Import
        try:
            drug_id = record["id"]
            # Use Controller
            batch_id = self.inv_ctrl.import_batch(drug_id, qty, hsd_new)
            messagebox.showinfo(
                "Thành công", f"Đã nhập {qty} đơn vị vào lô mới (ID: {batch_id})"
            )
            self._load_data()
            self.qty_var.set("0")
            self.hsd_var.set("")
        except ValueError as ve:
            messagebox.showwarning("Lỗi dữ liệu", str(ve))
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể nhập kho: {e}")
