import html
import json
import re
import anthropic
from . import db
from .config import DIGEST_MODEL, DEDUPE_THRESHOLD, RETENTION_DAYS
from .dedupe import cluster
from .notify import send

client = anthropic.AsyncAnthropic()
MAX_CLUSTERS = 400

PROMPT = """Ты редактор ежедневной сводки новостей о полиграфии (печать, широкоформатная печать, оборудование, материалы, рынок, выставки).
Ниже пронумерованные новости из разных каналов; часть из них про одно и то же событие.
Задача:
1. Объедини новости про одно событие (даже если написаны разными словами).
2. Выброси рекламу, розыгрыши, вакансии и пустые посты без новости.
3. Сгруппируй по 3-7 тематическим разделам, внутри разделов важное выше.
4. Каждая новость: 1-2 предложения по-русски, только факты из текста.
Верни ТОЛЬКО JSON без пояснений:
{"sections":[{"title":"...","items":[{"text":"...","ids":[номера исходных новостей]}]}]}

Новости:
"""


async def _ask(clusters) -> dict:
    lines = []
    for i, cl in enumerate(clusters):
        src = ", ".join(sorted({m["channel"] for m in cl["members"]}))
        lines.append(f"[{i}] ({src}) {cl['rep']['text'][:600]}")
    resp = await client.messages.create(
        model=DIGEST_MODEL, max_tokens=8000,
        messages=[{"role": "user", "content": PROMPT + "\n\n".join(lines)}])
    raw = resp.content[0].text
    raw = re.search(r"\{.*\}", raw, re.S).group(0)
    return json.loads(raw)


def _render(data, clusters) -> str:
    out = []
    for sec in data["sections"]:
        out.append(f"\n<b>{html.escape(sec['title'])}</b>")
        for it in sec["items"]:
            links = []
            for n, i in enumerate(it["ids"][:3], 1):
                if 0 <= i < len(clusters):
                    ch = html.escape(clusters[i]["rep"]["channel"])
                    links.append(f'<a href="{clusters[i]["rep"]["url"]}">{ch}</a>')
            out.append(f"• {html.escape(it['text'])} ({', '.join(links)})")
    return "\n".join(out)


async def run_digest():
    posts = db.pending()
    if not posts:
        return
    clusters = cluster(posts, DEDUPE_THRESHOLD)[:MAX_CLUSTERS]
    try:
        data = await _ask(clusters)
        text = f"📰 <b>Полиграфия: сводка за сутки</b> "\
               f"({len(posts)} постов → {len(clusters)} уникальных)\n" + \
               _render(data, clusters)
    except Exception as e:  # запасной вариант без LLM
        text = f"📰 Сводка (без LLM: {html.escape(str(e))[:100]})\n" + "\n".join(
            f'• {html.escape(c["rep"]["text"][:200])} '
            f'(<a href="{c["rep"]["url"]}">{html.escape(c["rep"]["channel"])}</a>)'
            for c in clusters)
    await send(text)
    db.mark_digested()
    db.cleanup(RETENTION_DAYS)
