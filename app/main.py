
from fastapi import FastAPI

from app.routers import health, document, qa, auth, chat


app = FastAPI(
    title="DocuMind AI",
    description="AI-powered document question-answering system",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to DocuMind AI!",
        "status": "Application is running"
    }


# Register API routers
app.include_router(health.router)
app.include_router(document.router)
app.include_router(qa.router)
app.include_router(auth.router)
app.include_router(chat.router)
