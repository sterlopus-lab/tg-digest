import httpx
from .config import BOT_TOKEN, BOT_CHAT_ID

API = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"


async def send(text: str, html: bool = True):
    """Отправка через бота; режет на куски по лимиту Telegram (4096)."""
    chunks, cur = [], ""
    for line in text.split("\n"):
        if len(cur) + len(line) + 1 > 3900:
            chunks.append(cur)
            cur = ""
        cur += line + "\n"
    if cur.strip():
        chunks.append(cur)
    async with httpx.AsyncClient(timeout=30) as c:
        for ch in chunks:
            r = await c.post(API, json={
                "chat_id": BOT_CHAT_ID, "text": ch,
                "parse_mode": "HTML" if html else None,
                "disable_web_page_preview": True})
            r.raise_for_status()
