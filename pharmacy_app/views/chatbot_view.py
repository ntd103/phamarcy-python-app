import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import google.generativeai as genai
from datetime import datetime
from controller.thuoc_controller import ThuocController

class ChatbotView(tk.Frame):
    def __init__(self, parent, current_user=None):
        super().__init__(parent, bg="#ecf0f1")
        self.pack(fill="both", expand=True)
        self.parent = parent
        self.current_user = current_user or {}
        self.conversation_history = []
        
        # Cấu hình Gemini API
        self.setup_gemini()
        
        self.build_ui()
        self.send_system_prompt()
    
    def setup_gemini(self):
        """Cấu hình Gemini API"""
        # TODO: Thêm API key của bạn vào đây
        API_KEY = "AIzaSyAsjJ-ACrixLjNpkpZU5bmaMtgr4tBYGVI"
        
        try:
            genai.configure(api_key=API_KEY)
            # Dùng gemini-2.5-flash (nhanh nhất, miễn phí)
            self.model = genai.GenerativeModel('gemini-2.5-flash')
            self.chat = self.model.start_chat(history=[])
            self.api_ready = True
        except Exception as e:
            self.api_ready = False
            self.error_message = str(e)
    
    def get_drug_inventory(self):
        """Lấy danh sách thuốc có sẵn từ Controller"""
        try:
            controller = ThuocController()
            return controller.get_chatbot_inventory()
        except Exception as e:
            print(f"Lỗi khi lấy danh sách thuốc: {e}")
            return []
    
    def send_system_prompt(self):
        """Gửi system prompt với thông tin thuốc hiện có"""
        if not self.api_ready:
            return
        
        drugs = self.get_drug_inventory()
        
        if not drugs:
            drug_list = "Hiện tại nhà thuốc không có thuốc nào trong kho."
        else:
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
        
        system_prompt = f"""Bạn là dược sĩ tư vấn AI của Nhà Thuốc ABC. 

🔍 DANH SÁCH THUỐC HIỆN CÓ TRONG KHO (CHỈ TƯ VẤN NHỮNG THUỐC NÀY):
{drug_list}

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

        try:
            response = self.chat.send_message(system_prompt)
            welcome_msg = response.text
            self.display_message("Bot", welcome_msg)
            self.conversation_history.append({"role": "bot", "message": welcome_msg})
        except Exception as e:
            self.display_message("Hệ thống", f"⚠️ Lỗi kết nối API: {e}")
    
    def build_ui(self):
        """Xây dựng giao diện chat"""
        # Header
        header = tk.Frame(self, bg="#2c3e50", height=60)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="🤖 Chatbot Tư Vấn Thuốc",
            font=("Segoe UI", 16, "bold"),
            bg="#2c3e50",
            fg="white"
        ).pack(side="left", padx=20, pady=15)
        
        # Nút làm mới
        ttk.Button(
            header,
            text="🔄 Làm mới",
            command=self.reset_chat
        ).pack(side="right", padx=10)
        
        # Main content
        content = tk.Frame(self, bg="white")
        content.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Chat display area
        chat_frame = tk.Frame(content, bg="white")
        chat_frame.pack(fill="both", expand=True)
        
        self.chat_display = scrolledtext.ScrolledText(
            chat_frame,
            wrap=tk.WORD,
            font=("Segoe UI", 11),
            bg="#f8f9fa",
            relief="flat",
            padx=10,
            pady=10
        )
        self.chat_display.pack(fill="both", expand=True)
        self.chat_display.config(state="disabled")
        
        # Configure tags for styling
        self.chat_display.tag_config("user", foreground="#2c3e50", font=("Segoe UI", 11, "bold"))
        self.chat_display.tag_config("bot", foreground="#27ae60", font=("Segoe UI", 11))
        self.chat_display.tag_config("system", foreground="#e74c3c", font=("Segoe UI", 10, "italic"))
        self.chat_display.tag_config("timestamp", foreground="#95a5a6", font=("Segoe UI", 9))
        
        # Input area
        input_frame = tk.Frame(content, bg="white")
        input_frame.pack(fill="x", pady=(10, 0))
        
        self.input_var = tk.StringVar()
        input_entry = ttk.Entry(
            input_frame,
            textvariable=self.input_var,
            font=("Segoe UI", 11)
        )
        input_entry.pack(side="left", fill="x", expand=True, ipady=8)
        input_entry.bind("<Return>", lambda e: self.send_message())
        input_entry.focus()
        
        send_btn = ttk.Button(
            input_frame,
            text="📤 Gửi",
            command=self.send_message
        )
        send_btn.pack(side="right", padx=(10, 0))
        
        # Status bar
        if not self.api_ready:
            status_frame = tk.Frame(content, bg="#f8d7da", bd=1, relief="solid")
            status_frame.pack(fill="x", pady=(10, 0))
            
            error_text = getattr(self, 'error_message', 'Chưa cấu hình API Key')
            
            tk.Label(
                status_frame,
                text=f"⚠️ {error_text}",
                bg="#f8d7da",
                fg="#721c24",
                font=("Segoe UI", 9),
                padx=10,
                pady=8,
                justify="left",
                wraplength=800
            ).pack()
            
            # Nút mở hướng dẫn
            ttk.Button(
                status_frame,
                text="📖 Xem hướng dẫn",
                command=self.show_setup_guide
            ).pack(pady=5)
    
    def display_message(self, sender, message):
        """Hiển thị tin nhắn trong chat"""
        self.chat_display.config(state="normal")
        
        timestamp = datetime.now().strftime("%H:%M")
        
        # Add newline if not first message
        if self.chat_display.get("1.0", "end-1c"):
            self.chat_display.insert("end", "\n\n")
        
        # Display sender and timestamp
        if sender == "user":
            self.chat_display.insert("end", f"Bạn ", "user")
        elif sender == "Bot":
            self.chat_display.insert("end", f"🤖 Dược sĩ AI ", "bot")
        else:
            self.chat_display.insert("end", f"{sender} ", "system")
        
        self.chat_display.insert("end", f"({timestamp})\n", "timestamp")
        
        # Display message
        tag = "user" if sender == "user" else ("bot" if sender == "Bot" else "system")
        self.chat_display.insert("end", message, tag)
        
        self.chat_display.config(state="disabled")
        self.chat_display.see("end")
    
    def send_message(self):
        """Gửi tin nhắn từ user"""
        message = self.input_var.get().strip()
        if not message:
            return
        
        if not self.api_ready:
            messagebox.showerror(
                "Lỗi API",
                "Chưa cấu hình Gemini API Key.\n\n"
                "Vui lòng thêm API key vào file chatbot_view.py:\n"
                "API_KEY = 'your-api-key-here'\n\n"
                "Lấy API key miễn phí tại: https://makersuite.google.com/app/apikey"
            )
            return
        
        # Display user message
        self.display_message("user", message)
        self.conversation_history.append({"role": "user", "message": message})
        
        # Clear input
        self.input_var.set("")
        
        # Get bot response
        self.get_bot_response(message)
    
    def get_bot_response(self, user_message):
        """Lấy phản hồi từ bot"""
        try:
            # Cập nhật thông tin thuốc mới nhất nếu hỏi về tồn kho
            if any(keyword in user_message.lower() for keyword in ['có thuốc', 'còn thuốc', 'tồn kho', 'danh sách']):
                drugs = self.get_drug_inventory()
                context = f"\n\n[Thông tin cập nhật: Hiện có {len(drugs)} loại thuốc trong kho]"
                user_message += context
            
            response = self.chat.send_message(user_message)
            bot_reply = response.text
            
            self.display_message("Bot", bot_reply)
            self.conversation_history.append({"role": "bot", "message": bot_reply})
            
        except Exception as e:
            error_msg = f"Xin lỗi, có lỗi xảy ra: {str(e)}"
            self.display_message("Hệ thống", error_msg)
    
    def reset_chat(self):
        """Reset cuộc trò chuyện"""
        if messagebox.askyesno("Xác nhận", "Bạn có muốn bắt đầu cuộc hội thoại mới?"):
            self.chat_display.config(state="normal")
            self.chat_display.delete("1.0", "end")
            self.chat_display.config(state="disabled")
            
            self.conversation_history = []
            
            if self.api_ready:
                self.chat = self.model.start_chat(history=[])
                self.send_system_prompt()
    
    def show_setup_guide(self):
        """Hiển thị hướng dẫn chi tiết cách lấy API key"""
        guide = tk.Toplevel(self.parent)
        guide.title("📖 Hướng dẫn lấy API Key miễn phí")
        guide.geometry("700x600")
        
        # Header
        header = tk.Frame(guide, bg="#2c3e50")
        header.pack(fill="x")
        tk.Label(
            header,
            text="🔑 Lấy Gemini API Key miễn phí",
            font=("Segoe UI", 16, "bold"),
            bg="#2c3e50",
            fg="white",
            pady=15
        ).pack()
        
        # Content
        content = scrolledtext.ScrolledText(
            guide,
            wrap=tk.WORD,
            font=("Consolas", 10),
            padx=20,
            pady=20
        )
        content.pack(fill="both", expand=True, padx=10, pady=10)
        
        guide_text = """
📝 HƯỚNG DẪN CHI TIẾT

Bước 1: Lấy API Key
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
1. Mở trình duyệt và truy cập:
   👉 https://aistudio.google.com/app/apikey

2. Đăng nhập bằng tài khoản Google của bạn

3. Click nút "Create API Key" (hoặc "Get API Key")

4. Chọn một Google Cloud project (hoặc tạo mới)

5. Copy API key (dạng: AIzaSy...)

⚠️ LƯU Ý: Giữ API key bí mật, đừng share!


Bước 2: Cấu hình trong App
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
1. Mở file: views/chatbot_view.py

2. Tìm dòng số 30 (hoặc tìm "API_KEY = ")

3. Dán API key vào giữa dấu ngoặc kép:

   API_KEY = "AIzaSyC9xxxxxxxxxxxxxxxxxxx"
            ↑
      Dán vào đây

4. Lưu file (Ctrl + S)

5. Restart app


Bước 3: Test API Key
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Chạy file test (không bắt buộc):

   python test_gemini.py

Nếu thấy ✅ là thành công!


🎯 Giới hạn API Miễn phí
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
• 15 requests/phút
• 1,500 requests/ngày
• 1 triệu tokens/ngày

➡️ Đủ cho nhà thuốc nhỏ sử dụng cả ngày!


❓ Gặp vấn đề?
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Lỗi "API_KEY_INVALID":
  → API key sai hoặc hết hạn
  → Thử tạo API key mới

Lỗi "PERMISSION_DENIED":
  → Chưa enable Gemini API
  → Vào Google Cloud Console enable API

Lỗi kết nối:
  → Kiểm tra internet
  → Thử lại sau vài phút


💡 Tip: Sau khi cấu hình xong, click "Làm mới" 
   để chatbot reload với API key mới!
"""
        
        content.insert("1.0", guide_text)
        content.config(state="disabled")
        
        # Button
        ttk.Button(
            guide,
            text="Đóng",
            command=guide.destroy
        ).pack(pady=10)
