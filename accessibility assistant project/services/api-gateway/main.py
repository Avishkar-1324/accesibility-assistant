from fastapi import FastAPI, HTTPException
import httpx

app = FastAPI(
    title="Lecture Accessibility API Gateway",
    version="1.0.0"
)

SPEECH_SERVICE_URL = "http://127.0.0.1:8002"
AI_SERVICE_URL = "http://127.0.0.1:8003"


@app.get("/")
def home():
    return {
        "message": "API Gateway Running"
    }


@app.get("/health")
def health():
    return {
        "service": "api-gateway",
        "status": "ok"
    }


@app.get("/speech/health")
async def speech_health():
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(
                f"{SPEECH_SERVICE_URL}/health"
            )
            response.raise_for_status()
            return response.json()

    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="Speech Service unavailable"
        )
    except httpx.HTTPStatusError:
        raise HTTPException(
            status_code=502,
            detail="Speech Service returned an error"
        )


@app.get("/ai/health")
async def ai_health():
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(
                f"{AI_SERVICE_URL}/health"
            )
            response.raise_for_status()
            return response.json()

    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="AI Service unavailable"
        )
    except httpx.HTTPStatusError:
        raise HTTPException(
            status_code=502,
            detail="AI Service returned an error"
        )