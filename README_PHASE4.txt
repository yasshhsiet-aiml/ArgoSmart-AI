AGROSMART AI - PHASE 4 BACKEND

1. Copy backend/app.py into your main AgroSmart-AI/backend/ folder.
2. Keep trained Phase 3 model files in AgroSmart-AI/models/:
   - crop_recommendation_best.joblib
   - yield_prediction_best.joblib
3. Install dependencies:
   pip install -r requirements.txt
4. Start API from the project root:
   python backend/app.py

API endpoints:
  GET  http://127.0.0.1:5000/api/health
  GET  http://127.0.0.1:5000/api/model-info
  POST http://127.0.0.1:5000/api/crop-recommendation
  POST http://127.0.0.1:5000/api/yield-prediction

Example crop request JSON:
{
  "district": "East Godavari",
  "season": "Kharif",
  "N": 90,
  "P": 42,
  "K": 43,
  "pH": 6.5,
  "temperature": 28.5,
  "rainfall": 850,
  "humidity": 75
}

Example yield request JSON:
{
  "district": "East Godavari",
  "crop": "Rice",
  "season": "Kharif",
  "year": 2023,
  "N": 90,
  "P": 42,
  "K": 43,
  "pH": 6.5,
  "temperature": 28.5,
  "rainfall": 850,
  "humidity": 75,
  "area_hectares": 2
}

FRONTEND CONNECTION:
Use fetch() from your JavaScript. Send Content-Type: application/json and
JSON.stringify(formData). Read the JSON response and show success/error state.

IMPORTANT:
- The API loads the model bundles created by Phase 3.
- If Phase 3 has not completed successfully, the API will report that model
  files are missing and prediction endpoints return HTTP 503.
- The crop model predicts historical crop labels, not proven optimal crops.
- Only load trusted joblib files; pickle/joblib can execute code on load.
- This development server/debug mode is not production deployment security.
- Configure CORS to allow only your frontend origin before deployment.
