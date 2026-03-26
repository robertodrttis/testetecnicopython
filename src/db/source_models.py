from sqlalchemy import DateTime, Float
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class SourceBase(DeclarativeBase):
    pass


class SourceData(SourceBase):
    __tablename__ = "data"

    timestamp: Mapped[DateTime] = mapped_column(DateTime, primary_key=True, index=True)
    wind_speed: Mapped[float] = mapped_column(Float, nullable=False)
    power: Mapped[float] = mapped_column(Float, nullable=False)
    ambient_temprature: Mapped[float] = mapped_column(Float, nullable=False)
