from fastapi import APIRouter

from app.api.v1.routes import auth, chat, documents, health, profile, semester, subjects

api_router = APIRouter()
api_router.include_router(health.router, prefix="/health", tags=["health"])
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(profile.router, prefix="/profile", tags=["profile"])
api_router.include_router(subjects.router, prefix="/subjects", tags=["subjects"])
api_router.include_router(semester.router, prefix="/semester", tags=["semester"])
# These two use full paths (/subjects/{id}/documents, /documents/{id}, /subjects/{id}/chat/...).
# Every route in them takes `CurrentUser`, so all of them require login.
api_router.include_router(documents.router, tags=["documents"])
api_router.include_router(chat.router, tags=["chat"])
