# HubSpot Deals ETL (DLT)

This repository implements a small ETL service that extracts HubSpot Deals (CRM v3)
and writes them to a PostgreSQL destination using `dlt` pipelines. It provides a
small HTTP API to schedule scans, check results, and inspect health.

This README documents how to run the project locally (virtualenv or Docker), run
the unit tests, and how the API works. It also lists implementation notes and
next steps.

---

## Contents
- **Service**: FastAPI application (entry: `main.py`).
- **Extraction**: `app/extraction_service.py` orchestrates `dlt` pipelines.
- **HubSpot client**: `app/hubspot_api_service.py` (rate limiting + retries).
- **Data source**: `app/data_source.py` contains the streaming resource and
	checkpoint & scan-status persistence (`./state/<tenant>/<scan_id>/`).
- **Tests**: `tests/` and CI workflow in `.github/workflows/ci.yml`.

---

## Prerequisites
- Python 3.11
- Docker & Docker Compose (for containerized local run)
- (Optional) A HubSpot Private App access token with scope `crm.objects.deals.read`
- (Optional) A running PostgreSQL instance (Docker Compose provides one)

---

## Local development (recommended)

1. Clone the repo and change directory:

```bash
cd "d:/Hubspot DLT/hubspot-deals-etl"
```

2. Create and activate a virtual environment (Windows example):

```powershell
python -m venv .venv
.venv\Scripts\activate
```

3. Install runtime dependencies:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

4. Install test dependencies (optional, for running unit tests locally):

```bash
pip install -r requirements-test.txt
```

5. Create an environment file from the example and edit values:

```bash
copy .env.example .env
# edit .env and set API_TOKEN, POSTGRES_*, and HUBSPOT_* values as needed
```

6. Start the app locally (uvicorn):

```bash
uvicorn main:app --host 0.0.0.0 --port 5200
```

Or simply run:

```bash
python main.py
```

The service will be available at `http://localhost:5200`.

---

## Docker (development) using Docker Compose

The repository includes a `Dockerfile` and `docker-compose.yml` for development.
Compose will start the API and a Postgres database and mount `./state` into the
container so checkpoints persist across restarts.

Start services:

```bash
docker compose up --build
```

Services:
- `app_dev` — API on host port `5200`
- `db` — Postgres on host port `5432`

Notes:
- `.env` values will be used by the container; set `API_TOKEN` before starting
	to avoid using the default `test-token` in development.
- Checkpoints and scan status files are stored in `./state/<tenant>/<scan_id>/`.

---

## API

Authentication: a simple bearer token using the `API_TOKEN` environment value.

1) Health

- GET /health

Returns JSON: `{"status":"ok|degraded","db":bool,"dlt":bool,"state_dir":bool}`

Example:

```bash
curl http://localhost:5200/health
```

2) Start a scan

- POST /scans/start
- Body JSON: see `StartScanRequest` in `main.py`:
	- `tenant_id` (string)
	- `scan_id` (optional string)
	- `hubspot_access_token` (string)
	- `properties` (comma-separated string)
	- `limit` (int), `archived` (bool), `checkpoint_every_pages` (int)

This endpoint schedules a background scan and returns immediately with
`{"scan_id": "...", "status": "scheduled"}`. The scan runs in the same
process using FastAPI `BackgroundTasks` and persists progress under `./state`.

Example (curl):

```bash
curl -X POST http://localhost:5200/scans/start \
	-H "Authorization: Bearer $API_TOKEN" \
	-H "Content-Type: application/json" \
	-d '{"tenant_id":"demo","hubspot_access_token":"<HUBSPOT_TOKEN>"}'
```

3) Get scan results / status

- GET /scans/results?scan_id=<id>&tenant_id=<tenant>

If the scan is still running you'll get status information from the persisted
scan status file. When completed the endpoint returns `deals_extracted` if
available or a DB-backed count as fallback.

Example:

```bash
curl "http://localhost:5200/scans/results?scan_id=scan_xxx&tenant_id=demo" \
	-H "Authorization: Bearer $API_TOKEN"
```

---

## Tests & CI

- Unit tests are in `tests/`. I added a minimal suite and a GitHub Actions
	workflow (`.github/workflows/ci.yml`) that runs `pytest`.
- Run locally:

```bash
pip install -r requirements-test.txt
python -m pytest -q
```

When you push the branch, GitHub Actions will run the same tests automatically.

---

## Implementation notes (what I changed)

- Started app with `uvicorn` in `Dockerfile` and added a `__main__` uvicorn
	fallback so `python main.py` works locally.
- `/scans/start` was modified to schedule scans via `BackgroundTasks` and run
	them in background via `ExtractionService.run_scan()`.
- Checkpoints and scan status are saved to `./state/<tenant>/<scan_id>/`.
- `app/extraction_service.py` now lazily imports `dlt` so tests/CI do not need
	the full `dlt` package installed unless you run actual pipelines.
- `get_results()` will consult the persisted scan status before falling back to
	a DB count using the configured `DLT_SCHEMA_NAME`.
- Added basic logging and a health endpoint that checks DB connectivity,
	DLT importability (presence of `dlt` package), and `./state` directory.
- Added unit tests and `requirements-test.txt` and a CI workflow.

---

## Known limitations & next steps

- Checkpoint storage currently uses the filesystem under `./state` — consider
	moving checkpoints into Postgres for higher durability if you run multiple
	replicas or a distributed deployment.
- The service uses a simple static `API_TOKEN` for auth. For production, use
	stronger API auth or an identity provider.
- Background scans run in-process; for higher scale or reliability, run
	background workers (Celery/RQ) and persist job state in a database/queue.

---

## Demo / verification checklist (recommended before submission)

1. Create `.env` and set `API_TOKEN` + DB/HUBSPOT values.
2. Start services: `docker compose up --build` or run `python main.py`.
3. Check health: `GET /health` (expect `status: ok` when DB and `dlt` are
	 available).
4. Start a scan using the API (see curl above). The API returns `scheduled`.
5. Poll `/scans/results` until `status: completed` or check `./state/<tenant>/<scan_id>/scan_status.json`.
6. Inspect the `hubspot_deals` table in Postgres to confirm records.

---

If you'd like, I can:
- run a live demo here (requires Docker and valid HubSpot token), or
- switch checkpoint persistence to Postgres, or
- add more comprehensive integration tests that spin up a test Postgres and
	use a mocked HubSpot API.

Thanks — let me know which of the optional follow-ups you'd like me to do.

