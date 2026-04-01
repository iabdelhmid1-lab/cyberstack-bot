
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes, MessageHandler, filters
import random
import string
import requests
import time

# =========================
# ⚙️ الإعدادات (حط بياناتك هنا)
# =========================

BOT_TOKEN = "8740578724:AAHZN0T6njJIYyrYTWcRHEvwD4EdtLdPU5Y"   # 👈 توكن البوت
ADMIN_ID = 6426666468                  # 👈 اكتب ID بتاعك هنا
VT_API_KEY = "f1a1fcbe3c161ec6f294fe80aa3e2b6ca15babc877349615382613406e7650f6"  # 👈 API بتاع فحص اللينكات

# =========================
# 🔐 توليد باسورد
# =========================

def generate_password():
    chars = string.ascii_letters + string.digits + "!@#$%^&*"
    return ''.join(random.choice(chars) for _ in range(12))

def password_strength(p):
    if len(p) >= 12:
        return "🔥 قوي جدًا"
    elif len(p) >= 8:
        return "⚠️ متوسط"
    else:
        return "❌ ضعيف"

# =========================
# 🔍 فحص اللينك
# =========================

def check_link(url):
    headers = {"x-apikey": VT_API_KEY}
    data = {"url": url}

    response = requests.post("https://www.virustotal.com/api/v3/urls", headers=headers, data=data)

    if response.status_code != 200:
        return "❌ فشل الفحص"

    result_id = response.json()["data"]["id"]

    time.sleep(3)

    report = requests.get(f"https://www.virustotal.com/api/v3/analyses/{result_id}", headers=headers)

    stats = report.json()["data"]["attributes"]["stats"]

    if stats["malicious"] > 0:
        return f"❌ خطر!\nعدد التهديدات: {stats['malicious']}"
    else:
        return "✅ آمن"

# =========================
# 🧠 حالة المستخدم
# =========================

user_state = {}

# =========================
# 🎛️ القوائم
# =========================

def main_menu():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🛠 الأدوات", callback_data="tools"),
            InlineKeyboardButton("🛡 الحماية", callback_data="security")
        ],
        [
            InlineKeyboardButton("📚 معلومات", callback_data="info"),
            InlineKeyboardButton("⚙️ الإعدادات", callback_data="settings")
        ]
    ])

def tools_menu():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🔐 باسورد", callback_data="pass"),
            InlineKeyboardButton("🔍 فحص لينك", callback_data="link")
        ],
        [
            InlineKeyboardButton("📧 فحص ايميل", callback_data="email"),
            InlineKeyboardButton("📱 فحص رقم", callback_data="phone")
        ],
        [
            InlineKeyboardButton("🌐 فحص موقع", callback_data="site"),
            InlineKeyboardButton("🧠 تحليل صورة", callback_data="ai")
        ],
        [
            InlineKeyboardButton("🕵️ OSINT", callback_data="osint"),
            InlineKeyboardButton("📊 إحصائيات", callback_data="stats")
        ],
        [
            InlineKeyboardButton("⭐ تقييمك", callback_data="feedback"),
            InlineKeyboardButton("🔙 رجوع", callback_data="back")
        ]
    ])

def back():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🔙 رجوع", callback_data="back")]
    ])

# =========================
# 🧠 النصوص
# =========================

WELCOME = """🔥 CyberStack

بوت احترافي للأمن السيبراني

👇 اختار من القائمة
"""

SECURITY = """🛡 نصائح الحماية:

• فعل التحقق بخطوتين
• متفتحش لينكات مشبوهة
• استخدم باسورد قوي
"""

INFO = """📚 معلومات:

الأمن السيبراني هو حماية بياناتك
من الاختراق والهجمات
"""

COMING = "🚧 هذه الأداة ستتوفر قريبًا..."

# =========================
# 🚀 start
# =========================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    # 👇 إشعار لك
    try:
        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=f"👤 مستخدم جديد:\n{user.full_name}\nID: {user.id}"
        )
    except:
        pass

    await update.message.reply_text(WELCOME, reply_markup=main_menu())

# =========================
# 🎛️ الأزرار
# =========================

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "tools":
        await query.edit_message_text("🛠 الأدوات:", reply_markup=tools_menu())

    elif query.data == "pass":
        p = generate_password()
        await query.edit_message_text(
            f"🔐 الباسورد:\n{p}\n\nالقوة: {password_strength(p)}",
            reply_markup=back()
        )

    elif query.data == "link":
        user_state[query.from_user.id] = "waiting_link"
        await query.edit_message_text("🔗 ابعت اللينك:", reply_markup=back())

    elif query.data == "security":
        await query.edit_message_text(SECURITY, reply_markup=back())

    elif query.data == "info":
        await query.edit_message_text(INFO, reply_markup=back())

    elif query.data in ["email","phone","site","ai","osint","stats","feedback"]:
        await query.edit_message_text(COMING, reply_markup=back())

    elif query.data == "settings":
        await query.edit_message_text("⚙️ الإعدادات قريبًا...", reply_markup=back())

    elif query.data == "back":
        await query.edit_message_text(WELCOME, reply_markup=main_menu())

# =========================
# 💬 استقبال الرسائل
# =========================

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if user_state.get(user_id) == "waiting_link":
        url = update.message.text

        await update.message.reply_text("⏳ جاري الفحص...")

        result = check_link(url)

        await update.message.reply_text(result, reply_markup=back())

        user_state[user_id] = None

# =========================
# ▶️ تشغيل
# =========================

app = ApplicationBuilder().token(BOT_TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(buttons))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

print("🔥 البوت شغال احترافي...")

app.run_polling()
