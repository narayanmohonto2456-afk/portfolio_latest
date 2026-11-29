"""One-shot training script for the house price model.
Run: python -m app.ml.train
Generates app/ml/artifacts/house_model.pkl
"""
import numpy as np
import joblib
from pathlib import Path
from sklearn.linear_model import LinearRegression

ARTIFACT_DIR = Path(__file__).parent / "artifacts"
ARTIFACT_DIR.mkdir(exist_ok=True)
MODEL_PATH = ARTIFACT_DIR / "house_model.pkl"

# Synthetic data generator — realistic Kolkata-style pricing (INR)
# Price ≈ base + sqft*rate + bedrooms*bd + bathrooms*ba + location*lc + noise
np.random.seed(42)
N = 5000

sqft = np.random.randint(400, 3500, N).astype(float)
bedrooms = np.random.randint(1, 6, N).astype(float)
bathrooms = np.random.randint(1, 5, N).astype(float)
location_score = np.random.uniform(1.0, 10.0, N)

# Base formula (INR): a 1000 sqft 3BHK in a good area ≈ ₹80 lakh
price = (
    1_500_000                       # base
    + sqft * 6_500                  # ₹6,500 per sqft
    + bedrooms * 400_000            # ₹4 lakh per extra bedroom
    + bathrooms * 250_000           # ₹2.5 lakh per extra bathroom
    + location_score * 500_000      # up to ₹50 lakh for top location
)
# Add realistic noise (±8%)
price = price * np.random.uniform(0.92, 1.08, N)

X = np.column_stack([sqft, bedrooms, bathrooms, location_score])
y = price

model = LinearRegression()
model.fit(X, y)

joblib.dump(model, MODEL_PATH)

print(f"✅ Model trained on {N} samples")
print(f"📦 Saved to {MODEL_PATH}")
print(f"📊 Coefficients: {model.coef_.round(2).tolist()}")
print(f"📊 Intercept:    {model.intercept_:.2f}")
print(f"📊 R² on train:  {model.score(X, y):.4f}")

# Sanity check
sample = np.array([[1200, 3, 2, 8]])
pred = model.predict(sample)[0]
print(f"🔎 Sample prediction (1200 sqft, 3BHK, 2BA, loc=8): ₹{pred:,.0f}")