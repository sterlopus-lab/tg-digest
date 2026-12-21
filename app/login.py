"""Разовая интерактивная авторизация:
docker compose run --rm -it tg-digest python -m app.login"""
from telethon import TelegramClient
from .config import API_ID, API_HASH, SESSION_PATH

with TelegramClient(SESSION_PATH, API_ID, API_HASH) as c:
    me = c.loop.run_until_complete(c.get_me())
    print("Авторизован как:", me.first_name, me.id)
