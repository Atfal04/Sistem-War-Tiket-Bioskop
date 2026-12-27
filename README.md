# War Ticket Bioskop

Butuh Python 3.10+, Node.js 18+, dan MySQL (atau MariaDB dari XAMPP).

## 1. Backend (terminal 1)
    cd backend
    python -m venv .venv
    .venv\Scripts\activate          # Windows. Mac/Linux: source .venv/bin/activate
    pip install -r requirements.txt
    copy .env.example .env          # Mac/Linux: cp .env.example .env
Isi `.env`: password MySQL, SECRET_TOKEN (min. 32 karakter), ADMIN_PASSWORD (min. 8).

    python check_env.py
    python create_db.py
    alembic upgrade head
    python seed.py
    python isi_film.py              # 16 film (10 tayang, 6 akan tayang)
    python run.py

Swagger: http://localhost:8000/docs  ·  Tes: `pytest`

## 2. WebSocket (terminal 2)
    cd websocket-server
    npm install
    npm start

## 3. Frontend (terminal 3)
    cd frontend
    copy .env.example .env.local    # Mac/Linux: cp
    npm install
    npm run dev

Buka http://localhost:3000. Admin: ADMIN_EMAIL dan ADMIN_PASSWORD dari backend/.env.

## Demo retry dan fallback
Set `AI_FAIL_MODE=temporary` atau `always` di `.env`, restart backend, kirim ulasan lewat
Swagger (`POST /api/films/{id}/reviews`), lalu lihat `backend/logs/resilience.jsonl`.

## Letak materi
| Materi | File |
|---|---|
| 1 Audit log | audit_log/tracker.py, middleware di main.py |
| 2-3 SOLID | business_logic/ (payments, reports, service), tests/test_units.py |
| 4 Env | config.py, check_env.py, .env.example |
| 5 Layered | presentation/, business_logic/, data_access/ |
| Database | models/entities.py, migrations/ |
| 6 REST API | presentation/routes.py, schemas/dto.py |
| 7 AI Evaluator | ai_evaluator/evaluator.py |
| 8 Retry/Fallback | retry_fallback/resilient.py |
