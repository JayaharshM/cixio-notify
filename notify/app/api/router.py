from fastapi import APIRouter
from app.api.routes import notify, health

api_router = APIRouter()
api_router.include_router(notify.router)
api_router.include_router(health.router)
