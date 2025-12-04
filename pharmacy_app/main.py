import tkinter as tk
from views.login_view import LoginView
from views.main_view import MainView
from model.database import create_tables
import utils

def start_main_app(user, remember=False):
    # if remember flag is set, persist the user
    if remember:
        try:
            utils.save_session(user)
        except Exception:
            pass
    
    def on_logout():
        open_login()

    app = MainView(user=user, on_logout=on_logout)
    app.mainloop()

def open_login():
    # If a session exists, auto-login
    user = utils.load_session()
    if user:
        start_main_app(user, remember=True)
        return

    root = tk.Tk()
    # LoginView will call on_login_success(user, remember)
    LoginView(root, on_login_success=start_main_app)
    root.mainloop()

if __name__ == "__main__":
    create_tables()
    open_login()
    import sys
    sys.exit(0)
