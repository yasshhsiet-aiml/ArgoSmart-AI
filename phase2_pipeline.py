"""AgroSmart AI - Phase 2: merge raw CSVs into data/processed/agrosmart_merged_research.csv
(Reconstructed because the original phase-2 script was not supplied; output columns match Phase 3.)
Join logic: crop rows + soil (district, fiscal year mean) + weather (district, season mean).
Weather sample covers one year only, so it is joined by district+season, not by year."""
from pathlib import Path
import pandas as pd
R = Path(__file__).resolve().parent
raw = R / "data" / "raw"
crop = pd.read_csv(raw / "crop_production.csv")
soil = pd.read_csv(raw / "soil_health.csv")
wx = pd.read_csv(raw / "weather_daily.csv", parse_dates=["date"])
key = lambda s: s.astype(str).str.strip().str.lower().str.replace("-", " ").str.split().str.join(" ")
for d, c in ((crop, "district_as_per_lgd"), (soil, "district_as_per_lgd"), (wx, "district")):
    d["district_key"] = key(d[c])
# Kharif = Jun-Oct, Rabi = Nov-Feb, Zaid = Mar-May
wx["season"] = wx["date"].dt.month.map(lambda m: "Kharif" if 6 <= m <= 10 else ("Rabi" if m in (11, 12, 1, 2) else ("Zaid" if m in (3, 4, 5) else None)))
wx = wx.dropna(subset=["season"])
wx_s = wx.groupby(["district_key", "season"], as_index=False).agg(
    temperature=("temperature_c", "mean"), rainfall=("rainfall_mm", "sum"), humidity=("relative_humidity", "mean"))
soil_y = soil.groupby(["district_key", "fiscal_year"], as_index=False).agg(
    N=("nitrogen_kg_per_hectare", "mean"), P=("phosphorous_kg_per_hectare", "mean"),
    K=("potassium_kg_per_hectare", "mean"), pH=("ph", "mean"))
df = crop.merge(soil_y, on=["district_key", "fiscal_year"], how="left").merge(wx_s, on=["district_key", "season"], how="left")
df["year"] = df["fiscal_year"].str[:4].astype(int)
df["yield_t_ha"] = df["production"] / df["area"]  # tonnes / hectare (equals crop_yield/1000 in the sample)
df["crop"] = df["crop"].str.strip()
cols = ["district_key", "fiscal_year", "year", "season", "crop", "area", "production", "yield_t_ha",
        "N", "P", "K", "pH", "temperature", "rainfall", "humidity"]
out = df[cols].round(4)
(R / "data" / "processed").mkdir(parents=True, exist_ok=True)
out.to_csv(R / "data" / "processed" / "agrosmart_merged_research.csv", index=False)
print("Saved", out.shape, "| missing weather rows:", int(out["temperature"].isna().sum()))
print(out.describe().T[["min", "max"]])
