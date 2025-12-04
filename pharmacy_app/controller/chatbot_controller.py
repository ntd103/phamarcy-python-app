from controller.thuoc_controller import ThuocController
from services.chatbot_service import ChatbotService

class ChatbotController:
    def __init__(self):
        self.service = ChatbotService()

    @property
    def api_ready(self):
        return self.service.api_ready

    @property
    def error_message(self):
        return self.service.error_message

    def get_drug_inventory(self):
        """Lấy danh sách thuốc có sẵn từ ThuocController"""
        try:
            controller = ThuocController()
            return controller.get_chatbot_inventory()
        except Exception as e:
            print(f"Lỗi khi lấy danh sách thuốc: {e}")
            return []

    def send_system_prompt(self):
        """Gửi system prompt với thông tin thuốc hiện có"""
        drugs = self.get_drug_inventory()
        return self.service.initialize_session(drugs)

    def get_bot_response(self, user_message):
        """Lấy phản hồi từ bot"""
        drugs = None
        # Cập nhật thông tin thuốc mới nhất nếu hỏi về tồn kho
        if any(keyword in user_message.lower() for keyword in ['có thuốc', 'còn thuốc', 'tồn kho', 'danh sách']):
            drugs = self.get_drug_inventory()
            
        return self.service.send_message(user_message, context_drugs=drugs)

    def reset_chat(self):
        """Reset cuộc trò chuyện"""
        return self.send_system_prompt()
