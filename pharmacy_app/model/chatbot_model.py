import google.generativeai as genai

class ChatbotModel:
    def __init__(self):
        self.api_key = "AIzaSyAsjJ-ACrixLjNpkpZU5bmaMtgr4tBYGVI"
        self.model = None
        self.chat = None
        self.api_ready = False
        self.error_message = ""
        self.setup_gemini()

    def setup_gemini(self):
        """Cấu hình Gemini API"""
        try:
            genai.configure(api_key=self.api_key)
            # Dùng gemini-2.5-flash (nhanh nhất, miễn phí)
            self.model = genai.GenerativeModel('gemini-2.5-flash')
            self.chat = self.model.start_chat(history=[])
            self.api_ready = True
        except Exception as e:
            self.api_ready = False
            self.error_message = str(e)

    def send_message(self, message):
        """Gửi tin nhắn đến Gemini API"""
        if not self.api_ready:
            raise Exception("API chưa sẵn sàng")
        return self.chat.send_message(message)

    def start_new_chat(self):
        """Bắt đầu cuộc trò chuyện mới"""
        if self.api_ready:
            self.chat = self.model.start_chat(history=[])
