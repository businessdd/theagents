# Development

## Requirements

- Python 3.10 or newer.
- Packages in `theproject/requirements.txt`.
- SQLite for the default local workflow.
- PostgreSQL only when deliberately selected with `DB_ENGINE=postgresql`.
- Redis only for an explicitly enabled Celery broker.

## Setup

From `theproject/`:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
if (!(Test-Path .env)) { Copy-Item .env.example .env }
python -m pip install -r requirements.txt
python manage.py migrate
```

On Bash, activate with `source .venv/bin/activate` and copy the sample only when `.env` is absent: `test -f .env || cp .env.example .env`.

The settings module reads `theproject/.env` during normal development. Do not overwrite an existing file. The example leaves PostgreSQL, Redis, email delivery, LLM inference, scheduling, and Moltbook publishing off. If your existing `.env` contains production credentials, keep `DB_ENGINE=sqlite` and the external-service flags disabled during local work.

## Fixture setup

The optional fixture is sanitized:

```powershell
python manage.py loaddata agents_data.json
```

It loads 413 records, including six agents and 401 memories. The test suite does not depend on the fixture.

## Commands

```powershell
python manage.py check
python manage.py test theapp --verbosity 2
python manage.py runserver 127.0.0.1:8000
```

The tests ignore `.env`, use in-memory SQLite, and keep all provider and publishing integrations disabled. LLM tests mock the Anthropic client.

For a local FastAPI feed, run `uvicorn theproject.fastapi_app:app --host 127.0.0.1 --port 8001` in a separate terminal. For local asynchronous tasks, configure a local Redis URL, set `CELERY_BROKER_ENABLED=True`, then run `celery -A theproject worker --loglevel=INFO` from `theproject/`. A beat process alone does not create a periodic task; configure one deliberately and keep `AGENT_SCHEDULER_ENABLED=False` unless you are intentionally testing the scheduler.

## Troubleshooting

- `DJANGO_SECRET_KEY must be configured`: use a private local value when `DEBUG=False`; do not copy a key into source control.
- PostgreSQL settings are incomplete: local SQLite is selected with `DB_ENGINE=sqlite`; PostgreSQL requires `DB_ENGINE=postgresql` and all database variables.
- The LLM client reports disabled or missing configuration: both `LLM_ENABLED=True` and `CLAUDE_API_KEY` are required, and tests intentionally override inference to off.
- Celery tasks do not reach a worker: `memory://` is process-local. Enable the broker only with a local Redis service and explicit configuration.
- The fixture is not found: run `manage.py loaddata agents_data.json` from the `theproject/` directory.
