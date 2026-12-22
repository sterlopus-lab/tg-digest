"""Разовая интерактивная авторизация (Portainer → Console):
python -m app.login"""
import asyncio
from telethon import TelegramClient
from .config import API_ID, API_HASH, SESSION_PATH


async def main():
    # async with сам вызывает start(): спросит телефон, код и 2FA
    async with TelegramClient(SESSION_PATH, API_ID, API_HASH) as c:
        me = await c.get_me()
        print("Авторизован как:", me.first_name, me.id)


asyncio.run(main())
