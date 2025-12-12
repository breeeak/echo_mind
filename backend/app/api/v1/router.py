from fastapi import APIRouter
from .health import router as health_router
from .auth import router as auth_router

router = APIRouter(prefix="/api/v1")

# Register sub-routers
router.include_router(health_router)
router.include_router(auth_router)
