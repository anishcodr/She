import json
import requests
import time
import re
import os

# --- CONFIGURATION ---
TG_TOKEN = "8277411138:AAFF3VjnSflwh4xLyEA8dfkxyD-lrgU7DCU"
CHAT_ID = "7616065999"
CHECK_DELAY = 2  # Seconds between checks to avoid IP bans

def send_telegram_msg(message):
    url = f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": message, "parse_mode": "Markdown"}
    try:
        requests.post(url, json=payload, timeout=10)
    except Exception as e:
        print(f"Telegram Error: {e}")

def load_cookies():
    try:
        with open("cookies.json", "r", encoding="utf-8") as f:
            raw = f.read().strip()
        cookie_dict = json.loads(raw)
        return "; ".join(f"{k}={v}" for k, v in cookie_dict.items())
    except:
        return ""

def get_headers(cookie_string):
    return {
        "accept": "application/json",
        "content-type": "application/json",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "x-tenant-id": "SHEIN",
        "cookie": cookie_string
    }

def check_voucher(voucher_code, headers):
    url = "https://www.sheinindia.in/api/cart/apply-voucher"
    payload = {"voucherId": voucher_code, "device": {"client_type": "web"}}
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=15)
        return response.status_code, response.json()
    except:
        return None, None

def main():
    print("🚀 Bot Started on DigitalOcean...")
    send_telegram_msg("⚡ *Voucher Bot Started*\nMonitoring codes now...")
    
    cookie_str = load_cookies()
    headers = get_headers(cookie_str)
    
    # Load vouchers
    if not os.path.exists("vouchers.txt"):
        print("vouchers.txt missing!")
        return

    with open("vouchers.txt", "r") as f:
        vouchers = [line.strip() for line in f if line.strip() and not line.startswith("===")]

    for code in vouchers:
        print(f"Testing: {code}")
        status, data = check_voucher(code, headers)

        # Logic for a working voucher
        if status == 200 and "errorMessage" not in str(data):
            msg = f"✅ *VALID VOUCHER FOUND!*\n\nCode: `{code}`\nStatus: Active"
            print(msg)
            send_telegram_msg(msg)
            
            # Save to a local file too
            with open("success.txt", "a") as f:
                f.write(f"{code}\n")
        
        time.sleep(CHECK_DELAY)

    send_telegram_msg("🏁 *Process Finished*\nAll vouchers in list have been checked.")

if __name__ == "__main__":
    main()
