from model.thuoc_model import ThuocModel
from model.drug_batch_model import DrugBatchModel

class ThuocController:
    def __init__(self):
        self.model = ThuocModel()
        self.batch_model = DrugBatchModel()

    def them(self, *args):
        """
        Thêm thuốc mới
        Các tham số theo thứ tự:
        (ten, loai_id, ncc_id, ham_luong, quy_cach, hang_sx, gia_quy_doi, 
         gia_ban, don_vi_ban, so_luong_dv, don_vi_cb, so_luong, han_sd, gia_ban_dv, mo_ta)
        """
        self.model.them(*args)

    def lay_tat_ca(self):
        """Lấy toàn bộ danh sách thuốc với số lượng còn hạn"""
        try:
            drugs = self.model.lay_tat_ca()
            # Thay thế số lượng tồn (index 12) bằng số lượng còn hạn từ lô
            result = []
            for drug in drugs:
                drug_list = list(drug)
                drug_id = drug[0]
                # Tính tổng số lượng còn hạn từ các lô
                valid_qty = self.batch_model.lay_tong_sl_con_han(drug_id)
                drug_list[12] = valid_qty  # Cập nhật số lượng
                result.append(tuple(drug_list))
            return result
        except Exception as e:
            print(f"ERROR in lay_tat_ca: {e}")
            import traceback
            traceback.print_exc()
            # Fallback: trả về dữ liệu gốc nếu có lỗi
            return self.model.lay_tat_ca()
    
    def nhap_thuoc(self, drug_id, quantity, expiry_date, batch_number=None):
        """Nhập thuốc mới - tạo lô mới"""
        from datetime import datetime
        if not batch_number:
            # Tạo mã lô tự động
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            batch_number = f'BATCH-{drug_id}-{timestamp}'
        
        return self.batch_model.them_lo(drug_id, batch_number, quantity, expiry_date)
    
    def lay_lo_thuoc(self, drug_id):
        """Lấy danh sách các lô của một thuốc"""
    
    def get_chatbot_inventory(self):
        """Lấy thông tin thuốc cho chatbot (có format sẵn)"""
        raw_data = self.model.get_available_drugs_for_chatbot()
        
        drugs = []
        for row in raw_data:
            drug_info = {
                'id': row[0],
                'ten': row[1],
                'loai': row[2] or 'Không phân loại',
                'ham_luong': row[3] or '',
                'gia': int(row[4] or 0),
                'mo_ta': row[5] or '',
                'so_luong': row[6]
            }
            drugs.append(drug_info)
        
        return drugs
    
    def get_earliest_expiry_date(self, drug_id):
        """Lấy hạn sử dụng sớm nhất của thuốc"""
        return self.model.get_earliest_expiry_date(drug_id)
    
    def get_drug_statistics(self):
        """Lấy thống kê thuốc (count, total_quantity)"""
        return self.model.get_drug_statistics()
    
    def get_expiring_drugs_count(self, days=90):
        """Đếm số thuốc sắp hết hạn"""
        return self.model.get_expiring_drugs_count(days)
        return self.batch_model.lay_tat_ca_lo(drug_id)
    
    def tru_so_luong_theo_lo(self, drug_id, quantity):
        """Trừ số lượng thuốc theo FIFO (lô sắp hết hạn trước)"""
        batches = self.batch_model.lay_lo_con_han(drug_id)
        remaining = quantity
        
        for batch in batches:
            batch_id, _, batch_qty, _, _ = batch
            if remaining <= 0:
                break
            
            deduct = min(remaining, batch_qty)
            if self.batch_model.tru_so_luong(batch_id, deduct):
                remaining -= deduct
        
        return remaining == 0  # True nếu trừ đủ

    def cap_nhat(self, id, *args):
        """Cập nhật thông tin thuốc theo ID"""
        self.model.cap_nhat(id, *args)

    def xoa(self, id):
        """Xóa thuốc theo ID"""
        self.model.xoa(id)
