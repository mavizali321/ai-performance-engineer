from fastapi import APIRouter

from backend.app.api.v1.endpoints import analysis, health, lighthouse

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(analysis.router, tags=["analysis"])
api_router.include_router(lighthouse.router, tags=["lighthouse"])
