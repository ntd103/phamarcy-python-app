from services.statistics_service import StatisticsService

class StatisticsController:
    def __init__(self):
        pass

    def get_dashboard_stats(self):
        """Get summary stats for dashboard"""
        return StatisticsService.get_dashboard_stats()

    def get_revenue_trend(self, days=30):
        """Get revenue trend data"""
        return StatisticsService.get_revenue_trend(days)

    def get_top_products_chart_data(self, limit=10):
        """Get top products data"""
        return StatisticsService.get_top_products_chart_data(limit)

    def get_inventory_chart_data(self):
        """Get inventory status data"""
        return StatisticsService.get_inventory_chart_data()
    
    def calculate_revenue(self, start_date, end_date):
        """Calculate revenue for a period"""
        return StatisticsService.calculate_revenue(start_date, end_date)
    
    def get_inventory_stats(self):
        """Get detailed inventory stats"""
        return StatisticsService.get_inventory_stats()

    # Aliases/Aggregators for StatsView compatibility
    def get_revenue_and_inventory_summary(self, start_date, end_date):
        """Aggregate revenue and inventory summary"""
        rev_stats = self.calculate_revenue(start_date, end_date)
        inv_stats = self.get_inventory_stats()
        
        # Merge dictionaries
        summary = rev_stats.copy()
        summary.update({
            'total_items': inv_stats['total_items'],
            'total_value': inv_stats['total_value'],
            'low_stock_count': len(inv_stats['low_stock_items']),
            'expiring_count': len(inv_stats['expiring_items'])
        })
        return summary

    def get_inventory_details(self):
        """Alias for get_inventory_stats"""
        return self.get_inventory_stats()

    def get_top_selling_products(self, start_date, end_date, limit=10):
        """Get top selling products list (table data)"""
        # This requires fetching invoices first, which Service does internally in calculate_revenue
        # But get_top_selling_products in Service takes 'invoices' list.
        # We should probably refactor Service to handle date range directly or expose a method.
        # For now, let's re-fetch revenue stats to get invoices.
        rev_stats = self.calculate_revenue(start_date, end_date)
        return StatisticsService.get_top_selling_products(rev_stats['filtered_invoices'], limit)
