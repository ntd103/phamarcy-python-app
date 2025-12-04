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
        new_id = self.model.them(*args)
        
        # args mapping: 
        # 0: ten, 1: loai_id, 2: ncc_id, 3: ham_luong, 4: quy_cach, 5: hang_sx, 6: gia_quy_doi, 
        # 7: gia_ban, 8: don_vi_ban, 9: so_luong_dv, 10: don_vi_cb, 11: so_luong, 12: han_sd, ...
        
        so_luong = args[11]
        han_sd = args[12]
        
        # Nếu có số lượng ban đầu, tạo lô mặc định
        if new_id and so_luong and int(so_luong) > 0 and han_sd:
            try:
                self.nhap_thuoc(new_id, int(so_luong), han_sd)
            except Exception as e:
                print(f"Lỗi tạo lô mặc định: {e}")

    def lay_tat_ca(self):
        """Lấy toàn bộ danh sách thuốc với số lượng còn hạn"""
        try:
            drugs = self.model.lay_tat_ca()
            result = []
            from datetime import datetime
            today = datetime.now().strftime('%Y-%m-%d')
            
            for drug in drugs:
                # Convert Row to dict
                drug_dict = dict(drug)
                drug_id = drug_dict['id']
                
                valid_qty = 0
                expired_qty = 0
                
                # Nếu có lô thuốc, tính tổng từ lô
                if self.batch_model.co_lo_thuoc(drug_id):
                    valid_qty = self.batch_model.lay_tong_sl_con_han(drug_id)
                    expired_qty = self.batch_model.lay_tong_sl_het_han(drug_id)
                    
                    earliest = self.model.get_earliest_expiry_date(drug_id)
                    if earliest:
                        drug_dict['han_su_dung'] = earliest

                # Nếu không có lô, kiểm tra hạn sử dụng legacy
                else:
                    total_qty = int(drug_dict.get('so_luong') or 0)
                    han_sd = drug_dict.get('han_su_dung')
                    
                    if han_sd and han_sd < today:
                        valid_qty = 0
                        expired_qty = total_qty
                    else:
                        valid_qty = total_qty
                        expired_qty = 0
                
                drug_dict['so_luong'] = valid_qty
                drug_dict['expired_qty'] = expired_qty
                
                result.append(drug_dict)
            return result
        except Exception as e:
            print(f"ERROR in lay_tat_ca: {e}")
            import traceback
            traceback.print_exc()
            return [dict(r) for r in self.model.lay_tat_ca()]

    def lay_chi_tiet(self, id):
        """Lấy chi tiết một thuốc theo ID (bao gồm tính toán tồn kho)"""
        try:
            drug = self.model.lay_chi_tiet(id)
            if not drug:
                return None
            
            drug_dict = dict(drug)
            drug_id = drug_dict['id']
            
            valid_qty = 0
            expired_qty = 0
            
            if self.batch_model.co_lo_thuoc(drug_id):
                valid_qty = self.batch_model.lay_tong_sl_con_han(drug_id)
                expired_qty = self.batch_model.lay_tong_sl_het_han(drug_id)
                earliest = self.model.get_earliest_expiry_date(drug_id)
                if earliest:
                    drug_dict['han_su_dung'] = earliest
            else:
                from datetime import datetime
                today = datetime.now().strftime('%Y-%m-%d')
                total_qty = int(drug_dict.get('so_luong') or 0)
                han_sd = drug_dict.get('han_su_dung')
                
                if han_sd and han_sd < today:
                    valid_qty = 0
                    expired_qty = total_qty
                else:
                    valid_qty = total_qty
                    expired_qty = 0
            
            drug_dict['so_luong'] = valid_qty
            drug_dict['expired_qty'] = expired_qty
            return drug_dict
        except Exception as e:
            print(f"Lỗi lay_chi_tiet: {e}")
            return None
    

    
    def lay_lo_thuoc(self, drug_id):
        """Lấy danh sách các lô của một thuốc"""
        return self.batch_model.lay_tat_ca_lo(drug_id)
    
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
    
    def tru_so_luong_theo_lo(self, drug_id, quantity):
        """Trừ số lượng thuốc (ưu tiên lô FIFO, fallback về legacy)"""
        # 1. Nếu có lô -> Trừ theo lô (FIFO)
        if self.batch_model.co_lo_thuoc(drug_id):
            batches = self.batch_model.lay_lo_con_han(drug_id)
            remaining = quantity
            
            for batch in batches:
                batch_id, _, batch_qty, _, _ = batch
                if remaining <= 0:
                    break
                
                deduct = min(remaining, batch_qty)
                if self.batch_model.tru_so_luong(batch_id, deduct):
                    remaining -= deduct
            
            return remaining == 0
            
        # 2. Nếu không có lô -> Trừ trực tiếp bảng Thuoc (Legacy)
        else:
            return self.model.tru_so_luong_legacy(drug_id, quantity)

    def cap_nhat(self, id, *args):
        """Cập nhật thông tin thuốc theo ID"""
        self.model.cap_nhat(id, *args)

    def xoa(self, id):
        """Xóa thuốc theo ID"""
        self.model.xoa(id)

    def delete_expired_batches(self):
        """Xóa tất cả lô hết hạn và thuốc legacy hết hạn"""
        # Xóa lô hết hạn
        count_batches, qty_batches = self.batch_model.xoa_lo_het_han()
        
        # Xóa legacy hết hạn
        count_legacy = self.model.xoa_legacy_het_han()
        
        # Tổng hợp kết quả (lưu ý: legacy không trả về tổng số lượng bị xóa, chỉ trả về số dòng)
        # Để đơn giản, ta cộng số dòng bị ảnh hưởng
        total_count = (count_batches or 0) + (count_legacy or 0)
        total_qty = (qty_batches or 0) # Chỉ tính được lượng từ lô, legacy không tính được chính xác lượng đã xóa mà không query trước
        
        return total_count, total_qty

    def get_expiring_batches(self, days=90):
        """Lấy danh sách lô sắp hết hạn"""
        return self.batch_model.lay_lo_sap_het_han(days)
