# AgroSmart AI — Phase 6 Climate Scenario Analysis

## Package files
- `backend/climate_scenario.py`: scenario comparison engine.
- `PHASE6_APP_INTEGRATION.py`: Flask route integration template.
- `requirements_phase6.txt`: dependencies.
- `README_PHASE6.txt`: instructions and research cautions.

## Installation
1. Copy `backend/climate_scenario.py` into your existing AgroSmart AI `backend/` directory.
2. Open `PHASE6_APP_INTEGRATION.py`.
3. Add its import, engine initialization and API route to your existing `backend/app.py`.
4. Replace `crop_model_bundle` and `yield_model_bundle` with the exact variables used in Phase 4.
5. Confirm every input field matches the exact `feature_columns` in each Phase 3 model bundle.
6. Restart Flask.

No new ML model is trained in Phase 6. It reuses the Phase 3 crop classifier and yield regressor.

## API
`POST /api/climate-scenario`

The JSON request requires:
- `crop_inputs`: all exact features required by the crop model.
- `yield_inputs`: all exact features required by the yield model.
- `climate_changes`: optional temperature, rainfall and humidity changes.

Change modes:
- `delta`: add a fixed amount, e.g. +2 °C or -50 mm rainfall.
- `percent`: percentage change, e.g. -15 means a 15% decrease.
- `set`: set an absolute value.

## Test
Use the example JSON in `PHASE6_APP_INTEGRATION.py` after adapting the feature names.
Send it to `http://127.0.0.1:5000/api/climate-scenario` with Content-Type application/json.

## Interpretation
- `recommendation_changed`: whether the predicted crop label changes.
- `yield_prediction.difference`: scenario yield minus baseline yield.
- `yield_prediction.percentage_change`: relative change from baseline.
- `class_scores`: probability scores only if the classifier supports `predict_proba`.

## Critical research limitations
1. This is a climate what-if sensitivity analysis, not a climate forecast.
2. A model prediction under changed weather does not prove a real-world crop response.
3. Scenario inputs outside the training-data range are extrapolations and may be unreliable. Before thesis evaluation, implement range checks using training-data quantiles/ranges and flag out-of-distribution scenarios.
4. A single annual or seasonal rainfall feature cannot represent rainfall timing, dry spells, floods or irrigation. State this limitation.
5. Soil, crop, season and district are held constant unless explicitly changed. The tool does not simulate crop physiology or adaptation practices.
6. Use credible climate scenario ranges and cite the source of those ranges in the thesis. Do not present arbitrary sliders as official climate projections.
7. Crop labels learned from historical planting patterns are not automatically agronomically optimal recommendations.
8. Yield target units are inherited from Phase 3; verify the target is t/ha before labelling the UI output as t/ha.
9. Results are not actual findings until tested with verified data, saved models and held-out evaluation.

## Recommended research evaluation
- Select representative districts and crops.
- Define baseline and climate perturbation ranges with a documented rationale.
- Compare baseline and scenario predictions for every test observation.
- Report mean and median yield change, percentage change, crop-label change frequency and confidence changes.
- Report uncertainty / limitations and the proportion of scenarios outside training support.
- Compare model sensitivity across districts and seasons.