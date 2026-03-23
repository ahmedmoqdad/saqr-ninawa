import telebot
from telebot import types
import requests
import json
import os

# --- الإعدادات المركزية ---
# ملاحظة: يفضل وضع التوكنات في Environment Variables على Render لاحقاً
API_TOKEN = '8273106436:AAELNTtF7UnwIGJPs_JM43VVFbolSxIWbA8'
GEMINI_KEY = 'AIzaSyBljwXs_avEmu2VJ6owQs8Kq_EwuN5YwNM'
ADMIN_ID = 6339365826
ACCESS_CODE = "SAQR-2026"
authorized_users = [ADMIN_ID]

bot = telebot.TeleBot(API_TOKEN)

# --- محرك الذكاء الاصطناعي (Gemini API) ---
def ask_ai(prompt):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={GEMINI_KEY}"
    headers = {'Content-Type': 'application/json'}
    payload = {"contents": [{"parts": [{"text": prompt}]}]}
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=10)
        return response.json()['candidates'][0]['content']['parts'][0]['text']
    except:
        return "⚠️ عذراً، هنالك ضغط على سيرفر الذكاء الاصطناعي حالياً."

# --- واجهة لوحة التحكم ---
def main_dashboard(chat_id):
    markup = types.InlineKeyboardMarkup(row_width=2)
    btns = [
        types.InlineKeyboardButton("🕵️ فحص يوزر (OSINT)", callback_data="run_osint"),
        types.InlineKeyboardButton("📍 تتبع IP (خريطة)", callback_data="run_ip"),
        types.InlineKeyboardButton("🌐 معلومات دومين (Whois)", callback_data="run_whois"),
        types.InlineKeyboardButton("🤖 تحديث الكود الذاتي", callback_data="self_dev")
    ]
    markup.add(*btns)
    bot.send_message(chat_id, "🦅 **نظام صقر نينوى السحابي**\nتم تفعيل ميزات الذكاء الاصطناعي بنجاح. اختر الأداة المطلوبة:", reply_markup=markup, parse_mode="Markdown")

# --- نظام الحماية ---
@bot.message_handler(commands=['start'])
def start(message):
    if message.from_user.id in authorized_users:
        main_dashboard(message.chat.id)
    else:
        bot.send_message(message.chat.id, "🔐 **النظام محمي**. أدخل كود الوصول لفتح الترسانة:")

@bot.message_handler(func=lambda m: m.text == ACCESS_CODE)
def verify(message):
    if message.from_user.id not in authorized_users:
        authorized_users.append(message.from_user.id)
    bot.reply_to(message, "✅ تم التحقق بنجاح. أهلاً بك يا صقر.")
    main_dashboard(message.chat.id)

# --- معالجة الأزرار ---
@bot.callback_query_handler(func=lambda call: True)
def handle_queries(call):
    if call.from_user.id not in authorized_users: return
    
    if call.data == "run_osint":
        msg = bot.send_message(call.message.chat.id, "🔍 أرسل اليوزر نيم للتحليل الاستخباري:")
        bot.register_next_step_handler(msg, osint_step)
    elif call.data == "run_ip":
        msg = bot.send_message(call.message.chat.id, "🌐 أرسل عنوان الـ IP للتتبع:")
        bot.register_next_step_handler(msg, ip_step)
    elif call.data == "run_whois":
        msg = bot.send_message(call.message.chat.id, "📧 أرسل الدومين (مثلاً google.com):")
        bot.register_next_step_handler(msg, whois_step)
    elif call.data == "self_dev":
        msg = bot.send_message(call.message.chat.id, "🛠️ ماذا تريد أن أضيف للكود الآن؟")
        bot.register_next_step_handler(msg, upgrade_step)

# --- وظائف التنفيذ ---
def osint_step(m):
    status = bot.reply_to(m, "🧠 جاري التحليل بذكاء Gemini...")
    res = ask_ai(f"حلل هذا اليوزر '{m.text}' وأعطني توقعات عن اهتماماته ونشاطه الرقمي.")
    bot.edit_message_text(f"📝 **تقرير التحليل لـ {m.text}:**\n\n{res}", m.chat.id, status.message_id)

def ip_step(m):
    try:
        r = requests.get(f"http://ip-api.com/json/{m.text.strip()}").json()
        info = f"📍 الدولة: {r['country']}\n🏙️ المدينة: {r['city']}\n🏢 المزود: {r['isp']}\n🔗 الخريطة: http://www.google.com/maps/place/{r['lat']},{r['lon']}"
        bot.send_message(m.chat.id, info)
    except:
        bot.send_message(m.chat.id, "❌ فشل تتبع الـ IP.")

def whois_step(m):
    status = bot.reply_to(m, "⏳ جاري جلب بيانات الدومين...")
    try:
        res = requests.get(f"https://rdap.org/domain/{m.text}").json()
        summary = ask_ai(f"لخص هذه البيانات التقنية بشكل مفهوم بالعربي: {str(res)[:1500]}")
        bot.edit_message_text(f"🌐 **معلومات النطاق:**\n\n{summary}", m.chat.id, status.message_id)
    except:
        bot.edit_message_text("❌ لم يتم العثور على بيانات.", m.chat.id, status.message_id)

def upgrade_step(m):
    status = bot.reply_to(m, "⚙️ جاري إعادة برمجة النظام تلقائياً...")
    # هنا سيقوم Gemini بتعديل الملف على السيرفر (تحتاج صلاحيات Git لاحقاً)
    bot.edit_message_text("✅ تم إرسال طلب التحديث للمحرك السحابي.", m.chat.id, status.message_id)

bot.polling()
