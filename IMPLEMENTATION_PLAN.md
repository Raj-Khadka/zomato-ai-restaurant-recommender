# Implementation Plan — Zomato AI Restaurant Recommender

## Build Order (Dependency-Aware)

### Phase 1: Data Loading (`src/data_loading/`)
**Required for:** Phases 3, 4, 5, 6, 7
| File | Purpose | Key Functions |
|------|---------|---------------|
| `schema.py` | Column names, expected dtypes, validation rules | `EXPECTED_COLUMNS`, `validate_row()`, `clean_city()`, `clean_price()` |
| `load.py` | Download, validate, clean, persist | `download_dataset()`, `clean_dataframe()`, `save_parquet()`, `main()` |
| `__init__.py` | Exports | `load_processed()`, `get_data_path()` |

**Tests:** `tests/test_data_loading.py` — schema check, cleaning idempotence, Parquet round-trip

---

### Phase 2: User Input (`src/user_input/`)
**Required for:** Phases 5, 6, 7
| File | Purpose | Key Functions |
|------|---------|---------------|
| `schema.py` | Pydantic models for input | `UserInput(city: str, price: PositiveInt, preferences: Optional[str], top_k: int = 10)` |
| `validate.py` | Validation helpers | `validate_city()`, `validate_price()`, `sanitize_preferences()` |
| `__init__.py` | Exports | `UserInput`, `validate_input()` |

**Tests:** `tests/test_user_input.py` — valid/invalid city, price bounds, prefs length, extra fields rejected

---

### Phase 3: Integrate (`src/integrate/`)
**Required for:** Phases 4, 5, 6, 7
| File | Purpose | Key Functions |
|------|---------|---------------|
| `filter.py` | City + price filtering | `get_candidates(city: str, max_price: int, df: pd.DataFrame) -> pd.DataFrame`, `normalize_city()` |
| `__init__.py` | Exports | `get_candidates`, `load_candidates()` (loads Parquet + filters) |

**Tests:** `tests/test_integrate.py` — exact city match, case insensitivity, price boundary, empty result

---

### Phase 4: Recommendation (`src/recommendation/`)
**Required for:** Phases 5, 6, 7
| File | Purpose | Key Functions |
|------|---------|---------------|
| `prompts.py` | Prompt templates | `SYSTEM_PROMPT`, `build_user_prompt(candidates, city, price, prefs, top_k)` |
| `groq_client.py` | Groq API wrapper | `call_groq(messages) -> str`, `GroqError` exception |
| `ranker.py` | Main ranking logic | `recommend(candidates, city, price, prefs, top_k) -> RankedResult`, `RankedResult` dataclass |
| `fallback.py` | Deterministic fallback | `fallback_rank(candidates, top_k) -> RankedResult` (sort by rating desc) |
| `__init__.py` | Exports | `recommend`, `fallback_rank`, `RankedResult`, `RecommendationItem` |

**Types:**
```python
@dataclass
class RecommendationItem:
    name: str
    rate_numeric: float
    approx_cost_for_two: int
    location: str
    cuisines: str
    rationale: str

@dataclass
class RankedResult:
    items: List[RecommendationItem]
    used_fallback: bool
```

**Tests:** `tests/test_recommendation.py` — prompt building, JSON parse success, fallback on bad JSON, fallback on Groq error, candidate cap (30–50)

---

### Phase 5: CLI Display (`src/cli/`)
**Required for:** Local dev only (not for Streamlit deploy)
| File | Purpose | Key Functions |
|------|---------|---------------|
| `cli.py` | CLI entrypoint | `main()`, `argparse` setup, calls pipeline |
| `format.py` | Output formatting | `print_summary()`, `print_table(items)`, `print_empty()` |
| `pipeline.py` | Glue Phase 1–4 | `run_cli_pipeline(input) -> RankedResult` |
| `__init__.py` | Exports | `run_cli_pipeline` |

**Tests:** `tests/test_cli.py` — output capture, formatting, empty state

---

### Phase 6: Web (FastAPI + Frontend) (`src/web/`) — **Optional for Streamlit Deploy**
**Required for:** Local dev API contract only
| File | Purpose | Key Functions |
|------|---------|---------------|
| `pipeline.py` | Structured pipeline (reused by API) | `run_pipeline_structured(input: UserInput) -> APIResponse` |
| `api.py` | FastAPI app | `app = FastAPI()`, `POST /api/recommend`, CORS, static file mount |
| `ui/index.html` | Frontend HTML | Form, results container, fetch logic |
| `ui/app.js` | Frontend JS | `submitForm()`, `renderResults()`, `showError()` |
| `ui/style.css` | Basic styling | Card layout, loading, empty state |
| `__init__.py` | Exports | `app`, `run_pipeline_structured` |

**API Contract** (per architecture doc):
- Request: `{city, price, preferences?, top_k?}`
- Success (200): `{ok: true, summary, used_fallback, items: [{name, rate_numeric, approx_cost_for_two, location, cuisines, rationale}]}`
- Validation error (422): `{ok: false, error}`
- Server error (500): `{ok: false, error}`

**Tests:** `tests/test_web.py` — request/response shapes, CORS headers, static file serving

---

### Phase 7: Streamlit Deployment (`streamlit_app.py`)
**Required for:** Production deploy (Streamlit Cloud)
| File | Purpose | Key Functions |
|------|---------|---------------|
| `streamlit_app.py` | Streamlit entrypoint | `main()`, form UI, calls `run_pipeline_structured` in-process, renders cards |
| (Reuses) | `src.web.pipeline.run_pipeline_structured` | Same function as FastAPI — no HTTP hop |

**Config via Streamlit Secrets:**
```
GROQ_API_KEY = "..."
GROQ_MODEL = "llama-3.1-70b-versatile"  # optional
RESTAURANTS_PARQUET = "data/processed/restaurants.parquet"  # optional
BOOTSTRAP_MAX_ROWS = "50000"  # optional
```

**Bootstrap Logic:** On first run, if Parquet missing → call `src.data_loading.load.main()` → then proceed.

---

## Dependencies (requirements.txt)

```
# Core
pandas>=2.2
pydantic>=2.7
pydantic-settings>=2.3
python-dotenv>=1.0

# Data
datasets>=2.19
huggingface-hub>=0.22

# LLM
groq>=0.11

# API
fastapi>=0.110
uvicorn>=0.29
starlette>=0.37

# Deployment
streamlit>=1.35

# Quality
ruff>=0.4
black>=24.3
pytest>=8.2
pytest-mock>=3.14
```

## Frontend Dependencies (package.json) — Only if building custom UI
```json
{
  "name": "zomato-recommender-ui",
  "private": true,
  "scripts": {
    "dev": "vite",
    "build": "vite build"
  },
  "devDependencies": {
    "vite": "^5.0"
  }
}
```
*Note: Phase 6 uses plain HTML/JS served by FastAPI static files — no build step required. Vite only if you want a dev server.*

---

## What's Required for Streamlit Deploy (Phase 7) vs Optional

| Component | Required for Streamlit? | Notes |
|-----------|------------------------|-------|
| Phase 1 (data loading) | **Yes** | Bootstraps Parquet on first run |
| Phase 2 (input schemas) | **Yes** | `UserInput` model used by pipeline |
| Phase 3 (filter) | **Yes** | Core logic |
| Phase 4 (recommendation) | **Yes** | Core logic + Groq + fallback |
| Phase 5 (CLI) | No | Local dev only |
| Phase 6 (FastAPI + UI) | **No** | Local dev only; `pipeline.py` reused in-process |
| Phase 7 (streamlit_app.py) | **Yes** | Deploy entrypoint |

**Minimal deploy subset:** Phases 1–4 + `src/web/pipeline.py` + `streamlit_app.py`

---

## File Creation Checklist

- [ ] `src/data_loading/schema.py`
- [ ] `src/data_loading/load.py`
- [ ] `src/data_loading/__init__.py`
- [ ] `src/user_input/schema.py`
- [ ] `src/user_input/validate.py`
- [ ] `src/user_input/__init__.py`
- [ ] `src/integrate/filter.py`
- [ ] `src/integrate/__init__.py`
- [ ] `src/recommendation/prompts.py`
- [ ] `src/recommendation/groq_client.py`
- [ ] `src/recommendation/ranker.py`
- [ ] `src/recommendation/fallback.py`
- [ ] `src/recommendation/__init__.py`
- [ ] `src/cli/cli.py`
- [ ] `src/cli/format.py`
- [ ] `src/cli/__init__.py`
- [ ] `src/web/pipeline.py`
- [ ] `src/web/api.py`
- [ ] `src/web/ui/index.html`
- [ ] `src/web/ui/app.js`
- [ ] `src/web/ui/style.css`
- [ ] `src/web/__init__.py`
- [ ] `streamlit_app.py`
- [ ] `requirements.txt`
- [ ] `.env` (with `GROQ_API_KEY=`)
- [ ] `tests/` structure
- [ ] `pyproject.toml` (ruff, black, pytest config)