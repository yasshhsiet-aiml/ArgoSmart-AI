"""
AgroSmart AI - Phase 4 Flask REST API
-------------------------------------
Loads the trained Phase 3 Joblib bundles and exposes JSON endpoints.

Run from the project root:
    pip install -r requirements.txt
    python backend/app.py

Endpoints:
    GET  /api/health
    GET  /api/model-info
    POST /api/crop-recommendation
    POST /api/yield-prediction

Security note:
- Joblib/pickle model files must come from a trusted source.
- This is a development API. Add authentication, rate limiting, HTTPS,
  production WSGI server and stricter deployment configuration before release.
"""

from pathlib import Path
import sys
import traceback

import joblib
import numpy as np
import pandas as pd
from flask import Flask, jsonify, request, send_from_directory
from climate_scenario import ClimateScenarioEngine

try:
    from flask_cors import CORS
except ImportError:
    CORS = None

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = PROJECT_ROOT / "models"
CROP_MODEL_PATH = MODEL_DIR / "crop_recommendation_best.joblib"
YIELD_MODEL_PATH = MODEL_DIR / "yield_prediction_best.joblib"

FRONTEND_DIR = PROJECT_ROOT / "frontend"
app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path="/static")
app.config["JSON_SORT_KEYS"] = False

# The website and API share one origin, so CORS is off by default.
# To allow a separately hosted frontend, set CORS_ORIGINS="https://your-site.com,https://other.com".
import os
if CORS and os.environ.get("CORS_ORIGINS"):
    CORS(app, origins=[o.strip() for o in os.environ["CORS_ORIGINS"].split(",") if o.strip()])

crop_bundle = None
yield_bundle = None
model_load_errors = {}

def load_model(path, key):
    if not path.exists():
        model_load_errors[key] = f"Model file not found: {path}"
        return None
    try:
        bundle = joblib.load(path)
        if not isinstance(bundle, dict) or "model" not in bundle:
            raise ValueError("Unexpected model bundle format.")
        return bundle
    except Exception as exc:
        model_load_errors[key] = str(exc)
        return None

def ensure_models():
    """If model files are missing (e.g. fresh deploy), rebuild them from data/raw."""
    if CROP_MODEL_PATH.exists() and YIELD_MODEL_PATH.exists():
        return
    import subprocess
    for script in ("phase2_pipeline.py", "phase3_train_models.py"):
        subprocess.run([sys.executable, str(PROJECT_ROOT / script)], cwd=PROJECT_ROOT, check=False)


ensure_models()
crop_bundle = load_model(CROP_MODEL_PATH, "crop_recommendation")
yield_bundle = load_model(YIELD_MODEL_PATH, "yield_prediction")


def error(message, status=400, details=None):
    payload = {"success": False, "error": message}
    if details is not None:
        payload["details"] = details
    return jsonify(payload), status


def get_json_body():
    if not request.is_json:
        return None, error("Content-Type must be application/json.", 415)
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return None, error("Request body must be a JSON object.", 400)
    return body, None


def normalize_district(value):
    return " ".join(str(value).strip().lower().replace("-", " ").split())


def validate_number(data, key, required=True, minimum=None, maximum=None):
    value = data.get(key)
    if value is None or value == "":
        if required:
            raise ValueError(f"'{key}' is required.")
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"'{key}' must be numeric.")
    if not np.isfinite(number):
        raise ValueError(f"'{key}' must be a finite number.")
    if minimum is not None and number < minimum:
        raise ValueError(f"'{key}' must be at least {minimum}.")
    if maximum is not None and number > maximum:
        raise ValueError(f"'{key}' must be at most {maximum}.")
    return number


def validate_text(data, key, required=True):
    value = data.get(key)
    if value is None or str(value).strip() == "":
        if required:
            raise ValueError(f"'{key}' is required.")
        return None
    return str(value).strip()


def check_model(bundle, name):
    if bundle is None:
        raise RuntimeError(
            f"{name} model is not loaded. Train it in Phase 3 and place the "
            f"resulting .joblib file in the project's models/ folder."
        )


@app.get("/")
def home():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.get("/sw.js")
def service_worker():
    resp = send_from_directory(FRONTEND_DIR, "sw.js", mimetype="application/javascript")
    resp.headers["Cache-Control"] = "no-cache"
    resp.headers["Service-Worker-Allowed"] = "/"
    return resp


@app.get("/manifest.webmanifest")
def manifest():
    return send_from_directory(FRONTEND_DIR, "manifest.webmanifest", mimetype="application/manifest+json")


@app.get("/api/health")
def health():
    return jsonify({
        "success": True,
        "service": "AgroSmart AI API",
        "models": {
            "crop_recommendation_loaded": crop_bundle is not None,
            "yield_prediction_loaded": yield_bundle is not None
        },
        "model_errors": model_load_errors
    })


@app.get("/api/model-info")
def model_info():
    def describe(bundle):
        if bundle is None:
            return None
        return {
            "model_name": bundle.get("model_name", "Unknown"),
            "features": bundle.get("feature_columns", []),
            "target": bundle.get("target"),
            "target_unit": bundle.get("target_unit")
        }
    return jsonify({
        "success": True,
        "crop_recommendation": describe(crop_bundle),
        "yield_prediction": describe(yield_bundle)
    })


@app.post("/api/crop-recommendation")
def crop_recommendation():
    try:
        check_model(crop_bundle, "Crop recommendation")
        data, response = get_json_body()
        if response:
            return response

        row = {
            "district_key": normalize_district(validate_text(data, "district")),
            "season": validate_text(data, "season").title(),
            "N": validate_number(data, "N", minimum=0),
            "P": validate_number(data, "P", minimum=0),
            "K": validate_number(data, "K", minimum=0),
            "pH": validate_number(data, "pH", minimum=0, maximum=14),
            "temperature": validate_number(data, "temperature", minimum=-10, maximum=60),
            "rainfall": validate_number(data, "rainfall", minimum=0, maximum=2000),
            "humidity": validate_number(data, "humidity", minimum=0, maximum=100)
        }

        feature_columns = crop_bundle["feature_columns"]
        X = pd.DataFrame([row]).reindex(columns=feature_columns)
        model = crop_bundle["model"]
        prediction = str(model.predict(X)[0])

        alternatives = []
        estimator = model.named_steps.get("model") if hasattr(model, "named_steps") else None
        if estimator is not None and hasattr(estimator, "predict_proba"):
            probabilities = model.predict_proba(X)[0]
            classes = estimator.classes_
            ranked = sorted(zip(classes, probabilities), key=lambda item: item[1], reverse=True)
            alternatives = [
                {"crop": str(label), "probability": round(float(prob), 4)}
                for label, prob in ranked if str(label) != prediction
            ][:3]
            confidence = float(max(probabilities))
        else:
            confidence = None

        return jsonify({
            "success": True,
            "task": "crop_classification",
            "predicted_crop": prediction,
            "confidence": round(confidence, 4) if confidence is not None else None,
            "alternatives": alternatives,
            "interpretation": (
                "This model predicts the historically recorded crop class from "
                "the training data. It does not by itself establish agronomic "
                "optimality or guarantee crop suitability."
            )
        })
    except ValueError as exc:
        return error(str(exc), 400)
    except RuntimeError as exc:
        return error(str(exc), 503)
    except Exception as exc:
        app.logger.exception("Crop recommendation failed")
        return error("Crop recommendation failed.", 500, str(exc))


@app.post("/api/yield-prediction")
def yield_prediction():
    try:
        check_model(yield_bundle, "Yield prediction")
        data, response = get_json_body()
        if response:
            return response

        row = {
            "district_key": normalize_district(validate_text(data, "district")),
            "crop": validate_text(data, "crop"),
            "season": validate_text(data, "season").title(),
            "year": validate_number(data, "year", minimum=1900, maximum=2100),
            "N": validate_number(data, "N", minimum=0),
            "P": validate_number(data, "P", minimum=0),
            "K": validate_number(data, "K", minimum=0),
            "pH": validate_number(data, "pH", minimum=0, maximum=14),
            "temperature": validate_number(data, "temperature", minimum=-10, maximum=60),
            "rainfall": validate_number(data, "rainfall", minimum=0, maximum=2000),
            "humidity": validate_number(data, "humidity", minimum=0, maximum=100)
        }

        feature_columns = yield_bundle["feature_columns"]
        X = pd.DataFrame([row]).reindex(columns=feature_columns)
        prediction = float(yield_bundle["model"].predict(X)[0])
        if not np.isfinite(prediction):
            raise ValueError("Model returned a non-finite yield prediction.")
        prediction = max(0.0, prediction)

        area = validate_number(data, "area_hectares", required=False, minimum=0)
        result = {
            "success": True,
            "task": "yield_regression",
            "predicted_yield_t_ha": round(prediction, 4),
            "unit": "tonnes per hectare"
        }
        if area is not None:
            result["area_hectares"] = area
            result["estimated_production_tonnes"] = round(prediction * area, 3)
            result["production_unit"] = "tonnes"

        result["note"] = (
            "Prediction is an estimate based on the model's training data. "
            "It is not a guaranteed harvest outcome."
        )
        return jsonify(result)
    except ValueError as exc:
        return error(str(exc), 400)
    except RuntimeError as exc:
        return error(str(exc), 503)
    except Exception as exc:
        app.logger.exception("Yield prediction failed")
        return error("Yield prediction failed.", 500, str(exc))


DATA_FILE = PROJECT_ROOT / "data" / "processed" / "agrosmart_merged_research.csv"
REPORT_DIR = PROJECT_ROOT / "reports"
FEATURES = ["N", "P", "K", "pH", "temperature", "rainfall", "humidity"]


@app.get("/api/summary")
def summary():
    if not DATA_FILE.exists():
        return error("Merged dataset not found. Run phase2_pipeline.py.", 503)
    df = pd.read_csv(DATA_FILE)
    share = (df["crop"].value_counts(normalize=True) * 100).round(1)
    by_year = df.groupby("year")["yield_t_ha"].mean().round(3)
    return jsonify({
        "success": True, "records": int(len(df)),
        "districts": sorted(df["district_key"].str.title().unique().tolist()),
        "crops": sorted(df["crop"].unique().tolist()),
        "seasons": sorted(df["season"].unique().tolist()),
        "crop_share": share.to_dict(),
        "yield_by_year": {str(k): float(v) for k, v in by_year.items()},
        "ranges": {f: [float(df[f].min()), float(df[f].max())] for f in FEATURES},
    })


@app.get("/api/performance")
def performance():
    try:
        c = pd.read_csv(REPORT_DIR / "classification_model_comparison.csv").iloc[0]
        r = pd.read_csv(REPORT_DIR / "regression_model_comparison.csv").iloc[0]
        split = next((l.split(":", 1)[1].strip() for l in
                      (REPORT_DIR / "regression_report.txt").read_text().splitlines()
                      if l.startswith("Split:")), "")
    except Exception:
        return error("Reports not found. Run phase3_train_models.py.", 503)
    return jsonify({"success": True, "classifier": {
        "model": c["model"], "accuracy": float(c["accuracy"]),
        "precision": float(c["precision_weighted"]), "recall": float(c["recall_weighted"]),
        "f1": float(c["f1_weighted"])},
        "regressor": {"model": r["model"], "mae": float(r["MAE_t_ha"]),
                      "rmse": float(r["RMSE_t_ha"]), "r2": float(r["R2"]), "split": split}})


climate_engine = (ClimateScenarioEngine(crop_bundle, yield_bundle)
                  if crop_bundle and yield_bundle else None)


@app.post("/api/climate-scenario")
def climate_scenario():
    try:
        check_model(crop_bundle, "Crop recommendation")
        if climate_engine is None:
            raise RuntimeError("Climate engine unavailable: both models are required.")
        data, response = get_json_body()
        if response:
            return response
        result = climate_engine.compare(data)
        result["success"] = True
        return jsonify(result)
    except ValueError as exc:
        return error(str(exc), 400)
    except RuntimeError as exc:
        return error(str(exc), 503)
    except Exception:
        app.logger.exception("Climate scenario failed")
        return error("Unable to calculate climate scenario.", 500)


if __name__ == "__main__":
    # Development server only. Use a production WSGI server when deploying.
    app.run(host=os.environ.get("HOST", "127.0.0.1"), port=int(os.environ.get("PORT", 5000)), debug=False)
