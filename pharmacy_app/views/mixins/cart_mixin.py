"""Mixin for cart operations"""
from tkinter import messagebox


class CartMixin:
    """Mixin cung cấp cart operations"""
    
    def _add_to_cart(self):
        """Add selected product to cart"""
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
        
        # Get product record
        record = self._get_product_by_id(pid)
        if not record:
            messagebox.showerror("Lỗi", "Không tìm thấy thuốc.")
            return
        
        available = int(record[12] or 0)
        if qty > available:
            messagebox.showwarning("Không đủ tồn", f"Tồn kho hiện tại: {available}")
            return
        
        price = float(record[8] or 0)
        
        # Add or update cart item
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
        """Refresh cart display"""
        if not hasattr(self, 'tree_cart'):
            return
        
        for i in self.tree_cart.get_children():
            self.tree_cart.delete(i)
        
        subtotal = 0.0
        for pid, item in self.cart.items():
            line = item["qty"] * item["price"]
            subtotal += line
            self.tree_cart.insert("", "end", values=(
                pid, item["ten"], item["qty"], 
                f"{item['price']:,.0f}", f"{line:,.0f}"
            ))
        
        self._recalc_total(subtotal)
    
    def _recalc_total(self, subtotal=None):
        """Recalculate total with discount and tax"""
        try:
            if subtotal is None:
                subtotal = sum(it["qty"] * it["price"] for it in self.cart.values())
            
            disc = float(self.discount_var.get().strip() or 0)
            tax = float(self.tax_var.get().strip() or 0)
            disc = max(0, disc)
            tax = max(0, tax)
        except Exception:
            disc, tax = 0.0, 0.0
        
        discount_amt = subtotal * disc / 100.0
        taxable = max(0.0, subtotal - discount_amt)
        tax_amt = taxable * tax / 100.0
        grand_total = max(0.0, taxable + tax_amt)
        
        self.total_var.set(f"{grand_total:,.0f}")
        
        # Calculate change
        try:
            cash = float(self.cash_var.get().strip() or 0)
        except Exception:
            cash = 0.0
        
        change = max(0.0, cash - grand_total)
        self.change_var.set(f"{change:,.0f}")
    
    def _remove_selected(self):
        """Remove selected item from cart"""
        if not hasattr(self, 'tree_cart'):
            return
        
        sel = self.tree_cart.selection()
        if not sel:
            return
        
        pid = self.tree_cart.item(sel[0])["values"][0]
        if pid in self.cart:
            del self.cart[pid]
            self._refresh_cart()
    
    def _clear_cart(self):
        """Clear all items from cart"""
        self.cart.clear()
        self._refresh_cart()
    
    def _inc_qty(self):
        """Increment quantity of selected cart item"""
        if not hasattr(self, 'tree_cart'):
            return
        
        sel = self.tree_cart.selection()
        if not sel:
            return
        
        pid = self.tree_cart.item(sel[0])["values"][0]
        if pid in self.cart:
            record = self._get_product_by_id(pid)
            if record:
                available = int(record[12] or 0)
                if self.cart[pid]["qty"] < available:
                    self.cart[pid]["qty"] += 1
                    self._refresh_cart()
                else:
                    messagebox.showwarning("Không đủ tồn", f"Tồn kho hiện tại: {available}")
    
    def _dec_qty(self):
        """Decrement quantity of selected cart item"""
        if not hasattr(self, 'tree_cart'):
            return
        
        sel = self.tree_cart.selection()
        if not sel:
            return
        
        pid = self.tree_cart.item(sel[0])["values"][0]
        if pid in self.cart:
            if self.cart[pid]["qty"] > 1:
                self.cart[pid]["qty"] -= 1
                self._refresh_cart()
            else:
                messagebox.showinfo("Thông báo", "Số lượng tối thiểu là 1. Dùng 'Xóa dòng' để xóa sản phẩm.")
