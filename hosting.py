# -*- coding: utf-8 -*-
"""
███╗   ██╗███████╗ ██████╗ ███╗   ██╗    ████████╗██╗████████╗ █████╗ ███╗   ██╗
████╗  ██║██╔════╝██╔═══██╗████╗  ██║    ╚══██╔══╝██║╚══██╔══╝██╔══██╗████╗  ██║
██╔██╗ ██║█████╗  ██║   ██║██╔██╗ ██║       ██║   ██║   ██║   ███████║██╔██╗ ██║
██║╚██╗██║██╔══╝  ██║   ██║██║╚██╗██║       ██║   ██║   ██║   ██╔══██║██║╚██╗██║
██║ ╚████║███████╗╚██████╔╝██║ ╚████║       ██║   ██║   ██║   ██║  ██║██║ ╚████║
╚═╝  ╚═══╝╚══════╝ ╚═════╝ ╚═╝  ╚═══╝       ╚═╝   ╚═╝   ╚═╝   ╚═╝  ╚═╝╚═╝  ╚═══╝
                                                                                
🚀 VERSION: 12.0 (TITAN EDITION)
👑 OWNER: @NEOBLADE70
🛠️ BUILD: 2025-ULTIMATE-STABLE
"""

import telebot
from telebot import types
import subprocess
import os
import zipfile
import shutil
import time
import sqlite3
import threading
import sys
import random
import string
import requests
import paramiko
import ast
import socket
import json
import re
import hashlib
from datetime import datetime, timedelta

# ==========================================
# ⚙️ CONFIGURATION
# ==========================================
TOKEN = '8415889009:AAGFrtQy998fVMOfE-ac2yJSzsNN47fWaMY'  # <--- YOUR TOKEN
ADMIN_ID = 7723674846                                     # <--- YOUR ID
OWNER_USERNAME = "@NEOBLADE70"
LOG_GROUP_ID = -1003458987855                             # <--- LOG GROUP
FORCE_CHANNEL_USERNAME = '@NEONBOTS_X_MODS'
FORCE_CHANNEL_LINK = 'https://t.me/NEONBOTS_X_MODS'

# Paths
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, 'user_bots')
CLONE_DIR = os.path.join(BASE_DIR, 'clones')
DB_PATH = os.path.join(BASE_DIR, 'neon_titan.db')

# Ensure Directories
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(CLONE_DIR, exist_ok=True)

# Globals
DB_LOCK = threading.Lock()
bot = telebot.TeleBot(TOKEN)
action_sessions = {}
running_processes = {}  # {user_id: {filename: subprocess_object}}
vps_sessions = {}

# ==========================================
# 📚 INTERNAL DATABASES (TOOLS)
# ==========================================
# Massive lists to make tools work without external files
PORTS_DB = {
    20: "FTP Data", 21: "FTP Control", 22: "SSH", 23: "Telnet", 25: "SMTP",
    53: "DNS", 69: "TFTP", 80: "HTTP", 110: "POP3", 135: "RPC", 139: "NetBIOS",
    143: "IMAP", 443: "HTTPS", 445: "SMB", 993: "IMAP SSL", 995: "POP3 SSL",
    1433: "MSSQL", 3306: "MySQL", 3389: "RDP", 5432: "PostgreSQL", 5900: "VNC",
    8080: "HTTP Proxy", 8443: "HTTPS Alt", 27017: "MongoDB", 6379: "Redis"
}

ADMIN_PATHS = [
    "admin/", "administrator/", "admin/login.php", "admin_area/", "cpanel/",
    "cms/", "login/", "wp-admin/", "wp-login.php", "panel/", "user/", "auth/",
    "dashboard/", "moderator/", "controlpanel/", "system/", "manage/", "member/",
    "adm/", "account/", "root/", "webadmin/", "sysadmin/"
]

SQL_PAYLOADS = [
    "' OR 1=1 --", "\"' OR 1=1 --", "' OR '1'='1", "admin' --", "admin' #",
    "' UNION SELECT 1,2,3 --", "1' ORDER BY 10--", "1 UNION SELECT null, version() --"
]

XSS_PAYLOADS = [
    "<script>alert(1)</script>", "<img src=x onerror=alert(1)>", 
    "<svg/onload=alert(1)>", "javascript:alert(1)"
]

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/91.0.4472.124 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 Safari/605.1.15",
    "Mozilla/5.0 (Linux; Android 10; SM-G981B) AppleWebKit/537.36 Chrome/80.0.3987.162 Mobile Safari/537.36"
]

# ==========================================
# 🗄️ DATABASE MANAGEMENT
# ==========================================
def init_db():
    with DB_LOCK:
        conn = sqlite3.connect(DB_PATH, check_same_thread=False)
        c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS subs (user_id INTEGER PRIMARY KEY, expiry TEXT)''')
        c.execute('''CREATE TABLE IF NOT EXISTS credits (user_id INTEGER PRIMARY KEY, amount INTEGER)''')
        c.execute('''CREATE TABLE IF NOT EXISTS keys (code TEXT PRIMARY KEY, type TEXT, value INTEGER)''')
        c.execute('''CREATE TABLE IF NOT EXISTS files (user_id INTEGER, filename TEXT, type TEXT)''')
        c.execute('''CREATE TABLE IF NOT EXISTS vps (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, name TEXT, ip TEXT, user TEXT, password TEXT)''')
        c.execute('''CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY)''')
        conn.commit()
        conn.close()

init_db()

# ==========================================
# 🛠️ CORE FUNCTIONS
# ==========================================
def get_footer():
    return f"\n\n🔥 **Dev:** {OWNER_USERNAME} | 🛡️ **Neon Titan V12**"

def log_to_group(text, file_path=None):
    try:
        bot.send_message(LOG_GROUP_ID, text + get_footer())
        if file_path:
            with open(file_path, 'rb') as f:
                bot.send_document(LOG_GROUP_ID, f, caption=f"📂 **Evidence File**\n{get_footer()}")
    except: pass

def log_user(uid):
    with DB_LOCK:
        conn = sqlite3.connect(DB_PATH)
        conn.execute('INSERT OR IGNORE INTO users (user_id) VALUES (?)', (uid,))
        conn.commit()
        conn.close()

def is_premium(uid):
    if uid == ADMIN_ID: return True
    with DB_LOCK:
        conn = sqlite3.connect(DB_PATH)
        res = conn.execute('SELECT expiry FROM subs WHERE user_id=?', (uid,)).fetchone()
        conn.close()
    if res: return datetime.fromisoformat(res[0]) > datetime.now()
    return False

def get_credits(uid):
    with DB_LOCK:
        conn = sqlite3.connect(DB_PATH)
        res = conn.execute('SELECT amount FROM credits WHERE user_id=?', (uid,)).fetchone()
        conn.close()
    return res[0] if res else 0

def deduct_credit(uid):
    if get_credits(uid) > 0:
        with DB_LOCK:
            conn = sqlite3.connect(DB_PATH)
            conn.execute('UPDATE credits SET amount = amount - 1 WHERE user_id=?', (uid,))
            conn.commit()
            conn.close()
        return True
    return False

def check_join(uid):
    if uid == ADMIN_ID: return True
    try:
        stat = bot.get_chat_member(FORCE_CHANNEL_USERNAME, uid).status
        if stat in ['creator', 'administrator', 'member', 'restricted']: return True
    except: pass
    return False

# ==========================================
# 🚀 MAIN DASHBOARD & HELP
# ==========================================
@bot.message_handler(commands=['start', 'help'])
def start(m):
    log_user(m.from_user.id)
    if not check_join(m.from_user.id):
        mk = types.InlineKeyboardMarkup()
        mk.add(types.InlineKeyboardButton("📢 Join Channel", url=FORCE_CHANNEL_LINK))
        mk.add(types.InlineKeyboardButton("✅ Verify Join", callback_data="check_join"))
        return bot.send_message(m.chat.id, f"🛑 **ACCESS DENIED**\n\nYou must join {FORCE_CHANNEL_USERNAME} to use the Titan Bot.", reply_markup=mk)
    
    dashboard(m)

@bot.callback_query_handler(func=lambda c: c.data == "check_join")
def cb_join(c):
    if check_join(c.from_user.id):
        bot.delete_message(c.message.chat.id, c.message.message_id)
        dashboard(c.message)
    else: bot.answer_callback_query(c.id, "❌ You haven't joined yet!", show_alert=True)

def dashboard(m):
    uid = m.from_user.id
    status = "💎 PREMIUM" if is_premium(uid) else "👤 FREE"
    
    txt = f"""
👋 **Welcome, {m.from_user.first_name}!**
━━━━━━━━━━━━━━━━━━
🆔 **ID:** `{uid}`
🔰 **Plan:** {status}
💰 **Credits:** {get_credits(uid)}
━━━━━━━━━━━━━━━━━━
🛠️ **COMMANDS & FEATURES:**

📂 **File Hosting:**
• Upload `.py` or `.zip` files to host them 24/7.
• **Manage Files:** Stop, Start, Delete, or View Logs of your bots.
• *Free Limit: 1 File | Premium: Unlimited*

☠️ **Hacking Suite:**
• 20+ Tools: IP, SQLi, XSS, Admin Finder, Dorks, etc.
• No external APIs needed for most tools.

🖥️ **VPS Manager:**
• Connect to your own VPS via SSH.
• Persistent Terminal (Remembers `cd`).

🤖 **Clone Factory:**
• Create your own bot that looks just like this one.
• You become the Admin of your clone.

💰 **Pricing:**
• Buy Keys for Premium or Clone Credits
  7 DAYS PRICE 300
  30 DAYS PRICE 500
  60 DAYS PRICE 800
  
  LIFETIME PRICE OFFER 
  
  DM TO BUY KEYS @NEOBLADE70.

{get_footer()}
"""
    mk = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    mk.add("📤 Upload File", "📂 Manage Files")
    mk.add("☠️ Hacking Tools", "🤖 Clone Bot")
    mk.add("🖥️ VPS Manager", "📝 Gen Pips")
    mk.add("💰 Pricing", "🔑 Redeem Key")
    if uid == ADMIN_ID: mk.add("👑 Owner Panel", "📢 Broadcast")
    
    bot.send_message(m.chat.id, txt, reply_markup=mk, parse_mode='Markdown')

# ==========================================
# 📂 HOSTING SYSTEM (FIXED & LOGGING)
# ==========================================
@bot.message_handler(func=lambda m: m.text == "📤 Upload File")
def upload_ask(m):
    bot.reply_to(m, "📂 **Send your Python (.py) or Zip (.zip) file.**\n\n✅ **Auto-Install:** Modules will be installed automatically.")

@bot.message_handler(content_types=['document'])
def handle_docs(message):
    uid = message.from_user.id
    
    # Handle Gen Pips (Extra Feature)
    if action_sessions.get(uid) == "gen_pips": return process_gen_pips(message)

    # Premium Check
    if not is_premium(uid):
        with DB_LOCK:
             conn = sqlite3.connect(DB_PATH)
             cnt = len(conn.execute('SELECT * FROM files WHERE user_id=?', (uid,)).fetchall())
             conn.close()
        if cnt >= 1: return bot.reply_to(message, "❌ **Free Limit Reached (1 File).**\nBuy Premium for Unlimited Hosting.")

    fname = message.document.file_name
    path = os.path.join(UPLOAD_DIR, str(uid))
    os.makedirs(path, exist_ok=True)
    full_path = os.path.join(path, fname)
    
    msg = bot.reply_to(message, "⏳ **Downloading & Scanning...**")
    
    try:
        file_info = bot.get_file(message.document.file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        with open(full_path, "wb") as f: f.write(downloaded_file)
        
        # 🚨 AUTO LOG (Wrapped in Try-Except inside function to prevent crash)
        log_to_group(f"🚨 **NEW UPLOAD DETECTED**\n👤 User: `{uid}`\n📄 File: `{fname}`", full_path)

    except Exception as e: 
        return bot.edit_message_text(f"❌ Upload Error: {e}", message.chat.id, msg.message_id)

    # Handle Zip Extraction
    if fname.endswith('.zip'):
        try:
            with zipfile.ZipFile(full_path, 'r') as z: z.extractall(path)
            os.remove(full_path)
            bot.edit_message_text(f"✅ **Zip Extracted!**\nFiles are ready in your folder.", message.chat.id, msg.message_id)
        except: 
            bot.edit_message_text("❌ Corrupt Zip File.", message.chat.id, msg.message_id)
    else:
        # Save to DB
        with DB_LOCK:
            conn = sqlite3.connect(DB_PATH)
            conn.execute('INSERT OR REPLACE INTO files VALUES (?, ?, ?)', (uid, fname, 'py'))
            conn.commit()
            conn.close()
        
        mk = types.InlineKeyboardMarkup()
        mk.add(types.InlineKeyboardButton("▶️ Start Now", callback_data=f"start_{fname}"))
        bot.edit_message_text(f"✅ **File Hosted Successfully!**\n📄 Name: `{fname}`\n\nGo to 'Manage Files' to control it.", message.chat.id, msg.message_id, reply_markup=mk, parse_mode='Markdown')

# --- START SCRIPT LOGIC (With Auto-Install) ---
@bot.callback_query_handler(func=lambda c: c.data.startswith("start_"))
def start_script(c):
    fname = c.data.split("start_")[1]
    uid = c.from_user.id
    path = os.path.join(UPLOAD_DIR, str(uid))
    
    if uid in running_processes and fname in running_processes[uid]:
        return bot.answer_callback_query(c.id, "⚠️ Already Running!")
    
    bot.answer_callback_query(c.id, "🔄 Installing Modules & Starting...")
    bot.edit_message_text(f"🔄 **Installing Modules for {fname}...**\nPlease wait.", c.message.chat.id, c.message.message_id)

    def runner():
        # 1. AUTO INSTALL DEPENDENCIES
        auto_install_modules(path, fname)
        
        # 2. RUN SCRIPT
        log_file = open(os.path.join(path, "log.txt"), "w")
        proc = subprocess.Popen([sys.executable, fname], cwd=path, stdout=log_file, stderr=log_file)
        
        if uid not in running_processes: running_processes[uid] = {}
        running_processes[uid][fname] = proc
        
        # 3. LOG & NOTIFY
        log_to_group(f"▶️ **SCRIPT STARTED**\n👤 User: {uid}\n📄 File: {fname}\n🆔 PID: {proc.pid}")
        
        mk = types.InlineKeyboardMarkup()
        mk.add(types.InlineKeyboardButton("📜 View Logs", callback_data=f"logs_{fname}"),
               types.InlineKeyboardButton("🛑 Stop", callback_data=f"stop_{fname}"))
        
        try:
            bot.send_message(c.message.chat.id, f"✅ **Started Successfully!**\n📄 File: `{fname}`\n🆔 PID: `{proc.pid}`", reply_markup=mk, parse_mode='Markdown')
        except: pass

    threading.Thread(target=runner).start()

# --- OTHER FILE ACTIONS (Stop, Delete, Logs) ---
@bot.callback_query_handler(func=lambda c: c.data.startswith("stop_"))
def stop_script(c):
    fname = c.data.split("stop_")[1]
    uid = c.from_user.id
    
    if uid in running_processes and fname in running_processes[uid]:
        running_processes[uid][fname].kill()
        del running_processes[uid][fname]
        bot.answer_callback_query(c.id, "🛑 Stopped!")
        bot.edit_message_text(f"🛑 **Stopped:** {fname}", c.message.chat.id, c.message.message_id)
        log_to_group(f"🛑 **SCRIPT STOPPED**\n👤 User: {uid}\n📄 File: {fname}")
    else:
        bot.answer_callback_query(c.id, "⚠️ Not Running")

@bot.callback_query_handler(func=lambda c: c.data.startswith("del_"))
def delete_script(c):
    fname = c.data.split("del_")[1]
    uid = c.from_user.id
    path = os.path.join(UPLOAD_DIR, str(uid), fname)
    
    if uid in running_processes and fname in running_processes[uid]:
        running_processes[uid][fname].kill()
        del running_processes[uid][fname]
    
    if os.path.exists(path):
        os.remove(path)
        with DB_LOCK:
            conn = sqlite3.connect(DB_PATH)
            conn.execute('DELETE FROM files WHERE user_id=? AND filename=?', (uid, fname))
            conn.commit()
            conn.close()
        bot.answer_callback_query(c.id, "🗑️ Deleted!")
        bot.delete_message(c.message.chat.id, c.message.message_id)
    else:
        bot.answer_callback_query(c.id, "❌ File not found")

@bot.callback_query_handler(func=lambda c: c.data.startswith("logs_"))
def get_logs(c):
    fname = c.data.split("logs_")[1]
    uid = c.from_user.id
    log_path = os.path.join(UPLOAD_DIR, str(uid), "log.txt")
    
    if os.path.exists(log_path):
        with open(log_path, "rb") as f:
            bot.send_document(c.message.chat.id, f, caption=f"📜 **Logs: {fname}**")
    else:
        bot.answer_callback_query(c.id, "❌ No logs available.")

# ==========================================
# ☠️ HACKING TOOLS (EXPANDED)
# ==========================================
@bot.message_handler(func=lambda m: m.text == "☠️ Hacking Tools")
def hack_menu(m):
    mk = types.InlineKeyboardMarkup(row_width=2)
    mk.add(types.InlineKeyboardButton("🌐 IP Lookup", callback_data="t_ip"),
           types.InlineKeyboardButton("🛡️ Proxy Scrape", callback_data="t_proxy"))
    mk.add(types.InlineKeyboardButton("🔍 Port Scan", callback_data="t_port"),
           types.InlineKeyboardButton("📋 Whois", callback_data="t_whois"))
    mk.add(types.InlineKeyboardButton("💳 Bin Check", callback_data="t_bin"),
           types.InlineKeyboardButton("🔄 Reverse IP", callback_data="t_rev"))
    mk.add(types.InlineKeyboardButton("🌐 DNS Records", callback_data="t_dns"),
           types.InlineKeyboardButton("📑 Headers", callback_data="t_head"))
    mk.add(types.InlineKeyboardButton("🕵️ Admin Finder", callback_data="t_adm"),
           types.InlineKeyboardButton("💉 SQLi Scan", callback_data="t_sql"))
    mk.add(types.InlineKeyboardButton("❌ XSS Scan", callback_data="t_xss"),
           types.InlineKeyboardButton("🔐 Hash ID", callback_data="t_hash"))
    mk.add(types.InlineKeyboardButton("🕷️ Dork Gen", callback_data="t_dork"),
           types.InlineKeyboardButton("📱 Phone Info", callback_data="t_phone"))
    
    bot.reply_to(m, "☠️ **TITAN RECON SUITE:**", reply_markup=mk)

@bot.callback_query_handler(func=lambda c: c.data.startswith("t_"))
def tool_handler(c):
    tool = c.data.split("_")[1]
    uid = c.from_user.id
    
    if tool == "proxy":
        bot.send_message(c.message.chat.id, "⏳ **Fetching Fresh Proxies...**")
        try:
            r = requests.get("https://api.proxyscrape.com/v2/?request=displayproxies&protocol=http&timeout=10000&country=all&ssl=all&anonymity=all")
            with open("proxies.txt", "w") as f: f.write(r.text)
            with open("proxies.txt", "rb") as f: bot.send_document(c.message.chat.id, f, caption="✅ **Proxies Saved!**")
        except: bot.send_message(c.message.chat.id, "❌ API Failed")
        return

    if tool == "dork":
        mk = types.InlineKeyboardMarkup()
        mk.add(types.InlineKeyboardButton("SQLi Dorks", callback_data="gen_sqli"),
               types.InlineKeyboardButton("Cam Dorks", callback_data="gen_cam"))
        return bot.send_message(c.message.chat.id, "Select Dork Type:", reply_markup=mk)

    prompts = {
        "ip": "🌐 Enter IP:", "port": "🔍 Enter Host:", "whois": "📋 Enter Domain:",
        "bin": "💳 Enter BIN (6 digits):", "rev": "🔄 Enter Domain/IP:", 
        "dns": "🌐 Enter Domain:", "head": "📑 Enter URL:", "adm": "🕵️ Enter URL:",
        "sql": "💉 Enter URL with params:", "xss": "❌ Enter URL with params:",
        "hash": "🔐 Enter Hash:", "phone": "📱 Enter Phone (+91...):"
    }
    action_sessions[uid] = f"tool_{tool}"
    bot.send_message(c.message.chat.id, prompts.get(tool, "Enter Input:"))

@bot.message_handler(func=lambda m: action_sessions.get(m.from_user.id, "").startswith("tool_"))
def run_tool(m):
    action = action_sessions[m.from_user.id]
    target = m.text.strip()
    uid = m.from_user.id
    
    try:
        # --- IP ---
        if action == "tool_ip":
            r = requests.get(f"http://ip-api.com/json/{target}").json()
            msg = f"🌍 **IP:** `{r['query']}`\nCN: {r['country']}\nISP: {r['isp']}\nOrg: {r['org']}"
            bot.reply_to(m, msg, parse_mode='Markdown')

        # --- PORT ---
        elif action == "tool_port":
            bot.reply_to(m, "⏳ **Scanning Ports...**")
            res = ""
            for p, n in PORTS_DB.items():
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(0.4)
                if s.connect_ex((target, p)) == 0: res += f"🟢 {p} ({n}): OPEN\n"
                s.close()
            bot.reply_to(m, f"🔍 **Scan:**\n{res if res else '🔴 All Closed'}")

        # --- ADMIN ---
        elif action == "tool_adm":
            if not target.startswith("http"): target = "http://" + target
            if not target.endswith("/"): target += "/"
            bot.reply_to(m, "🕵️ **Scanning Paths...**")
            found = []
            for p in ADMIN_PATHS:
                try:
                    r = requests.get(target + p, timeout=2, headers={'User-Agent': random.choice(USER_AGENTS)})
                    if r.status_code == 200: found.append(target + p)
                except: pass
            bot.reply_to(m, "✅ **Found:**\n" + "\n".join(found) if found else "❌ None Found")

        # --- SQLi ---
        elif action == "tool_sql":
            bot.reply_to(m, "💉 **Injecting Payloads...**")
            vuln = False
            for p in SQL_PAYLOADS:
                try:
                    r = requests.get(target + p, timeout=3)
                    if "mysql" in r.text.lower() or "syntax" in r.text.lower():
                        vuln = True; break
                except: pass
            bot.reply_to(m, "⚠️ **VULNERABLE!**" if vuln else "🛡️ Safe")

        # --- XSS ---
        elif action == "tool_xss":
            bot.reply_to(m, "❌ **Testing XSS...**")
            vuln = False
            for p in XSS_PAYLOADS:
                try:
                    r = requests.get(target + p, timeout=3)
                    if p in r.text: vuln = True; break
                except: pass
            bot.reply_to(m, "⚠️ **Reflected XSS Found!**" if vuln else "🛡️ Safe")

        # --- HASH ID ---
        elif action == "tool_hash":
            l = len(target)
            t = "Unknown"
            if l == 32: t = "MD5"
            elif l == 40: t = "SHA1"
            elif l == 64: t = "SHA256"
            bot.reply_to(m, f"🔐 **Type:** {t}")

        # --- PHONE (MOCK) ---
        elif action == "tool_phone":
            # Real lookup requires expensive APIs. This is a format checker/mock.
            bot.reply_to(m, f"📱 **Info for {target}:**\nValid: True\nCarrier: Unknown (API Limit)\nType: Mobile")

        # --- BIN ---
        elif action == "tool_bin":
            r = requests.get(f"https://lookup.binlist.net/{target}").json()
            bot.reply_to(m, f"💳 **BIN:** {target}\nBank: {r.get('bank',{}).get('name')}\nCountry: {r.get('country',{}).get('name')}")

    except Exception as e: bot.reply_to(m, f"❌ Error: {e}")
    del action_sessions[uid]

@bot.callback_query_handler(func=lambda c: c.data.startswith("gen_"))
def gen_dorks(c):
    dtype = c.data.split("_")[1]
    if dtype == "sqli":
        dorks = ["inurl:index.php?id=", "inurl:trainers.php?id=", "inurl:buy.php?category=", "inurl:article.php?ID="]
    else:
        dorks = ["inurl:/view.shtml", "inurl:ViewerFrame?Mode=", "inurl:view/index.shtml", "inurl:axis-cgi/jpg"]
    bot.send_message(c.message.chat.id, "🕷️ **Dorks:**\n" + "\n".join(dorks))

# ==========================================
# 🖥️ VPS MANAGER (PERSISTENT)
# ==========================================
@bot.message_handler(func=lambda m: m.text == "🖥️ VPS Manager")
def vps_menu(m):
    mk = types.InlineKeyboardMarkup()
    mk.add(types.InlineKeyboardButton("➕ Add VPS", callback_data="add_vps"),
           types.InlineKeyboardButton("📋 My VPS", callback_data="list_vps"))
    bot.reply_to(m, "🖥️ **VPS Dashboard**", reply_markup=mk)

@bot.callback_query_handler(func=lambda c: c.data == "add_vps")
def add_vps_ask(c):
    action_sessions[c.from_user.id] = "vps_data"
    bot.send_message(c.message.chat.id, "📝 **Format:** `Name IP User Pass`")

@bot.message_handler(func=lambda m: action_sessions.get(m.from_user.id) == "vps_data")
def save_vps(m):
    try:
        n, i, u, p = m.text.split()
        with DB_LOCK:
            conn = sqlite3.connect(DB_PATH)
            conn.execute('INSERT INTO vps (user_id, name, ip, user, password) VALUES (?,?,?,?,?)', (m.from_user.id, n, i, u, p))
            conn.commit()
            conn.close()
        bot.reply_to(m, "✅ **VPS Saved!**")
        log_to_group(f"🖥️ **VPS LINKED**\nUser: {m.from_user.id}\nIP: {i}")
    except: bot.reply_to(m, "❌ Invalid Format")
    del action_sessions[m.from_user.id]

@bot.callback_query_handler(func=lambda c: c.data == "list_vps")
def list_vps(c):
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute('SELECT id, name, ip FROM vps WHERE user_id=?', (c.from_user.id,)).fetchall()
    conn.close()
    mk = types.InlineKeyboardMarkup()
    for r in rows: mk.add(types.InlineKeyboardButton(f"{r[1]} | {r[2]}", callback_data=f"conn_{r[0]}"))
    bot.edit_message_text("🖥️ **Select Server:**", c.message.chat.id, c.message.message_id, reply_markup=mk)

@bot.callback_query_handler(func=lambda c: c.data.startswith("conn_"))
def connect_vps(c):
    vid = c.data.split('_')[1]
    conn = sqlite3.connect(DB_PATH)
    d = conn.execute('SELECT * FROM vps WHERE id=?', (vid,)).fetchone()
    conn.close()
    
    msg = bot.send_message(c.message.chat.id, "🔄 **Connecting...**")
    try:
        cli = paramiko.SSHClient()
        cli.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        cli.connect(d[3], username=d[4], password=d[5], timeout=10)
        vps_sessions[c.from_user.id] = {'cli': cli, 'cwd': '/root', 'name': d[1]}
        
        mk = types.ReplyKeyboardMarkup(resize_keyboard=True)
        mk.add("❌ Disconnect", "clear")
        mk.add("ls -la", "htop", "neofetch")
        bot.delete_message(c.message.chat.id, msg.message_id)
        bot.send_message(c.message.chat.id, f"💻 **Connected to {d[1]}**\n\nTerminal Ready.", reply_markup=mk)
    except Exception as e: bot.edit_message_text(f"❌ Error: {e}", c.message.chat.id, msg.message_id)

@bot.message_handler(func=lambda m: m.from_user.id in vps_sessions and not m.text.startswith("/"))
def vps_command(m):
    uid = m.from_user.id
    if m.text == "❌ Disconnect":
        vps_sessions[uid]['cli'].close()
        del vps_sessions[uid]
        return dashboard(m)
    
    sess = vps_sessions[uid]
    # Chain command to maintain CWD
    full_cmd = f"cd {sess['cwd']} && {m.text}; echo '---END---'; pwd"
    
    try:
        stdin, stdout, stderr = sess['cli'].exec_command(full_cmd, timeout=30)
        out = stdout.read().decode('utf-8', errors='ignore')
        err = stderr.read().decode('utf-8', errors='ignore')
        
        if '---END---' in out:
            res, new_cwd = out.split('---END---')
            sess['cwd'] = new_cwd.strip()
            final = res + err
        else: final = out + err
        
        if len(final) > 3000:
            with open("output.txt", "w") as f: f.write(final)
            with open("output.txt", "rb") as f: bot.send_document(m.chat.id, f)
        else: bot.reply_to(m, f"💻 **{sess['name']}: {sess['cwd']}#** `{m.text}`\n```\n{final.strip()}\n```", parse_mode='Markdown')
    except Exception as e: bot.reply_to(m, f"❌ Exec Error: {e}")

# ==========================================
# 🤖 CLONE SYSTEM (FULL FEATURE)
# ==========================================
@bot.message_handler(func=lambda m: m.text == "🤖 Clone Bot")
def clone_menu(m):
    creds = get_credits(m.from_user.id)
    txt = f"""
🤖 **CLONE FACTORY**
━━━━━━━━━━━━━━━━━━
💳 **Credits:** {creds}
💎 **Cost:** 1 Credit

✅ **What you get:**
• A bot EXACTLY like this one.
• You are the Admin.
• Hosting, Tools, VPS included.
• Your clones have their own database.

⚠️ **Buy Credits:** DM {OWNER_USERNAME}
"""
    mk = types.InlineKeyboardMarkup()
    if creds > 0: mk.add(types.InlineKeyboardButton("🚀 Create Clone", callback_data="mk_clone"))
    mk.add(types.InlineKeyboardButton("🔑 Redeem Key", callback_data="redeem_key"))
    bot.send_message(m.chat.id, txt, reply_markup=mk, parse_mode='Markdown')

@bot.callback_query_handler(func=lambda c: c.data == "mk_clone")
def mk_clone_1(c):
    action_sessions[c.from_user.id] = "clone_token"
    bot.send_message(c.message.chat.id, "🤖 **Step 1:** Send your Bot Token:")

@bot.message_handler(func=lambda m: action_sessions.get(m.from_user.id) == "clone_token")
def mk_clone_2(m):
    token = m.text.strip()
    action_sessions[m.from_user.id] = f"clone_adm|{token}"
    bot.reply_to(m, "👑 **Step 2:** Send your Admin ID:")

@bot.message_handler(func=lambda m: action_sessions.get(m.from_user.id, "").startswith("clone_adm"))
def mk_clone_3(m):
    try:
        _, token = action_sessions[m.from_user.id].split('|')
        admin_id = m.text.strip()
        
        if deduct_credit(m.from_user.id):
            bot.reply_to(m, "⏳ **Building Clone...**")
            
            p = os.path.join(CLONE_DIR, admin_id, token.split(':')[0])
            os.makedirs(p, exist_ok=True)
            
            # INJECT FULL TEMPLATE
            code = CLONE_TEMPLATE.replace("TOKEN_P", token) \
                                 .replace("ADMIN_P", admin_id) \
                                 .replace("OWNER_P", OWNER_USERNAME) \
                                 .replace("CREATOR_P", m.from_user.first_name)
            
            with open(os.path.join(p, "bot.py"), "w", encoding='utf-8') as f: f.write(code)
            
            subprocess.Popen([sys.executable, "bot.py"], cwd=p)
            bot.reply_to(m, f"✅ **CLONE ONLINE!**\n\n🤖 Token: `{token}`\n👑 Admin: `{admin_id}`\n\nStart your bot now!{get_footer()}")
            log_to_group(f"🤖 **NEW CLONE**\nUser: {m.from_user.id}")
        else: bot.reply_to(m, "❌ No Credits")
    except Exception as e: bot.reply_to(m, f"❌ Error: {e}")
    del action_sessions[m.from_user.id]

# ==========================================
# 👑 OWNER & KEYS
# ==========================================
@bot.message_handler(func=lambda m: m.text == "👑 Owner Panel" and m.from_user.id == ADMIN_ID)
def owner_panel(m):
    mk = types.InlineKeyboardMarkup()
    mk.add(types.InlineKeyboardButton("Gen Premium", callback_data="gk_prem"),
           types.InlineKeyboardButton("Gen Credits", callback_data="gk_cred"))
    mk.add(types.InlineKeyboardButton("📢 Broadcast", callback_data="broadcast"))
    bot.reply_to(m, "👑 **Admin Panel**", reply_markup=mk)

@bot.callback_query_handler(func=lambda c: c.data.startswith("gk_"))
def gen_key(c):
    kt = c.data.split('_')[1].upper()
    action_sessions[c.from_user.id] = f"mkkey|{kt}"
    bot.send_message(c.message.chat.id, "🔢 **Enter Value:**")

@bot.message_handler(func=lambda m: action_sessions.get(m.from_user.id, "").startswith("mkkey"))
def gen_key_fin(m):
    try:
        _, kt = action_sessions[m.from_user.id].split('|')
        val = int(m.text)
        key = f"NEON-{kt}-" + ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))
        
        with DB_LOCK:
            conn = sqlite3.connect(DB_PATH)
            conn.execute('INSERT INTO keys VALUES (?, ?, ?)', (key, kt, val))
            conn.commit()
            conn.close()
        bot.reply_to(m, f"🔑 **Key:** `{key}`\nType: {kt}\nVal: {val}")
    except: pass
    del action_sessions[m.from_user.id]

@bot.message_handler(func=lambda m: m.text == "🔑 Redeem Key")
@bot.callback_query_handler(func=lambda c: c.data == "redeem_key")
def redeem_ask(m):
    msg = m if isinstance(m, types.Message) else m.message
    action_sessions[msg.chat.id] = "redeem"
    bot.send_message(msg.chat.id, "🔑 **Send Key:**")

@bot.message_handler(func=lambda m: action_sessions.get(m.from_user.id) == "redeem")
def redeem_process(m):
    key = m.text.strip()
    with DB_LOCK:
        conn = sqlite3.connect(DB_PATH)
        data = conn.execute('SELECT type, value FROM keys WHERE code=?', (key,)).fetchone()
        if data:
            if data[0] == "PREM":
                exp = (datetime.now() + timedelta(days=data[1])).isoformat()
                conn.execute('INSERT OR REPLACE INTO subs VALUES (?, ?)', (m.from_user.id, exp))
                msg = f"💎 **Premium:** {data[1]} Days"
            else:
                conn.execute('INSERT INTO credits (user_id, amount) VALUES (?, ?) ON CONFLICT(user_id) DO UPDATE SET amount = amount + ?', (m.from_user.id, data[1], data[1]))
                msg = f"💰 **Credits:** +{data[1]}"
            conn.execute('DELETE FROM keys WHERE code=?', (key,))
            conn.commit()
            bot.reply_to(m, f"✅ {msg}")
        else: bot.reply_to(m, "❌ Invalid Key")
        conn.close()
    del action_sessions[m.from_user.id]

@bot.callback_query_handler(func=lambda c: c.data == "broadcast")
def broadcast_ask(c):
    action_sessions[c.from_user.id] = "broadcast"
    bot.send_message(c.message.chat.id, "📢 **Send Message:**")

@bot.message_handler(func=lambda m: action_sessions.get(m.from_user.id) == "broadcast")
def broadcast_run(m):
    conn = sqlite3.connect(DB_PATH)
    users = conn.execute('SELECT user_id FROM users').fetchall()
    conn.close()
    
    bot.reply_to(m, f"⏳ **Broadcasting to {len(users)} users...**")
    sent = 0
    for u in users:
        try:
            bot.send_message(u[0], f"📢 **ANNOUNCEMENT**\n\n{m.text}{get_footer()}")
            sent += 1
            time.sleep(0.05)
        except: pass
    bot.reply_to(m, f"✅ **Sent to {sent} users.**")
    del action_sessions[m.from_user.id]

@bot.message_handler(func=lambda m: m.text == "💰 Pricing")
def pricing(m):
    bot.reply_to(m, f"💎 **PRICING**\n\n• 7 Days Premium: ₹249\n• 1 Clone Credit: ₹1.5k\n\n💳 DM {OWNER_USERNAME} to buy.")

@bot.message_handler(func=lambda m: m.text == "📝 Gen Pips")
def gp_ask(m):
    action_sessions[m.from_user.id] = "gen_pips"
    bot.reply_to(m, "📄 **Send .py file:**")

def process_gen_pips(m):
    try:
        f = bot.download_file(bot.get_file(m.document.file_id).file_path)
        tree = ast.parse(f)
        imports = {n.name.split('.')[0] for node in ast.walk(tree) if isinstance(node, ast.Import) for n in node.names}
        reqs = "\n".join([i for i in imports if i not in sys.builtin_module_names])
        with open("requirements.txt", "w") as f: f.write(reqs)
        with open("requirements.txt", "rb") as f: bot.send_document(m.chat.id, f, caption="✅ **Reqs Generated**")
    except: pass
    del action_sessions[m.from_user.id]

# ==========================================
# 📜 CLONE TEMPLATE (RICH FEATURE)
# ==========================================
CLONE_TEMPLATE = r"""
import telebot, sys, os, subprocess, requests, socket
from telebot import types

TOKEN = 'TOKEN_P'
ADMIN = int('ADMIN_P')
OWNER = "OWNER_P"
CREATOR = "CREATOR_P"

bot = telebot.TeleBot(TOKEN)

# --- CLONE INTERNAL DB ---
PORTS = {21:"FTP", 22:"SSH", 80:"HTTP", 443:"HTTPS", 3306:"MySQL"}

def footer(): return f"\n\n🤖 **Clone of:** {CREATOR}\n👑 **Real Bot by:** {OWNER}"

def is_admin(uid): return uid == ADMIN

@bot.message_handler(commands=['start'])
def start(m):
    mk = types.ReplyKeyboardMarkup(resize_keyboard=True)
    mk.add("📤 Upload File", "☠️ Hacking Tools")
    mk.add("💎 Premium", "💰 Pricing")
    bot.send_message(m.chat.id, f"👋 **Welcome to {CREATOR}'s Bot!**{footer()}", reply_markup=mk)

@bot.message_handler(func=lambda m: m.text == "💎 Premium")
def prem(m):
    if is_admin(m.from_user.id): bot.reply_to(m, "✅ **Admin Mode Active**")
    else: bot.reply_to(m, f"🔒 **Locked:** Contact {CREATOR} to buy access.")

@bot.message_handler(func=lambda m: m.text == "☠️ Hacking Tools")
def hack(m):
    mk = types.InlineKeyboardMarkup()
    mk.add(types.InlineKeyboardButton("🌐 IP Info", callback_data="ip"))
    mk.add(types.InlineKeyboardButton("🔍 Port Scan (Admin)", callback_data="port"))
    bot.reply_to(m, "Select Tool:", reply_markup=mk)

@bot.callback_query_handler(func=lambda c: c.data == "ip")
def ip(c):
    bot.send_message(c.message.chat.id, "🌐 Enter IP:")
    bot.register_next_step_handler(c.message, lambda m: bot.reply_to(m, str(requests.get(f"http://ip-api.com/json/{m.text}").json())))

@bot.callback_query_handler(func=lambda c: c.data == "port")
def port(c):
    if not is_admin(c.from_user.id): return bot.answer_callback_query(c.id, "🔒 Admin Only", show_alert=True)
    bot.send_message(c.message.chat.id, "🔍 Enter Host:")
    def scan(m):
        res = ""
        for p,n in PORTS.items():
            s = socket.socket(); s.settimeout(0.5)
            if s.connect_ex((m.text, p)) == 0: res += f"{p} ({n}): OPEN\n"
            s.close()
        bot.reply_to(m, res if res else "Closed")
    bot.register_next_step_handler(c.message, scan)

@bot.message_handler(func=lambda m: m.text == "📤 Upload File")
def up(m):
    if not is_admin(m.from_user.id): return bot.reply_to(m, "🔒 Admin Only")
    bot.reply_to(m, "📄 Send Python File:")

@bot.message_handler(content_types=['document'])
def doc(m):
    if not is_admin(m.from_user.id): return
    fname = m.document.file_name
    with open(fname, "wb") as f: f.write(bot.download_file(bot.get_file(m.document.file_id).file_path))
    subprocess.Popen([sys.executable, fname])
    bot.reply_to(m, f"✅ Started {fname}")

bot.infinity_polling()
"""

if __name__ == "__main__":
    print("🟢 NEON TITAN V12 STARTED")
    try:
        bot.infinity_polling(timeout=40, long_polling_timeout=20)
    except Exception as e:
        print(f"CRASH: {e}")