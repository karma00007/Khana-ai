import json
import os
import requests
import threading
import time
from flask import Flask, render_template_string, request

# ================== CONFIG ==================
TELEGRAM_TOKEN = "8998825242:AAHDm9jCzmvvPWhZYoNIGwY7W_oleLhVwdQ"
ADMIN_ID = "6236556853"  # Teri ID
WEB_APP_URL = "https://example.com" # Render par deploy karne ke baad apna link daalna

app = Flask(__name__)

# ================== DATABASE (users.json) ==================
DB_FILE = "users.json"

def load_users():
    if not os.path.exists(DB_FILE):
        return {}
    with open(DB_FILE, "r") as f:
        return json.load(f)

def save_users(users):
    with open(DB_FILE, "w") as f:
        json.dump(users, f)

def get_user_credits(chat_id):
    chat_id = str(chat_id)
    if chat_id == ADMIN_ID:
        return "∞"  # Admin unlimited
    users = load_users()
    if chat_id not in users:
        users[chat_id] = 3  # Naye user ko 3 credit
        save_users(users)
    return users[chat_id]

def deduct_credits(chat_id, amount):
    chat_id = str(chat_id)
    if chat_id == ADMIN_ID:
        return True # Admin se kuch nahi katega
    
    users = load_users()
    if users.get(chat_id, 0) >= amount:
        users[chat_id] -= amount
        save_users(users)
        return True
    return False

# ================== TELEGRAM HELPERS ==================
def tg_api(method, **params):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/{method}"
    try:
        r = requests.post(url, json=params, timeout=10)
        return r.json()
    except: return None

def tg_send(chat_id, text, reply_markup=None):
    params = {"chat_id": chat_id, "text": text, "parse_mode": "HTML", "disable_web_page_preview": True}
    if reply_markup: params["reply_markup"] = json.dumps(reply_markup)
    tg_api("sendMessage", **params)

# ================== MENU LOGIC ==================
def show_menu(chat_id, message_id=None):
    credits = get_user_credits(chat_id)
    
    text = (
        "🔧 <b>Select a Tool</b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"💰 <b>Credits:</b> {credits}\n"
        "⏱ <b>Links auto-delete in 720 min</b>\n\n"
        "Choose one 👇"
    )
    
    keyboard = {
        "inline_keyboard": [
            [{"text": "📍 Full Location HACK — 1 💰", "callback_data": "loc_1"}],
            [{"text": "🎬 BACK CAMERA HACK — 1 💰", "callback_data": "cam_back_1"}],
            [{"text": "🎥 Front Camera HACK — 1 💰", "callback_data": "cam_front_1"}],
            [{"text": "🔥 All-in-One HACK — 2 💰", "callback_data": "all_2"}],
            [{"text": "📸 Instagram HACK — 2 💰", "callback_data": "insta_2"}],
            [{"text": "📸 Snapchat HACK — 2 💰", "callback_data": "snap_2"}],
            [{"text": "📸 NUMBER REVERSE PHISH — 2 💰", "callback_data": "num_2"}],
            [{"text": "📸 Facebook Phishing — 2 💰", "callback_data": "fb_2"}],
            [{"text": "🔙 BACK", "callback_data": "back"}]
        ]
    }
    
    if message_id:
        tg_api("editMessageText", chat_id=chat_id, message_id=message_id, text=text, parse_mode="HTML", reply_markup=keyboard)
    else:
        tg_send(chat_id, text, reply_markup=keyboard)

# ================== BOT LISTENER ==================
def telegram_listener():
    global WEB_APP_URL
    last_id = 0
    print("[*] Bot Started...")
    
    while True:
        try:
            res = requests.get(f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/getUpdates?offset={last_id + 1}&timeout=30", timeout=35)
            if res.status_code != 200:
                time.sleep(2)
                continue
                
            data = res.json()
            for upd in data.get("result", []):
                last_id = upd["update_id"]
                
                # Message Handler
                if "message" in upd and "text" in upd["message"]:
                    msg = upd["message"]
                    chat_id = msg["chat"]["id"]
                    text = msg["text"].strip()
                    
                    if text == "/start":
                        tg_send(chat_id, "🔥 <b>Welcome to TRY TRACE HACK</b>\n\nYahan se tools use karo.")
                        show_menu(chat_id)
                        
                    elif text.startswith("/seturl") and str(chat_id) == ADMIN_ID:
                        WEB_APP_URL = text.split(" ")[1]
                        tg_send(chat_id, f"✅ URL Set: {WEB_APP_URL}")
                        
                    elif text.startswith("/addcredit") and str(chat_id) == ADMIN_ID:
                        # Format: /addcredit 12345678 10
                        parts = text.split(" ")
                        if len(parts) == 3:
                            target_id = parts[1]
                            amount = int(parts[2])
                            users = load_users()
                            users[target_id] = users.get(target_id, 0) + amount
                            save_users(users)
                            tg_send(chat_id, f"✅ Added {amount} credits to {target_id}")
                        else:
                            tg_send(chat_id, "❌ Format: <code>/addcredit user_id amount</code>")

                # Callback (Button Click) Handler
                elif "callback_query" in upd:
                    cb = upd["callback_query"]
                    callback_id = cb["id"]
                    chat_id = cb["message"]["chat"]["id"]
                    message_id = cb["message"]["message_id"]
                    data = cb["data"]
                    
                    if data == "back":
                        tg_api("answerCallbackQuery", callback_query_id=callback_id)
                        show_menu(chat_id, message_id)
                        continue
                    
                    # data format: "insta_2" -> name="insta", cost=2
                    action, cost = data.split("_")
                    cost = int(cost)
                    
                    # Check Credits
                    if deduct_credits(chat_id, cost):
                        tg_api("answerCallbackQuery", callback_query_id=callback_id, text="✅ Link Generated!")
                        
                        # Yahan link generate ho raha hai
                        # (Safe placeholder links, apne hisaab se change kar lena)
                        if action == "insta": link = f"{WEB_APP_URL}/insta"
                        elif action == "fb": link = f"{WEB_APP_URL}/fb"
                        elif action == "cam_back": link = f"{WEB_APP_URL}/cam/back"
                        elif action == "cam_front": link = f"{WEB_APP_URL}/cam/front"
                        elif action == "loc": link = f"{WEB_APP_URL}/loc"
                        elif action == "all": link = f"{WEB_APP_URL}/all"
                        elif action == "snap": link = f"{WEB_APP_URL}/snap"
                        elif action == "num": link = f"{WEB_APP_URL}/num"
                        else: link = WEB_APP_URL
                        
                        text = f"✅ <b>Your Link is Ready!</b>\n\n🔗 <a href='{link}'>Click Here to Open</a>\n\n⚠️ <i>Note: This link will expire in 720 minutes.</i>"
                        keyboard = {"inline_keyboard": [[{"text": "🔙 Back to Menu", "callback_data": "back"}]]}
                        tg_api("editMessageText", chat_id=chat_id, message_id=message_id, text=text, parse_mode="HTML", reply_markup=keyboard)
                    else:
                        # Credits khatam
                        tg_api("answerCallbackQuery", callback_query_id=callback_id, text="❌ Not enough credits! Contact Admin: @Auroo188", show_alert=True)
                        
        except Exception as e:
            time.sleep(1)

# ================== FLASK WEB PAGES (Dummy) ==================
@app.route('/')
def home():
    return "System Online. Go to Telegram Bot."

@app.route('/insta')
def insta():
    return "<h2 style='text-align:center;margin-top:50px;'>Instagram Login Page (Placeholder)</h2>"

@app.route('/fb')
def fb():
    return "<h2 style='text-align:center;margin-top:50px;'>Facebook Login Page (Placeholder)</h2>"

@app.route('/cam/<type>')
def cam(type):
    return f"<h2 style='text-align:center;margin-top:50px;'>Camera Access ({type}) (Placeholder)</h2>"

@app.route('/loc')
def loc():
    return "<h2 style='text-align:center;margin-top:50px;'>Location Hack (Placeholder)</h2>"

@app.route('/all')
def all_in_one():
    return "<h2 style='text-align:center;margin-top:50px;'>All-in-One Hack (Placeholder)</h2>"

def run_flask():
    app.run(host='0.0.0.0', port=8080)

if __name__ == "__main__":
    # Flask background me chalega
    threading.Thread(target=run_flask, daemon=True).start()
    # Bot main thread me chalega
    telegram_listener()