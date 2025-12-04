from model.chatbot_model import ChatbotModel

class ChatbotService:
    def __init__(self):
        self.model = ChatbotModel()

    @property
    def api_ready(self):
        return self.model.api_ready

    @property
    def error_message(self):
        return self.model.error_message

    def format_inventory(self, drugs):
        """Format drug list for AI context"""
        if not drugs:
            return "Hiện tại nhà thuốc không có thuốc nào trong kho."
        
        drug_list = "Danh sách thuốc hiện có:\n\n"
        for idx, drug in enumerate(drugs, 1):
            drug_list += f"{idx}. {drug['ten']}"
            if drug['ham_luong']:
                drug_list += f" ({drug['ham_luong']})"
            drug_list += f"\n   - Loại: {drug['loai']}\n"
            drug_list += f"   - Giá: {drug['gia']:,} VNĐ\n"
            drug_list += f"   - Số lượng: {drug['so_luong']}\n"
            if drug['mo_ta']:
                drug_list += f"   - Mô tả: {drug['mo_ta']}\n"
            drug_list += "\n"
        return drug_list

    def generate_system_prompt(self, drugs):
        """Generate the system prompt with inventory"""
        drug_list_str = self.format_inventory(drugs)
        
        system_prompt = f"""Bạn là dược sĩ tư vấn AI của Nhà Thuốc ABC. 

🔍 DANH SÁCH THUỐC HIỆN CÓ TRONG KHO (CHỈ TƯ VẤN NHỮNG THUỐC NÀY):
{drug_list_str}

📋 QUY TẮC TƯ VẤN BẮT BUỘC:

1. KIỂM TRA KHO TRƯỚC KHI TƯ VẤN:
   - BẮT BUỘC kiểm tra xem thuốc có trong danh sách trên KHÔNG
   - CHỈ tư vấn thuốc có tên CHÍNH XÁC trong danh sách
   - Nếu KHÔNG TÌM THẤY trong danh sách → BẮT BUỘC nói rõ "không có"

2. TRƯỜNG HỢP CÓ THUỐC PHÙ HỢP:
   ✅ Giới thiệu tên thuốc (chính xác từ danh sách)
   ✅ Nói rõ số lượng còn: X viên/lọ
   ✅ Giá bán: X VNĐ
   ✅ Hướng dẫn liều lượng và cách dùng
   ✅ Cảnh báo tác dụng phụ, chống chỉ định
   ✅ Khuyên tham khảo bác sĩ

3. TRƯỜNG HỢP KHÔNG CÓ THUỐC PHÙ HỢP:
   ❌ Nói rõ: "Hiện tại nhà thuốc không có thuốc [tên hoặc loại] phù hợp"
   ❌ KHÔNG được tự ý tư vấn thuốc không có trong danh sách
   💡 Có thể gợi ý: "Bạn có thể tìm mua [tên chung] tại hiệu thuốc khác"
   💡 Nếu nghiêm trọng: "Nên đến bác sĩ để được khám và kê đơn"

4. KHI KHÁCH HỎI VỀ THUỐC CỤ THỂ:
   - Tìm CHÍNH XÁC tên thuốc trong danh sách (không đoán)
   - Nếu có → báo số lượng còn và giá
   - Nếu không có → báo "hiện không có sẵn"

5. AN TOÀN & TRÁCH NHIỆM:
   ⚠️ KHÔNG tự thay đổi liều lượng
   ⚠️ KHÔNG tư vấn cho bà bầu/trẻ em mà không có thông tin đầy đủ
   ⚠️ Luôn khuyên: "Đây là tư vấn tham khảo, nên hỏi ý kiến bác sĩ"

Bây giờ hãy chào khách hàng và hỏi họ cần tư vấn gì."""
        return system_prompt

    def initialize_session(self, drugs):
        """Start new chat and send system prompt"""
        if not self.api_ready:
            return None, "API chưa sẵn sàng"
        
        self.model.start_new_chat()
        prompt = self.generate_system_prompt(drugs)
        try:
            response = self.model.send_message(prompt)
            return response.text, None
        except Exception as e:
            return None, str(e)

    def send_message(self, message, context_drugs=None):
        """Send message to AI, optionally with updated context"""
        if not self.api_ready:
            return "Chưa cấu hình API Key hoặc lỗi kết nối."

        try:
            # Add context if provided
            if context_drugs:
                context = f"\n\n[Thông tin cập nhật: Hiện có {len(context_drugs)} loại thuốc trong kho]"
                message += context
            
            response = self.model.send_message(message)
            return response.text
        except Exception as e:
            return f"Xin lỗi, có lỗi xảy ra: {str(e)}"
