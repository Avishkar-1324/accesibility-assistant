from fastapi import FastAPI

app = FastAPI(
    title="Lecture AI Service",
    version="1.0.0"
)

@app.get("/")
def home():
    return {"message": "AI Service Running"}

@app.get("/health")
def health():
    return {
        "service": "ai-service",
        "status": "ok"
    }