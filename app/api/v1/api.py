"""
API v1 router
"""
from fastapi import APIRouter
from app.api.v1.endpoints import auth, users, roles, admin, manager

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(roles.router, prefix="/roles", tags=["roles"])
api_router.include_router(admin.router, prefix="/admin", tags=["admin"])
api_router.include_router(manager.router, prefix="/manager", tags=["manager"])