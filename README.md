# CyberSafe

**Cyber Security Awareness Platform for Phishing, Digital Arrest Scams, and Malicious Applications.**

A minimal, editorial Django web platform featuring an explainable backend Scam Message Analyzer, three interactive learning modules, a server-scored awareness quiz, and automatic downloadable PDF certificate generation with verification codes.

## Features

- **Minimal Editorial Interface** — Warm off-white (`#F5F4F0`) and pure white (`#FFFFFF`) rounded panels, `#52745E` muted forest green accents, `Plus Jakarta Sans` typography, responsive layouts, smooth CSS & IntersectionObserver transitions, and reduced-motion support.
- **AI Scam Message Analyzer** (`POST /api/analyze/`) — Weighted multi-signal backend engine evaluating URL heuristics, lookalike domains, digital arrest intimidation cues, malicious APK/remote-access lures, credential/OTP harvesting, payment coercion, and benign-alert dampening.
- **Interactive Learning Modules** (`/learning/`) — Phishing Awareness, Digital Arrest Scams, and Malicious Applications with red flags, annotated real-world examples, protective checklists, and persisted completion tracking.
- **Quiz & Automatic PDF Certificate** (`/quiz/`) — 12 DB-backed multiple-choice questions, server-side scoring, detailed answer review, and automatic ReportLab PDF certificates (`CS-YYYY-XXXXXX`) with public verification (`/certificate/verify/<code>/`).
- **Accounts & History** (`/register/`, `/login/`, `/dashboard/`) — Session authentication, guest-to-account lesson sync, saved analysis history, quiz attempt records, and earned certificates.
- **PostgreSQL Ready** — Uses SQLite out of the box and switches cleanly to PostgreSQL via `.env` (`DB_ENGINE=postgresql` or `DATABASE_URL`).

## Local Setup

```powershell
# 1. Activate the virtual environment
.\.venv\Scripts\Activate.ps1

# 2. Run database migrations
python manage.py migrate

# 3. Seed learning modules & quiz questions
python manage.py seed_cybersafe

# 4. Run tests
python manage.py test

# 5. Start the development server
python manage.py runserver
```

## PostgreSQL Configuration

Copy `.env.example` to `.env` and set:

```env
DB_ENGINE=postgresql
POSTGRES_DB=cybersafe
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_password
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
```

Then run `python manage.py migrate` and `python manage.py seed_cybersafe`.
