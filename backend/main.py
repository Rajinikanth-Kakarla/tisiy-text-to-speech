import io
import os
import time
from collections import defaultdict, deque

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from gtts import gTTS
from pydantic import BaseModel, Field

app = FastAPI(title="Voxify Text-to-Speech API", version="1.0.0")

# For production, set ALLOWED_ORIGINS to your GitHub Pages URL.
# Example: https://yourname.github.io
origins_env = os.getenv("ALLOWED_ORIGINS", "*")
allowed_origins = [origin.strip() for origin in origins_env.split(",") if origin.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

class SpeechRequest(BaseModel):
    text: str = Field(min_length=1, max_length=5000)
    language: str = Field(default="en", min_length=2, max_length=10)

# Basic per-process request throttle. This is not a substitute for production
# authentication/rate limiting if the service receives significant public traffic.
requests_by_ip = defaultdict(deque)
WINDOW_SECONDS = 60
MAX_REQUESTS_PER_WINDOW = 8

@app.get("/")
def root():
    return {"service": "Voxify TTS API", "status": "online"}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/api/tts")
def text_to_speech(payload: SpeechRequest, request: Request):
    text = payload.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Please enter some text.")

    client_ip = request.client.host if request.client else "unknown"
    now = time.time()
    recent = requests_by_ip[client_ip]
    while recent and now - recent[0] > WINDOW_SECONDS:
        recent.popleft()
    if len(recent) >= MAX_REQUESTS_PER_WINDOW:
        raise HTTPException(status_code=429, detail="Too many requests. Please wait a minute and try again.")
    recent.append(now)

    try:
        audio_buffer = io.BytesIO()
        tts = gTTS(text=text, lang=payload.language, slow=False)
        tts.write_to_fp(audio_buffer)
        audio_buffer.seek(0)
        return StreamingResponse(
            audio_buffer,
            media_type="audio/mpeg",
            headers={"Content-Disposition": 'attachment; filename="voxify-speech.mp3"'}
        )
    except ValueError:
        raise HTTPException(status_code=400, detail="That language is not supported. Choose another language.")
    except Exception:
        raise HTTPException(status_code=502, detail="The speech provider could not generate audio. Please try again.")
