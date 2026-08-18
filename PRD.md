# PRD — Zomato AI Restaurant Recommender

## Problem
Users in Indian cities want personalized restaurant recommendations matching their budget and vibe (cuisine, dietary, atmosphere). Existing apps show generic lists; users waste time cross-referencing ratings, menus, and prices.

## User Flow
**Share your vibe → We rank it → Pick & go**

1. User enters **city/locality**, **max budget for two**, optional **preferences** (e.g., "vegetarian, quiet, South Indian")
2. System filters dataset to matching city + budget
3. Groq LLM ranks top candidates with short rationales
4. User sees ranked cards: name, rating, cost for two, location, cuisines, "Why this pick"
5. User picks a restaurant and goes

## Tech Stack
| Layer | Technology |
|-------|------------|
| Data | Hugging Face `datasets` → Parquet (`data/processed/restaurants.parquet`) |
| Pipeline | Python 3.11, Pandas, Pydantic v2 |
| LLM | Groq API (chat/completions, e.g. `llama-3.1-70b-versatile`) |
| Local API | FastAPI (Phase 6 contract: `POST /api/recommend`) |
| Frontend (dev) | Plain HTML + fetch (served by FastAPI static files) |
| Deployment | Streamlit Cloud (`streamlit_app.py`, in-process pipeline) |
| Secrets | `.env` local / Streamlit Secrets (prod) — `GROQ_API_KEY` only |
| Quality | Ruff, Black, Pytest, type hints |

## Scope (Phases 1–7)

| Phase | Deliverable |
|-------|-------------|
| 1 | `src/data_loading/load.py` — downloads HF dataset, validates, cleans, writes Parquet |
| 2 | `src/user_input/schema.py` — `UserInput(city, price, preferences?, top_k?)` + validation |
| 3 | `src/integrate/filter.py` — `get_candidates(city, max_price) -> DataFrame` |
| 4 | `src/recommendation/ranker.py` — `recommend(candidates, prefs) -> RankedList` via Groq + fallback |
| 5 | `src/cli/cli.py` — CLI that runs pipeline and prints formatted results |
| 6 | `src/web/api.py` — FastAPI `POST /api/recommend` (JSON contract per architecture) + `ui/` static frontend |
| 7 | `streamlit_app.py` — Streamlit form → pipeline → ranked cards; deploys to Streamlit Cloud |

## Out of Scope
- Production infrastructure (K8s, Docker, CI/CD beyond Streamlit Cloud)
- Authentication, user accounts, history
- Real-time data updates, reservations, ordering
- Embeddings, RAG, vector search
- Evaluation harness, A/B testing, analytics
- Multi-language, internationalization
- Mobile app, PWA

## Success Criteria
1. **Phase 1**: `data/processed/restaurants.parquet` exists, < 5% rows dropped, schema documented
2. **Phase 2**: CLI accepts city/price/prefs, rejects invalid input with clear messages
3. **Phase 3**: `get_candidates("Bangalore", 1500)` returns ~100–500 rows in < 200ms
4. **Phase 4**: Groq returns valid JSON for 95%+ calls; fallback activates on parse failure; latency < 3s
5. **Phase 5**: CLI prints table with name, rating, cost, location, cuisines, rationale
6. **Phase 6**: `POST /api/recommend` returns 200 with contract shape; UI renders cards; CORS works locally
7. **Phase 7**: Streamlit app loads, accepts input, shows results, runs on Streamlit Cloud with secrets

## Non-Functional
- **Local-only deps**: `.venv` for Python, `node_modules` for frontend (if any)
- **No global installs** ever
- **Groq key never in frontend or repo**
- **Deterministic fallback** works without network for offline testing
- **Sub-500ms** API response (excluding Groq call) on local machine