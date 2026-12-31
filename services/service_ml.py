

import io
import os
import uuid
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score, f1_score, mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

MODEL_DIR = Path(os.getenv("MODEL_DIR", "ml_models"))
MAX_BYTES = 5 * 1024 * 1024


def read_csv(content: bytes) -> pd.DataFrame:
    if len(content) > MAX_BYTES:
        raise ValueError("File is larger than 5 MB")
    df = pd.read_csv(io.BytesIO(content))
    if df.empty:
        raise ValueError("CSV has no rows")
    return df


def summarize(df: pd.DataFrame) -> dict:
    numeric = df.select_dtypes("number")
    return {
        "rows": len(df),
        "columns": {c: str(t) for c, t in df.dtypes.items()},
        "missing": {c: int(n) for c, n in df.isna().sum().items()},
        "duplicates": int(df.duplicated().sum()),
        "numeric_stats": _clean(numeric.describe()) if not numeric.empty else {},
        "correlation": _clean(numeric.corr()),
    }


def _clean(frame: pd.DataFrame) -> dict:
    # NaN is not valid JSON, so turn it into null
    return frame.astype(object).where(frame.notna(), None).to_dict()


def train(df: pd.DataFrame, target: str) -> dict:
    if target not in df.columns:
        raise ValueError(f"Column '{target}' not found")
    df = df.dropna(subset=[target])
    if len(df) < 20:
        raise ValueError("Need at least 20 rows with a target value")

    X, y = df.drop(columns=[target]).dropna(axis=1, how="all"), df[target]
    if X.shape[1] == 0:
        raise ValueError("Need at least one feature column")

    is_regression = pd.api.types.is_numeric_dtype(y) and y.nunique() > 10
    if not is_regression and y.nunique() < 2:
        raise ValueError("Target needs at least 2 different values")

    numeric = X.select_dtypes("number").columns.tolist()
    categorical = [c for c in X.columns if c not in numeric]

    prep = ColumnTransformer([
        ("num", SimpleImputer(strategy="median"), numeric),
        ("cat", Pipeline([
            ("impute", SimpleImputer(strategy="most_frequent")),
            ("encode", OneHotEncoder(handle_unknown="ignore")),
        ]), categorical),
    ])
    estimator = RandomForestRegressor if is_regression else RandomForestClassifier
    model = Pipeline([("prep", prep), ("model", estimator(random_state=42))])

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    model.fit(X_train, y_train)
    pred = model.predict(X_test)

    if is_regression:
        metrics = {"r2": r2_score(y_test, pred), "mae": mean_absolute_error(y_test, pred)}
    else:
        metrics = {
            "accuracy": accuracy_score(y_test, pred),
            "f1_weighted": f1_score(y_test, pred, average="weighted"),
        }

    info = {
        "model_id": uuid.uuid4().hex,
        "task": "regression" if is_regression else "classification",
        "target": target,
        "features": X.columns.tolist(),
        "numeric_features": numeric,
        "metrics": {k: round(float(v), 4) for k, v in metrics.items()},
    }
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": model, "info": info}, MODEL_DIR / f"{info['model_id']}.joblib")
    return info


def load(model_id: uuid.UUID) -> dict:
    # Only loads files this API created; never load uploaded .joblib files
    path = MODEL_DIR / f"{model_id.hex}.joblib"
    if not path.exists():
        raise FileNotFoundError("Model not found")
    return joblib.load(path)


def predict(model_id: uuid.UUID, records: list[dict]) -> list:
    saved = load(model_id)
    info = saved["info"]
    X = pd.DataFrame(records)
    missing = set(info["features"]) - set(X.columns)
    if missing:
        raise ValueError(f"Missing features: {sorted(missing)}")
    X = X[info["features"]].copy()
    for col in info["numeric_features"]:
        X[col] = pd.to_numeric(X[col])
    return saved["model"].predict(X).tolist()
