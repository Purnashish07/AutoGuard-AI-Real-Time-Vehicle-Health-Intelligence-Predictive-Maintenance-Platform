from datetime import datetime, timezone
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict

class TelemetryIn(BaseModel):
    model_config = ConfigDict(extra="allow")
    vehicle_id: str = Field(min_length=2, max_length=64)
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    engine_temperature: float = Field(ge=-40, le=250)
    battery_voltage: float = Field(ge=0, le=60)
    engine_rpm: int = Field(ge=0, le=20000)
    speed: float = Field(ge=0, le=400)
    vibration: float = Field(ge=0, le=100)
    oil_pressure: float = Field(ge=0, le=200)
    coolant_temperature: Optional[float] = None
    fuel_rate: Optional[float] = None
    odometer_km: Optional[float] = None
    source: str = "simulator"
