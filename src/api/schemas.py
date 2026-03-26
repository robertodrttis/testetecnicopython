from datetime import datetime

from pydantic import BaseModel


class SourceDataOut(BaseModel):
    timestamp: datetime
    wind_speed: float | None = None
    power: float | None = None
    ambient_temprature: float | None = None
