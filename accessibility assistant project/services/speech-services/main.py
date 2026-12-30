
import os
import logging
import tempfile
from functools import lru_cache

from fastapi import FastAPI, UploadFile, File, HTTPException
from faster_whisper import WhisperModel


# ==========================================
# FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="Accessibility Assistant - Speech Service",
    description="Hindi and English Audio Speech-to-Text API",
    version="1.2.0"
)


# ==========================================
# LOGGING CONFIGURATION
# ==========================================

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ==========================================
# FILE CONFIGURATION
# ==========================================

ALLOWED_TYPES = {
    "audio/wav",
    "audio/x-wav",
    "audio/wave",
    "audio/mpeg",
    "audio/mp3",
    "audio/webm",
    "audio/ogg",
    "video/mp4",
    "audio/mp4",
    "application/mp4",
    "application/ogg"
}

ALLOWED_EXTENSIONS = {
    ".wav",
    ".mp3",
    ".webm",
    ".ogg",
    ".mp4"
}

MAX_FILE_SIZE = 20 * 1024 * 1024

DEBUG = True


# ==========================================
# WHISPER MODEL
# ==========================================

@lru_cache(maxsize=1)
def get_whisper_model():

    logger.info("Loading Whisper base model...")

    model = WhisperModel(
        "base",
        device="cpu",
        compute_type="int8"
    )

    logger.info("Whisper model loaded successfully")

    return model


# ==========================================
# HOME ENDPOINT
# ==========================================

@app.get("/")
def home():

    return {
        "message": "Speech Service Running",
        "service": "Accessibility Assistant",
        "status": "active",
        "supported_languages": ["English", "Hindi"]
    }


# ==========================================
# HEALTH ENDPOINT
# ==========================================

@app.get("/health")
def health():

    return {
        "service": "speech-service",
        "status": "ok"
    }


# ==========================================
# AUDIO VALIDATION
# ==========================================

async def validate_audio(file: UploadFile):

    filename = file.filename or ""

    extension = os.path.splitext(filename)[1].lower()

    if extension not in ALLOWED_EXTENSIONS:

        raise HTTPException(
            status_code=400,
            detail="Unsupported file extension"
        )

    if file.content_type not in ALLOWED_TYPES:

        raise HTTPException(
            status_code=400,
            detail="Unsupported audio format"
        )

    contents = await file.read(MAX_FILE_SIZE + 1)

    if not contents:

        raise HTTPException(
            status_code=400,
            detail="Empty audio file"
        )

    if len(contents) > MAX_FILE_SIZE:

        raise HTTPException(
            status_code=413,
            detail="File exceeds 20 MB limit"
        )

    return contents, extension


# ==========================================
# UPLOAD AUDIO ENDPOINT
# ==========================================

@app.post("/upload-audio")
async def upload_audio(file: UploadFile = File(...)):

    contents, extension = await validate_audio(file)

    return {
        "message": "Audio uploaded successfully",
        "filename": file.filename,
        "content_type": file.content_type,
        "size_bytes": len(contents)
    }


# ==========================================
# AUDIO TRANSCRIPTION ENDPOINT
# ==========================================

@app.post("/transcribe")
async def transcribe_audio(file: UploadFile = File(...)):

    contents, extension = await validate_audio(file)

    temp_path = None

    try:

        # Create temporary audio file

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=extension
        ) as temp_file:

            temp_file.write(contents)

            temp_path = temp_file.name

        logger.info(
            "Processing audio: %s",
            file.filename
        )

        # Load Whisper model

        model = get_whisper_model()

        # Automatically detect Hindi or English

        segments, info = model.transcribe(
            temp_path,
            language=None,
            task="transcribe",
            beam_size=5,
            vad_filter=True,
            condition_on_previous_text=False
        )

        # Collect transcription segments

        transcript_parts = []

        for segment in segments:

            text = segment.text.strip()

            if text:

                transcript_parts.append(text)

        transcript = " ".join(transcript_parts).strip()

        # Log language detection

        logger.info(
            "Detected language: %s",
            info.language
        )

        logger.info(
            "Language probability: %.2f",
            info.language_probability
        )

        logger.info(
            "Transcription: %s",
            transcript
        )

        if not transcript:

            logger.warning(
                "No speech recognized in uploaded audio."
            )

        logger.info(
            "Transcription completed successfully"
        )

        return {
            "message": "Transcription completed",
            "filename": file.filename,
            "language": info.language,
            "transcription": transcript
        }

    except HTTPException:

        raise

    except Exception as error:

        logger.exception(
            "Audio transcription failed"
        )

        if DEBUG:

            raise HTTPException(
                status_code=500,
                detail=f"{type(error).__name__}: {str(error)}"
            ) from error

        raise HTTPException(
            status_code=500,
            detail="Audio transcription failed. Check server logs."
        ) from error

    finally:

        # Delete temporary audio file

        if temp_path and os.path.exists(temp_path):

            try:

                os.remove(temp_path)

            except OSError:

                logger.exception(
                    "Failed to delete temporary audio file"
                )
