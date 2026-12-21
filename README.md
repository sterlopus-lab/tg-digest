# tg-digest

## Деплой (Portainer + GitHub)
Stacks → Add stack → **Repository**:
- Repository URL: URL репозитория (для приватного: Authentication → логин + PAT с правом read на contents)
- Reference: `refs/heads/main`
- Compose path: `docker-compose.yml`
- Environment variables: по образцу `.env.example` (без `DEDUPE_THRESHOLD` и т.п. — есть значения по умолчанию)
- (опц.) GitOps updates: Polling / Webhook для автообновления при push

## Авторизация Telegram (один раз)
Containers → tg-digest → Console → `/bin/sh` → `python -m app.login`

## Сводка по требованию
В консоли: `python -c "import asyncio; from app.digest import run_digest; asyncio.run(run_digest())"`

Сессия (том tg_digest_data) и ключи = полный доступ к аккаунту. `.env` и `data/` в .gitignore — не коммитить.
