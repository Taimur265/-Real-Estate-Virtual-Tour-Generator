"""
API routes for the Virtual Tour Generator.
"""

from fastapi import APIRouter
from backend.api.routes import auth, properties, tours, users

router = APIRouter()

router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
router.include_router(users.router, prefix="/users", tags=["Users"])
router.include_router(properties.router, prefix="/properties", tags=["Properties"])
router.include_router(tours.router, prefix="/tours", tags=["Tours"])
