from fastapi import APIRouter, Depends

from app.api.deps import get_current_user
from app.api.v1.routes import auth, chat, documents, health, profile, subjects

api_router = APIRouter()
api_router.include_router(health.router, prefix="/health", tags=["health"])
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(profile.router, prefix="/profile", tags=["profile"])
api_router.include_router(subjects.router, prefix="/subjects", tags=["subjects"])
api_router.include_router(documents.router, prefix="/documents", tags=["documents"])
# Every chat route needs a logged-in user (401 otherwise).
api_router.include_router(
    chat.router, prefix="/chat", tags=["chat"], dependencies=[Depends(get_current_user)]
)
