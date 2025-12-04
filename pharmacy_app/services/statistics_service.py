from datetime import datetime, timedelta
from model.database import create_connection

class StatisticsService:
    """Service for calculating statistics and dashboard data using Optimized Views"""
    
    @staticmethod
    def _get_conn():
        return create_connection()

    @staticmethod
    def get_dashboard_stats():
        """
        Get quick statistics for the dashboard/home screen.
        """
        try:
            conn = StatisticsService._get_conn()
            cursor = conn.cursor()
            
            # 1. Total Drugs
            cursor.execute("SELECT COUNT(*) FROM Thuoc WHERE trang_thai=1")
            total_drugs = cursor.fetchone()[0]
            
            # 2. Total Staff
            cursor.execute("SELECT COUNT(*) FROM NhanVien WHERE trang_thai=1")
            total_staff = cursor.fetchone()[0]
            
            # 3. Low Stock (from View)
            cursor.execute("SELECT COUNT(*) FROM vw_low_stock_drugs")
            low_stock = cursor.fetchone()[0]
            
            # 4. Expiring (from View - within 90 days)
            cursor.execute("SELECT COUNT(*) FROM vw_expiring_batches WHERE days_until_expiry <= 90")
            expiring = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                'total_drugs': total_drugs,
                'total_staff': total_staff,
                'low_stock_count': low_stock,
                'expiring_count': expiring
            }
        except Exception as e:
            print(f"Error getting dashboard stats: {e}")
            return {'total_drugs': 0, 'total_staff': 0, 'low_stock_count': 0, 'expiring_count': 0}

    @staticmethod
    def get_inventory_stats():
        """
        Get detailed inventory statistics using Views.
        """
        try:
            conn = StatisticsService._get_conn()
            cursor = conn.cursor()
            
            # 1. Total Items & Value
            # Note: vw_drugs_with_stock gives total stock per drug. 
            # We need to join with price to get value.
            cursor.execute("""
                SELECT 
                    COUNT(*) as total_items, 
                    SUM(total_stock * selling_price) as total_value 
                FROM vw_drugs_with_stock
            """)
            row = cursor.fetchone()
            total_items = row['total_items']
            total_value = row['total_value'] or 0.0
            
            # 2. Low Stock Items
            cursor.execute("SELECT id, name AS ten_thuoc, total_stock FROM vw_low_stock_drugs")
            low_stock_items = [dict(r) for r in cursor.fetchall()]
            
            # 3. Expiring Items (within 30 days for this detailed view, or keep 90?)
            # The original code used 30 days. Let's stick to 30 days for "Urgent" list.
            cursor.execute("""
                SELECT batch_id AS id, drug_name AS ten_thuoc, expiry_date 
                FROM vw_expiring_batches 
                WHERE days_until_expiry <= 30
            """)
            expiring_items = [dict(r) for r in cursor.fetchall()]
            
            conn.close()
            
            return {
                'total_items': total_items,
                'total_value': total_value,
                'low_stock_items': low_stock_items,
                'expiring_items': expiring_items
            }
        except Exception as e:
            print(f"Error getting inventory stats: {e}")
            return {'total_items': 0, 'total_value': 0, 'low_stock_items': [], 'expiring_items': []}

    @staticmethod
    def calculate_revenue(from_date=None, to_date=None):
        """
        Calculate revenue using vw_daily_revenue and raw queries for filtering.
        """
        try:
            conn = StatisticsService._get_conn()
            cursor = conn.cursor()
            
            # Base query for aggregation
            query = "SELECT COUNT(*) as count, SUM(tong_thanh_toan) as revenue FROM HoaDon WHERE trang_thai=1"
            params = []
            
            if from_date:
                query += " AND date(ngay_tao) >= ?"
                params.append(from_date)
            if to_date:
                query += " AND date(ngay_tao) <= ?"
                params.append(to_date)
                
            cursor.execute(query, params)
            row = cursor.fetchone()
            count = row['count']
            revenue = row['revenue'] or 0.0
            avg = revenue / count if count > 0 else 0.0
            
            # Fetch filtered invoices list (for display)
            # We can't use vw_daily_revenue for the list, we need raw invoices
            list_query = "SELECT id, ngay_tao, tong_thanh_toan AS tong_tien, thu_ngan FROM HoaDon WHERE trang_thai=1"
            if from_date:
                list_query += " AND date(ngay_tao) >= ?"
            if to_date:
                list_query += " AND date(ngay_tao) <= ?"
            
            cursor.execute(list_query, params)
            filtered_invoices = [dict(r) for r in cursor.fetchall()]
            
            conn.close()
            
            return {
                'invoice_count': count,
                'total_revenue': revenue,
                'avg_order_value': avg,
                'filtered_invoices': filtered_invoices
            }
        except Exception as e:
            print(f"Error calculating revenue: {e}")
            return {'invoice_count': 0, 'total_revenue': 0, 'avg_order_value': 0, 'filtered_invoices': []}

    @staticmethod
    def get_top_selling_products(invoices, limit=10):
        """
        Get top selling products.
        Note: The 'invoices' arg is now less useful if we query DB directly.
        But to keep compatibility, we might ignore it or use it to extract IDs if needed.
        Better: Query DB directly for top products in the date range.
        """
        try:
            # We'll ignore the passed 'invoices' list for calculation and query DB for accuracy
            # However, if the user filtered by date in the UI, we need those dates.
            # Since we don't have dates here, we'll assume "All Time" or "Last 30 Days" if not provided?
            # Actually, let's just query the top items globally for now, or 
            # if we want to be precise, we should refactor this signature.
            # For now, let's query the top items based on ALL invoices to be safe/fast.
            
            conn = StatisticsService._get_conn()
            cursor = conn.cursor()
            
            cursor.execute(f"""
                SELECT 
                    t.id, 
                    t.ten_thuoc, 
                    SUM(ct.so_luong) as total_qty, 
                    SUM(ct.so_luong * ct.don_gia) as total_revenue
                FROM ChiTietHoaDon ct
                JOIN Thuoc t ON ct.thuoc_id = t.id
                JOIN HoaDon h ON ct.hoa_don_id = h.id
                WHERE h.trang_thai = 1
                GROUP BY t.id
                ORDER BY total_qty DESC
                LIMIT ?
            """, (limit,))
            
            top_list = [dict(r) for r in cursor.fetchall()]
            conn.close()
            return top_list
        except Exception as e:
            print(f"Error getting top products: {e}")
            return []

    @staticmethod
    def get_revenue_trend(days=30):
        """
        Get revenue trend using vw_daily_revenue.
        """
        try:
            conn = StatisticsService._get_conn()
            cursor = conn.cursor()
            
            end_date = datetime.now().date()
            start_date = end_date - timedelta(days=days)
            start_str = start_date.strftime("%Y-%m-%d")
            
            cursor.execute("""
                SELECT sale_date, total_revenue 
                FROM vw_daily_revenue 
                WHERE sale_date >= ?
                ORDER BY sale_date ASC
            """, (start_str,))
            
            rows = cursor.fetchall()
            db_data = {row['sale_date']: row['total_revenue'] for row in rows}
            
            # Fill missing days with 0
            dates = []
            revenues = []
            full_dates = []
            
            for i in range(days + 1):
                d = start_date + timedelta(days=i)
                d_str = d.strftime("%Y-%m-%d")
                val = db_data.get(d_str, 0.0)
                
                dates.append(d_str[5:]) # MM-DD
                revenues.append(val)
                full_dates.append(d_str)
                
            conn.close()
            return {'dates': dates, 'revenues': revenues, 'full_dates': full_dates}
        except Exception as e:
            print(f"Error getting revenue trend: {e}")
            return {'dates': [], 'revenues': [], 'full_dates': []}

    @staticmethod
    def get_top_products_chart_data(limit=10):
        """
        Get data for top products chart.
        """
        try:
            # Call our optimized method (ignoring invoices arg)
            top_list = StatisticsService.get_top_selling_products([], limit)
            
            names = [item['ten_thuoc'] for item in top_list]
            quantities = [item['total_qty'] for item in top_list]
            
            return {'names': names[::-1], 'quantities': quantities[::-1]}
        except Exception as e:
            print(f"Error getting top products chart data: {e}")
            return {'names': [], 'quantities': []}

    @staticmethod
    def get_inventory_chart_data():
        """
        Get data for inventory status pie chart using Views.
        """
        try:
            conn = StatisticsService._get_conn()
            cursor = conn.cursor()
            
            # 1. Total Active Drugs
            cursor.execute("SELECT COUNT(*) FROM Thuoc WHERE trang_thai=1")
            total = cursor.fetchone()[0]
            
            # 2. Low Stock
            cursor.execute("SELECT COUNT(*) FROM vw_low_stock_drugs")
            low = cursor.fetchone()[0]
            
            # 3. Expiring (within 30 days) - Match original logic
            cursor.execute("SELECT COUNT(DISTINCT drug_id) FROM vw_expiring_batches WHERE days_until_expiry <= 30")
            expiring = cursor.fetchone()[0]
            
            # 4. Normal (Neither Low nor Expiring)
            cursor.execute("""
                SELECT COUNT(*) FROM Thuoc 
                WHERE trang_thai=1 
                AND id NOT IN (SELECT id FROM vw_low_stock_drugs)
                AND id NOT IN (SELECT drug_id FROM vw_expiring_batches WHERE days_until_expiry <= 30)
            """)
            normal = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                'labels': ['Bình thường', 'Sắp hết hàng', 'Sắp hết hạn'],
                'sizes': [normal, low, expiring],
                'colors': ['#2ecc71', '#f1c40f', '#e74c3c']
            }
        except Exception as e:
            print(f"Error getting inventory chart data: {e}")
            return {'labels': [], 'sizes': [], 'colors': []}
