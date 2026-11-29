import joblib
from pathlib import Path

import numpy as np
from fastapi import HTTPException

from app.schemas.ml import HousePriceInput, HousePriceOutput

MODEL_PATH = Path(__file__).parent / "artifacts" / "house_model.pkl"

# Load once at import time — FastAPI caches modules
_model = None

def _load():
    global _model
    if _model is None:
        if not MODEL_PATH.exists():
            raise RuntimeError(
                f"Model file not found: {MODEL_PATH}. Run `python -m app.ml.train` first."
            )
        _model = joblib.load(MODEL_PATH)
    return _model


def predict_house_price(payload: HousePriceInput) -> HousePriceOutput:
    try:
        model = _load()
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e))

    features = np.array(
        [[payload.sqft, payload.bedrooms, payload.bathrooms, payload.location_score]]
    )
    price = float(model.predict(features)[0])

    # Guard against negative predictions on edge inputs
    price = max(price, 0.0)

    return HousePriceOutput(
        predicted_price=round(price, 2),
        confidence_range={
            "low": round(price * 0.92, 2),
            "high": round(price * 1.08, 2),
        },
    )