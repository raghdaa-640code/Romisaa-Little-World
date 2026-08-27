# Romisaa's Little World ❤️

A private, animated Arabic/RTL personal memory website built with Django.

## Faable deployment

This package is prepared for **Faable Deploy**:
- Django is detected from `requirements.txt` + `manage.py` + `romisaa_world/wsgi.py`.
- `runtime.txt` pins Python 3.12.
- `faable.json` runs migrations, optionally creates the admin user, collects static files, then starts Gunicorn on Faable's `$PORT`.
- WhiteNoise serves collected static files.
- Faable's HTTPS proxy is configured through `SECURE_PROXY_SSL_HEADER`.
- Faable hosts are allowed by default (`*.faable.link` and `*.faable.app`).

### Recommended Faable secrets

Set these in the Faable app settings before deploying:

```text
DJANGO_SECRET_KEY=<long-random-secret>
DJANGO_ADMIN_USERNAME=romisaa
DJANGO_ADMIN_PASSWORD=<strong-password>
DJANGO_ADMIN_EMAIL=your-email@example.com
```

Optional:
```text
DJANGO_ALLOWED_HOSTS=.faable.link,.faable.app,your-domain.com
DJANGO_CSRF_TRUSTED_ORIGINS=https://*.faable.link,https://*.faable.app,https://your-domain.com
DJANGO_SECURE_SSL_REDIRECT=True
```

The `bootstrap_admin` deployment command creates/updates the admin account from the three `DJANGO_ADMIN_*` variables.

## Important storage note

The current app uses SQLite and local `media/` storage. Faable's filesystem is **ephemeral**, so data and uploaded images stored only on disk can disappear after redeploys/restarts. The app can run this way for testing, but for permanent memories/photos use an external PostgreSQL database and persistent object storage.

## Local setup

```bat
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_quotes
python manage.py runserver
```

Open http://127.0.0.1:8000/

## Features

- Secure Django login/logout and protected pages
- Personal dashboard with dynamic quotes
- Albums and multi-image upload with previews/progress
- Public/private photos; private files are served through an authenticated endpoint
- Extra PIN-protected private area
- Diary with mood, tags, search and private entries
- Calendar with day/week/month views
- Server-side event conflict detection
- Latest memories and On this day
- Toast notifications
- Light/Dark theme
- Responsive Arabic RTL UI
- SQLite for local development
# Faable redeploy
