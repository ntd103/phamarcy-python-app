"""Mixin for cart operations"""
from tkinter import messagebox
from services.sales_service import SalesService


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
        
        # Get product record
        record = self._get_product_by_id(pid)
        if not record:
            messagebox.showerror("Lỗi", "Không tìm thấy thuốc.")
            return
        
        # Use dictionary keys instead of indices
        available = int(record['so_luong'] or 0)
        price = float(record['gia_ban'] or 0)
        ten_thuoc = record['ten_thuoc']
        
        # Calculate total requested quantity
        current_qty = 0
        item = self.cart.get(pid)
        if item:
            current_qty = item["qty"]
            
        total_qty = current_qty + qty
        
        # Validate stock using service
        is_valid, error_msg = SalesService.check_stock_availability(total_qty, available, ten_thuoc)
        if not is_valid:
            messagebox.showwarning("Không đủ tồn", error_msg)
            return
            
        # Add or update cart item
        if item:
            item["qty"] += qty
        else:
            self.cart[pid] = {"ten": ten_thuoc, "qty": qty, "price": price}
        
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
        """Recalculate total with discount and tax using SalesService"""
        try:
            # Get cart items
            cart_items = [(k, v["ten"], v["qty"], v["price"]) for k, v in self.cart.items()]
            
            # Get discount and tax
            try:
                disc = float(self.discount_var.get().strip() or 0)
                tax = float(self.tax_var.get().strip() or 0)
                disc = max(0, disc)
                tax = max(0, tax)
            except Exception:
                disc, tax = 0.0, 0.0
            
            # Calculate totals using service
            totals = SalesService.calculate_cart_totals(
                cart_items=cart_items,
                discount_percent=disc,
                tax_percent=tax,
                points_discount=0.0
            )
            
            grand_total = totals['grand_total']
            self.total_var.set(f"{grand_total:,.0f}")
            
            # Calculate change
            try:
                cash = float(self.cash_var.get().strip() or 0)
            except Exception:
                cash = 0.0
            
            change = SalesService.calculate_change(cash, grand_total)
            self.change_var.set(f"{change:,.0f}")
        except Exception as e:
            print(f"Error in _recalc_total: {e}")
            self.total_var.set("0")
            self.change_var.set("0")
    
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
                available = int(record['so_luong'] or 0)
                new_qty = self.cart[pid]["qty"] + 1
                
                # Validate stock using service
                is_valid, error_msg = SalesService.check_stock_availability(new_qty, available, record['ten_thuoc'])
                if is_valid:
                    self.cart[pid]["qty"] = new_qty
                    self._refresh_cart()
                else:
                    messagebox.showwarning("Không đủ tồn", error_msg)
    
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
