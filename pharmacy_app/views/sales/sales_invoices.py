"""Invoices section - Invoice list and management"""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from tkcalendar import DateEntry
from .sales_base import SalesBase


class InvoicesSection(SalesBase):
    """Invoice list, filtering, and export"""
    
    def __init__(self, parent, current_user=None):
        super().__init__(parent, current_user)
        self.invoice_search_var = tk.StringVar()
        self.inv_from_var = tk.StringVar()
        self.inv_to_var = tk.StringVar()
        
    def build(self, host):
        """Build invoices UI"""
        main = tk.Frame(host)
        main.pack(fill="both", expand=True)
        
        # Left panel: Invoice list
        left = tk.Frame(main)
        left.pack(side="left", fill="both", expand=True)
        ttk.Label(left, text="Danh sách hóa đơn", font=("Arial", 14, "bold")).pack(anchor="w")
        
        # Filter row 1
        flt = tk.Frame(left)
        flt.pack(fill="x", pady=4)
        ttk.Label(flt, text="Tìm:").pack(side="left")
        e_inv = ttk.Entry(flt, textvariable=self.invoice_search_var, width=24)
        e_inv.pack(side="left", padx=6)
        btn_filter = self._create_button_with_hover(
            flt, text="🔍 Lọc", command=self.load_invoices,
            bg="#3498db", fg="white", hover_bg="#2980b9",
            font=("Arial", 9, "bold"), relief="flat", padx=10, pady=5
        )
        btn_filter.pack(side="left")
        e_inv.bind("<KeyRelease>", lambda e: self.load_invoices())
        
        # Filter row 2: Date range
        flt2 = tk.Frame(left)
        flt2.pack(fill="x", pady=2)
        ttk.Label(flt2, text="Từ ngày:").pack(side="left")
        de_from = DateEntry(flt2, textvariable=self.inv_from_var, width=12, date_pattern="yyyy-mm-dd")
        de_from.pack(side="left", padx=(4,10))
        ttk.Label(flt2, text="Đến:").pack(side="left")
        de_to = DateEntry(flt2, textvariable=self.inv_to_var, width=12, date_pattern="yyyy-mm-dd")
        de_to.pack(side="left", padx=(4,10))
        btn_apply = self._create_button_with_hover(
            flt2, text="✓ Áp dụng", command=self.load_invoices,
            bg="#3498db", fg="white", hover_bg="#2980b9",
            font=("Arial", 9, "bold"), relief="flat", padx=10, pady=5
        )
        btn_apply.pack(side="left")
        de_from.bind("<<DateEntrySelected>>", lambda e: self.load_invoices())
        de_to.bind("<<DateEntrySelected>>", lambda e: self.load_invoices())
        
        # Invoice table
        cols = ("id", "created", "total", "cashier")
        self.tree_inv = ttk.Treeview(left, columns=cols, show="headings")
        for c, label, w, a in [("id","ID",70,"center"),("created","Ngày",160,"w"),("total","Tổng",100,"e"),("cashier","Thu ngân",120,"w")]:
            self.tree_inv.heading(c, text=label)
            self.tree_inv.column(c, width=w, anchor=a)
        self.tree_inv.pack(fill="both", expand=True)
        
        # Action buttons
        btn_row = tk.Frame(left)
        btn_row.pack(fill="x", pady=6)
        btn_pdf = self._create_button_with_hover(
            btn_row, text="📄 Xuất PDF", command=self._export_invoices_pdf,
            bg="#e67e22", fg="white", hover_bg="#d35400",
            font=("Arial", 9, "bold"), relief="flat", padx=12, pady=6
        )
        btn_pdf.pack(side="left")
        self.tree_inv.bind("<<TreeviewSelect>>", lambda e: self._load_invoice_items())
        
        # Right panel: Invoice items
        right = tk.Frame(main)
        right.pack(side="left", fill="both", expand=True, padx=(10,0))
        ttk.Label(right, text="Chi tiết hóa đơn", font=("Arial", 14, "bold")).pack(anchor="w")
        cols2 = ("drug_id", "ten", "qty", "price", "sum")
        self.tree_inv_items = ttk.Treeview(right, columns=cols2, show="headings")
        for c, label, w, a in [("drug_id","Mã thuốc",80,"center"),("ten","Tên thuốc",220,"w"),("qty","SL",60,"e"),("price","Giá",90,"e"),("sum","Thành tiền",120,"e")]:
            self.tree_inv_items.heading(c, text=label)
            self.tree_inv_items.column(c, width=w, anchor=a)
        self.tree_inv_items.pack(fill="both", expand=True)
    
    def load_invoices(self):
        """Load and display invoices based on filters"""
        for i in getattr(self, "tree_inv", []).get_children() if hasattr(self, "tree_inv") else []:
            self.tree_inv.delete(i)
        term = self.invoice_search_var.get().strip().lower()
        dfrom = self.inv_from_var.get().strip() or ""
        dto = self.inv_to_var.get().strip() or ""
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
        """Load items for selected invoice"""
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
    
    def _export_invoices_pdf(self):
        """Export currently displayed invoices to PDF"""
        path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            title="Lưu danh sách hóa đơn (PDF)"
        )
        if not path:
            return
        data = []
        try:
            for iid in self.tree_inv.get_children():
                vals = self.tree_inv.item(iid)["values"]
                data.append(vals)
        except Exception:
            data = []
        if not data:
            messagebox.showinfo("Thông báo", "Không có dữ liệu để xuất.")
            return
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
            c.setFont("Helvetica-Bold", 14)
            c.drawString(margin, y, "Danh sách hóa đơn")
            y -= 10 * mm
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
            headers = ["ID", "Ngày", "Tổng", "Thu ngân"]
            col_widths = [25*mm, 50*mm, 30*mm, 60*mm]
            c.setFont("Helvetica-Bold", 10)
            x = margin
            for h, wmm in zip(headers, col_widths):
                c.drawString(x, y, str(h))
                x += wmm
            y -= 6 * mm
            c.setFont("Helvetica", 10)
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
