# Narayan Mohanta's Developer Portfolio

A developer portfolio that combines an illustrated, scroll-driven React interface with a FastAPI backend. Visitors can browse my public GitHub projects, try a machine learning model for GitHub issue triage, and find me on [GitHub](https://github.com/narayanmohonto2456-afk) and [LinkedIn](https://www.linkedin.com/in/narayan-mohanta-python/).

## Live deployment

| Service | URL |
| --- | --- |
| Portfolio on Vercel | [Open the live portfolio](https://narayan-mohanta-portfolio.vercel.app/) |
| FastAPI on Render | [API documentation](https://narayan-mohanta-portfolio-api.onrender.com/docs) |
| Backend health | [Health endpoint](https://narayan-mohanta-portfolio-api.onrender.com/api/health) |

The custom hostname `narayan-mohanta.is-a.dev` is pending DNS registration. Use the Vercel URL in the meantime.

## Features

- **Project showcase** loads public repository data from GitHub. The API falls back to a recent snapshot if GitHub rate-limits the request or is unavailable. The API excludes forks and sorts by stars, then recency. The portfolio hides repositories whose primary language is HTML.
- **Interactive ML demo** accepts a GitHub issue title and optional description and suggests a bug, feature request, or documentation label.
- **Illustrated interface** uses layered parallax, chapter navigation, and a scroll progress indicator. Visitors can pause the animations, and the interface respects the system's reduced-motion preference.

## Run locally

Use **Python 3.12**, **Node.js 24 LTS**, and npm. Run these commands from the repository root. The examples use Windows PowerShell.

### 1. Start the API

```powershell
py -3.12 -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\venv\Scripts\python.exe -m app.ml.train
.\venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

Training fetches public GitHub issues on the first run and writes a local model artifact. If GitHub rate-limits the request, add a token to `.env` and rerun training. The API documents its endpoints in [Swagger UI](http://127.0.0.1:8000/docs).

### 2. Start the portfolio

In a second terminal, run:

```powershell
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run dev
```

Open [the local portfolio](http://localhost:5173). Vite proxies `/api` requests to FastAPI on port 8000. Set `PORTFOLIO_API_PROXY` before starting Vite if your API uses a different address.

## Configuration

| Variable | Where to set it | Purpose |
| --- | --- | --- |
| `GITHUB_USERNAME` | Backend `.env` | GitHub account for the profile and project list |
| `GITHUB_TOKEN` | Backend `.env` | Optional token for GitHub API requests and training data collection |
| `ALLOWED_ORIGINS` | Backend `.env` | Comma-separated origins allowed to call the API from a browser |
| `CACHE_TTL_SECONDS` | Backend `.env` | GitHub response cache lifetime, 300 seconds by default |
| `PORTFOLIO_API_PROXY` | Vite process environment | Override the local API proxy target |
| `VITE_API_BASE` | Frontend build environment | Public API base URL when the frontend and backend use different origins |

## API

| Method and path | Returns |
| --- | --- |
| `GET /api/health` | API health and GitHub configuration status |
| `GET /api/github/profile` | Public GitHub profile |
| `GET /api/github/repos` | Public, non-fork GitHub repositories |
| `POST /api/ml/predict` | Suggested issue label, model score, and model version |

Example request body for `POST /api/ml/predict`:

```json
{
  "title": "DOC: Correct the typo in the installation guide",
  "description": "The documentation example links to the wrong reference page."
}
```

The API returns a `null` label if the text contains no recognized features or the top two model scores differ by less than 0.06.

## Model and evaluation

The training script collects closed, labeled issues from scikit-learn, NumPy, Matplotlib, and pandas. It filters out pull requests and issues with conflicting target labels, then trains a TF-IDF and logistic regression pipeline. The evaluation holds out the entire pandas repository and reports per-class precision, recall, and F1, alongside a majority-class baseline and the number of issues receiving a suggestion.

One development run used 265 training issues and 35 held-out issues. The top prediction reached 0.94 macro F1 versus 0.08 for the baseline, and the API's scoring rule produced suggestions for 33 of the 35 issues. These figures describe a small evaluation on one held-out repository. Results may change as the GitHub issues change.

Training data and the model artifact live under `app/ml/artifacts/` and are generated locally. To refresh the data, remove `app/ml/artifacts/issues.json` before rerunning the trainer.

## Repository layout

| Path | Contents |
| --- | --- |
| [`frontend/`](frontend/) | React and Vite app, animation styles, and original illustrations |
| [`app/main.py`](app/main.py) | FastAPI routes and CORS configuration |
| [`app/services/`](app/services/) | GitHub API client and caching |
| [`app/ml/`](app/ml/) | Data collection, training, evaluation, and inference |

## Deploy to Render and Vercel

1. In Render, create a Blueprint from this repository. [`render.yaml`](render.yaml) defines a free Python web service, trains the classifier during the build, and checks `/api/health`. Once the deploy finishes, copy the service's public URL. If training hits a GitHub API limit, set `GITHUB_TOKEN` on the Render service and retry the deploy.
2. In Vercel, import this repository and set the Root Directory to `frontend`. Select the Vite preset and set the production environment variable `VITE_API_BASE` to the Render service URL. Deploy the project.
3. In Render, set `ALLOWED_ORIGINS` to the Vercel production origin, with no trailing slash. After Render redeploys, open the Vercel site and verify that the GitHub project list loads and the classifier returns a result.
