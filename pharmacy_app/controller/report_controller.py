from services.report_service import ReportService

class ReportController:
    def __init__(self):
        pass

    def export_invoices_csv(self, invoices, path):
        """Export invoices to CSV"""
        return ReportService.export_invoices_csv(path, invoices)

    def export_invoice_pdf(self, invoice_data, path, items):
        """Export single invoice to PDF"""
        return ReportService.generate_invoice_pdf(path, invoice_data, items)

    def export_invoice_list_pdf(self, invoices, path, filters=None):
        """Export invoice list to PDF"""
        return ReportService.export_invoices_pdf_list(path, invoices, filters)
