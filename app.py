import os
import telebot
import google.generativeai as genai
from gtts import gTTS
import schedule
import time
import threading

# ========== الإعدادات من متغيرات البيئة ==========
BOT_TOKEN = os.environ.get("BOT_TOKEN")
YOUR_CHAT_ID = int(os.environ.get("YOUR_CHAT_ID"))
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
# =============================================

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-2.0-flash')
bot = telebot.TeleBot(BOT_TOKEN)

def ask_gemini(prompt):
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"عذراً، حدث خطأ: {e}"

def text_to_speech(text):
    tts = gTTS(text=text, lang='ar')
    filename = "voice.mp3"
    tts.save(filename)
    return filename

def make_voice_call(chat_id, message_text):
    voice_path = text_to_speech(message_text)
    with open(voice_path, 'rb') as voice:
        bot.send_voice(chat_id, voice, caption="📞 مكالمة واردة من البوت!")
    os.remove(voice_path)
    markup = telebot.types.InlineKeyboardMarkup()
    markup.add(
        telebot.types.InlineKeyboardButton("رد على المكالمة", callback_data='answer_call'),
        telebot.types.InlineKeyboardButton("تجاهل", callback_data='ignore_call')
    )
    bot.send_message(chat_id, "هل تريد الرد على المكالمة؟", reply_markup=markup)

def scheduled_jobs():
    schedule.every().day.at("08:00").do(send_morning_msg)
    schedule.every().day.at("20:00").do(send_evening_msg)
    while True:
        schedule.run_pending()
        time.sleep(30)

def send_morning_msg():
    msg = "صباح الخير يا بطل! أنا بوتك الشخصي، يومك سعيد إن شاء الله. 🌅"
    try:
        voice_path = text_to_speech(msg)
        with open(voice_path, 'rb') as v:
            bot.send_voice(YOUR_CHAT_ID, v, caption="🌅 رسالة الصباح")
        os.remove(voice_path)
    except:
        bot.send_message(YOUR_CHAT_ID, f"🌅 {msg}")

def send_evening_msg():
    msg = "مساء الخير! متنساش ترتاح شوية وتاخد بريك. 🌙"
    try:
        voice_path = text_to_speech(msg)
        with open(voice_path, 'rb') as v:
            bot.send_voice(YOUR_CHAT_ID, v, caption="🌙 رسالة المساء")
        os.remove(voice_path)
    except:
        bot.send_message(YOUR_CHAT_ID, f"🌙 {msg}")

@bot.message_handler(func=lambda m: True)
def handle_all(m):
    if m.chat.id != YOUR_CHAT_ID:
        bot.reply_to(m, "🔒 هذا البوت خاص بمالكه فقط.")
        return
    
    user_text = m.text
    
    if "اتصل" in user_text or "كلمني" in user_text:
        make_voice_call(m.chat.id, "مرحباً! هذه مكالمة تجريبية من البوت. كيف أقدر أساعدك؟")
        return
    
    bot.send_chat_action(m.chat.id, 'typing')
    reply = ask_gemini(user_text)
    
    if "صوت" in user_text or "قول" in user_text:
        voice_path = text_to_speech(reply)
        with open(voice_path, 'rb') as v:
            bot.send_voice(m.chat.id, v)
        os.remove(voice_path)
    else:
        bot.reply_to(m, reply)

@bot.callback_query_handler(func=lambda c: True)
def callback(c):
    if c.data == 'answer_call':
        bot.send_message(c.message.chat.id, "👋 أنا معك، تفضل.")
    else:
        bot.send_message(c.message.chat.id, "👋 حسناً، تم تجاهل المكالمة.")

if __name__ == "__main__":
    threading.Thread(target=scheduled_jobs, daemon=True).start()
    print("✅ البوت يعمل الآن...")
    bot.infinity_polling()