"""Base class with shared utilities for sales sections"""
import tkinter as tk
from tkinter import messagebox
from datetime import datetime
from views.base import BaseView
from controller.thuoc_controller import ThuocController
from controller.loaiduocpham_controller import LoaiDuocPhamController
from controller.nhacungcap_controller import NhaCungCapController
from controller.invoice_controller import InvoiceController
from controller.prescription_controller import PrescriptionController
from controller.patient_controller import PatientController
from controller.user_controller import UserController


class SalesBase(BaseView):
    """Base class with shared data and methods for all sales sections"""
    
    def __init__(self, parent, current_user=None):
        super().__init__(parent, current_user)
        self.ctrl = ThuocController()
        self.invoice_ctrl = InvoiceController()
        self.patient_ctrl = PatientController()
        
        # Shared variables
        self.cart = {}
        self.cat_values = []
        self.cat_map = {}
        self.patient_values = []
        self.patient_map = {}
        self.saved_carts = {}
        
    def _is_admin(self):
        """Check if current user is admin"""
        return self.current_user.get("role", "").lower() == "admin"
    
    def _parse_money(self, s):
        """Parse money string to float"""
        from views.utils import parse_money
        return parse_money(s)
    
    def _get_stock_for(self, pid):
        """Get current stock for product ID"""
        try:
            for r in self.ctrl.lay_tat_ca() or []:
                if r['id'] == pid:
                    return int(r['so_luong'] or 0)
        except Exception:
            pass
        return 0
    
    def _load_categories(self):
        """Load categories for filter dropdowns"""
        try:
            cats = LoaiDuocPhamController().lay_tat_ca() or []
        except Exception:
            cats = []
        vals = []
        mapping = {}
        for c in cats:
            cid, name = c[0], c[1]
            label = f"{cid} - {name}"
            vals.append(label)
            mapping[label] = cid
        self.cat_values = ["Tất cả"] + vals
        mapping["Tất cả"] = None
        self.cat_map = mapping
    
    def _load_patients(self):
        """Load patient list for dropdown"""
        try:
            rows = self.patient_ctrl.lay_tat_ca() or []
        except Exception:
            rows = []
        vals = []
        mapping = {}
        points_map = {}
        for r in rows:
            # r: id, name, dob, gender, phone, address, points
            pid, name = r['id'], r['ten_benh_nhan']
            points = r['diem_tich_luy'] if 'diem_tich_luy' in r else 0
            label = f"{pid} - {name}"
            vals.append(label)
            mapping[label] = pid
            points_map[pid] = points
        self.patient_values = vals
        self.patient_map = mapping
        self.patient_points_map = points_map
