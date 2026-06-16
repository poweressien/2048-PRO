# 2048 Pro — Play & Earn 🎮🪙

A full-stack, production-ready **Play & Earn** web game built with Django + PostgreSQL. Players merge tiles, earn coins, and withdraw real money to Nigerian banks.

---

## ✨ Features

### Gameplay
- Classic 2048 on a 4×4 grid with infinite tile doubling
- Smooth CSS animations — tile pop, bounce, merge effects
- Particle explosions (fire, lightning, galaxy) for big merges
- Floating reaction texts: "Brooo 😹", "LEGEND 👑", "GOD MODE ⚡"
- Combo multiplier system (×2, ×3, ×5)
- One-shot Undo button (server-validated)
- Swipe controls (mobile) + arrow keys (desktop)
- Web Audio API sound effects with mute/volume control
- Screen shake and haptic vibration on big merges

### 9 Themes
Dark, Light, Neon, Galaxy, Fire, Ice, Cyberpunk, Golden, Retro

### Accounts & Profile
- Email/password registration & login
- Profile page with avatar upload
- Stats: best score, best tile, total games, win count, combo record
- Referral system with unique codes (earn 50 coins per referral)

### Economy
- Every 100 points = 1 coin (configurable)
- Daily rewards with streak bonuses
- Lucky Wheel (spin once/day) — coins, multipliers, jackpot
- Daily & weekly missions
- Achievement system with coin rewards
- In-game shop: themes, effects, sound packs

### Leaderboards
- Daily, weekly, monthly, all-time rankings
- Live updates via WebSocket (Django Channels)

### Withdrawals
- Request payout to Nigerian banks (GTBank, Opay, PalmPay, Kuda, etc.)
- Admin approve/reject workflow
- Email notifications on status change

### Admin Dashboard
- Custom staff dashboard at `/dashboard/`
- Django admin at `/admin/`
- Manage users, withdrawals, achievements, missions, shop items

### Security
- CSRF protection on all forms/APIs
- JWT authentication for REST API
- Anti-cheat middleware (rate limiting, suspicious activity flagging)
- Server-side score validation
- IP monitoring via Django cache

### PWA
- Installable as mobile app
- Service worker for offline support (gameplay state cached locally)

---

## 🚀 Quick Start (Local)

### Option A — Docker (Recommended)
```bash
git clone <repo>
cd 2048pro
cp .env.example .env          # Edit values if needed
docker-compose up --build
# In another terminal:
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py seed_data
docker-compose exec web python manage.py createsuperuser
```
Visit **http://localhost:8000**

### Option B — Manual
```bash
# 1. Create and activate virtualenv
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set environment variables
cp .env.example .env
# Edit .env — set DATABASE_URL, REDIS_URL, SECRET_KEY

# 4. Run migrations
python manage.py migrate

# 5. Seed initial data (achievements, shop, wheel prizes, missions)
python manage.py seed_data

# 6. Create superuser
python manage.py createsuperuser

# 7. Collect static files
python manage.py collectstatic --noinput

# 8. Start the dev server
python manage.py runserver

# 9. (Optional) Start Celery worker for background tasks
celery -A game2048 worker --loglevel=info

# 10. (Optional) Start Celery beat for scheduled tasks
celery -A game2048 beat --loglevel=info
```

---

## ☁️ Deploy to Render.com

1. Push code to a GitHub/GitLab repo
2. Go to [render.com](https://render.com) → New → Blueprint
3. Select your repo — Render reads `render.yaml` automatically
4. Set the following environment variables in the Render dashboard:
   - `SECRET_KEY` — generate a strong random key
   - `EMAIL_HOST_USER` / `EMAIL_HOST_PASSWORD` — Gmail or SMTP creds
   - `ALLOWED_HOSTS` — your Render domain, e.g. `2048pro.onrender.com`
5. Deploy — Render auto-runs migrations and collectstatic

---

## 🗂 Project Structure

```
2048pro/
├── accounts/          # User model, auth, profiles, withdrawals
├── game/              # Game sessions, moves, score submission
├── leaderboard/       # Rankings, WebSocket consumer
├── rewards/           # Daily rewards, lucky wheel, missions
├── shop/              # In-game store, purchases
├── admin_panel/       # Staff dashboard
├── api/               # DRF REST endpoints + JWT
├── game2048/          # Django project settings, URLs, middleware
├── templates/         # All HTML templates
├── static/            # CSS, JS, manifest
│   ├── css/main.css   # All site styles + 9 themes
│   ├── css/game.css   # Game-specific styles + animations
│   ├── js/game.js     # Full 2048 game engine (vanilla JS)
│   ├── js/sw.js       # Service worker (PWA)
│   └── js/base.js     # Site-wide utilities
├── requirements.txt
├── render.yaml        # Render.com deployment config
├── docker-compose.yml # Local dev with Postgres + Redis
├── Dockerfile
└── manage.py
```

---

## 🔑 Key URLs

| URL | Description |
|-----|-------------|
| `/` | Landing page |
| `/accounts/register/` | Sign up |
| `/accounts/login/` | Sign in |
| `/game/` | Play the game |
| `/leaderboard/` | Global rankings |
| `/rewards/` | Daily reward + wheel + missions |
| `/shop/` | In-game store |
| `/accounts/profile/` | User profile & stats |
| `/accounts/withdraw/` | Request withdrawal |
| `/dashboard/` | Staff admin panel |
| `/admin/` | Django admin |
| `/api/leaderboard/` | REST leaderboard endpoint |
| `/api/profile/` | REST profile endpoint |
| `ws://host/ws/leaderboard/` | Live leaderboard WebSocket |

---

## ⚙️ Configuration (`.env`)

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | Django secret key | — |
| `DEBUG` | Debug mode | `False` |
| `DATABASE_URL` | PostgreSQL connection string | sqlite |
| `REDIS_URL` | Redis connection string | local |
| `EMAIL_HOST_USER` | SMTP email address | — |
| `EMAIL_HOST_PASSWORD` | SMTP password / app password | — |
| `MIN_WITHDRAWAL_AMOUNT` | Minimum coins to withdraw | `1000` |
| `POINTS_TO_COIN_RATE` | Points needed per coin | `100` |
| `COIN_TO_NAIRA_RATE` | Naira value per coin | `0.01` |
| `SITE_URL` | Full site URL for referral links | `http://localhost:8000` |

---

## 🧪 Run Tests

```bash
python manage.py test game accounts leaderboard
```

---

## 📋 Management Commands

```bash
# Seed achievements, shop items, wheel prizes, missions
python manage.py seed_data

# Standard Django commands
python manage.py migrate
python manage.py createsuperuser
python manage.py collectstatic
```

---

## 🔧 Celery Scheduled Tasks

Configure in Django Admin → Periodic Tasks (django-celery-beat):

| Task | Schedule |
|------|----------|
| `game.tasks.reset_daily_leaderboard` | Daily midnight |
| `game.tasks.reset_weekly_leaderboard` | Monday midnight |
| `game.tasks.update_user_earnings` | Every hour |
| `game.tasks.send_daily_reminder_notifications` | Daily 9am |
| `game.tasks.cleanup_inactive_sessions` | Daily 3am |

---

## 💸 Supported Payment Methods

Opay · PalmPay · Moniepoint · Kuda · Access Bank · UBA · GTBank · Zenith Bank · First Bank · PayPal · Wise

---

## 🛡️ Anti-Cheat

- All scores are validated server-side before being saved
- Rate limiting on game API endpoints (50 req/min)
- Suspicious users are flagged and score submissions rejected
- Session tokens prevent replay attacks
- Django CSRF protection on all state-changing endpoints

---

Built with ❤️ for Nigerian gamers.
