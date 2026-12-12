# AgroSmart AI — complete project

Crop recommendation, yield prediction and climate what-if analysis (Andhra Pradesh), built from your Phase 2–6 files.

## Run it (3 commands)
```
pip install -r requirements.txt
python backend/app.py
# open http://127.0.0.1:5000
```
Windows: double-click `run.bat`. macOS/Linux: `./run.sh`.

The trained models (`models/*.joblib`) are already included. To rebuild everything from the raw CSVs:
```
python phase2_pipeline.py      # merge raw CSVs -> data/processed/
python phase3_train_models.py  # train + compare models -> models/, reports/
python build_frontend.py       # regenerate frontend/index.html
```

## Deploy
See `DEPLOY.md` - Render (`render.yaml`), Railway/Heroku (`Procfile`), or Docker (`Dockerfile`) work with no edits.

## Mobile app
Installable PWA - see `MOBILE.md` (Android/iPhone install steps, APK via PWABuilder).

## Layout
- `backend/app.py` – Flask API (Phase 4) + Phase 6 route `/api/climate-scenario` + `/api/summary`, `/api/performance`; also serves the website
- `backend/climate_scenario.py` – Phase 6 engine (one bug fixed: integer inputs could not take decimal scenario values)
- `frontend/` – your interface, wired to the API (`agro-connect.js`)
- `phase2_pipeline.py` – **new**: your original Phase 2 script was not uploaded, so this reconstructs it
- `data/`, `models/`, `reports/`, `docs/`

## Honest limitations
- All data is **synthetic** (see `docs/README_DATASETS.txt`). Metrics are demonstration-only, not research results. The crop classifier scores about 16% on 4 classes (at or below chance), as expected for random data.
- Konaseema (district) and Zaid (season, Mar-May) were **added as synthetic rows** by `add_synthetic_konaseema_zaid.py` so the models can use them. They are random draws, not observations - replace with real data. The data now has 6 districts, 4 crops and 3 seasons; Zaid has only these 4 crops (no watermelon, cucumber, etc.).
- Season mapping for weather: Kharif Jun-Oct, Rabi Nov-Feb, Zaid Mar-May.
- Soil data ends 2023-24 (32 merged rows have missing soil values) while crop data runs to 2024-25; those rows have missing soil values 
- Rainfall is the sum of sampled daily readings per district-season (an approximation).
- Explainable AI (SHAP) and the MySQL database mentioned in the interface are not implemented.
- Dev server only: add authentication, HTTPS and a production WSGI server before real deployment.
