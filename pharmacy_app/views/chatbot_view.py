import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from datetime import datetime
from controller.chatbot_controller import ChatbotController

class ChatbotView(tk.Frame):
    def __init__(self, parent, current_user=None):
        super().__init__(parent, bg="#ecf0f1")
        self.pack(fill="both", expand=True)
        self.parent = parent
        self.current_user = current_user or {}
        self.conversation_history = []
        
        # Khởi tạo Controller
        self.controller = ChatbotController()
        
        self.build_ui()
        self.init_chat()
    
    def init_chat(self):
        """Khởi tạo chat và gửi system prompt"""
        if self.controller.api_ready:
            welcome_msg, error = self.controller.send_system_prompt()
            if welcome_msg:
                self.display_message("Bot", welcome_msg)
                self.conversation_history.append({"role": "bot", "message": welcome_msg})
            elif error:
                self.display_message("Hệ thống", f"⚠️ Lỗi: {error}")
        else:
            self.display_message("Hệ thống", f"⚠️ Lỗi kết nối API: {self.controller.error_message}")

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
        if not self.controller.api_ready:
            status_frame = tk.Frame(content, bg="#f8d7da", bd=1, relief="solid")
            status_frame.pack(fill="x", pady=(10, 0))
            
            error_text = self.controller.error_message or 'Chưa cấu hình API Key'
            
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
        
        if not self.controller.api_ready:
            messagebox.showerror(
                "Lỗi API",
                "Chưa cấu hình Gemini API Key.\n"
                "Vui lòng kiểm tra lại kết nối hoặc API Key trong controller."
            )
            return
        
        # Display user message
        self.display_message("user", message)
        self.conversation_history.append({"role": "user", "message": message})
        
        # Clear input
        self.input_var.set("")
        
        # Get bot response
        bot_reply = self.controller.get_bot_response(message)
        self.display_message("Bot", bot_reply)
        self.conversation_history.append({"role": "bot", "message": bot_reply})
    
    def reset_chat(self):
        """Reset cuộc trò chuyện"""
        if messagebox.askyesno("Xác nhận", "Bạn có muốn bắt đầu cuộc hội thoại mới?"):
            self.chat_display.config(state="normal")
            self.chat_display.delete("1.0", "end")
            self.chat_display.config(state="disabled")
            
            self.conversation_history = []
            
            welcome_msg, error = self.controller.reset_chat()
            if welcome_msg:
                self.display_message("Bot", welcome_msg)
                self.conversation_history.append({"role": "bot", "message": welcome_msg})
            elif error:
                self.display_message("Hệ thống", f"⚠️ Lỗi: {error}")
    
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
1. Mở file: controller/chatbot_controller.py

2. Tìm dòng chứa "API_KEY = "

3. Dán API key vào giữa dấu ngoặc kép:

   API_KEY = "AIzaSyC9xxxxxxxxxxxxxxxxxxx"
            ↑
      Dán vào đây

4. Lưu file (Ctrl + S)

5. Restart app
"""
        
        content.insert("1.0", guide_text)
        content.config(state="disabled")
        
        # Button
        ttk.Button(
            guide,
            text="Đóng",
            command=guide.destroy
        ).pack(pady=10)
