from fastapi import FastAPI
from api.routes import router as ai_router

app = FastAPI(title="AI Reconciliation Engine", version="1.0")

app.include_router(ai_router, prefix="/api/v1")

@app.get("/")
def health_check():
    return {"status": "AI Engine is running", "version": "1.0"}
