# Voxify — Text to Speech

A text-to-speech website with a static frontend and Python API.

## Architecture
- `frontend/`: HTML, CSS and JavaScript; deploy this folder to GitHub Pages.
- `backend/`: FastAPI + gTTS; deploy as a Python web service on Render.

GitHub Pages serves static files only; it cannot run Python. The frontend calls the separately hosted API.

## Deploy backend
1. Sign in to Render and create a New → Blueprint service from this repository.
2. Render detects `backend/render.yaml`. Deploy `voxify-tts-api`.
3. Copy the deployed service URL.
4. Replace `https://YOUR-BACKEND-NAME.onrender.com` in `frontend/app.js` with that URL and commit the change.
5. Set Render's `ALLOWED_ORIGINS` to your exact GitHub Pages origin for tighter CORS settings.

## Deploy frontend
1. In GitHub, open Settings → Pages.
2. Choose Deploy from a branch, branch `main`, folder `/frontend`, then Save.
3. GitHub will show the published Pages URL.

## Run locally
Install dependencies with `pip install -r backend/requirements.txt`, then run `cd backend && uvicorn main:app --reload`. The API is available at `http://127.0.0.1:8000`; set `API_BASE` to that address for local testing.

## Notes
- Speech generation requires internet access and depends on the gTTS provider.
- The starter has a basic per-IP throttle; public production use needs stronger rate limiting and monitoring.
- Free hosting may sleep when idle, making the first request slower.
- Never commit API keys, passwords, or private credentials.
- Audio is held in the browser; this starter does not save text history.
