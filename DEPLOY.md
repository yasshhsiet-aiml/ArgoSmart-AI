# Deploy AgroSmart AI (no code changes needed)

## Option A - Render (free, easiest)
1. Create a free GitHub repo and upload the contents of this folder (so `render.yaml` is at the repo root).
2. On render.com: New -> Blueprint -> pick the repo -> Apply. (Or New -> Web Service with
   Build: `pip install -r requirements.txt`, Start: `gunicorn --chdir backend app:app --bind 0.0.0.0:$PORT`.)
3. Wait for the build; open the https://....onrender.com URL. Free instances sleep when idle (first load ~30-60 s).

## Option B - Railway / Heroku-style hosts
Connect the repo; the included `Procfile` and `runtime.txt` are detected automatically.

## Option C - Docker (any VPS, Cloud Run, Fly.io, Azure)
    docker build -t agrosmart .
    docker run -p 8000:8000 agrosmart        # open http://localhost:8000

## Option D - PythonAnywhere
Upload the folder, create a virtualenv, `pip install -r requirements.txt`, and point the WSGI file at
`backend/app.py` (`from app import app as application`, with `backend` on sys.path).

## Notes
- Versions in requirements.txt are pinned to the ones that trained `models/*.joblib`. If you change
  them, retrain: `python phase2_pipeline.py && python phase3_train_models.py`. If model files are ever
  missing at startup, the app retrains them automatically from `data/raw`.
- CORS is off (site and API share one origin). To allow another frontend: set env `CORS_ORIGINS`.
- No login or rate limiting yet, and the data is synthetic: present it as a demo.
