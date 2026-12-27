"""Бот, который отправляет в любой чат сообщение с кнопкой «открыть».

Запуск: python3 bot.py   (ничего устанавливать не нужно, Python 3.8+)
В любом чате набери:  @твой_бот            -> надпись «для тебя:»
                      @твой_бот для Алисы: -> своя надпись
"""
import base64
import json
import time
import urllib.error
import urllib.request

# ───── вставь токен между кавычками ─────
TOKEN = "9268097361:AAFo1q6n9HQm9IipgXH97IL4GEqUV2f1F8s"
BOT = "iloveuvikusya_bot"
APP = "rose"  # короткое имя, которое ты указал в /newapp
# ──────────────────────────────────

MESSAGE = "<i>для тебя</i> 🌸"
BUTTON = "открыть"


def api(method, **params):
    request = urllib.request.Request(
        f"https://api.telegram.org/bot{TOKEN}/{method}",
        data=json.dumps(params).encode(),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return json.load(response)["result"]
    except urllib.error.HTTPError as error:
        raise RuntimeError(f"{method}: {error.read().decode()}") from None


def app_link(title):
    link = f"https://t.me/{BOT}/{APP}"
    if title:
        code = base64.urlsafe_b64encode(title.encode()).decode().rstrip("=")
        link += f"?startapp={code}"
    return link


def keyboard(title):
    return {"inline_keyboard": [[{"text": BUTTON, "url": app_link(title)}]]}


def handle(update):
    if "inline_query" in update:
        query = update["inline_query"]
        title = query["query"].strip()[:60]
        api(
            "answerInlineQuery",
            inline_query_id=query["id"],
            cache_time=0,
            results=[{
                "type": "article",
                "id": "rose",
                "title": "Отправить розу 🌹",
                "description": title or "для тебя:",
                "input_message_content": {"message_text": MESSAGE, "parse_mode": "HTML"},
                "reply_markup": keyboard(title),
            }],
        )
    elif "message" in update:
        chat = update["message"]["chat"]
        if chat["type"] == "private":
            api("sendMessage", chat_id=chat["id"], text=MESSAGE,
                parse_mode="HTML", reply_markup=keyboard(""))


def main():
    print(f"Бот @{api('getMe')['username']} запущен")
    offset = 0
    while True:
        try:
            updates = api("getUpdates", offset=offset, timeout=30,
                          allowed_updates=["message", "inline_query"])
        except Exception as error:
            print("Ошибка сети:", error)
            time.sleep(3)
            continue
        for update in updates:
            offset = update["update_id"] + 1
            try:
                handle(update)
            except Exception as error:
                print("Ошибка:", error)


if __name__ == "__main__":
    main()
