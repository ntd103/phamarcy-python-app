import csv
import os
from datetime import datetime

class ReportService:
    """Service for generating reports (CSV, PDF)"""
    
    @staticmethod
    def export_invoices_csv(path, data):
        """
        Export invoices data to CSV.
        
        Args:
            path (str): File path to save
            data (list): List of invoice data [id, created, total, cashier]
            
        Returns:
            tuple: (success, message)
        """
        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as f:
                w = csv.writer(f)
                w.writerow(["ID", "Ngay", "Tong", "Thu ngan"])
                for row in data:
                    # Format data if needed
                    iid, created, total, cashier = row
                    created_str = str(created)[:19] if created else ""
                    w.writerow([iid, created_str, total, cashier])
            return True, f"Đã xuất {len(data)} hóa đơn ra CSV"
        except Exception as e:
            return False, str(e)

    @staticmethod
    def export_invoices_pdf_list(path, data, filters=None):
        """
        Export list of invoices to PDF.
        """
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.pdfgen import canvas
            from reportlab.lib.units import mm
            from reportlab.pdfbase import pdfmetrics
            from reportlab.pdfbase.ttfonts import TTFont
        except ImportError:
            return False, "Thiếu thư viện reportlab. Vui lòng cài đặt: pip install reportlab"

        try:
            c = canvas.Canvas(path, pagesize=A4)
            width, height = A4
            margin = 15 * mm
            y = height - margin
            
            # Try to register font
            font_regular = 'Helvetica'
            font_bold = 'Helvetica-Bold'
            try:
                # Check for DejaVu font usually available in Linux/some envs, or use default
                # For simplicity in this snippet, we stick to Helvetica if TTF not found
                # In a real app, we should bundle the font
                pass 
            except:
                pass

            # Title
            c.setFont(font_bold, 14)
            c.drawString(margin, y, "Danh sách hóa đơn")
            y -= 10 * mm
            
            # Filters
            if filters:
                c.setFont(font_regular, 9)
                filter_text = f"Tìm: {filters.get('term','-')}   Từ: {filters.get('from','-')}   Đến: {filters.get('to','-')}"
                c.drawString(margin, y, filter_text)
                y -= 8 * mm
            
            # Header
            headers = ["ID", "Ngày", "Tổng", "Thu ngân"]
            col_widths = [25*mm, 50*mm, 30*mm, 60*mm]
            c.setFont(font_bold, 10)
            x = margin
            for h, wmm in zip(headers, col_widths):
                c.drawString(x, y, str(h))
                x += wmm
            y -= 6 * mm
            
            c.setFont(font_regular, 10)
            for row in data:
                if y < margin + 15*mm:
                    c.showPage()
                    y = height - margin
                    c.setFont(font_bold, 10)
                    x = margin
                    for h, wmm in zip(headers, col_widths):
                        c.drawString(x, y, str(h))
                        x += wmm
                    y -= 6 * mm
                    c.setFont(font_regular, 10)
                
                x = margin
                # row: [id, created, total, cashier]
                vals = [row[0], str(row[1])[:19], row[2], row[3]]
                for v, wmm in zip(vals, col_widths):
                    c.drawString(x, y, str(v))
                    x += wmm
                y -= 6 * mm
                
            c.save()
            return True, f"Đã xuất {len(data)} dòng hóa đơn ra PDF"
        except Exception as e:
            return False, str(e)

    @staticmethod
    def generate_invoice_pdf(path, invoice_data, items, shop_info=None):
        """
        Generate detailed invoice PDF.
        
        Args:
            path: Save path
            invoice_data: dict {id, created, total, cashier, patient_name, note}
            items: list of tuples (..., ten, qty, price, total)
            shop_info: dict {name, address, phone}
        """
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.pdfgen import canvas
            from reportlab.lib.units import mm
            from reportlab.pdfbase import pdfmetrics
            from reportlab.pdfbase.ttfonts import TTFont
        except ImportError:
            return False, "Thiếu thư viện reportlab"

        try:
            c = canvas.Canvas(path, pagesize=A4)
            width, height = A4
            
            # Font setup
            font_regular = 'Helvetica'
            font_bold = 'Helvetica-Bold'
            try:
                # Try to register DejaVu if available for Vietnamese support
                # Assuming fonts are in assets or system
                pdfmetrics.registerFont(TTFont('DejaVu', 'DejaVuSans.ttf'))
                pdfmetrics.registerFont(TTFont('DejaVu-Bold', 'DejaVuSans-Bold.ttf'))
                font_regular = 'DejaVu'
                font_bold = 'DejaVu-Bold'
            except:
                pass

            # Shop Info
            shop = shop_info or {
                "name": "NHA THUOC ABC",
                "address": "123 Duong ABC, Quan XYZ, TP.HCM",
                "phone": "0123-456-789"
            }
            
            y = height - 20*mm
            c.setFont(font_bold, 18)
            c.drawCentredString(width/2, y, shop["name"])
            y -= 6*mm
            c.setFont(font_regular, 10)
            c.drawCentredString(width/2, y, f"Dia chi: {shop['address']}")
            y -= 5*mm
            c.drawCentredString(width/2, y, f"Dien thoai: {shop['phone']}")
            y -= 8*mm
            
            c.setLineWidth(0.5)
            c.line(20*mm, y, width-20*mm, y)
            y -= 8*mm
            
            # Title
            c.setFont(font_bold, 16)
            c.drawCentredString(width/2, y, "HOA DON BAN HANG")
            y -= 10*mm
            
            # Invoice Info
            c.setFont(font_regular, 10)
            left_x = 25*mm
            right_x = width - 25*mm
            
            c.drawString(left_x, y, f"So hoa don: #{invoice_data.get('id')}")
            y -= 5*mm
            c.drawString(left_x, y, f"Ngay: {str(invoice_data.get('created'))[:19]}")
            y -= 5*mm
            c.drawString(left_x, y, f"Thu ngan: {invoice_data.get('cashier') or 'N/A'}")
            
            if invoice_data.get('patient_name'):
                c.drawRightString(right_x, y + 10*mm, f"Khach hang: {invoice_data.get('patient_name')}")
            
            y -= 10*mm
            
            # Table Header
            c.setLineWidth(1)
            c.line(left_x, y, right_x, y)
            y -= 6*mm
            
            c.setFont(font_bold, 10)
            c.drawString(left_x, y, "STT")
            c.drawString(left_x + 15*mm, y, "Ten san pham")
            c.drawRightString(left_x + 110*mm, y, "SL")
            c.drawRightString(left_x + 135*mm, y, "Don gia")
            c.drawRightString(right_x, y, "Thanh tien")
            
            y -= 2*mm
            c.setLineWidth(0.5)
            c.line(left_x, y, right_x, y)
            y -= 6*mm
            
            # Items
            c.setFont(font_regular, 10)
            stt = 1
            subtotal = 0
            
            for item in items:
                # item: dict
                ten = item['ten_thuoc']
                qty = item['so_luong']
                price = item['don_gia']
                line_total = item['line_total']
                
                if y < 40*mm:
                    c.showPage()
                    y = height - 20*mm
                    c.setFont(font_regular, 10)
                
                c.drawString(left_x, y, str(stt))
                c.drawString(left_x + 15*mm, y, str(ten)[:40])
                c.drawRightString(left_x + 110*mm, y, str(int(qty)))
                c.drawRightString(left_x + 135*mm, y, f"{float(price):,.0f}")
                c.drawRightString(right_x, y, f"{float(line_total):,.0f}")
                
                subtotal += float(line_total)
                y -= 6*mm
                stt += 1
            
            c.setLineWidth(1)
            c.line(left_x, y, right_x, y)
            y -= 8*mm
            
            # Totals
            c.setFont(font_bold, 11)
            label_x = right_x - 60*mm
            
            c.drawString(label_x, y, "Tong cong:")
            c.drawRightString(right_x, y, f"{float(invoice_data.get('total', 0)):,.0f} VND")
            
            # Footer
            y = 30*mm
            c.setFont(font_regular, 9)
            c.drawCentredString(width/2, y, "Cam on quy khach!")
            
            c.save()
            return True, f"Đã xuất hóa đơn #{invoice_data.get('id')} ra PDF"
        except Exception as e:
            return False, str(e)
