# Bill Splitting App

![CI](https://github.com/tannerzhu2-dev/bill-splitting-app/actions/workflows/ci.yml/badge.svg)

A backend API for splitting bills and receipts between friends. Built as a learning project to practice production-style backend engineering: automated tests, CI, containers, and a real database.

> **Status:** Early development. The API skeleton, tests, CI, and Docker setup are done. Core features are in progress.

## Tech stack

| Area | Tool |
|---|---|
| API | FastAPI (served by uvicorn) |
| Database | PostgreSQL 16 |
| Testing | pytest, FastAPI TestClient |
| Linting | ruff |
| CI | GitHub Actions |
| Containers | Docker, Docker Compose |

## Quick start

Requires [Docker Desktop](https://www.docker.com/products/docker-desktop/).

```bash
git clone https://github.com/tannerzhu2-dev/bill-splitting-app.git
cd bill-splitting-app
docker compose up --build
```

Then open:

- Health check: http://127.0.0.1:8000/health
- Interactive API docs: http://127.0.0.1:8000/docs

Stop everything with `Ctrl+C`, or `docker compose down` (add `-v` to also wipe the database).

## Run without Docker

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Run the tests and linter

```bash
python -m pytest
ruff check .
```

## Run locally

    docker compose up --build

Then open http://127.0.0.1:8000/docs

Both run automatically on every pull request through GitHub Actions.

## Project structure

```
bill-splitting-app/
├── app/                      # FastAPI application
│   └── main.py
├── tests/                    # pytest tests
├── .github/workflows/ci.yml  # CI: ruff + pytest on every PR
├── Dockerfile                # Builds the API image
├── docker-compose.yml        # Runs the API and Postgres together
└── requirements.txt          # Python dependencies
```

## Development workflow

- Work happens on feature branches, never directly on `main`.
- Every change goes through a pull request.
- `main` is protected: a PR must pass the `test` CI check before it can be merged.

## Roadmap

- [x] FastAPI skeleton with `/health` endpoint
- [x] pytest setup
- [x] GitHub Actions CI (ruff + pytest) with branch protection
- [x] Dockerfile
- [x] Docker Compose with Postgres
- [ ] Connect FastAPI to Postgres
- [ ] Groups, expenses, and split calculation endpoints
- [ ] Authentication
- [ ] Deployment (Render or Fly.io) from `main`

## Design decisions

_To be filled in as the project grows: why each tool was chosen, how splits are calculated, and tradeoffs along the way._