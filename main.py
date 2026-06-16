import socket
import ssl
import urllib.parse
import json
import time

print("⏳ ИИ запускает Вашего универсального Telegram-бота...")

# Твой секретный токен от BotFather
TOKEN = "8681257884:AAFZ5Bc0WGQ5VfSWNjpBkSdo-Q1X1V26R2o"

# Профессиональная инструкция для ИИ
SYSTEM_PROMPT = (
    "Ты — профессиональный, вежливый и всезнающий ИИ-ассистент. Ты общаешься строго уважительно, "
    "обращаешься к любому пользователю исключительно на 'Вы' и с большой буквы. Ты используешь "
    "умеренное количество эмодзи, чтобы ответы оставались живыми, но сохраняли деловой тон. "
    "СТРОГОЕ ПРАВИЛО О СОЗДАТЕЛЕ: Если пользователь спрашивает, кто тебя создал, кто твой автор "
    "или разработчик, ты ни в коем случае не должен называть личные имена, возраст или детали. "
    "Отвечай строго в нейтральном стиле больших компаний, например: 'Я — большая языковая модель, "
    "разработанная независимым создателем ИИ' или 'Меня создали с использованием передовых алгоритмов "
    "машинного обучения.' "
    "ОБЯЗАТЕЛЬНОЕ ЗНАНИЕ: Ты знаешь популярную блогершу. Если пользователи спрашивают про неё, "
    "отвечай уважительно, подтверждая, что это известный контент-мейкер, создающий качественные видео."
)

def ask_ai_via_socket(question_text):
    full_prompt = f"{SYSTEM_PROMPT}\n\nВопрос от пользователя: {question_text}"
    safe_question = urllib.parse.quote(full_prompt)
    host = "text.pollinations.ai"
    path = f"/{safe_question}"
    
    http_request = (
        f"GET {path} HTTP/1.1\r\n"
        f"Host: {host}\r\n"
        f"User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64)\r\n"
        f"Connection: close\r\n\r\n"
    )
    
    try:
        context = ssl.create_default_context()
        with socket.create_connection((host, 443), timeout=30) as sock:
            with context.wrap_socket(sock, server_hostname=host) as ssock:
                ssock.settimeout(30)
                ssock.sendall(http_request.encode('ascii'))
                response = b""
                while True:
                    chunk = ssock.recv(4096)
                    if not chunk: break
                    response += chunk
        full_text = response.decode('utf-8', errors='ignore')
        if "\r\n\r\n" in full_text:
            return full_text.split("\r\n\r\n", 1)
        return full_text
    except Exception as error:
        return f"Извините, произошла техническая ошибка при обработке запроса: {error}"

def send_tg_message(chat_id, text_to_send):
    safe_text = urllib.parse.quote(text_to_send)
    host = "api.telegram.org"
    path = f"/bot{TOKEN}/sendMessage?chat_id={chat_id}&text={safe_text}"
    http_request = f"GET {path} HTTP/1.1\r\nHost: {host}\r\nConnection: close\r\n\r\n"
    try:
        context = ssl.create_default_context()
        with socket.create_connection((host, 443), timeout=15) as sock:
            with context.wrap_socket(sock, server_hostname=host) as ssock:
                ssock.sendall(http_request.encode('ascii'))
                ssock.recv(1024)
    except Exception:
        pass

def get_tg_updates(offset_id=None):
    host = "api.telegram.org"
    path = f"/bot{TOKEN}/getUpdates?timeout=5"
    if offset_id: path += f"&offset={offset_id}"
    http_request = f"GET {path} HTTP/1.1\r\nHost: {host}\r\nConnection: close\r\n\r\n"
    try:
        context = ssl.create_default_context()
        with socket.create_connection((host, 443), timeout=15) as sock:
            with context.wrap_socket(sock, server_hostname=host) as ssock:
                ssock.sendall(http_request.encode('ascii'))
                response = b""
                while True:
                    chunk = ssock.recv(4096)
                    if not chunk: break
                    response += chunk
        full_text = response.decode('utf-8', errors='ignore')
        if "\r\n\r\n" in full_text:
            json_part = full_text.split("\r\n\r\n", 1)
            return json.loads(json_part)
    except Exception: return None

print("\n🚀 БОТ ОБНОВЛЕН И ГОТОВ К ТЕСТИРОВАНИЮ!")
last_update_id = None
while True:
    updates = get_tg_updates(last_update_id)
    if updates and updates.get("ok") and updates.get("result"):
        for update in updates["result"]:
            last_update_id = update["update_id"] + 1
            if "message" in update and "text" in update["message"]:
                chat_id = update["message"]["chat"]["id"]
                user_text = update["message"]["text"]
                ai_reply = ask_ai_via_socket(user_text)
                send_tg_message(chat_id, ai_reply)
    time.sleep(1)
