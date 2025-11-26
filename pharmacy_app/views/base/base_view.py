"""Base view class với common functionality"""
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import os


class BaseView:
    """Base class cho tất cả views"""
    
    def __init__(self, parent, current_user=None):
        self.parent = parent
        self.current_user = current_user or {}
        self.icons = {}
        # Don't auto-clear parent - let subclasses control when to clear
        # self._clear_parent()
    
    def _clear_parent(self):
        """Clear all widgets from parent"""
        for widget in self.parent.winfo_children():
            widget.destroy()
    
    def _is_admin(self):
        """Check if current user is admin"""
        return self.current_user.get("role") == "admin"
    
    def _get_username(self):
        """Get current username"""
        return self.current_user.get("username", "User")
    
    def _load_icon(self, icon_name, size=(20, 20)):
        """Load and cache icon"""
        if icon_name in self.icons:
            return self.icons[icon_name]
        
        try:
            base_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets", "icon")
            img = Image.open(os.path.join(base_dir, icon_name)).resize(size)
            photo = ImageTk.PhotoImage(img)
            self.icons[icon_name] = photo
            return photo
        except Exception:
            return None
    
    def _create_header(self, title, bg_color="#27ae60", show_user=True):
        """Create standard header"""
        header = tk.Frame(self.parent, bg=bg_color, height=70)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text=title,
            font=("Segoe UI", 18, "bold"),
            bg=bg_color,
            fg="white"
        ).pack(side="left", padx=30, pady=20)
        
        if show_user:
            tk.Label(
                header,
                text=f"👤 {self._get_username()}",
                font=("Segoe UI", 10),
                bg=bg_color,
                fg="white"
            ).pack(side="right", padx=30)
        
        return header
    
    def _create_button_with_hover(self, parent, text, command, bg="white", fg="#2c3e50", 
                                   hover_bg="#27ae60", hover_fg="white", **kwargs):
        """Create button with hover effect"""
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=fg,
            cursor="hand2",
            **kwargs
        )
        
        def on_enter(e):
            btn.config(bg=hover_bg, fg=hover_fg)
        
        def on_leave(e):
            btn.config(bg=bg, fg=fg)
        
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        
        return btn
    
    def _show_error(self, message):
        """Show error message"""
        messagebox.showerror("Lỗi", message)
    
    def _show_info(self, message):
        """Show info message"""
        messagebox.showinfo("Thông báo", message)
    
    def _show_success(self, message):
        """Show success message"""
        messagebox.showinfo("Thành công", message)
    
    def _show_warning(self, message):
        """Show warning message"""
        messagebox.showwarning("Cảnh báo", message)
