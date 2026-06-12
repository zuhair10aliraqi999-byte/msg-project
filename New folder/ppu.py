# ========== anonymous_msg_bot.py ==========
import os
import sqlite3
import hashlib
import secrets
from datetime import datetime
from flask import Flask, request, render_template_string, jsonify
import telebot
from threading import Thread

# ---------- الإعدادات ----------
BOT_TOKEN = '8526888185:AAEGkDwa_GSP2taVnrBRghJBxmxvtlJKKUU'
CHANNEL_USERNAME = 'qlq_II'
ADMIN_ID = '6974569395'

# ---------- تهيئة البوت ----------
bot = telebot.TeleBot(BOT_TOKEN)
app = Flask(__name__)

# ---------- قاعدة البيانات ----------
def init_db():
    conn = sqlite3.connect('messages.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS recipients
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT NOT NULL,
                  unique_code TEXT UNIQUE NOT NULL)''')
    c.execute('''CREATE TABLE IF NOT EXISTS messages
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  recipient_code TEXT NOT NULL,
                  message TEXT NOT NULL,
                  timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                  message_hash TEXT,
                  FOREIGN KEY (recipient_code) REFERENCES recipients(unique_code))''')
    # الأسماء الجديدة
    default_names = ['حسن', 'يوليو', 'برق', 'سياو', 'ايفن', 'مايو', 'استيفان', 'ماريو', 'سيجو', 'حسن البصراوي', 'مصطفى', 'سكنل', 'اكازا', 'عبود', 'عراقي', 'قاسم', 'اورهارا', 'حيدر', 'ريف', 'يوسف', 'توبو', 'امير', 'احمد']
    for name in default_names:
        try:
            code = hashlib.md5(name.encode() + secrets.token_hex(4).encode()).hexdigest()[:8]
            c.execute("INSERT INTO recipients (name, unique_code) VALUES (?, ?)", (name, code))
        except:
            pass
    conn.commit()
    conn.close()

init_db()

# ---------- صفحة الويب الرئيسية ----------
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html dir="rtl" lang="ar">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>رسائل مجهولة - أرسل بسرية تامة</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700&display=swap');
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Cairo', sans-serif;
            background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            color: #fff;
        }
        .container {
            background: rgba(255,255,255,0.05);
            backdrop-filter: blur(15px);
            border-radius: 25px;
            padding: 35px;
            width: 90%;
            max-width: 800px;
            box-shadow: 0 15px 40px rgba(0,0,0,0.4);
            border: 1px solid rgba(255,255,255,0.1);
        }
        h1 {
            text-align: center;
            margin-bottom: 10px;
            font-size: 2.2em;
            background: linear-gradient(to right, #f7971e, #ffd200);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .subtitle {
            text-align: center;
            margin-bottom: 30px;
            color: #aaa;
            font-size: 0.95em;
        }
        .shield-icon { font-size: 3em; text-align: center; margin-bottom: 10px; }
        .main-content {
            display: flex;
            gap: 25px;
            flex-wrap: wrap;
        }
        .select-area {
            flex: 0 0 220px;
        }
        .write-area {
            flex: 1;
            min-width: 280px;
        }
        label {
            display: block;
            margin-bottom: 8px;
            font-weight: 600;
            color: #ffd200;
        }
        select {
            width: 100%;
            padding: 14px;
            border-radius: 12px;
            border: 2px solid rgba(255,210,0,0.3);
            background: rgba(0,0,0,0.3);
            color: #fff;
            font-family: 'Cairo', sans-serif;
            font-size: 1em;
            cursor: pointer;
            transition: 0.3s;
        }
        select:focus { outline: none; border-color: #f7971e; }
        textarea {
            width: 100%;
            height: 200px;
            padding: 15px;
            border-radius: 12px;
            border: 2px solid rgba(255,210,0,0.3);
            background: rgba(0,0,0,0.3);
            color: #fff;
            font-family: 'Cairo', sans-serif;
            font-size: 1em;
            resize: vertical;
            transition: 0.3s;
        }
        textarea:focus { outline: none; border-color: #f7971e; }
        .char-count {
            text-align: left;
            color: #aaa;
            font-size: 0.8em;
            margin-top: 5px;
        }
        button {
            width: 100%;
            padding: 15px;
            margin-top: 20px;
            border: none;
            border-radius: 12px;
            background: linear-gradient(135deg, #f7971e, #ffd200);
            color: #1a1a2e;
            font-family: 'Cairo', sans-serif;
            font-size: 1.2em;
            font-weight: 700;
            cursor: pointer;
            transition: 0.3s;
            letter-spacing: 1px;
        }
        button:hover { transform: translateY(-2px); box-shadow: 0 8px 25px rgba(247,151,30,0.4); }
        .privacy-note {
            text-align: center;
            margin-top: 20px;
            font-size: 0.85em;
            color: #666;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
        }
        .success-msg {
            background: rgba(46,213,115,0.2);
            border: 1px solid #2ed573;
            padding: 15px;
            border-radius: 12px;
            text-align: center;
            margin-top: 20px;
            display: none;
            color: #2ed573;
        }
        .error-msg {
            background: rgba(255,71,87,0.2);
            border: 1px solid #ff4757;
            color: #ff4757;
            padding: 15px;
            border-radius: 12px;
            text-align: center;
            margin-top: 20px;
            display: none;
        }
        @media (max-width: 650px) {
            .main-content { flex-direction: column; }
            .select-area { flex: 1; }
            .container { padding: 20px; }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="shield-icon">🛡️</div>
        <h1>رسائل مجهولة</h1>
        <p class="subtitle">أرسل رسالتك بسرية تامة · لا نعرف من أرسلها</p>
        
        <div class="main-content">
            <div class="select-area">
                <label>👤 اختر المرسل إليه:</label>
                <select id="recipient">
                    {% for r in recipients %}
                    <option value="{{ r.code }}">{{ r.name }}</option>
                    {% endfor %}
                </select>
            </div>
            <div class="write-area">
                <label>✍️ اكتب رسالتك (حتى 5000 حرف):</label>
                <textarea id="message" maxlength="5000" placeholder="اكتب رسالتك هنا... كل شي يظل مجهول 🔒"></textarea>
                <div class="char-count"><span id="counter">0</span>/5000</div>
            </div>
        </div>
        
        <button onclick="sendMessage()">🚀 أرسل الرسالة</button>
        <div class="success-msg" id="successMsg">✅ تم إرسال رسالتك بنجاح!</div>
        <div class="error-msg" id="errorMsg"></div>
        <p class="privacy-note">🔒 لا يتم تسجيل أي بيانات مرسل · رسالتك مشفرة ومجهولة بالكامل</p>
    </div>

    <script>
        const textarea = document.getElementById('message');
        const counter = document.getElementById('counter');
        textarea.addEventListener('input', () => counter.textContent = textarea.value.length);

        function sendMessage() {
            const recipient = document.getElementById('recipient').value;
            const message = document.getElementById('message').value.trim();
            
            document.getElementById('successMsg').style.display = 'none';
            document.getElementById('errorMsg').style.display = 'none';
            
            if (!message) {
                document.getElementById('errorMsg').textContent = '⚠️ اكتب رسالة قبل الإرسال';
                document.getElementById('errorMsg').style.display = 'block';
                return;
            }
            
            fetch('/send', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ recipient: recipient, message: message })
            })
            .then(r => r.json())
            .then(data => {
                if (data.success) {
                    document.getElementById('message').value = '';
                    counter.textContent = '0';
                    document.getElementById('successMsg').style.display = 'block';
                    setTimeout(() => document.getElementById('successMsg').style.display = 'none', 4000);
                } else {
                    document.getElementById('errorMsg').textContent = '❌ ' + data.error;
                    document.getElementById('errorMsg').style.display = 'block';
                }
            });
        }
    </script>
</body>
</html>
'''

# ---------- الصفحة الرئيسية ----------
@app.route('/')
def index():
    conn = sqlite3.connect('messages.db')
    c = conn.cursor()
    c.execute("SELECT name, unique_code FROM recipients ORDER BY name")
    recipients = [{'name': row[0], 'code': row[1]} for row in c.fetchall()]
    conn.close()
    return render_template_string(HTML_TEMPLATE, recipients=recipients)

# ---------- إرسال الرسالة ----------
@app.route('/send', methods=['POST'])
def send_message():
    data = request.json
    recipient_code = data.get('recipient', '').strip()
    message = data.get('message', '').strip()
    
    if not message or len(message) > 5000:
        return jsonify({'success': False, 'error': 'الرسالة فارغة أو تتجاوز 5000 حرف'})
    
    conn = sqlite3.connect('messages.db')
    c = conn.cursor()
    
    c.execute("SELECT name FROM recipients WHERE unique_code = ?", (recipient_code,))
    recipient = c.fetchone()
    if not recipient:
        conn.close()
        return jsonify({'success': False, 'error': 'الشخص غير موجود'})
    
    msg_hash = hashlib.sha256(message.encode()).hexdigest()[:16]
    
    c.execute("INSERT INTO messages (recipient_code, message, message_hash) VALUES (?, ?, ?)",
              (recipient_code, message, msg_hash))
    conn.commit()
    conn.close()
    
    try:
        bot.send_message(
            '@' + CHANNEL_USERNAME,
            f"📨 رسالة جديدة\n\n"
            f"👤 إلى: {recipient[0]}\n"
            f"🕐 الوقت: {datetime.now().strftime('%Y-%m-%d %I:%M %p')}\n"
            f"🔐 رمز التحقق: {msg_hash}\n\n"
            f"💬 الرسالة:\n{message}\n\n"
            f"✨ مرسلة من موقع الرسائل المجهولة"
        )
        print(f"✅ تم الإرسال إلى القناة: {CHANNEL_USERNAME}")
    except Exception as e:
        print(f"❌ خطأ في الإرسال للتلغرام: {e}")
    
    return jsonify({'success': True})

# ---------- أوامر البوت ----------
@bot.message_handler(commands=['start'])
def start(msg):
    if str(msg.chat.id) == ADMIN_ID:
        bot.reply_to(msg, "👋 أهلاً مدير النظام\n"
                     "/add_name [الاسم] - إضافة شخص جديد\n"
                     "/list_names - عرض كل الأشخاص\n"
                     "/remove_name [الكود] - حذف شخص")
    else:
        bot.reply_to(msg, "👋 هذا البوت لإدارة نظام الرسائل المجهولة")

@bot.message_handler(commands=['add_name'])
def add_name(msg):
    if str(msg.chat.id) != ADMIN_ID: return
    name = msg.text.replace('/add_name', '').strip()
    if not name:
        bot.reply_to(msg, "⚠️ استخدم: /add_name الاسم")
        return
    code = hashlib.md5(name.encode() + secrets.token_hex(4).encode()).hexdigest()[:8]
    conn = sqlite3.connect('messages.db')
    c = conn.cursor()
    try:
        c.execute("INSERT INTO recipients (name, unique_code) VALUES (?, ?)", (name, code))
        conn.commit()
        bot.reply_to(msg, f"✅ تمت إضافة: {name}\n🔑 الكود: {code}")
    except:
        bot.reply_to(msg, "⚠️ الاسم موجود مسبقاً")
    conn.close()

@bot.message_handler(commands=['list_names'])
def list_names(msg):
    if str(msg.chat.id) != ADMIN_ID: return
    conn = sqlite3.connect('messages.db')
    c = conn.cursor()
    c.execute("SELECT name, unique_code FROM recipients")
    names = c.fetchall()
    conn.close()
    text = "📋 قائمة الأسماء:\n\n"
    for n in names:
        text += f"👤 {n[0]} — {n[1]}\n"
    bot.reply_to(msg, text)

@bot.message_handler(commands=['remove_name'])
def remove_name(msg):
    if str(msg.chat.id) != ADMIN_ID: return
    code = msg.text.replace('/remove_name', '').strip()
    conn = sqlite3.connect('messages.db')
    c = conn.cursor()
    c.execute("DELETE FROM recipients WHERE unique_code = ?", (code,))
    conn.commit()
    if c.rowcount > 0:
        bot.reply_to(msg, "✅ تم حذف الشخص")
    else:
        bot.reply_to(msg, "⚠️ الكود غير موجود")
    conn.close()

# ---------- تشغيل ----------
def run_bot():
    print("🤖 البوت يشتغل...")
    bot.polling(none_stop=True)

if __name__ == '__main__':
    Thread(target=run_bot).start()
    print("🌐 الموقع يشتغل على: http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=False)