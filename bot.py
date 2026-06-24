import telebot
import google.generativeai as genai
import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime
from PIL import Image
import io
import requests
import time
import os

# ===== НАСТРОЙКИ =====
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "8840946483:AAEnqVnP_TLQaZYaNf6V1k7n78_G6HEOXek")
GEMINI_KEY = os.getenv("GEMINI_KEY", "AQ.Ab8RN6JrXeNvejG-MQUf2Thbn-3cuLJgRrr5lE1mHMSwgLHfCw")
SPREADSHEET_ID = "1OUA6wMAjwrAb2ExSnHA0Dt_inb0KpeGBglLSUtvwr2A"

CREDENTIALS_JSON = {
  "type": "service_account",
  "project_id": "fotoproject-500317",
  "private_key_id": "33e4793e9f865a1c7a2810f86e4bbcedfb4d5780",
  "private_key": "-----BEGIN PRIVATE KEY-----\nMIIEugIBADANBgkqhkiG9w0BAQEFAASCBKQwggSgAgEAAoIBAQCzqFewR48tD9mQ\nPefpGsB4bLYDcgY5SW50ja9Nz2kmqiEQrnn/U/Qb4JLFhWwMOm6i86mZXxdY6ibi\neonkNZWfZQSu/1HDVC8rRpYDk7RV36tqBGK9Bf8bFqivJTVqRtka/vfsSmvGsprc\nq6KWGBYusIIRhOz4JP6nszcZ/AmdrinnWvJQRua8d9Hx0yoTjX7Z+1Kk8He5/5lQ\nj01sBX1D5pi92Kn99ozoGteNUYbcWFQw/+L4jZPh4hIoQrrAGHq8z/RwVXvXRLy3\n5oKZ/AC8Vbv+PKuY8R9nbw4hGE3UE8Mh79JQPP4Mzcw08zKpOi/Kcs4BWFjJZQTh\n0IawCjctAgMBAAECggEADUeU/bx4XpQUmJce2Inn7q7YcF5CDAN7xOVBLz70zo0W\nRxmifmdJ/LKHns6LK0c5bNWWdHYFL4cVSznUDfiQ//hzVW0dcdL77pa32XlWQ9+1\n168NzluOXQX6f4HAVkP44cg1crOYjlYe4M9WBAKxRw+4eYuKCZiQczxpxwOsgUlh\n7mNKgGRMs/MNEI149kAQPWgouw2crxto2H5t/K6DKPHHjvgjwy5zSY4FjI3O2l/i\n5vNet6Y5K9+2KjuQScia/A2qJjyBtmdaX+QGHyUU+LL/LUmdNSTgskrAeAm6o7Yi\nif+e8t8sMMLD4nwVI5JtpmCJ3WypWzes3uQrCnQiYQKBgQDYcVW5g0brTHN6Jq6h\nGDoYi0EzXsD4vtpXCIRbU9zMVoVTVlrkCLhfAWH5lfgKxRspyga6uJkJB7IZF2qe\nBVcuxOhQQuNY4wy875i5QX7+FqSykQviGj5HRtyY7pVEwYB67aVRF5qjDlQsWrzX\nM8zRcge39ujntaQlpM77y8V8IQKBgQDUffLj3gpE2qkJiT3Y/gUEHvWeoqlR/1Qi\nza0Xh612Vhxs9a03hUbtT00zY1XDlPym+4Jqjrm/T2gHBScyBXjROYuL0hfP265z\nyxVphtLaT43SR51i3gPukI5Lq9zTLDDy0wGKTEX6IWwFpbYemSJrw+/jj7mi1pUS\nNHTDk3G5jQJ/PN+jPImvaH4X/ELk2mn17PE9ZTVBELScs92xW/46Gz46QTYIWhoZ\nwJ6i748+M8k72oT3X4yLff6sGGJ9mfPmkUDQFcK6LkWtT3YTfgbtsIityYsBzJWU\n7nb/lAOF99B0Uh6EYEpDM5jUE6VxdxUahc2MXjETUBfGEtBHZonpAQKBgDuLk83x\nAdWrpKTMda1h+YvfFRtAH8yfjTc3haLLXXuEw/Bwo/qj+W00xMB6vKTTEj3EyxYL\nKtgGa3NUKVimGeYfhxBGbm/L8sX2CekJY/rTQj3D3cG/z0BB9+4Smg3/GzRgltTn\nbNCcHwYyGqfWZ8PlI0sUkoOkOB/i3TmVDtBdAoGAE1gNSJEiTQ/5J6DYauMGAL9O\niJ1rKgam+MhUPaSqRwGzvk1jDoxq8JeRB/HLbXDPDkjUA9JtSQHf2L67vy+BJbKd\nQdSSkSHjANfHCwQimUNTsqEuxkjI1mVuQJrmXIXOK0ZuaxaESUY/5MMt+ywzlnUg\nrpf9gMZqJsF8KyIIq0o=\n-----END PRIVATE KEY-----\n",
  "client_email": "fotoproject@fotoproject-500317.iam.gserviceaccount.com",
  "client_id": "104338761762402368040",
  "auth_uri": "https://accounts.google.com/o/oauth2/auth",
  "token_uri": "https://oauth2.googleapis.com/token",
  "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
  "client_x509_cert_url": "https://www.googleapis.com/robot/v1/metadata/x509/fotoproject%40fotoproject-500317.iam.gserviceaccount.com",
  "universe_domain": "googleapis.com"
}

# ===== ПОДКЛЮЧЕНИЕ =====
bot = telebot.TeleBot(TELEGRAM_TOKEN)
genai.configure(api_key=GEMINI_KEY)
model = genai.GenerativeModel("gemini-2.0-flash")

scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
creds = Credentials.from_service_account_info(CREDENTIALS_JSON, scopes=scope)
client = gspread.authorize(creds)
sheet = client.open_by_key(SPREADSHEET_ID).sheet1

# ===== ОБРАБОТКА ФОТО =====
def process_photo(file_id):
    try:
        file_info = bot.get_file(file_id)
        file = requests.get(f"https://api.telegram.org/file/bot{TELEGRAM_TOKEN}/{file_info.file_path}")
        image = Image.open(io.BytesIO(file.content))
        
        image.thumbnail((800, 800))
        buf = io.BytesIO()
        image.convert("RGB").save(buf, format="JPEG", quality=70)
        buf.seek(0)
        image = Image.open(buf)

        prompt = """
Ты читаешь текст с фото экрана. Найди:
1. ФИО (фамилия, имя, отчество — если есть, если два слова — скопируй два)
2. Номер (телефон, паспорт, ИНН, СНИЛС, любой номер)
3. Адрес (полностью, как на фото)

Верни СТРОГО через | :
ФИО | номер | адрес
Если нет — "не найдено".
        """
        
        print(f"Обрабатываю фото...")
        response = model.generate_content([prompt, image])
        text = response.text.strip()
        print(f"Ответ Gemini: {text}")
        
        parts = text.split("|")
        fio = parts[0].strip() if len(parts) > 0 else "не найдено"
        number = parts[1].strip() if len(parts) > 1 else "не найдено"
        address = parts[2].strip() if len(parts) > 2 else "не найдено"
        
        date = datetime.now().strftime("%d.%m.%Y %H:%M")
        sheet.append_row([date, fio, number, address])
        print(f"Записано: {fio} | {number} | {address}")
        return True
    except Exception as e:
        print(f"Ошибка: {e}")
        return False

@bot.channel_post_handler(content_types=["photo"])
def handle_single_photo(message):
    print("Получено фото")
    process_photo(message.photo[-1].file_id)

@bot.channel_post_handler(content_types=["media_group"])
def handle_album(message):
    if message.photo:
        print("Фото из альбома")
        process_photo(message.photo[-1].file_id)
        time.sleep(0.2)

print("Бот запущен (Render + Gemini)...")
bot.polling(none_stop=True)
