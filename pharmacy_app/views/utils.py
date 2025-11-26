"""Utility helpers for sales operations"""
import subprocess
import urllib.parse
import urllib.request
import io
from datetime import datetime


def parse_money(s):
    """Parse money string to float"""
    try:
        return float(str(s).replace(",", ""))
    except Exception:
        return 0.0


def open_calculator():
    """Open Windows calculator"""
    try:
        subprocess.Popen("calc.exe")
    except Exception:
        pass


def open_notepad():
    """Open Windows notepad"""
    try:
        subprocess.Popen("notepad.exe")
    except Exception:
        pass


def open_word():
    """Open Microsoft Word"""
    try:
        subprocess.Popen(["start", "winword"], shell=True)
    except Exception:
        pass


def generate_qr_url(bank, account, name, amount, note):
    """
    Generate VietQR URL
    
    Args:
        bank: Bank code (e.g., "VCB", "TCB")
        account: Account number
        name: Account holder name
        amount: Transfer amount
        note: Transfer note
    
    Returns:
        QR code image URL
    """
    try:
        base = "https://img.vietqr.io/image"
        acct_name = urllib.parse.quote(name)
        desc = urllib.parse.quote(note)
        url = f"{base}/{bank}-{account}-compact2.jpg?amount={amount}&addInfo={desc}&accountName={acct_name}"
        return url
    except Exception:
        return None


def download_qr_image(url):
    """Download QR code image from URL"""
    try:
        with urllib.request.urlopen(url, timeout=10) as resp:
            data = resp.read()
            return io.BytesIO(data)
    except Exception:
        return None


def format_invoice_id():
    """Generate invoice ID with timestamp"""
    return datetime.now().strftime("HD-%Y%m%d-%H%M%S")


def format_cart_name():
    """Generate cart name with timestamp"""
    return datetime.now().strftime("Cart-%Y%m%d-%H%M%S")
