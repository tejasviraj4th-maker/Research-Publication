# Research Publications Data Management (Django + PostgreSQL)

**This build includes initial migrations and a clean fixture.**  
No template errors (custom `in_group` filter added). Idempotent demo loader.

## Quick Start (macOS/Linux)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py bootstrap_roles           # creates groups + users + staff
python manage.py load_demo                 # safe demo data loader (idempotent)
python manage.py runserver
```

Accounts:
- Faculty: `faculty1 / pass1234`
- Coordinator: `coordinator1 / pass1234`

## Optional: use Postgres
Set `DATABASE_URL` in `.env` (examples inside). Docker compose provided for local DB.

## Exports
Coordinator view → Export XLSX/PDF.

## Clean Fixture (optional)
If you want fixtures: `python manage.py loaddata publications/fixtures/sample_clean.json`  
(Does **not** create users; relies on `bootstrap_roles`.)

## Deployment
- Env: `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False`, `ALLOWED_HOSTS`, `DATABASE_URL`
- Build: `pip install -r requirements.txt`
- Start: `gunicorn pubs_site.wsgi:application --bind 0.0.0.0:$PORT`
- Static: `python manage.py collectstatic --noinput`

MIT
