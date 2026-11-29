from pydantic import BaseModel, Field


class HousePriceInput(BaseModel):
    sqft: float = Field(..., gt=100, le=10000, description="Square footage")
    bedrooms: int = Field(..., ge=1, le=10, description="Number of bedrooms")
    bathrooms: int = Field(..., ge=1, le=10, description="Number of bathrooms")
    location_score: float = Field(
        ..., ge=0, le=10, description="Neighbourhood score (0 = poor, 10 = prime)"
    )


class HousePriceOutput(BaseModel):
    predicted_price: float = Field(..., description="Predicted price in INR")
    currency: str = "INR"
    model_version: str = "house-lr-v1"
    confidence_range: dict = Field(
        default_factory=dict,
        description="Estimated lower/upper bound (±8%)",
    )