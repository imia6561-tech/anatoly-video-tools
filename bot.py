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
                 "Я твой облачный помощник по очистке видео.\n"
                 "Отправь мне файл (.mp4) весом до 20 МБ.")

@bot.message_handler(content_types=['video', 'document'])
def handle_video(message):
    try:
        # Проверяем размер файла в Telegram (лимит бесплатного API — 20 МБ)
        file_size = 0
        if message.video:
            file_size = message.video.file_size
        elif message.document:
            file_size = message.document.file_size

        if file_size > 20 * 1024 * 1024:
            bot.reply_to(message, "❌ Файл слишком большой! Ограничение Telegram-бота — 20 МБ. Пожалуйста, сожмите видео перед отправкой.")
            return

        msg = bot.reply_to(message, "⏳ Скачиваю видео из Telegram...")
        
        file_id = message.video.file_id if message.video else message.document.file_id
        file_info = bot.get_file(file_id)
        file_url = f"https://api.telegram.org/file/bot{TOKEN}/{file_info.file_path}"
        
        # Скачиваем файл по прямой ссылке
        response = requests.get(file_url, stream=True, timeout=60)
        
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
        bot.reply_to(message, f"❌ Произошла ошибка: {e}")

if __name__ == "__main__":
    print("Бот запущен и ожидает файлы...")
    bot.infinity_polling(timeout=60, long_polling_timeout=60)
           
