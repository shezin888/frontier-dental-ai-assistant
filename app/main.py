from fastapi import FastAPI
from app.chat import router as chat_router

app = FastAPI(title="Frontier Dental Chatbot")

app.include_router(chat_router, prefix="/api", tags=["chat"])


@app.get("/")
def root():
    return {"message": "Frontier Dental Chatbot API is running"}


@app.get("/health")
def health():
    return {"status": "ok"}