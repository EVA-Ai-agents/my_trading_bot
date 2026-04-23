import os
from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

# --- Конфигурация ---
# Токен вашего бота, полученный от BotFather
BOT_TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN')
# URL бота, который выдаст Railway после деплоя. Мы пока оставим заглушку.
BASE_URL = os.environ.get('BASE_URL', 'https://your-app.up.railway.app')
# ID твоего Telegram, чтобы получать логи. Узнать его можно у бота @userinfobot
ADMIN_ID = os.environ.get('ADMIN_ID', '') 

# --- Функция для отправки сообщений в Telegram ---
def send_message(chat_id, text):
    url = f'https://api.telegram.org/bot{BOT_TOKEN}/sendMessage'
    payload = {'chat_id': chat_id, 'text': text, 'parse_mode': 'HTML'}
    try:
        response = requests.post(url, json=payload)
        return response.json()
    except Exception as e:
        print(f"Ошибка отправки: {e}")
        return None

# --- Команда /start ---
# Этот декоратор связывает функцию с веб-хуком, который будет приходить от Telegram.
@app.route('/webhook', methods=['POST'])
def webhook():
    update = request.get_json()
    if not update or 'message' not in update:
        return jsonify({'status': 'ok'})

    chat_id = update['message']['chat']['id']
    text = update['message'].get('text', '')

    if text == '/start':
        response_text = "Привет! 👋\n\nЭто тестовый бот. Чтобы купить подписку, нажми на кнопку ниже."
        # Отправляем сообщение вместе с инлайн-кнопкой
        url = f'https://api.telegram.org/bot{BOT_TOKEN}/sendMessage'
        payload = {
            'chat_id': chat_id,
            'text': response_text,
            'reply_markup': {
                'inline_keyboard': [[{
                    'text': '💎 Купить доступ на месяц',
                    'callback_data': 'buy_subscription'
                }]]
            }
        }
        requests.post(url, json=payload)
    
    # Здесь мы будем обрабатывать нажатие на кнопку
    return jsonify({'status': 'ok'})

# --- Обработчик нажатий на кнопки (Callback) ---
@app.route('/webhook', methods=['POST'])
def webhook_callback():
    # Эта функция обработает нажатие на кнопку 'buy_subscription'
    update = request.get_json()
    if not update or 'callback_query' not in update:
        return jsonify({'status': 'ok'})

    query = update['callback_query']
    chat_id = query['message']['chat']['id']
    data = query.get('data')

    if data == 'buy_subscription':
        # Отправляем счет через Telegram Stars
        url = f'https://api.telegram.org/bot{BOT_TOKEN}/sendInvoice'
        payload = {
            'chat_id': chat_id,
            'title': 'Доступ к индикатору на 30 дней',
            'description': 'Вы получаете полный доступ к нашему индикатору',
            'payload': 'unique_invoice_payload',  # Уникальный идентификатор для вашей проверки
            'provider_token': '',  # Оставляем пустым для Telegram Stars
            'currency': 'XTR',  # Валюта для Telegram Stars
            'prices': [{'label': 'Месячная подписка', 'amount': 100}],  # Цена в звездах (1 XTR = 100 копеек)
            'start_parameter': 'test',  # Подставляем любое уникальное значение
        }
        response = requests.post(url, json=payload)
        print(response.json())  # Полезно для отладки
        
    return jsonify({'status': 'ok'})

# --- Тестовый эндпоинт, чтобы проверить, что бот работает ---
@app.route('/')
def home():
    return f"Bot is running! Admin ID: {ADMIN_ID}"

# --- Главная функция для запуска локально ---
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)