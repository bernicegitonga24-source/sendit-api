from fastapi import FastAPI
from models.user import User
from models.document import Document
from routers.auth import router as auth_router
from routers.documents import router as documents_router
app = FastAPI(title="SendIt API")

app.include_router(auth_router)
app.include_router(documents_router)

@app.get("/")
def root():
    return {"message": "Welcome to SendIt API"}


@app.get("/health")
def health():
    return {"status": "ok"}