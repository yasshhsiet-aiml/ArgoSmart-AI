# AgroSmart AI as a mobile app (PWA)

The site is an installable Progressive Web App: home-screen icon, full-screen launch (no browser bar),
bottom tab bar, and an offline app shell. Predictions still need the server (offline shows a clear message).

PWAs need **HTTPS**, so deploy first (see DEPLOY.md). `localhost` also works for testing.

## Install on a phone
- **Android (Chrome):** open your URL -> tap **Install app** (top bar) or Chrome menu -> *Install app*.
- **iPhone (Safari):** open your URL -> Share -> **Add to Home Screen**.
- **Desktop (Chrome/Edge):** install icon in the address bar.

## Test on your phone before deploying
Run `python backend/app.py` with `HOST=0.0.0.0` (e.g. `HOST=0.0.0.0 python backend/app.py`), then open
`http://<your-computer-LAN-IP>:5000` on the phone (same Wi-Fi). Install prompts need HTTPS, so use the deployed URL to install.

## Want a Play Store / APK file?
Once deployed, paste your HTTPS URL into https://www.pwabuilder.com and download the Android package
(it wraps this PWA; the manifest and icons are already set up). A native build needs the Android SDK, which is not included here.
