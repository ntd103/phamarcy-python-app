from tkinter import ttk

class HelpView:
    def __init__(self, parent):
        ttk.Label(parent, text="📞 Trợ giúp & Liên hệ", font=("Arial", 24, "bold")).pack(pady=30)
        ttk.Label(parent, text="Liên hệ admin: support@pharmacy.com").pack()
