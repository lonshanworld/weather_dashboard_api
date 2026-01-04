
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Any
from datetime import datetime
from bson import ObjectId


class PyObjectId(ObjectId):
    """
    Custom ObjectId type for Pydantic models.
    Handles MongoDB _id field serialization.
    """
    @classmethod
    def __get_validators__(cls):
        yield cls.validate
    
    @classmethod
    def validate(cls, v, handler=None):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)
    
    @classmethod
    def __get_pydantic_core_schema__(cls, source_type: Any, handler):
        from pydantic_core import core_schema
        return core_schema.union_schema([
            core_schema.is_instance_schema(ObjectId),
            core_schema.chain_schema([
                core_schema.str_schema(),
                core_schema.no_info_plain_validator_function(cls.validate),
            ])
        ],
        serialization=core_schema.plain_serializer_function_ser_schema(
            lambda x: str(x)
        ))


class WeatherReading(BaseModel):
    """
    MongoDB document model for weather sensor readings.
    """
    # Merge everything into THIS single ConfigDict
    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
        json_schema_extra={
            "example": {
                "sensor_id": "SENSOR_001",
                "temperature": 22.5,
                "humidity": 65.0,
                "pressure": 1013.25,
                "location": "Office Room 101"
            }
        }
    )
    
    id: Optional[PyObjectId] = Field(default=None, alias="_id")
    sensor_id: str = Field(..., description="Unique sensor identifier")
    temperature: float = Field(..., description="Temperature in Celsius")
    humidity: float = Field(..., description="Humidity percentage (0-100)")
    pressure: Optional[float] = Field(None, description="Atmospheric pressure in hPa")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Reading timestamp")
    location: Optional[str] = Field(None, description="Sensor location description")