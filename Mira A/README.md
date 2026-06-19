# MIRA Health Predictor


## What it does

Three independent record types, each automatically screened by its own model on every
Create/Update:

| Panel | Fields | AI output |
|---|---|---|
| **Blood Panel** | Glucose, Haemoglobin, Cholesterol | Risk level (low/moderate/high) + remarks |
| **CBC Panel** | Platelets, RBC, WBC | Risk level (low/moderate/high) + remarks |
| **Symptom Checker** | Temperature, cough, sore throat, runny nose, body ache, fatigue, headache, days of symptoms | Condition (Healthy / Common Cold / Fever / Influenza) + remarks |

The **Dashboard** aggregates all three: total records per panel, a risk-by-panel chart, a
symptom-outcome breakdown, parameter averages, and recent activity feeds.

## Tech stack and why

**Backend: Flask, using an application factory + Blueprints.** Each panel (`routes/patients.py`,
`routes/cbc.py`, `routes/symptoms.py`) is a self-contained blueprint exposing both HTML pages
and a JSON REST API; `routes/dashboard.py` aggregates across all three. This keeps the three
prediction domains decoupled — a panel can be added or removed without touching the others —
while sharing one app, one database file, and one design system.

**Frontend: server-rendered HTML (Jinja2) + Bootstrap 5**, with **Chart.js** (CDN, no extra
Python dependency) for the dashboard's bar and doughnut charts. Keeps the whole stack in
Python and fast to demo, with no separate frontend build step.

**Storage: SQLite (`sqlite3`, standard library)** — one file, three tables (`patients`,
`cbc_records`, `symptom_checks`), all queries parameterised against SQL injection.

**AI/ML:** three independently trained scikit-learn `RandomForestClassifier` models (one
per panel), each with an optional external-API switch. See below.

## How the AI/ML prediction works

Each panel follows the same pattern, implemented in `ai_engine/<panel>/`:

1. **`rules.py`** — evidence-based reference ranges/thresholds for that panel (e.g. glucose
   >125 mg/dL = diabetes-range). Used both to label synthetic training data and to build the
   plain-English explanation in Remarks, so the two never disagree.
2. **`train_model.py`** — generates a synthetic dataset spanning the realistic clinical range
   for each feature, labels it via `rules.py`, and trains a `RandomForestClassifier` using the
   shared routine in `ai_engine/trainer.py` (this one file holds the actual scikit-learn
   training/evaluation/saving logic so it isn't duplicated three times over).
3. **`predictor.py`** — the integration point used by the routes. If `HEALTH_AI_API_URL` and
   `HEALTH_AI_API_KEY` are set (`.env.example`), it POSTs to that external API first; on any
   failure (or if unset) it falls back to the locally trained model plus the rule-based
   explanation.

If a model file doesn't exist yet (fresh clone), it's trained automatically the first time a
prediction is needed — no manual training step required.

## Project structure

```
app.py                     Flask application factory, registers all blueprints
wsgi.py / Procfile           Production WSGI entry point (Gunicorn)
config.py                    Centralised configuration (env vars)

database/
  __init__.py                 Connection helper + schema (all 3 tables)
  patients_repo.py            Blood panel CRUD + aggregate queries
  cbc_repo.py                 CBC panel CRUD + aggregate queries
  symptoms_repo.py            Symptom checker CRUD + aggregate queries

validators/
  common.py                   Shared name/DOB/email/numeric validators
  patient.py / cbc.py / symptom.py   Per-panel validation rules

ai_engine/
  trainer.py                   Shared train/evaluate/save routine
  blood/   rules.py, train_model.py, predictor.py
  cbc/     rules.py, train_model.py, predictor.py
  symptom/ rules.py, train_model.py, predictor.py

routes/
  dashboard.py                 Aggregated stats (HTML + JSON)
  patients.py / cbc.py / symptoms.py   HTML CRUD + JSON API per panel

templates/                    Jinja2 templates (Bootstrap-based UI)
static/css/style.css           Design system (clinical teal theme, risk badges, charts)
```

## Running it locally

```bash
python -m venv venv
source venv/bin/activate        # venv\Scripts\activate on Windows
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000`. The database and all three models are created automatically
on first run.

## Running with a WSGI server (production)

The dev server (`python app.py`) is fine for local testing but isn't meant for production —
it's single-threaded and not hardened against real traffic. `wsgi.py` exposes the same Flask
app for a real WSGI server:

```bash
pip install -r requirements.txt     # gunicorn is already included
gunicorn wsgi:app --workers 4 --bind 0.0.0.0:8000
```

`Procfile` (used by Heroku/Render and similar platforms) is already set up to run that same
command automatically — just push the repo and the platform picks it up. On Windows, Gunicorn
isn't available; use `waitress` instead (`pip install waitress`, then
`waitress-serve --listen=0.0.0.0:8000 wsgi:app`).

## REST API reference

Every panel exposes the same shape of API at its own prefix:

| Method | Path | Description |
|---|---|---|
| GET | `/api/patients`, `/api/cbc`, `/api/symptoms` | List all records |
| GET | `.../<id>` | Get one record |
| POST | `/api/patients`, `/api/cbc`, `/api/symptoms` | Create (JSON body) |
| PUT | `.../<id>` | Update (JSON body) |
| DELETE | `.../<id>` | Delete |
| GET | `/api/dashboard/stats` | Aggregated stats across all panels |

```bash
curl -X POST http://127.0.0.1:5000/api/symptoms \
  -H "Content-Type: application/json" \
  -d '{"full_name":"Jane Doe","date_of_birth":"1990-01-01","email":"jane@example.com",
       "temperature":102.3,"days_of_symptoms":3,"cough":true,"body_ache":true,
       "fatigue":true,"sore_throat":false,"runny_nose":false,"headache":false}'
```
