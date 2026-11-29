from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import ALLOWED_ORIGINS, GITHUB_USERNAME, GITHUB_TOKEN
from app.services import github_service
from app.schemas.ml import HousePriceInput, HousePriceOutput
from app.ml import service as ml_service

app = FastAPI(title="Portfolio API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
async def health():
    return {
        "status": "ok",
        "github_user": GITHUB_USERNAME,
        "github_token_loaded": bool(GITHUB_TOKEN),
    }


@app.get("/api/github/profile")
async def github_profile():
    return await github_service.get_profile()


@app.get("/api/github/repos")
async def github_repos():
    return await github_service.get_repos()

@app.post("/api/ml/predict", response_model=HousePriceOutput)
async def ml_predict(payload: HousePriceInput):
    return ml_service.predict_house_price(payload)