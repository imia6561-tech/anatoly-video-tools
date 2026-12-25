import os
import sys
import telebot
from metadata_cleaner import clean_video_metadata

# Считываем токен из секретов окружения
TOKEN = os.environ.get('BOT_TOKEN')
if not TOKEN:
    print("❌ Ошибка: не найден BOT_TOKEN в переменных окружения!")
    sys.exit(1)

bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, 
                 "🤖 Привет, Анатолий!\n\n"
                 "Я ваш облачный помощник по видео.\n"
                 "Отправьте мне видео (.mp4), и я очищу его от всех метаданных!")

@bot.message_handler(content_types=['video', 'document'])
def handle_video(message):
    try:
        bot.reply_to(message, "⏳ Получил файл, скачиваю и очищаю метаданные...")
        
        # Получаем файл от Telegram
        file_info = bot.get_file(message.video.file_id if message.video else message.document.file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        
        input_name = "input_video.mp4"
        output_name = "input_video_clean.mp4"
        
        with open(input_name, 'wb') as f:
            f.write(downloaded_file)
            
        # Очищаем метаданные с помощью нашего скрипта
        success = clean_video_metadata(input_name, output_name)
        
        if success and os.path.exists(output_name):
            with open(output_name, 'rb') as clean_vid:
                bot.send_video(message.chat.id, clean_vid, caption="✅ Готово! Метаданные полностью удалены.")
        else:
            bot.reply_to(message, "❌ Ошибка при очистке видео.")
            
        # Очищаем за собой временные файлы
        for f in [input_name, output_name]:
            if os.path.exists(f):
                os.remove(f)
                
    except Exception as e:
        bot.reply_to(message, f"❌ Произошла ошибка: {e}")

if __name__ == "__main__":
    print("Бот запущен и ожидает сообщения...")
    bot.infinity_polling()
