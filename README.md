# Causal Uplift & Intervention Engine

**Portfolio project | Decision science · causal machine learning · experimentation · marketing analytics**

An end-to-end demonstration using Kevin Hillstrom's randomized email experiment (64,000 customer observations). Estimate who may respond incrementally to an email, compare campaigns, recommend an action under a contact cap, and evaluate interventions on held-out randomized data.

**Result:** both email campaigns increased average conversion in the experiment. However, the validation-selected personalized policy did not outperform simpler baselines on the held-out split. The project reports that result transparently and supports a decision to collect further randomized evidence before deployment.

![Experiment overview](reports/experiment_overview.png)

## Run the project (Windows)

1. Install Python 3.12, extract this archive, and open the folder in VS Code.
2. For an immediate preview, double-click `dashboard/index.html`. It is self-contained and includes actual model evaluation and an interactive scenario explorer. No Python setup is needed for charts.
3. Double-click `setup_windows.bat` to create a virtual environment, install dependencies and populate the SQLite database. This requires internet to install Python packages.
4. Double-click `run_windows.bat` and visit http://127.0.0.1:8000 (dashboard) or http://127.0.0.1:8000/docs (interactive API documentation).

Alternatively, run in the VS Code PowerShell terminal:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m database.ingestion
.venv\Scripts\python.exe -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

On macOS/Linux, use `python3.12 -m venv .venv` and `.venv/bin/python` for the same commands.

### Reproduce everything

```powershell
.venv\Scripts\python.exe run_all.py
.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The archive includes trained models, the original CSV, held-out scoring data, and pre-generated reports. Reproduction replaces generated artifacts; it uses deterministic splits and a fixed random seed. The pipeline takes a short time on a typical laptop; installation time varies. The bundled `joblib` artifact is intended only for the pinned versions and should never be replaced with an untrusted pickle/joblib file. Retraining locally is an option.

## Architecture

```mermaid
flowchart TD
    A[Raw Hillstrom CSV] --> B[Data audit and EDA]
    B --> C[Randomized experiment checks]
    C --> D[Stratified train validation test split]
    D --> E[S T X learners and baselines]
    E --> F[Validation AUUC selection]
    F --> G[Held-out IPW evaluation]
    F --> H[Versioned scoring model]
    H --> I[FastAPI scoring and intervention policy]
    I --> J[(SQLite or PostgreSQL)]
    G --> K[Dashboard and Power BI source tables]
    J --> K
```

## Key findings

| Experiment | Observed conversion rate | Difference from control |
|---|---:|---:|
| No email | 0.573% | — |
| Men's email | 1.253% | +0.681 pp |
| Women's email | 0.884% | +0.311 pp |

The experiment contains 578 conversions (0.903%). The train/validation/test sizes are 38,400 / 12,800 / 12,800. The model predictors are restricted to the eight pre-campaign features; `segment` is assigned treatment and `visit`, `conversion`, `spend` are excluded from predictors. A model is selected by validation AUUC for each comparison. Test metrics are reported for the selected model, the constant ATE ranking and traditional purchase-propensity ranking. Financial policies are assessed with randomized assignment probabilities 1/3 per action, and 95% bootstrap intervals.

Read [the technical report](reports/final_results.md) for the actual outcome, [the phase notes](docs/phase_notes.md) for the decision log, and [interview preparation](docs/interview_preparation.md) before using this portfolio in applications.

## Project contents

| Location | Purpose |
|---|---|
| `data/raw/hillstrom.csv` | Unchanged source data |
| `data/processed/` | Split manifest and test recommendations |
| `src/` | Audit, EDA, experiment statistics, meta-learners, evaluation and decision engine |
| `models/uplift.joblib` | Fitted model bundle |
| `notebooks/01_walkthrough.ipynb` | Guided project walkthrough |
| `database/` | Schema, ingestion, SQL analysis, storage adapters |
| `api/` | FastAPI scoring, Pydantic validation and storage |
| `dashboard/index.html` | Runnable offline dashboard and live scoring form when served |
| `dashboard/POWER_BI_SETUP.md` | Steps and DAX for building a native Power BI report |
| `reports/` | Measured results, plots, tables and policy sensitivities |
| `tests/` | Unit and integration checks |
| `docs/` | Business problem, dataset dictionary, causal method, phase notes, interview guide |
| `.github/workflows/checks.yml` | Tests on push / pull request (when committed to GitHub) |

## Use PostgreSQL / Docker (optional)

The default uses SQLite so the project runs without setting up an external database. PostgreSQL uses the same schema and a psycopg adapter. For a local PostgreSQL server, install `requirements-postgres.txt`, create a database, and set `DATABASE_URL` to your connection URI, then run ingestion and the API. With Docker Desktop installed, from this folder:

```powershell
docker compose up -d --build
docker compose exec api python -m database.ingestion
```

Visit http://127.0.0.1:8000. Stop with `docker compose down`. The included credentials are local demo defaults; change them for a shared environment. PostgreSQL and Docker configuration are provided but were not executed in the build environment. The SQLite/API path was tested.

## Power BI

The completed interactive dashboard is HTML and works offline. CSV exports, data model guidance and DAX measures are included for a native Power BI Desktop dashboard. A `.pbix` file is not included; Power BI Desktop is a separate Windows application and needs to be used to build that file.

## Scope and attribution

Data: [Kevin Hillstrom's 2008 MineThatData E-Mail Analytics and Data Mining Challenge](https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html). The supplied example dataset matches the publisher's documented structure. No public redistribution license was verified; check permission or link to the dataset before publishing a public repository. The row IDs are generated CSV indices, not customer identifiers. Costs, margins and profit are not observed; calculations use a hypothetical $100 contribution per incremental conversion and $0.15 contact cost. The project does not claim a real marketing deployment, guaranteed lift, ground-truth response labels or an achieved financial return. The API is a local demonstration, not a secured production service.
