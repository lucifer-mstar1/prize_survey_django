# Prize Survey (Django + Bootstrap) — UZ/RU/EN + Dark/Light

## Features
- Cool landing page + countdown timer (to start/end)
- Join form: Full name + Surname + Phone (unique) + Age (10–65)
- One phone = one entry (duplicates blocked)
- 5-question fast survey (multi-step UI)
- After survey ends:
  - Confirmed winner: "Congrats" + optional winner photo
  - Others: "Try next time"
- Admin-only:
  - Edit survey start/end time
  - Pick random winner after end time
  - Confirm/Disqualify winner + upload winner photo
  - Export participants to Excel (.xlsx)

## Run locally
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/Mac: source .venv/bin/activate

pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open:
- Site:  http://127.0.0.1:8000/
- Admin: http://127.0.0.1:8000/admin/

## Admin: setup the time window
Admin -> Surveys -> edit:
- start_at
- end_at

## Admin: pick winner
After end time:
- Admin -> Surveys -> select survey -> Action: Pick random winner
Then:
- Admin -> Participants -> open the winner -> set winner_status=CONFIRMED
- Upload winner_photo (optional)

## Admin: export Excel
- Admin -> Participants -> Action: Export selected participants
- Or open: /admin/survey/participant/export-all-xlsx/

## Deploy for FREE with persistent DB + photo storage (Render + Supabase)

This project is ready for:
- **Supabase Postgres** via `DATABASE_URL`
- **Supabase Storage** for `winner_photo` uploads (persistent)

### Step A — Create Supabase resources
1) Create a Supabase project.
2) Create a Storage bucket named **media** and set it to **PUBLIC**.
3) Get these values from Supabase dashboard:
   - `SUPABASE_URL` (looks like `https://xxxx.supabase.co`)
   - `SUPABASE_SERVICE_ROLE_KEY` (keep secret!)
   - Postgres connection string (use it as `DATABASE_URL`)

> IMPORTANT: Use the **Service Role key** only on the server (Render env vars). Never expose it in frontend code.

### Step B — Deploy on Render
1) Push this project to GitHub.
2) Render -> New -> Web Service -> connect your repo
3) Set:
   - Build command:
     `pip install -r requirements.txt && python manage.py migrate && python manage.py collectstatic --noinput`
   - Start command:
     `gunicorn prizesurvey.wsgi:application`

4) Add Environment Variables in Render:
- `SECRET_KEY` = a long random string
- `DEBUG` = `0`
- `ALLOWED_HOSTS` = `YOUR-SERVICE.onrender.com`
- `CSRF_TRUSTED_ORIGINS` = `https://YOUR-SERVICE.onrender.com`
- `DATABASE_URL` = Supabase Postgres connection string
- `SUPABASE_URL` = your Supabase URL
- `SUPABASE_SERVICE_ROLE_KEY` = your Supabase service role key
- `SUPABASE_BUCKET` = `media`

5) Deploy.

### Winner photo persistence
On free hosts, local filesystem is not persistent. With Supabase Storage, uploaded winner photos will stay safe.
