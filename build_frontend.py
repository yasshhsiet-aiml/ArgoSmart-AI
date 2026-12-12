"""Builds frontend/index.html from the supplied interface, and (with --static) a standalone hosted preview."""
import re, sys, json
from pathlib import Path
R = Path(__file__).resolve().parent
h = (R / "frontend" / "_original_interface.html").read_text(encoding="utf-8")
# remove the placeholder demo handlers
h = re.sub(r'  document\.getElementById\("cropForm"\).*?(?=  \["temp","rain","humid"\])', '', h, flags=re.S)
h = re.sub(r'  document\.getElementById\("scenarioBtn"\).*?(?=  document\.getElementById\("clearHistory"\))', '', h, flags=re.S)
h = h.replace("Demo input saved", "Completed").replace('Humidity change</label><strong id="humidVal">0%', 'Humidity change (points)</label><strong id="humidVal">0 pts')
h = h.replace("key===\"temp\"?`${input.value} °C`:`${input.value}%`", "key===\"temp\"?`${input.value} °C`:key===\"humid\"?`${input.value} pts`:`${input.value}%`")
# data-aligned dropdowns (districts / seasons / crops present in the training data)
D = "".join(f"<option>{d}</option>" for d in ["East Godavari","Guntur","Kakinada","Konaseema","Krishna","West Godavari"])
C = "".join(f"<option>{c}</option>" for c in ["Rice","Maize","Groundnut","Blackgram"])
Sx = "<option>Kharif</option><option>Rabi</option><option>Zaid</option>"
for sid, ph in (("district","Select district"),("yieldDistrict","Select district")):
    h = re.sub(rf'(<select[^>]*id="{sid}"[^>]*>)<option value="">{ph}</option>.*?</select>', rf'\1<option value="">{ph}</option>{D}</select>', h, flags=re.S)
h = re.sub(r'(id="yieldCrop"[^>]*>)<option value="">Select crop</option>.*?</select>', rf'\1<option value="">Select crop</option>{C}</select>', h, flags=re.S)
for sid in ("season", "yieldSeason"):
    h = re.sub(rf'(id="{sid}"[^>]*>)<option value="">Select season</option>.*?</select>', rf'\1<option value="">Select season</option>{Sx}</select>', h, flags=re.S)
h = h.replace('<div class="field"><label>Soil type</label>', '<div class="field" style="display:none"><label>Soil type</label>')
extra = "".join(f'<div class="field"><label>{l}</label><input id="{i}" type="number" step="any" placeholder="from Crop Recommendation form"></div>' for l, i in
    [("Nitrogen (N) kg/ha","yieldN"),("Phosphorus (P) kg/ha","yieldP"),("Potassium (K) kg/ha","yieldK"),("Soil pH","yieldPh"),("Humidity (%)","yieldHum"),("Year","yieldYear")])
h = h.replace('</div><div class="actions"><button class="btn" type="submit">Estimate yield', extra + '</div><div class="actions"><button class="btn" type="submit">Estimate yield')
h = h.replace("Average rainfall (mm)", "Seasonal rainfall (mm)").replace('placeholder="e.g. 850"', 'placeholder="e.g. 150"')
# result panels
h = h.replace("Demo interface response", "Result").replace("Production calculation preview", "Result")
h = re.sub(r'<p id="cropResultText"></p><p><b>Important:</b>.*?</p>', '<p id="cropResultText"></p>', h, flags=re.S)
h = re.sub(r'<p id="yieldResultText"></p><p><b>Note:</b>.*?</p>', '<p id="yieldResultText"></p>', h, flags=re.S)
# climate card
h = h.replace('<button class="btn" id="scenarioBtn">', '<div class="field" style="margin-bottom:16px"><label>Crop for yield comparison</label><select id="scenarioCrop">' + C + '</select></div><button class="btn" id="scenarioBtn">')
h = h.replace('<strong>Pending</strong>', '<strong id="modelOut">Pending</strong>')
h = h.replace('</div></div><div class="notice">This is sensitivity', '</div><div id="scenarioOut" style="margin-top:12px"></div></div><div class="notice">This is sensitivity')
h = h.replace("Connect your trained models to populate these outputs.", "Baseline = the values in the Crop Recommendation form.")
h = h.replace("Precision (macro)", "Precision (weighted)").replace("Recall (macro)", "Recall (weighted)").replace("F1-score (macro)", "F1-score (weighted)")
js = (R / "frontend" / "agro-connect.js").read_text(encoding="utf-8")
mjs = (R / "frontend" / "mobile.js").read_text(encoding="utf-8")
CSS = """
.tabbar{display:none}
@media(max-width:760px){
 html{-webkit-text-size-adjust:100%}
 body{padding-bottom:calc(68px + env(safe-area-inset-bottom,0px));-webkit-tap-highlight-color:transparent}
 .tabbar{display:flex;position:fixed;left:0;right:0;bottom:0;background:#fff;border-top:1px solid var(--line);padding:6px 4px calc(6px + env(safe-area-inset-bottom,0px));z-index:8}
 .tab{flex:1;border:0;background:none;display:flex;flex-direction:column;align-items:center;gap:2px;font-size:10px;font-weight:700;color:#7a867e;padding:4px 0;cursor:pointer}
 .tab span{font-size:21px;line-height:1.1}.tab.active{color:var(--green)}
 main{padding-top:calc(10px + env(safe-area-inset-top,0px))}
 .topbar{position:sticky;top:0;background:var(--bg);z-index:4;padding:8px 0;margin-bottom:12px}
 .mobile-menu{display:none!important}
 aside{z-index:10;width:82%;max-width:300px;padding-top:calc(25px + env(safe-area-inset-top,0px))}
 .field input,.field select{font-size:16px;padding:13px}
 .actions{flex-direction:column}.btn{width:100%;padding:14px 18px;font-size:13px}
 .stats{grid-template-columns:1fr 1fr}.card{padding:15px}
 .hero{padding:18px}.hero .hero-icon{display:none}.date-pill{display:none}
 footer{display:none}
}
#installBtn{display:none;padding:8px 12px}
"""
TABS = ('<nav class="tabbar" aria-label="Main">' + "".join(f'<button class="tab{" active" if i==0 else ""}" data-page="{p}"><span>{e}</span>{l}</button>' for i,(p,e,l) in enumerate([("dashboard","🏠","Home"),("recommend","🌾","Crop"),("yield","📈","Yield"),("climate","☀","Climate")])) + '<button class="tab" id="moreTab"><span>☰</span>More</button></nav>')
h = h.replace("</style>", CSS + "</style>", 1).replace("<body>", "<body>" + TABS, 1)
h = h.replace('<div class="user">', '<div class="user"><button class="btn secondary" id="installBtn">Install app</button>', 1)
h = h.replace('width=device-width, initial-scale=1.0"', 'width=device-width, initial-scale=1.0, viewport-fit=cover"')
h = h.replace("<title>", '<meta name="theme-color" content="#176b45"><title>', 1)
defaults = ('<script>addEventListener("DOMContentLoaded",()=>{const d={district:"East Godavari",season:"Kharif",nitrogen:200,phosphorus:40,potassium:200,ph:6.5,temperature:28,humidity:75,rainfall:150};'
            'for(const k in d)document.getElementById(k).value=d[k];document.getElementById("area").value=2;document.getElementById("yieldYear").value=2024});</script>')
if "--static" in sys.argv:
    import pandas as pd
    sys.path.insert(0, str(R / "backend")); import app as a; c = a.app.test_client()
    rows = pd.read_csv(R / "data/processed/agrosmart_merged_research.csv").dropna(subset=["N","P","K","pH","temperature","rainfall","humidity"])[["district_key","season","crop","year","yield_t_ha","N","P","K","pH","temperature","rainfall","humidity"]].round(3).to_dict("records")
    S = {"offline": True, "rows": rows, "summary": c.get("/api/summary").json, "performance": c.get("/api/performance").json}
    banner = '<div style="background:#fff8e8;border-bottom:1px solid #f1e3bd;color:#7a6228;font:12px Inter,Arial;padding:8px 14px;text-align:center;z-index:9">Hosted preview: predictions come from an in-browser nearest-neighbour demo over <b>synthetic</b> sample data. The downloadable ZIP runs the real trained scikit-learn models.</div>'
    h = h.replace("<body>", "<body>" + banner, 1)
    h = h.replace("</body>", f'{defaults}<script>window.AGRO_STATIC={json.dumps(S, separators=(",",":"), allow_nan=False)};</script><script>{js}</script><script>{mjs}</script></body>')
    h = h.replace("<title>", '<meta name="claude:search" content="AgroSmart AI dashboard for Andhra Pradesh agriculture: crop recommendation, yield prediction and climate what-if analysis using synthetic sample data. Similar to a smart-farming decision-support tool."><title>', 1)
    (R / "AgroSmart-AI_preview.html").write_text(h, encoding="utf-8"); print("static built", len(h))
else:
    h = h.replace("<title>", '<link rel="manifest" href="/manifest.webmanifest"><link rel="apple-touch-icon" href="/static/icons/icon-192.png"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-status-bar-style" content="default"><meta name="apple-mobile-web-app-title" content="AgroSmart"><title>', 1)
    h = h.replace("</body>", defaults + '<script src="/static/agro-connect.js"></script><script src="/static/mobile.js"></script></body>')
    (R / "frontend" / "index.html").write_text(h, encoding="utf-8"); print("index built")
