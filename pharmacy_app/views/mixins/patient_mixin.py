"""Mixin for patient operations"""
from tkinter import messagebox, simpledialog


class PatientMixin:
    """Mixin cung cấp patient operations"""
    
    def _load_patients(self):
        """Load patients into combobox"""
        if not hasattr(self, 'patient_ctrl'):
            return
        
        try:
            rows = self.patient_ctrl.lay_tat_ca() or []
            self.patient_values = []
            self.patient_map = {}
            
            for r in rows:
                display = f"{r[0]} - {r[1]}"
                self.patient_values.append(display)
                self.patient_map[display] = r[0]
            
            if hasattr(self, 'cbo_patient'):
                self.cbo_patient['values'] = self.patient_values
        except Exception as e:
            print(f"Error loading patients: {e}")
    
    def _open_patient_add(self):
        """Open dialog to add new patient"""
        from tkinter import Toplevel
        import tkinter as tk
        from tkinter import ttk
        
        win = Toplevel(self.parent)
        win.title("Thêm bệnh nhân")
        win.geometry("400x300")
        
        # Form fields
        tk.Label(win, text="Tên bệnh nhân:").pack(pady=5)
        name_var = tk.StringVar()
        ttk.Entry(win, textvariable=name_var, width=40).pack(pady=5)
        
        tk.Label(win, text="Số điện thoại:").pack(pady=5)
        phone_var = tk.StringVar()
        ttk.Entry(win, textvariable=phone_var, width=40).pack(pady=5)
        
        tk.Label(win, text="Địa chỉ:").pack(pady=5)
        address_var = tk.StringVar()
        ttk.Entry(win, textvariable=address_var, width=40).pack(pady=5)
        
        def save():
            name = name_var.get().strip()
            if not name:
                messagebox.showwarning("Thiếu dữ liệu", "Vui lòng nhập tên bệnh nhân.")
                return
            
            try:
                self.patient_ctrl.them_moi(
                    name, 
                    phone_var.get().strip(), 
                    address_var.get().strip()
                )
                messagebox.showinfo("Thành công", "Đã thêm bệnh nhân mới.")
                self._load_patients()
                win.destroy()
            except Exception as e:
                messagebox.showerror("Lỗi", f"Không thể thêm: {e}")
        
        ttk.Button(win, text="Lưu", command=save).pack(pady=20)
    
    def _open_patient_edit(self):
        """Open dialog to edit selected patient"""
        sel = self.patient_var.get().strip()
        if not sel or sel not in self.patient_map:
            messagebox.showinfo("Thông báo", "Vui lòng chọn một bệnh nhân.")
            return
        
        patient_id = self.patient_map[sel]
        
        # Get patient details
        try:
            rows = self.patient_ctrl.lay_tat_ca() or []
            record = None
            for r in rows:
                if r[0] == patient_id:
                    record = r
                    break
            
            if not record:
                messagebox.showerror("Lỗi", "Không tìm thấy bệnh nhân.")
                return
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể lấy thông tin: {e}")
            return
        
        from tkinter import Toplevel
        import tkinter as tk
        from tkinter import ttk
        
        win = Toplevel(self.parent)
        win.title("Sửa bệnh nhân")
        win.geometry("400x300")
        
        # Form fields
        tk.Label(win, text="Tên bệnh nhân:").pack(pady=5)
        name_var = tk.StringVar(value=record[1])
        ttk.Entry(win, textvariable=name_var, width=40).pack(pady=5)
        
        tk.Label(win, text="Số điện thoại:").pack(pady=5)
        phone_var = tk.StringVar(value=record[2] if len(record) > 2 else "")
        ttk.Entry(win, textvariable=phone_var, width=40).pack(pady=5)
        
        tk.Label(win, text="Địa chỉ:").pack(pady=5)
        address_var = tk.StringVar(value=record[3] if len(record) > 3 else "")
        ttk.Entry(win, textvariable=address_var, width=40).pack(pady=5)
        
        def save():
            name = name_var.get().strip()
            if not name:
                messagebox.showwarning("Thiếu dữ liệu", "Vui lòng nhập tên bệnh nhân.")
                return
            
            try:
                self.patient_ctrl.cap_nhat(
                    patient_id,
                    name, 
                    phone_var.get().strip(), 
                    address_var.get().strip()
                )
                messagebox.showinfo("Thành công", "Đã cập nhật bệnh nhân.")
                self._load_patients()
                win.destroy()
            except Exception as e:
                messagebox.showerror("Lỗi", f"Không thể cập nhật: {e}")
        
        ttk.Button(win, text="Lưu", command=save).pack(pady=20)
    
    def _delete_patient(self):
        """Delete selected patient"""
        sel = self.patient_var.get().strip()
        if not sel or sel not in self.patient_map:
            messagebox.showinfo("Thông báo", "Vui lòng chọn một bệnh nhân.")
            return
        
        if not messagebox.askyesno("Xác nhận", "Bạn có chắc muốn xóa bệnh nhân này?"):
            return
        
        patient_id = self.patient_map[sel]
        
        try:
            self.patient_ctrl.xoa(patient_id)
            messagebox.showinfo("Thành công", "Đã xóa bệnh nhân.")
            self._load_patients()
            self.patient_var.set("")
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể xóa: {e}")
