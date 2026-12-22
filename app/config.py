import os

API_ID = int(os.environ["TG_API_ID"])
API_HASH = os.environ["TG_API_HASH"]
BOT_TOKEN = os.environ["BOT_TOKEN"]
BOT_CHAT_ID = os.environ["BOT_CHAT_ID"]
LLM_API_KEY = os.environ["DEEPSEEK_API_KEY"]
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.deepseek.com")
LLM_MODEL = os.getenv("LLM_MODEL", "deepseek-chat")
DIGEST_HOUR = int(os.getenv("DIGEST_HOUR", "9"))
DEDUPE_THRESHOLD = float(os.getenv("DEDUPE_THRESHOLD", "0.55"))
RETENTION_DAYS = int(os.getenv("RETENTION_DAYS", "14"))
SESSION_PATH = "/data/tg.session"
DB_PATH = "/data/posts.db"
BACKFILL_HOURS = int(os.getenv("BACKFILL_HOURS", "36"))
