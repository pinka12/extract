from fastapi import APIRouter 
from app.routes.v1.extraction import extraction_router
from app.routes.healthcheck import healthcheck_router
from app.routes.v1.repairs import repair_router

main_router = APIRouter()

main_router.include_router(extraction_router,
                      prefix="/api/v1/extraction",
                      tags=["extraction"])

main_router.include_router(repair_router,
                      prefix="/api/v1/extraction",
                      tags=["extraction"])

main_router.include_router(healthcheck_router,
                      prefix="/api/v1/healthcheck",
                      tags=["health_check"])