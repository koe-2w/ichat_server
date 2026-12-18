from fastapi import APIRouter

from app.api.routers import (
    chats,
    users,
    files,
)


api_router = APIRouter()


api_router.include_router(files.router)
api_router.include_router(users.router)
api_router.include_router(chats.router)
