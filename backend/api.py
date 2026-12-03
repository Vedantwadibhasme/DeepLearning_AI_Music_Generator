
import sys
import subprocess
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel


# ==============================
# PROJECT PATHS
# ==============================

ROOT = Path(__file__).resolve().parent.parent
BACKEND = ROOT / "backend"

MIDI_FILE = BACKEND / "generated" / "ai_music.mid"
WAV_FILE = BACKEND / "generated" / "ai_music.wav"

MODEL_FILE = BACKEND / "models" / "music_lstm.pth"
SOUNDFONT = BACKEND / "soundfonts" / "piano.sf2"

FLUIDSYNTH = Path(r"C:\tools\fluidsynth\bin\fluidsynth.exe")


# ==============================
# FASTAPI APPLICATION
# ==============================

app = FastAPI(title="AI Music Generator API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==============================
# GENERATION REQUEST MODEL
# ==============================

class GenerateRequest(BaseModel):
    genre: str = "classical"


# ==============================
# API STATUS
# ==============================

@app.get("/api/status")
def status():
    return {
        "api": "online",
        "model_exists": MODEL_FILE.exists(),
        "soundfont_exists": SOUNDFONT.exists(),
        "fluidsynth_exists": FLUIDSYNTH.exists(),
    }


# ==============================
# GENERATE AI MUSIC
# ==============================

@app.post("/api/generate")
def generate_music(request: GenerateRequest):

    genre = request.genre.lower().strip()

    allowed_genres = [
        "classical",
        "lofi",
        "cinematic",
    ]

    # Validate genre
    if genre not in allowed_genres:
        raise HTTPException(
            status_code=400,
            detail="Invalid genre. Choose classical, lofi, or cinematic."
        )

    try:

        # Check AI model
        if not MODEL_FILE.exists():
            raise HTTPException(
                status_code=500,
                detail="Trained AI model not found."
            )

        # Check SoundFont
        if not SOUNDFONT.exists():
            raise HTTPException(
                status_code=500,
                detail="Piano SoundFont not found."
            )

        # Check FluidSynth
        if not FLUIDSYNTH.exists():
            raise HTTPException(
                status_code=500,
                detail="FluidSynth is not installed."
            )

        # Create output directory if missing
        MIDI_FILE.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        # ==============================
        # RUN AI MUSIC GENERATOR
        # ==============================

        result = subprocess.run(
            [
                sys.executable,
                str(BACKEND / "generate.py"),
                "--genre",
                genre,
            ],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            timeout=180,
        )

        # Check generation error
        if result.returncode != 0:

            print("\n===== AI GENERATION ERROR =====")
            print("STDOUT:", result.stdout)
            print("STDERR:", result.stderr)

            raise HTTPException(
                status_code=500,
                detail="AI generation failed: " + result.stderr[-3000:]
            )

        # Check generated MIDI
        if not MIDI_FILE.exists():
            raise HTTPException(
                status_code=500,
                detail="AI did not create the MIDI file."
            )

        # ==============================
        # RENDER MIDI INTO WAV AUDIO
        # ==============================

        audio = subprocess.run(
            [
                str(FLUIDSYNTH),
                "-ni",
                "-F", str(WAV_FILE),
                "-T", "wav",
                str(SOUNDFONT),
                str(MIDI_FILE),
            ],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            timeout=120,
        )

        # Check audio rendering error
        if audio.returncode != 0 or not WAV_FILE.exists():

            print("\n===== AUDIO RENDERING ERROR =====")
            print("STDOUT:", audio.stdout)
            print("STDERR:", audio.stderr)

            raise HTTPException(
                status_code=500,
                detail="Audio rendering failed: " + audio.stderr[-3000:]
            )

        # ==============================
        # SUCCESS RESPONSE
        # ==============================

        return {
            "success": True,
            "message": "AI music generated successfully!",
            "genre": genre,
            "audio_url": "/api/audio",
            "midi_url": "/api/midi",
        }

    except subprocess.TimeoutExpired:
        raise HTTPException(
            status_code=504,
            detail="Music generation timed out."
        )


# ==============================
# PLAY GENERATED AUDIO
# ==============================

@app.get("/api/audio")
def get_audio():

    if not WAV_FILE.exists():
        raise HTTPException(
            status_code=404,
            detail="Generate music first."
        )

    return FileResponse(
        WAV_FILE,
        media_type="audio/wav",
        filename="ai_music.wav",
    )


# ==============================
# DOWNLOAD MIDI
# ==============================

@app.get("/api/midi")
def get_midi():

    if not MIDI_FILE.exists():
        raise HTTPException(
            status_code=404,
            detail="Generate music first."
        )

    return FileResponse(
        MIDI_FILE,
        media_type="audio/midi",
        filename="ai_music.mid",
    )
