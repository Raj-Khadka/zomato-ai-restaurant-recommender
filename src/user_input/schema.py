"""User input schemas and validation."""

from pydantic import BaseModel, Field, field_validator


class UserInput(BaseModel):
    """User input for restaurant recommendation."""

    city: str = Field(..., min_length=1, max_length=100, description="City or locality name")
    price: int = Field(..., gt=0, le=50000, description="Maximum budget for two people (INR)")
    preferences: str | None = Field(
        None, max_length=500, description="Optional preferences (cuisine, vibe, dietary)"
    )
    top_k: int = Field(10, ge=1, le=50, description="Number of recommendations to return")

    @field_validator("city")
    @classmethod
    def validate_city(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("City is required")
        return v

    @field_validator("preferences")
    @classmethod
    def validate_preferences(cls, v: str | None) -> str | None:
        if v is not None:
            v = v.strip()
            if not v:
                return None
        return v


class RecommendationItem(BaseModel):
    """Single recommendation item."""

    name: str
    rate_numeric: float
    approx_cost_for_two: int
    location: str
    cuisines: str
    rationale: str


class APIResponse(BaseModel):
    """API response for /api/recommend."""

    ok: bool
    summary: dict | None = None
    used_fallback: bool = False
    items: list[RecommendationItem] = []
    error: str | None = None
    message: str | None = None
