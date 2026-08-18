"""FastAPI app with /api/recommend endpoint."""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent.parent / ".env")

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from src.user_input import APIResponse, UserInput
from src.web.pipeline import run_pipeline_structured

app = FastAPI(title="Zomato AI Restaurant Recommender", version="1.0.0")

# CORS for local frontend development
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "service": "zomato-recommender"}


@app.get("/api/cities")
async def get_cities():
    """Get distinct city list from dataset for dropdown."""
    try:
        from src.data_loading import load_processed
        df = load_processed()
        cities = sorted(df["city"].dropna().unique().tolist())
        return {"cities": cities}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to load cities: {e}")


@app.get("/api/price-tiers")
async def get_price_tiers():
    """Get sensible price tiers based on dataset."""
    try:
        from src.data_loading import load_processed
        df = load_processed()
        max_price = int(df["avg_cost_for_two"].max())
        base_tiers = [300, 500, 1000, 1500, 2000, 3000, 5000]
        tiers = [t for t in base_tiers if t <= max_price]
        if max_price > 5000:
            tiers.append(max_price)
        return {"tiers": tiers}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to load price tiers: {e}")


@app.post("/api/recommend", response_model=APIResponse)
async def recommend_endpoint(input_data: UserInput):
    """
    Get restaurant recommendations.

    Request body:
    {
        "city": "Bellandur",
        "price": 2000,
        "preferences": "vegetarian, quiet",
        "top_k": 10
    }

    Response:
    {
        "ok": true,
        "summary": {"city": "...", "max_price_for_two": ..., "preferences": "..."},
        "used_fallback": false,
        "items": [
            {"name": "...", "rate_numeric": 4.5, "approx_cost_for_two": 1500, "location": "...", "cuisines": "...", "rationale": "..."}
        ]
    }
    """
    try:
        result = run_pipeline_structured(input_data)
        return result
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except FileNotFoundError as e:
        raise HTTPException(status_code=500, detail=f"Data not found: {e}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {e}")


# Mount static files for frontend at root (after API routes)
UI_DIR = Path(__file__).parent / "ui"
if UI_DIR.exists():
    app.mount("/", StaticFiles(directory=UI_DIR, html=True), name="static")


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("PORT", "8000"))
    uvicorn.run(app, host="0.0.0.0", port=port)