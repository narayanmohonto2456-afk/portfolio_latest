from functools import lru_cache
from pathlib import Path

import joblib
from fastapi import HTTPException

from app.schemas.ml import IssueInput, IssuePrediction

MODEL_PATH = Path(__file__).parent / "artifacts" / "issue_classifier.pkl"
MIN_LABEL_MARGIN = 0.06


@lru_cache(maxsize=1)
def load_model():
    return joblib.load(MODEL_PATH)


def classify_issue(payload: IssueInput) -> IssuePrediction:
    try:
        model = load_model()
    except FileNotFoundError as error:
        raise HTTPException(status_code=503, detail="Issue classifier has not been trained.") from error

    text = f"{payload.title}\n{payload.description}"
    features = model[0].transform([text])
    if features.nnz == 0:
        return IssuePrediction(label=None, score=0)

    probabilities = model[-1].predict_proba(features)[0]
    runner_up, best = probabilities.argsort()[-2:]
    score = float(probabilities[best])
    label = str(model.classes_[best]) if score - probabilities[runner_up] >= MIN_LABEL_MARGIN else None
    return IssuePrediction(
        label=label,
        score=score,
    )
