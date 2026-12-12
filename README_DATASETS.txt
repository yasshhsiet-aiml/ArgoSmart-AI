AGROSMART AI - SYNTHETIC SAMPLE DATASETS

This package contains three CSV files with 100 rows EACH:
1. data/raw/crop_production.csv
2. data/raw/soil_health.csv
3. data/raw/weather_daily.csv

IMPORTANT:
- These records are synthetic, generated for coding practice and pipeline testing.
- They are NOT official Andhra Pradesh government/IMD/NASA observations.
- Do NOT use them as empirical evidence, report research findings, or claim model
  performance from them in an M.Tech thesis.
- Replace them with verified source data before research evaluation.

The column names are aligned with the starter script agrosmart_phase2_pipeline.py.
Copy the data/raw folder into the same AgroSmart-AI project directory as the script.
Install: pip install pandas numpy matplotlib scikit-learn
Run: python agrosmart_phase2_pipeline.py

Note: weather_daily.csv contains 100 sample daily observations over a limited
illustrative period. It is not sufficient for robust seasonal climate analysis.
