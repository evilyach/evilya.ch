# evilyach

Personal website — blog platform and resume. Built with FastAPI, Jinja2, PostgreSQL.

## Prerequisites

- Python 3.14+
- [uv](https://docs.astral.sh/uv/)
- Docker (for PostgreSQL)

## Setup

### 1. Install dependencies

Development (includes linting tools):
```sh
uv sync
```

Production (runtime dependencies only):
```sh
uv sync --no-dev
```

### 2. Configure

```sh
cp config.yaml.example config.yaml
```

Edit `config.yaml` and fill in the required values. Generate secrets with:

```sh
# secret_key and ip_salt
python -c "import secrets; print(secrets.token_hex(32))"

# admin_password_hash
python -c "import bcrypt; print(bcrypt.hashpw(b'yourpassword', bcrypt.gensalt()).decode())"
```

### 3. Start the database

```sh
docker compose up -d
```

### 4. Run migrations

```sh
uv run alembic upgrade head
```

### 5. Start the server

```sh
uv run uvicorn app.main:app --reload
```

The site will be available at <http://localhost:8000>.
Admin panel: <http://localhost:8000/admin>.

## Scripts

Seed the database with a test post:
```sh
uv run python scripts/insert.py
```

## Development

Lint and format:
```sh
uv run ruff check
uv run ruff format
```
