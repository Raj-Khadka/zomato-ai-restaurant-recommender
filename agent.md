# Zomato AI Restaurant Recommender — Agent Instructions

## Project Overview
Restaurant recommendation web app using Hugging Face dataset `ManikaSaini/zomato-restaurant-recommendation` (~51k rows). Users provide city, budget, and optional preferences; Groq LLM ranks filtered candidates with rationales.

## Module Layout

```
src/
  __init__.py
  data_loading/           # Load, clean, save (HF → Parquet)
    __init__.py
    load.py               # download, validate, clean, persist
    schema.py             # column names, types, validation rules

  user_input/             # Input schemas + validation
    __init__.py
    schema.py             # Pydantic models for city, price, preferences
    validate.py           # validation functions

  integrate/              # Filter by city + price → candidates
    __init__.py
    filter.py             # get_candidates(city, max_price) -> DataFrame

  recommendation/         # Groq LLM ranking + fallback
    __init__.py
    groq_client.py        # Groq API wrapper
    prompts.py            # system/user prompt templates
    ranker.py             # recommend(candidates, ...) -> ranked list
    fallback.py           # deterministic ranker (sort by rating)

  cli/                    # CLI pipeline + formatting
    __init__.py
    cli.py                # CLI entrypoint, argument parsing
    format.py             # table/card rendering

  web/                    # FastAPI + static frontend
    __init__.py
    api.py                # FastAPI app, POST /api/recommend
    pipeline.py           # run_pipeline_structured (reuses core modules)
    ui/                   # static HTML/JS frontend
      index.html
      app.js
      style.css

streamlit_app.py          # Streamlit Cloud entrypoint
```

## Coding Conventions
- Python 3.11+, type hints required on all public functions
- Pydantic v2 for all schemas (request/response/config)
- Ruff for linting, Black for formatting
- No global state; pass dependencies explicitly
- Environment variables via `pydantic-settings` (`.env` for local, secrets for deploy)
- Structured logging with `logging` module
- Docstrings on all public modules/classes/functions (Google style)

## Environment Setup (Local Only)
```bash
# Create venv inside project folder
python -m venv .venv
source .venv/bin/activate

# Install deps
pip install -r requirements.txt

# Frontend (if needed)
npm install  # inside project folder, creates local node_modules
```

## Running Locally
```bash
# Load data
python -m src.data_loading.load

# CLI
python -m src.cli.cli --city "Bellandur" --price 1500 --preferences "vegetarian"

# FastAPI + Frontend
uvicorn src.web.api:app --reload --port 8000
# Open http://localhost:8000

# Streamlit
streamlit run streamlit_app.py
```

## Testing
- Unit tests in `tests/` mirroring module layout
- Phase 1: test schema validation, cleaning logic
- Phase 2: test input validation edge cases
- Phase 3: test city/price filtering with fixtures
- Phase 4: test prompt building, JSON parsing, fallback behavior (mock Groq)
- Phase 6: test API contract (request/response shapes)
- Run: `pytest -v`

## Deployment (Streamlit Cloud)
- Push to GitHub
- Connect repo to Streamlit Community Cloud
- Set `GROQ_API_KEY` in Streamlit Secrets
- App entrypoint: `streamlit_app.py`
- Data bootstraps on first run if `data/processed/restaurants.parquet` missing

## Key Principles
1. **Phases 1–4 are pure library code** — no CLI, no HTTP, no Streamlit
2. **Phase 5** consumes Phase 1–4 as a CLI
3. **Phase 6** wraps Phase 1–4 in FastAPI + serves static UI
4. **Phase 7** calls Phase 1–4 **in-process** (no HTTP hop)
5. **Groq key never leaves server** — not in frontend, not in repo
6. **Deterministic fallback** always works offline for testing