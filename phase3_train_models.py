"""
AgroSmart AI - Phase 3: Train and compare two ML models
======================================================

Input:
  data/processed/agrosmart_merged_research.csv
  (created by agrosmart_phase2_pipeline.py)

Outputs:
  models/crop_recommendation_best.joblib
  models/yield_prediction_best.joblib
  reports/classification_model_comparison.csv
  reports/regression_model_comparison.csv
  reports/classification_report.txt
  reports/regression_report.txt

IMPORTANT:
- If the input is synthetic sample data, all metrics are demonstration-only.
- The crop classifier learns historically recorded crop labels. This is not
  proof that the predicted crop is agronomically optimal.
- For research evaluation, use verified real data and a time-based test split.
"""

from pathlib import Path
import warnings
import joblib
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    mean_absolute_error, mean_squared_error, r2_score,
    classification_report, confusion_matrix
)
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
from sklearn.ensemble import (
    RandomForestClassifier, RandomForestRegressor, GradientBoostingRegressor
)
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.svm import SVC

ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "data" / "processed" / "agrosmart_merged_research.csv"
MODEL_DIR = ROOT / "models"
REPORT_DIR = ROOT / "reports"
MODEL_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

RANDOM_STATE = 42
TEST_SIZE = 0.25

def make_preprocessor(X, scale_numeric=False):
    categorical = X.select_dtypes(include=["object", "category", "string"]).columns.tolist()
    numeric = [c for c in X.columns if c not in categorical]

    numeric_steps = [("imputer", SimpleImputer(strategy="median"))]
    if scale_numeric:
        numeric_steps.append(("scaler", StandardScaler()))

    numeric_pipe = Pipeline(numeric_steps)
    categorical_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore"))
    ])

    return ColumnTransformer([
        ("numeric", numeric_pipe, numeric),
        ("categorical", categorical_pipe, categorical)
    ])

def load_data():
    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Could not find {DATA_FILE}. Run Phase 2 preprocessing first."
        )
    df = pd.read_csv(DATA_FILE)
    if df.empty:
        raise ValueError("Merged dataset is empty.")
    return df

def train_classification(df):
    print("\n========== MODEL 1: CROP CLASSIFICATION ==========")
    feature_cols = [
        "district_key", "season", "N", "P", "K", "pH",
        "temperature", "rainfall", "humidity"
    ]
    target = "crop"
    required = feature_cols + [target]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Classification table is missing columns: {missing}")

    data = df[required].copy()
    data[target] = data[target].astype("string").str.strip()
    data = data.dropna(subset=[target])
    data = data[data[target] != ""]

    # A model cannot learn a class represented by only one observation.
    counts = data[target].value_counts()
    valid_classes = counts[counts >= 2].index
    data = data[data[target].isin(valid_classes)]

    if data[target].nunique() < 2 or len(data) < 8:
        raise ValueError(
            "Not enough labelled records/classes for classification. "
            "Collect more aligned district-season-year records."
        )

    X = data[feature_cols]
    y = data[target]

    # Stratification preserves class proportions where possible.
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE, stratify=y
    )

    algorithms = {
        "Decision Tree": (DecisionTreeClassifier(
            max_depth=5, random_state=RANDOM_STATE), False),
        "Random Forest": (RandomForestClassifier(
            n_estimators=300, min_samples_leaf=1,
            random_state=RANDOM_STATE, class_weight="balanced"), False),
        "Logistic Regression": (LogisticRegression(
            max_iter=3000, class_weight="balanced"), True),
        "SVM": (SVC(kernel="rbf", C=2, class_weight="balanced"), True)
    }

    rows, fitted = [], {}
    for name, (estimator, scale) in algorithms.items():
        pipe = Pipeline([
            ("preprocessor", make_preprocessor(X_train, scale_numeric=scale)),
            ("model", estimator)
        ])
        pipe.fit(X_train, y_train)
        pred = pipe.predict(X_test)
        scores = {
            "model": name,
            "accuracy": accuracy_score(y_test, pred),
            "precision_weighted": precision_score(
                y_test, pred, average="weighted", zero_division=0),
            "recall_weighted": recall_score(
                y_test, pred, average="weighted", zero_division=0),
            "f1_weighted": f1_score(
                y_test, pred, average="weighted", zero_division=0)
        }
        rows.append(scores)
        fitted[name] = pipe
        print(f"{name}: accuracy={scores['accuracy']:.3f}, "
              f"weighted F1={scores['f1_weighted']:.3f}")

    results = pd.DataFrame(rows).sort_values(
        ["f1_weighted", "accuracy"], ascending=False
    )
    results.to_csv(REPORT_DIR / "classification_model_comparison.csv", index=False)

    best_name = results.iloc[0]["model"]
    best_model = fitted[best_name]
    best_pred = best_model.predict(X_test)

    joblib.dump({
        "model": best_model,
        "feature_columns": feature_cols,
        "target": target,
        "model_name": best_name,
        "label_meaning": "historically recorded crop, not guaranteed optimal crop"
    }, MODEL_DIR / "crop_recommendation_best.joblib")

    report = classification_report(y_test, best_pred, zero_division=0)
    cm = confusion_matrix(y_test, best_pred, labels=best_model.named_steps["model"].classes_)
    with open(REPORT_DIR / "classification_report.txt", "w", encoding="utf-8") as f:
        f.write("Best model: " + best_name + "\n\n")
        f.write("Classification report:\n" + report + "\n")
        f.write("Confusion matrix (rows=true, columns=predicted):\n")
        f.write(np.array2string(cm))
        f.write("\n\nWARNING: interpret scores in light of dataset size and split method.\n")

    print("\nClassification comparison:\n", results.to_string(index=False))
    print("\nBest classifier:", best_name)
    print("\n", report)
    return results

def train_regression(df):
    print("\n========== MODEL 2: CROP YIELD REGRESSION ==========")
    feature_cols = [
        "district_key", "crop", "season", "year",
        "N", "P", "K", "pH", "temperature", "rainfall", "humidity"
    ]
    target = "yield_t_ha"
    required = feature_cols + [target]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Regression table is missing columns: {missing}")

    data = df[required].copy()
    for col in ["year", target]:
        data[col] = pd.to_numeric(data[col], errors="coerce")
    data = data.dropna(subset=[target])
    data = data[np.isfinite(data[target])]
    data = data[data[target] >= 0]

    if len(data) < 10:
        raise ValueError(
            "Not enough aligned yield records for regression. "
            "Collect more years/districts and improve weather/soil coverage."
        )

    X = data[feature_cols]
    y = data[target]

    # Prefer a chronological holdout if enough distinct years exist.
    years = sorted(data["year"].dropna().unique())
    if len(years) >= 3:
        cutoff_index = max(1, int(np.floor(len(years) * 0.75)))
        cutoff_year = years[min(cutoff_index, len(years)-1)]
        train_mask = data["year"] < cutoff_year
        test_mask = data["year"] >= cutoff_year
        if train_mask.sum() >= 6 and test_mask.sum() >= 3:
            X_train, X_test = X.loc[train_mask], X.loc[test_mask]
            y_train, y_test = y.loc[train_mask], y.loc[test_mask]
            split_description = f"Temporal holdout: test years >= {cutoff_year}"
        else:
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE
            )
            split_description = "Random holdout (not enough temporal coverage)"
    else:
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE
        )
        split_description = "Random holdout (fewer than 3 distinct years)"

    algorithms = {
        "Linear Regression": (LinearRegression(), True),
        "Decision Tree": (DecisionTreeRegressor(
            max_depth=5, random_state=RANDOM_STATE), False),
        "Random Forest": (RandomForestRegressor(
            n_estimators=300, min_samples_leaf=2,
            random_state=RANDOM_STATE), False),
        "Gradient Boosting": (GradientBoostingRegressor(
            n_estimators=150, learning_rate=0.04,
            max_depth=2, random_state=RANDOM_STATE), False)
    }

    rows, fitted = [], {}
    for name, (estimator, scale) in algorithms.items():
        pipe = Pipeline([
            ("preprocessor", make_preprocessor(X_train, scale_numeric=scale)),
            ("model", estimator)
        ])
        pipe.fit(X_train, y_train)
        pred = pipe.predict(X_test)
        rmse = float(np.sqrt(mean_squared_error(y_test, pred)))
        scores = {
            "model": name,
            "MAE_t_ha": mean_absolute_error(y_test, pred),
            "RMSE_t_ha": rmse,
            "R2": r2_score(y_test, pred) if len(y_test) >= 2 else np.nan
        }
        rows.append(scores)
        fitted[name] = pipe
        print(f"{name}: MAE={scores['MAE_t_ha']:.3f}, "
              f"RMSE={scores['RMSE_t_ha']:.3f}, R2={scores['R2']:.3f}")

    results = pd.DataFrame(rows).sort_values(
        ["RMSE_t_ha", "MAE_t_ha"], ascending=True
    )
    results.to_csv(REPORT_DIR / "regression_model_comparison.csv", index=False)

    best_name = results.iloc[0]["model"]
    best_model = fitted[best_name]
    best_pred = best_model.predict(X_test)
    joblib.dump({
        "model": best_model,
        "feature_columns": feature_cols,
        "target": target,
        "model_name": best_name,
        "target_unit": "tonnes per hectare"
    }, MODEL_DIR / "yield_prediction_best.joblib")

    with open(REPORT_DIR / "regression_report.txt", "w", encoding="utf-8") as f:
        f.write("Best model: " + best_name + "\n")
        f.write("Split: " + split_description + "\n")
        f.write(f"Training records: {len(X_train)}\n")
        f.write(f"Testing records: {len(X_test)}\n\n")
        f.write(results.to_string(index=False))
        f.write("\n\nMetrics: MAE and RMSE are tonnes/hectare.\n")
        f.write("R2 can be negative when predictions are worse than a mean baseline.\n")

    print("\nRegression split:", split_description)
    print("\nRegression comparison:\n", results.to_string(index=False))
    print("\nBest regressor:", best_name)
    return results

def main():
    warnings.filterwarnings("ignore", category=UserWarning)
    df = load_data()
    print("Loaded merged dataset:", df.shape)
    print("Available years:", sorted(pd.to_numeric(df["year"], errors="coerce").dropna().unique())
          if "year" in df else "year column missing")
    class_results = train_classification(df)
    reg_results = train_regression(df)
    print("\nPhase 3 training completed.")
    print("Models saved in:", MODEL_DIR)
    print("Comparison reports saved in:", REPORT_DIR)
    print("\nRemember: sample/synthetic-data scores are not research results.")

if __name__ == "__main__":
    main()
