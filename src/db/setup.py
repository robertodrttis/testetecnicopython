from datetime import datetime, timedelta

import numpy as np
import pandas as pd
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from src.db.source_models import SourceBase, SourceData
from src.db.target_models import Signal, TargetBase


def ensure_source_schema(source_url: str) -> None:
    engine = create_engine(source_url)
    SourceBase.metadata.create_all(engine)


def ensure_target_schema(target_url: str) -> None:
    engine = create_engine(target_url)
    TargetBase.metadata.create_all(engine)
    _ensure_signals(engine)


def _ensure_signals(engine) -> None:
    signal_names = [
        "wind_speed_mean",
        "wind_speed_min",
        "wind_speed_max",
        "wind_speed_std",
        "power_mean",
        "power_min",
        "power_max",
        "power_std",
    ]
    with Session(engine) as session:
        existing = {row[0] for row in session.execute(select(Signal.name)).all()}
        missing = [Signal(name=name) for name in signal_names if name not in existing]
        if missing:
            session.add_all(missing)
            session.commit()


def seed_source_data(source_url: str, start: datetime, days: int = 10) -> tuple[datetime, datetime]:
    end = start + timedelta(days=days) - timedelta(minutes=1)
    engine = create_engine(source_url)

    with Session(engine) as session:
        exists = session.query(SourceData.timestamp).first()
        if exists:
            first_ts = session.query(SourceData.timestamp).order_by(SourceData.timestamp.asc()).first()[0]
            last_ts = session.query(SourceData.timestamp).order_by(SourceData.timestamp.desc()).first()[0]
            return first_ts, last_ts

    date_index = pd.date_range(start=start, end=end, freq="1min")
    rng = np.random.default_rng(seed=42)

    df = pd.DataFrame(
        {
            "timestamp": date_index,
            "wind_speed": np.clip(rng.normal(loc=8.5, scale=2.0, size=len(date_index)), 0, None),
            "power": np.clip(rng.normal(loc=1200.0, scale=220.0, size=len(date_index)), 0, None),
            "ambient_temprature": rng.normal(loc=26.0, scale=3.0, size=len(date_index)),
        }
    )

    df.to_sql("data", con=engine, if_exists="append", index=False, method="multi", chunksize=5000)
    return df["timestamp"].min().to_pydatetime(), df["timestamp"].max().to_pydatetime()
