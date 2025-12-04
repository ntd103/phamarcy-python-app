import sys
import os
import json

def get_resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.dirname(os.path.abspath(__file__))

    return os.path.join(base_path, relative_path)

def get_base_path(relative_path):
    """ Get absolute path to external file (db, config), works for dev and for PyInstaller """
    if getattr(sys, 'frozen', False):
        # If frozen, use the directory of the executable
        base_path = os.path.dirname(sys.executable)
    else:
        # If dev, use the directory of this script
        base_path = os.path.dirname(os.path.abspath(__file__))
    
    return os.path.join(base_path, relative_path)


def save_session(user):
    """Save minimal user info to a session file for 'remember me' functionality."""
    try:
        session_path = get_base_path("session.json")
        with open(session_path, "w", encoding="utf-8") as f:
            json.dump({"user": user}, f)
    except Exception as e:
        print(f"Không thể lưu session: {e}")


def load_session():
    session_path = get_base_path("session.json")
    if not os.path.exists(session_path):
        return None
    try:
        with open(session_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data.get("user")
    except Exception as e:
        print(f"Không thể đọc session: {e}")
        return None


def clear_session():
    session_path = get_base_path("session.json")
    try:
        if os.path.exists(session_path):
            os.remove(session_path)
    except Exception as e:
        print(f"Không thể xóa session: {e}")
