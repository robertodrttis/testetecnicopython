from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class TargetBase(DeclarativeBase):
    pass


class Signal(TargetBase):
    __tablename__ = "signal"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    data_points = relationship("TargetData", back_populates="signal")


class TargetData(TargetBase):
    __tablename__ = "data"
    __table_args__ = (
        UniqueConstraint("timestamp", "signal_id", name="uq_data_timestamp_signal"),
    )

    timestamp: Mapped[DateTime] = mapped_column(DateTime, primary_key=True, index=True)
    signal_id: Mapped[int] = mapped_column(ForeignKey("signal.id"), primary_key=True, index=True)
    value: Mapped[float] = mapped_column(Float, nullable=False)

    signal = relationship("Signal", back_populates="data_points")
