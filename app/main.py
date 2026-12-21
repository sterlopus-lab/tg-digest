import asyncio
import datetime as dt
import html
import logging
import os
from zoneinfo import ZoneInfo
from telethon import TelegramClient, events
from . import db
from .config import API_ID, API_HASH, SESSION_PATH, DIGEST_HOUR
from .digest import run_digest
from .notify import send

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("tg-digest")
client = TelegramClient(SESSION_PATH, API_ID, API_HASH)


def _url(chat, msg_id):
    if getattr(chat, "username", None):
        return f"https://t.me/{chat.username}/{msg_id}"
    return f"https://t.me/c/{chat.id}/{msg_id}"


@client.on(events.NewMessage(incoming=True))
async def on_message(event):
    try:
        if event.is_private:
            sender = await event.get_sender()
            if getattr(sender, "bot", False) or sender.id == 777000:
                return
            name = html.escape(" ".join(filter(None, [
                getattr(sender, "first_name", ""), getattr(sender, "last_name", "")]))
                or getattr(sender, "username", "") or str(sender.id))
            body = html.escape(event.raw_text or "[медиа/без текста]")
            await send(f"✉️ <b>{name}</b>:\n{body}")
        elif event.is_channel and not event.is_group:
            text = (event.raw_text or "").strip()
            if len(text) < 40:      # картинки без текста, короткие репосты
                return
            chat = await event.get_chat()
            db.add_post(chat.id, event.id, chat.title, text,
                        _url(chat, event.id), int(event.date.timestamp()))
    except Exception:
        log.exception("handler failed")


async def digest_loop():
    tz = ZoneInfo(os.getenv("TZ", "Europe/Moscow"))
    while True:
        now = dt.datetime.now(tz)
        nxt = now.replace(hour=DIGEST_HOUR, minute=0, second=0, microsecond=0)
        if nxt <= now:
            nxt += dt.timedelta(days=1)
        await asyncio.sleep((nxt - now).total_seconds())
        try:
            await run_digest()
        except Exception:
            log.exception("digest failed")


async def main():
    # Ждём, пока сессия будет создана через `python -m app.login` (Portainer → Console)
    while True:
        await client.connect()
        if await client.is_user_authorized():
            break
        await client.disconnect()
        log.warning("нет авторизации: выполните в консоли контейнера `python -m app.login`")
        await asyncio.sleep(60)
    log.info("started")
    await asyncio.gather(client.run_until_disconnected(), digest_loop())


if __name__ == "__main__":
    asyncio.run(main())
