import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.shared.config import settings
from app.features.auth.router import router as auth_router
from app.features.topics.router import router as topics_router
from app.features.schemes.router import router as schemes_router
from app.features.terms.router import router as terms_router
from app.features.files.router import router as files_router
from app.features.presentations.router import router as presentations_router
from app.features.users.router import router as users_router

app = FastAPI(title="Tactical Training Reference API", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs(settings.uploads_dir, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=settings.uploads_dir), name="uploads")

app.include_router(auth_router)
app.include_router(topics_router)
app.include_router(schemes_router)
app.include_router(terms_router)
app.include_router(files_router)
app.include_router(presentations_router)
app.include_router(users_router)


@app.get("/", tags=["health"])
async def health():
    return {"status": "ok"}
