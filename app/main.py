import asyncio
import datetime as dt
import html
import logging
import os
from zoneinfo import ZoneInfo
from telethon import TelegramClient, events
from . import db
from .config import API_ID, API_HASH, SESSION_PATH, DIGEST_HOUR, BACKFILL_HOURS
from .digest import run_digest
from .notify import send

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("tg-digest")
client = TelegramClient(SESSION_PATH, API_ID, API_HASH)


def _url(chat, msg_id):
    if getattr(chat, "username", None):
        return f"https://t.me/{chat.username}/{msg_id}"
    return f"https://t.me/c/{chat.id}/{msg_id}"


def _store(chat, msg):
    text = (msg.raw_text or "").strip()
    if len(text) < 40:      # картинки без текста, короткие репосты
        return
    db.add_post(chat.id, msg.id, chat.title, text,
                _url(chat, msg.id), int(msg.date.timestamp()))


async def backfill():
    """Догрузка постов, пропущенных пока контейнер не работал."""
    now = dt.datetime.now(dt.timezone.utc)
    n = 0
    async for d in client.iter_dialogs():
        e = d.entity
        if not (d.is_channel and getattr(e, "broadcast", False)):
            continue
        last = db.last_msg_id(e.id)
        # новый канал (в БД пусто) — только последние сутки, чтобы первая сводка не раздулась
        hours = BACKFILL_HOURS if last else min(24, BACKFILL_HOURS)
        cutoff = now - dt.timedelta(hours=hours)
        # limit=None: Telethon сам листает страницы, границу задаёт cutoff
        async for msg in client.iter_messages(e, min_id=last, limit=None):
            if msg.date < cutoff:   # новые идут первыми; старше окна — стоп
                break
            _store(e, msg)
            n += 1
    log.info("backfill: просмотрено %d сообщений", n)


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
            _store(await event.get_chat(), event.message)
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
    try:
        await backfill()
    except Exception:
        log.exception("backfill failed")
    await asyncio.gather(client.run_until_disconnected(), digest_loop())


if __name__ == "__main__":
    asyncio.run(main())
