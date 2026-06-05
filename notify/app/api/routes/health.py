from fastapi import APIRouter
from app.schemas.health import HealthResponse, HealthDependencies

router = APIRouter(tags=["health"])

@router.get("/health", response_model=HealthResponse)
async def health_check():
    # TODO: Implement actual health checks for dependencies
    return HealthResponse(
        status="healthy",
        service="notify-service",
        version="1.0.0",
        dependencies=HealthDependencies(
            postgres="connected",
            rabbitmq="connected",
            redis="connected"
        )
    )
