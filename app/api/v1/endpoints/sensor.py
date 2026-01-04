"""
Sensor data ingestion endpoint.
Handles POST requests for telemetry data and broadcasts to WebSocket clients.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from datetime import datetime
import logging

from app.db.mongodb import get_db
from app.schemas.telemetry import TelemetryCreate, TelemetryResponse, TelemetryBroadcast
from app.models.reading import WeatherReading
from app.services.broadcast_service import connection_manager

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/sensor", tags=["sensor"])


@router.post(
    "/ingest",
    response_model=TelemetryResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Ingest sensor telemetry data",
    description="Receive and store sensor readings, then broadcast to connected WebSocket clients"
)
async def ingest_telemetry(
    telemetry: TelemetryCreate,
    db: AsyncIOMotorDatabase = Depends(get_db)
) -> TelemetryResponse:
    """
    Ingest telemetry data from sensors.
    
    - **sensor_id**: Unique identifier for the sensor
    - **temperature**: Temperature reading in Celsius
    - **humidity**: Humidity percentage (0-100)
    - **pressure**: Optional atmospheric pressure in hPa
    - **location**: Optional sensor location description
    
    Returns the created reading with MongoDB ID and timestamp.
    """
    try:
        # Create reading document
        reading = WeatherReading(
            sensor_id=telemetry.sensor_id,
            temperature=telemetry.temperature,
            humidity=telemetry.humidity,
            pressure=telemetry.pressure,
            location=telemetry.location,
            timestamp=datetime.utcnow()
        )
        
        # Insert into MongoDB
        result = await db.weather_readings.insert_one(
            reading.model_dump(by_alias=True, exclude={"id"})
        )
        
        # Prepare response
        response = TelemetryResponse(
            id=str(result.inserted_id),
            sensor_id=reading.sensor_id,
            temperature=reading.temperature,
            humidity=reading.humidity,
            pressure=reading.pressure,
            location=reading.location,
            timestamp=reading.timestamp
        )
        
        # Broadcast to WebSocket clients
        broadcast_message = TelemetryBroadcast(
            event_type="new_reading",
            data=response
        )
        await connection_manager.broadcast(broadcast_message.model_dump(mode='json'))
        
        logger.info(f"Telemetry ingested: {telemetry.sensor_id} - Temp: {telemetry.temperature}°C")
        
        return response
        
    except Exception as e:
        logger.error(f"Error ingesting telemetry: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to ingest telemetry data: {str(e)}"
        )


@router.get(
    "/readings",
    response_model=list[TelemetryResponse],
    summary="Get recent sensor readings",
    description="Retrieve the most recent sensor readings from the database"
)
async def get_readings(
    limit: int = 10,
    sensor_id: str = None,
    db: AsyncIOMotorDatabase = Depends(get_db)
) -> list[TelemetryResponse]:
    """
    Get recent sensor readings.
    
    - **limit**: Maximum number of readings to return (default: 10, max: 100)
    - **sensor_id**: Optional filter by sensor ID
    
    Returns list of recent readings ordered by timestamp (newest first).
    """
    try:
        # Validate limit
        if limit > 100:
            limit = 100
        elif limit < 1:
            limit = 1
        
        # Build query filter
        query = {}
        if sensor_id:
            query["sensor_id"] = sensor_id
        
        # Query database
        cursor = db.weather_readings.find(query).sort("timestamp", -1).limit(limit)
        readings = await cursor.to_list(length=limit)
        
        # Convert to response models
        response_list = [
            TelemetryResponse(
                id=str(reading["_id"]),
                sensor_id=reading["sensor_id"],
                temperature=reading["temperature"],
                humidity=reading["humidity"],
                pressure=reading.get("pressure"),
                location=reading.get("location"),
                timestamp=reading["timestamp"]
            )
            for reading in readings
        ]
        
        return response_list
        
    except Exception as e:
        logger.error(f"Error retrieving readings: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve readings: {str(e)}"
        )
