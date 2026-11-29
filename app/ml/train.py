"""Train an issue classifier from closed, labeled public GitHub issues."""

import json
import re
from collections import Counter
from pathlib import Path

import httpx
import joblib
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, f1_score
from sklearn.pipeline import make_pipeline

from app.config import GITHUB_TOKEN
from app.ml.service import MIN_LABEL_MARGIN, MODEL_PATH

REPOSITORIES = {
    "pandas-dev/pandas": ("Bug", "Enhancement", "Docs"),
    "scikit-learn/scikit-learn": ("Bug", "Enhancement", "Documentation"),
    "numpy/numpy": ("00 - Bug", "01 - Enhancement", "04 - Documentation"),
    "matplotlib/matplotlib": ("type: bug", "type: enhancement", "Documentation"),
}
LABELS = ("bug", "feature request", "documentation")
HOLDOUT = "pandas-dev/pandas"
DATA_PATH = MODEL_PATH.with_name("issues.json")


def collect_issues():
    headers = {"Accept": "application/vnd.github+json"}
    if GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"

    rows = {}
    with httpx.Client(base_url="https://api.github.com", headers=headers, timeout=30) as client:
        for repository, aliases in REPOSITORIES.items():
            label_map = dict(zip((alias.casefold() for alias in aliases), LABELS))
            for alias in aliases:
                response = client.get(
                    f"/repos/{repository}/issues",
                    params={"state": "closed", "labels": alias, "per_page": 100},
                )
                response.raise_for_status()

                for issue in response.json():
                    if "pull_request" in issue:
                        continue
                    labels = {
                        label_map[label["name"].casefold()]
                        for label in issue["labels"]
                        if label["name"].casefold() in label_map
                    }
                    if len(labels) != 1:
                        continue
                    title = issue["title"][:300]
                    body = re.sub(r"<!--.*?-->", "", issue["body"] or "", flags=re.S)
                    body = re.sub(r"^\s*#+\s+.*$", "", body, flags=re.M)[:12_000]
                    rows[issue["id"]] = {
                        "repository": repository,
                        "text": f"{title}\n{body}",
                        "label": labels.pop(),
                    }
    return list(rows.values())


def main():
    MODEL_PATH.parent.mkdir(exist_ok=True)
    if DATA_PATH.exists():
        rows = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    else:
        rows = collect_issues()

    train = [row for row in rows if row["repository"] != HOLDOUT]
    test = [row for row in rows if row["repository"] == HOLDOUT]
    for split in (train, test):
        if set(row["label"] for row in split) != set(LABELS):
            raise ValueError("All issue classes must appear in both training and evaluation data.")

    DATA_PATH.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
    train_text = [row["text"] for row in train]
    train_labels = [row["label"] for row in train]
    test_text = [row["text"] for row in test]
    test_labels = [row["label"] for row in test]

    model = make_pipeline(
        TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True),
        LogisticRegression(class_weight="balanced", solver="newton-cg"),
    )
    model.fit(train_text, train_labels)
    baseline = DummyClassifier(strategy="most_frequent").fit(train_text, train_labels)

    print(f"Training examples: {len(train)} {dict(Counter(train_labels))}")
    print(f"Held-out repository: {HOLDOUT} ({len(test)} examples)")
    print(f"Majority baseline macro F1: {f1_score(test_labels, baseline.predict(test_text), average='macro'):.3f}")
    print(classification_report(test_labels, model.predict(test_text), labels=LABELS, zero_division=0))
    features = model[0].transform(test_text)
    probabilities = model[-1].predict_proba(features)
    probabilities.sort(axis=1)
    accepted = (features.getnnz(axis=1) > 0) & (
        probabilities[:, -1] - probabilities[:, -2] >= MIN_LABEL_MARGIN
    )
    print(f"Issues receiving a suggestion: {accepted.sum()}/{len(test)}")

    temporary_model = MODEL_PATH.with_suffix(".tmp")
    joblib.dump(model, temporary_model)
    temporary_model.replace(MODEL_PATH)


if __name__ == "__main__":
    main()
