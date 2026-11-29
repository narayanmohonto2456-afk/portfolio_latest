# Portfolio API

FastAPI backend for Narayan Mohanta's portfolio. It serves public GitHub profile and repository data and provides an interactive GitHub issue classification API.

## Run locally

From the repository root with Python 3.12:

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\venv\Scripts\python.exe -m app.ml.train
.\venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Set `GITHUB_TOKEN` in `.env` if you hit GitHub's anonymous API limit. Set `ALLOWED_ORIGINS` to include your frontend origin. Open Swagger UI at <http://127.0.0.1:8000/docs>.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/api/health` | Check backend health |
| GET | `/api/github/profile` | Get the portfolio owner's GitHub profile |
| GET | `/api/github/repos` | List non-fork repositories sorted by stars and recency |
| POST | `/api/ml/predict` | Suggest an issue label |

Example prediction request:

```json
{
  "title": "The dashboard crashes after uploading a CSV",
  "description": "Uploading a file with an empty header raises an exception."
}
```

The response contains `label`, `score`, and `model_version`. Labels are `bug`, `feature request`, and `documentation`. Scores are model estimates. When the two highest scores differ by less than 0.06, the API returns `label: null` so the demo can ask for more detail.

## Training and evaluation

Training fetches closed public GitHub issues from pandas, scikit-learn, NumPy, and Matplotlib. GitHub labels supply the target classes. The trainer excludes pull requests and issues with conflicting target labels, removes template comments and headings, and saves the fetched examples in a local snapshot. To refresh the snapshot, remove `app/ml/artifacts/issues.json` before training.

The classifier uses TF-IDF and logistic regression. The trainer holds out pandas and prints per-class precision, recall, and F1 alongside a majority-class baseline. Evaluation measures transfer to one Python repository. Both the snapshot and the trained model are generated locally and ignored by Git.

## Run the React portfolio

With the backend running on port 8000, open another terminal from the repository root:

```powershell
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run dev
```

Open <http://localhost:5173>. The dev server forwards API requests to FastAPI. To build for a separately hosted backend, set `VITE_API_BASE` in the frontend build environment, run `npm.cmd --prefix frontend run build`, and configure the deployed frontend origin in FastAPI's `ALLOWED_ORIGINS`.
