# Re:Forma MVP

Re:Forma is a Telegram bot plus Telegram Web App for gentle wellness support, daily micro-practices, a gradually updated psychological profile and HRF points.

This is an MVP foundation, not a medical product. The bot does not diagnose, treat or prescribe supplements.

## Stack

- Backend: Python, FastAPI, aiogram 3, SQLAlchemy, Alembic, PostgreSQL
- AI: OpenAI through `app/services/ai_service.py`, with a local heuristic fallback for demos
- Frontend: React, Vite, TypeScript, Telegram Web App SDK
- Deployment: Docker Compose, ready to adapt for Render, Railway, DigitalOcean or VPS

## Quick Start

```bash
git clone <your-repo-url>
cd reforma
cp backend/.env.example backend/.env
docker-compose up --build
```

API: `http://localhost:8000`

Web App: `http://localhost:5173`

## Telegram Bot Setup

1. Open Telegram and start `@BotFather`.
2. Run `/newbot` and follow the prompts.
3. Copy the bot token.
4. Paste it into `backend/.env`:

```env
BOT_TOKEN=123456:your-token
WEBAPP_URL=https://your-public-webapp-url
OPENAI_API_KEY=sk-your-key
```

For local Telegram testing, expose the frontend with a public HTTPS URL, for example via a tunnel, and set `WEBAPP_URL` to that URL.

## Migrations

Docker Compose runs migrations automatically for `backend` and `bot`.

Manual run:

```bash
cd backend
alembic upgrade head
```

## How To Test The MVP

1. Start services with `docker-compose up --build`.
2. Open your Telegram bot.
3. Send `/start`.
4. Send: `Я устал, нет сил`.
5. The bot saves the message, analyzes state, updates the profile and offers Energy Reboot.
6. Press `Добавить Energy Reboot`.
7. Open the Web App from the Telegram button.
8. Check avatar, energy, stress, mood, tasks, progress and HRF balance.
9. Press `Done` for a task.
10. Send `/balance` and verify that HRF increased.

## Main Commands

- `/start` — create or update Telegram user and show Web App button
- `/checkin` — run a short structured state assessment
- `/profile` — show current state map
- `/tasks` — show today's tasks with Done buttons
- `/balance` — show HRF balance and today's earned HRF
- `/help` — command list
- `/delete_data` — confirm and delete user data

## Check-In Flow

When the bot sees low energy, high stress, weak confidence or possible burnout risk, it offers a short check-in before giving a plan.

The MVP check-in asks:

- energy from 1 to 10
- stress from 1 to 10
- sleep quality
- body tension
- main pressure source
- duration
- desired support

Answers are stored in `checkin_sessions` and `checkin_answers`. After completion, Re:Forma updates the psychological profile using direct user answers, raises confidence for energy/stress/sleep/body signals, and then offers Energy Reboot when appropriate.

## API Endpoints

- `GET /api/users/me`
- `GET /api/profile/me`
- `PATCH /api/profile/me`
- `GET /api/tasks/today`
- `POST /api/tasks/{task_id}/done`
- `GET /api/hrf/balance`
- `GET /api/hrf/transactions`
- `GET /api/webapp/home`
- `GET /api/checkins/latest`
- `POST /api/checkins/start`
- `POST /api/checkins/{session_id}/answer`
- `GET /api/admin/stats` with `X-Admin-Token`
- `GET /privacy`

The Web App sends Telegram `initData` in `X-Telegram-Init-Data`. In development, empty `initData` creates a demo user.

## Privacy And Safety

- Secrets are read only from `.env`.
- Telegram Web App `initData` is verified outside development mode.
- `/delete_data` removes messages, profile, tasks, HRF transactions, recommendations and user row.
- Logs should not include sensitive message contents.
- Supplement reminders must include a disclaimer and are wellness reminders only.

## Project Structure

```text
reforma/
  backend/
    app/
      bot/
      models/
      routers/
      schemas/
      services/
      main.py
    alembic/
    Dockerfile
    requirements.txt
  frontend/
    src/
      api/
      components/
      pages/
      styles/
    Dockerfile
    package.json
  docker-compose.yml
```
