"""
API request/response schemas for telemetry data.
Pydantic models for validation and serialization.
"""
from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime


class TelemetryCreate(BaseModel):
    """
    Schema for creating a new telemetry reading (POST request).
    """
    sensor_id: str = Field(..., min_length=1, max_length=100, description="Unique sensor identifier")
    temperature: float = Field(..., ge=-100, le=100, description="Temperature in Celsius")
    humidity: float = Field(..., ge=0, le=100, description="Humidity percentage")
    pressure: Optional[float] = Field(None, ge=800, le=1200, description="Atmospheric pressure in hPa")
    location: Optional[str] = Field(None, max_length=200, description="Sensor location")
    
    @validator('temperature')
    def validate_temperature(cls, v):
        if v < -273.15:  # Absolute zero check
            raise ValueError('Temperature cannot be below absolute zero')
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "sensor_id": "SENSOR_001",
                "temperature": 22.5,
                "humidity": 65.0,
                "pressure": 1013.25,
                "location": "Office Room 101"
            }
        }


class TelemetryResponse(BaseModel):
    """
    Schema for telemetry reading response.
    """
    id: str = Field(..., description="MongoDB document ID")
    sensor_id: str = Field(..., description="Unique sensor identifier")
    temperature: float = Field(..., description="Temperature in Celsius")
    humidity: float = Field(..., description="Humidity percentage")
    pressure: Optional[float] = Field(None, description="Atmospheric pressure in hPa")
    location: Optional[str] = Field(None, description="Sensor location")
    timestamp: datetime = Field(..., description="Reading timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "507f1f77bcf86cd799439011",
                "sensor_id": "SENSOR_001",
                "temperature": 22.5,
                "humidity": 65.0,
                "pressure": 1013.25,
                "location": "Office Room 101",
                "timestamp": "2026-01-04T12:00:00Z"
            }
        }


class TelemetryBroadcast(BaseModel):
    """
    Schema for WebSocket broadcast messages.
    """
    event_type: str = Field(default="new_reading", description="Event type identifier")
    data: TelemetryResponse = Field(..., description="Telemetry data payload")
    
    class Config:
        json_schema_extra = {
            "example": {
                "event_type": "new_reading",
                "data": {
                    "id": "507f1f77bcf86cd799439011",
                    "sensor_id": "SENSOR_001",
                    "temperature": 22.5,
                    "humidity": 65.0,
                    "pressure": 1013.25,
                    "location": "Office Room 101",
                    "timestamp": "2026-01-04T12:00:00Z"
                }
            }
        }


class HealthResponse(BaseModel):
    """
    Schema for health check endpoint.
    """
    status: str = Field(..., description="Service status")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Current timestamp")
    database: str = Field(..., description="Database connection status")
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "timestamp": "2026-01-04T12:00:00Z",
                "database": "connected"
            }
        }
