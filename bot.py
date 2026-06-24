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
  "private_key_id": "02603e5e2f22cb744f31ed93016a988b7b0748b0",
  "private_key": "-----BEGIN PRIVATE KEY-----\nMIIEvgIBADANBgkqhkiG9w0BAQEFAASCBKgwggSkAgEAAoIBAQC4VTqMQrjgUQTs\npvx0RQIcjL0JmdEsn8pdskatjCO88eijq5pqHPgztZLj/qgv+KhuoBW6wwlMGdXp\nF/3n5pbklOJaIff67NgpDLGsx+9JrJeF3n+tdu3OSE+Y9VnltWDRjikkqd45u+Um\njhSAKgytvetF8xmYCi8pfV+2HcY09s0uEI3Ynrp1C0kTtR5ezB4sLTJERwtSiFix\nfJHrut0gkVOKB2ocveAcGazY+XRK0rZHc/ijj8X1opwcD5YZKGyTwpmQn6Y9QDa8\nMkKjK8rdtiyXIcQkBgC85mOz9rp8TFw7Ph+uR4iXtr1i3R0aYg868WcWc5Uh7wQ6\nBkBhlSZdAgMBAAECggEAA1joMa9YKESjCawaRf88eP8U7grJGbMYy5JG8R8BcCHW\nxxAWQ1Uy1veLYGYEW637ha9qWERIk9qdP+NuZNVoXzlqkddE552A6wqUDbk/ZGUE\nsbWMYn6YIL3p6h28dpd7Alsp7pnsveYmVLNRoSaCU+5bX8oOEyzOK0X0+hDjg5yB\nb24ZUyFya1dzvADyGRQ5juXuObStt1vt54qZ6VfsMonb2v7TB2EI0t/AzjhgrLxo\nZe8HiZpOWQWQvCyrYKbzs2fLMk2FeMLPd6UgFcmRp+aoMHDiwuvHMhTYm9DV2XZw\n1QSSrrZNt/TnjU4dzsxeQQAZGbUo+ciP4x+AyjnwGQKBgQDzsH2je+azRN9udoHs\nsTU/viLntwT5keLhDIRbn3GARbXote3N1HiFEkLke1eWycgN4i9ZUiFM9mZGpLZ4\nQnsre7tsFpbJTnph8JRWTpUrU6TuLcL3HwEE+HPRJtqSwMfE3VOzV/xaS2paXXkt\npQvoLc+Snyz+ZqSrpZK7k+In6QKBgQDBpRxxK2HPxVezy8lbAorh/RLQt0Lf9tKx\nCBSrsFS4DWn8q1Vsjj114BKwNRSPVy9OLDUfY2QfQtXHOesqbNM3loO0eVMSLwMp\nEx8Q1BSHdA8JlK5dxu77MCfHz2TmHQIif7DNU6Auud73FHKg1e/yFy9AsMw5EBuT\nkfKBuYT2VQKBgDMNjKTNdl2kVjLsPPf7gC5khSeKXk5y09dWKfyQANVgxWWFh9aR\nZtZqJv17IbSDfZf7BPRvkm5vSKoQI/I561gGyhMxAFIYUOdn4YvbVsEG+wyzJZ9k\nLXB/JLRysWQBY1jJDZoLGuFH33YjExoO89mmj1AmbOS3WFRlkcIej0jRAoGBAMCm\nMxWjwzuhaQ9Gvpv8e484528d4zpNpG7bSzVDyAUT0028ZtAI8rxCoFUNedbhNf7f\nnDoN953iMCx0QrGCct/qrjzuNubwPoSusUlctM/NduhhMte5AiiEUA9JFWiZk3Ye\n8xZTDBlwcZH+lcvNC1oeFrSVL5fVnpnBqTHGD7HBAoGBAMNsiUd66H1jw+X+nJeg\nWAI4WBwAwFimHvOVZtpl3NiUWd+Qg0F8PsLZOa7npwnllcXRNDuM9UWVVwf7MGR/\nc+BDN6FZgpYd4vaNEbeTZxKynyT/GzWEg8KmaLKN1LbQ9kdLC7GIzdHwPKi4g4+l\nhLIBvICTyjOowONDRUgWfTeZ\n-----END PRIVATE KEY-----\n",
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