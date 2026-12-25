import os
import sys
import telebot
import requests
from metadata_cleaner import clean_video_metadata

TOKEN = os.environ.get('BOT_TOKEN')
if not TOKEN:
    print("❌ Ошибка: не найден BOT_TOKEN!")
    sys.exit(1)

bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, 
                 "🤖 Привет, Анатолий!\n\n"
                 "Я готов очищать твои видео.\n"
                 "💡 **Совет:** Отправляй видео как **Файл (Документ)** через скрепку, чтобы обойти ограничение Telegram в 20 МБ!")

@bot.message_handler(content_types=['video', 'document'])
def handle_video(message):
    msg = None
    try:
        msg = bot.reply_to(message, "⏳ Получаю файл из Telegram...")
        
        # Определяем ID и получаем информацию о файле
        file_id = message.video.file_id if message.video else message.document.file_id
        file_info = bot.get_file(file_id)
        
        file_url = f"https://api.telegram.org/file/bot{TOKEN}/{file_info.file_path}"
        
        bot.edit_message_text("📥 Скачиваю видео на сервер...", message.chat.id, msg.message_id)
        
        # Скачиваем файл по ссылке
        response = requests.get(file_url, stream=True, timeout=120)
        
        input_name = "input_video.mp4"
        output_name = "input_video_clean.mp4"
        
        with open(input_name, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    
        bot.edit_message_text("⚙️ Очищаю метаданные...", message.chat.id, msg.message_id)
        
        # Очищаем метаданные
        success = clean_video_metadata(input_name, output_name)
        
        if success and os.path.exists(output_name):
            bot.edit_message_text("📤 Отправляю чистое видео обратно...", message.chat.id, msg.message_id)
            with open(output_name, 'rb') as clean_vid:
                bot.send_video(message.chat.id, clean_vid, caption="✅ Готово! Метаданные полностью удалены.")
            bot.delete_message(message.chat.id, msg.message_id)
        else:
            bot.edit_message_text("❌ Ошибка при обработке видео.", message.chat.id, msg.message_id)
            
        # Удаляем временные файлы
        for f in [input_name, output_name]:
            if os.path.exists(f):
                os.remove(f)
                
    except Exception as e:
        if msg:
            bot.edit_message_text(f"❌ Ошибка: {e}", message.chat.id, msg.message_id)
        else:
            bot.reply_to(message, f"❌ Ошибка: {e}")

if __name__ == "__main__":
    print("Бот запущен и ожидает файлы...")
    bot.infinity_polling(timeout=60, long_polling_timeout=60)
      
