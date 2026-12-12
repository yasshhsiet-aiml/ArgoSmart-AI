Hosted preview: predictions come from an in-browser nearest-neighbour demo over **synthetic** sample data. The downloadable ZIP runs the real trained scikit-learn models.

🌱

**AgroSmart AI** INTELLIGENT AGRICULTURE

WORKSPACE

SYSTEM

**🌿 Growing smarter together** Decision support for climate-aware agriculture in Andhra Pradesh.

AGROSMART AI / AGRICULTURE INTELLIGENCE

# Dashboard

A

Project Administrator

## Smarter decisions. Better harvests.

Explore data-driven crop recommendations, yield estimates and climate what-if analysis for Andhra Pradesh agriculture.

🌾

Districts covered 📍

6

East Godavari, Guntur, Kakinada, Konaseema, Krishna, West Godavari

Crop categories 🌱

4

Blackgram, Groundnut, Maize, Rice

Crop model 🤖

In-browser demo (k-nearest neighbours)

Trained on 200 synthetic sample records

Yield model 📊

In-browser demo (k-nearest neighbours)

Trained on 200 synthetic sample records

### Agricultural trend overview

Mean yield (t/ha) per year - synthetic sample data.

### Crop distribution

Sample categories for layout preview only.

Blackgram

**25%**

Groundnut

**25%**

Maize

**25%**

Rice

**25%**

### Recent activity

Predictions made during this browser session will appear here.

No predictions yet. Start with Crop Recommendation.

## Crop Recommendation

Enter soil and climate conditions to request a crop recommendation.

Andhra Pradesh

### Farm and environmental details

Fields marked with * are required for this interface demo.

District *

Season *

Nitrogen (N) — kg/ha *

Phosphorus (P) — kg/ha *

Potassium (K) — kg/ha *

Soil pH *

Temperature (°C) *

Humidity (%) *

Rainfall (mm) *

Soil type

### Result

## Yield Prediction

Estimate crop yield and total production using your trained regression model.

### Yield prediction inputs

Enter the crop and farm details.

District *

Crop *

Season *

Cultivated area (hectares) *

Seasonal rainfall (mm)

Average temperature (°C)

Nitrogen (N) kg/ha

Phosphorus (P) kg/ha

Potassium (K) kg/ha

Soil pH

Humidity (%)

Year

### Result

## Explainable AI

Understand which features influenced a model prediction.

### Global feature importance

Illustrative values only — replace with SHAP output.

Rainfall

**0.90**

Nitrogen

**0.76**

Temperature

**0.63**

Soil pH

**0.48**

Humidity

**0.36**

### How to interpret SHAP

Explanation guide for your thesis prototype.

Positive SHAP value **Pushes output higher**

Negative SHAP value **Pushes output lower**

Absolute SHAP value **Contribution strength**

Display SHAP explanations generated for the actual prediction and the exact model version. Do not present manually entered importance scores as model explanations.

## Climate What-if Analysis

Explore hypothetical changes in climate inputs and compare model outputs.

Scenario simulator

### Adjust scenario parameters

Change values to prepare a hypothetical scenario.

Temperature change **0 °C**

Rainfall change **0%**

Humidity change (points) **0 pts**

Crop for yield comparison

### Scenario comparison

Baseline = the values in the Crop Recommendation form.

### Scenario settings

Temperature shift **0 °C**

Rainfall shift **0%**

Humidity shift **0%**

Model output **Pending**

This is sensitivity / what-if analysis, not a weather forecast. Predictions should stay within the range supported by the training data.

## Dataset & Model Performance

Report metrics measured on held-out test data.

### Crop classifier

Best model: Logistic Regression (weighted metrics)

Accuracy **0.160**

Precision (weighted) **0.163**

Recall (weighted) **0.160**

F1-score (weighted) **0.159**

### Yield regressor

Best model: Random Forest

MAE **0.228 t/ha**

RMSE **0.351 t/ha**

R² score **0.963**

Test period **Temporal holdout: test years >= 2023**

Use a leakage-safe evaluation design. For yield prediction, consider a time-based holdout; for regional generalization, consider testing on districts not used during training.

## Prediction History

Session-only log of interactions with this front-end prototype.

| Type | District / Crop | Input summary | Status |
| --- | --- | --- | --- |
| No prediction history available. |  |  |  |

## Settings

Project configuration and implementation notes.

### AgroSmart AI configuration

Project focus **Andhra Pradesh**

Frontend **HTML · CSS · JavaScript**

Suggested backend **Python Flask / FastAPI**

Suggested database **MySQL**

Explainability **SHAP**

This file is a front-end prototype. Model training, SHAP calculations, database storage, authentication and live prediction APIs are not included yet.

AgroSmart AI · Explainable and Climate-Adaptive Crop Recommendation & Yield Prediction