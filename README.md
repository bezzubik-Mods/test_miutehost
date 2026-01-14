# MuteHost (Teahost-like) — bot + API

This project is a practical “full host” skeleton inspired by the structure/capabilities of `teahost-bot`,
implemented as a 2-service architecture:

- `api/` — FastAPI backend (users, plans, servers, billing, admin, maintenance/ban/outage)
- `bot/` — Telegram bot (aiogram v3) that operates the host via the API

## Implemented
User:
- Registration on first /start
- Balance (internal ledger)
- Plans (tariffs) and create server from a plan
- List servers, open server, actions (start/stop/restart/logs/delete)
- Maintenance mode awareness (API returns 503 on create)

Admin:
- Admin list (via env ADMIN_IDS)
- Maintenance on/off + message
- Outage banner on/off + message
- Ban/unban users

Provisioning:
- Docker engine backend (default): creates containers on same machine as API
- Pterodactyl backend (optional): create/delete scaffold via Application API (power/logs TODO)

Billing:
- Invoice creation + marking paid (manual provider scaffold)

## Quick start (Docker Compose)
```bash
cp .env.example .env
# edit .env (BOT_TOKEN, SERVICE_TOKEN, ADMIN_IDS)
docker compose up --build
```

API docs: http://localhost:8080/docs

## Run without Docker (Python)
API:
```bash
cd api
python -m venv venv && . venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8080
```
Bot:
```bash
cd bot
python -m venv venv && . venv/bin/activate
pip install -r requirements.txt
python -m app.main
```
