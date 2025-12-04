"""
Sales Service - Business logic for sales operations.
Handles cart calculations, loyalty points, and validation.
"""

class SalesService:
    """Service class for sales-related business logic."""
    
    # Loyalty points configuration
    POINTS_EARN_RATE = 10000  # 10,000 VND = 1 point
    POINTS_REDEEM_VALUE = 100  # 1 point = 100 VND discount
    
    @staticmethod
    def calculate_cart_totals(cart_items, discount_percent=0.0, tax_percent=0.0, points_discount=0.0):
        """
        Calculate all cart totals including subtotal, discount, tax, and grand total.
        
        Args:
            cart_items: List of tuples (drug_id, name, qty, price)
            discount_percent: Discount percentage (0-100)
            tax_percent: Tax percentage (0-100)
            points_discount: Discount amount from loyalty points
            
        Returns:
            dict: {
                'subtotal': float,
                'discount_amount': float,
                'tax_amount': float,
                'grand_total': float
            }
        """
        # Calculate subtotal
        subtotal = sum(float(qty) * float(price) for _, _, qty, price in cart_items)
        
        # Apply points discount first (before percentage discount)
        subtotal_after_points = max(0, subtotal - points_discount)
        
        # Calculate percentage discount
        discount_amount = subtotal_after_points * (float(discount_percent) / 100.0)
        subtotal_after_discount = subtotal_after_points - discount_amount
        
        # Calculate tax on discounted amount
        tax_amount = subtotal_after_discount * (float(tax_percent) / 100.0)
        
        # Calculate grand total
        grand_total = subtotal_after_discount + tax_amount
        
        return {
            'subtotal': subtotal,
            'discount_amount': discount_amount + points_discount,
            'tax_amount': tax_amount,
            'grand_total': grand_total
        }
    
    @staticmethod
    def calculate_points_earned(grand_total):
        """
        Calculate loyalty points earned from a purchase.
        
        Args:
            grand_total: Total purchase amount
            
        Returns:
            int: Points earned (10,000 VND = 1 point)
        """
        return int(grand_total / SalesService.POINTS_EARN_RATE)
    
    @staticmethod
    def calculate_points_discount(points_used):
        """
        Calculate discount amount from loyalty points.
        
        Args:
            points_used: Number of points to redeem
            
        Returns:
            float: Discount amount (1 point = 100 VND)
        """
        return float(points_used) * SalesService.POINTS_REDEEM_VALUE
    
    @staticmethod
    def validate_cart(cart_items):
        """
        Validate cart before checkout.
        
        Args:
            cart_items: List of cart items
            
        Returns:
            tuple: (is_valid, error_message)
        """
        if not cart_items:
            return False, "Giỏ hàng trống! Vui lòng thêm sản phẩm."
        
        for drug_id, name, qty, price in cart_items:
            if qty <= 0:
                return False, f"Số lượng của '{name}' phải lớn hơn 0."
            if price < 0:
                return False, f"Giá của '{name}' không hợp lệ."
        
        return True, ""
    
    @staticmethod
    def validate_points_usage(points_used, available_points, grand_total):
        """
        Validate loyalty points usage.
        
        Args:
            points_used: Points customer wants to use
            available_points: Points customer has
            grand_total: Total purchase amount
            
        Returns:
            tuple: (is_valid, error_message)
        """
        if points_used < 0:
            return False, "Số điểm sử dụng không hợp lệ."
        
        if points_used > available_points:
            return False, f"Không đủ điểm! Có: {available_points}, Dùng: {points_used}"
        
        # Calculate max discount from points
        max_discount = SalesService.calculate_points_discount(points_used)
        
        if max_discount > grand_total:
            return False, f"Điểm sử dụng vượt quá tổng hóa đơn."
        
        return True, ""
    
    @staticmethod
    def validate_payment(cash, grand_total):
        """
        Validate payment amount.
        
        Args:
            cash: Amount customer paid
            grand_total: Total amount due
            
        Returns:
            tuple: (is_valid, error_message)
        """
        if cash < grand_total:
            return False, f"Khách đưa thiếu tiền!\nCần: {grand_total:,.0f}\nĐưa: {cash:,.0f}"
        
        return True, ""
    
    @staticmethod
    def calculate_change(cash, grand_total):
        """
        Calculate change to return to customer.
        
        Args:
            cash: Amount customer paid
            grand_total: Total amount due
            
        Returns:
            float: Change amount
        """
        return max(0, cash - grand_total)

    @staticmethod
    def check_stock_availability(requested_qty, available_qty, item_name="Sản phẩm"):
        """
        Check if requested quantity is available in stock.
        
        Args:
            requested_qty: Quantity user wants to add/buy
            available_qty: Current stock quantity
            item_name: Name of the item for error message
            
        Returns:
            tuple: (is_valid, error_message)
        """
        if requested_qty <= 0:
            return False, "Số lượng phải lớn hơn 0."
            
        if requested_qty > available_qty:
            return False, f"Không đủ tồn kho cho '{item_name}'! Hiện có: {available_qty}"
            
        return True, ""
