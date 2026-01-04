"""
API v1 Router - Main hub for all API endpoints.
Aggregates all endpoint routers for version 1 of the API.
"""
from fastapi import APIRouter, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.api.v1.endpoints import sensor, live
from app.db.mongodb import get_db
from app.schemas.telemetry import HealthResponse
from datetime import datetime

# Create main v1 router
api_router = APIRouter()

# Include endpoint routers
api_router.include_router(sensor.router)
api_router.include_router(live.router)


@api_router.get(
    "/health",
    response_model=HealthResponse,
    tags=["health"],
    summary="Health check endpoint",
    description="Check the health status of the API and database connection"
)
async def health_check(db: AsyncIOMotorDatabase = Depends(get_db)) -> HealthResponse:
    """
    Health check endpoint to verify API and database connectivity.
    
    Returns:
        HealthResponse with status, timestamp, and database connection status
    """
    try:
        # Ping database to verify connection
        await db.command("ping")
        db_status = "connected"
    except Exception as e:
        db_status = f"error: {str(e)}"
    
    return HealthResponse(
        status="healthy" if db_status == "connected" else "degraded",
        timestamp=datetime.utcnow(),
        database=db_status
    )
