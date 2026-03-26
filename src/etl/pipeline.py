from datetime import datetime, timedelta

import httpx
import pandas as pd
from sqlalchemy import create_engine, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from src.config import api_base_url, target_db_url
from src.db.setup import ensure_target_schema
from src.db.target_models import Signal, TargetData

VARIABLES = ["wind_speed", "power"]
AGGREGATIONS = ["mean", "min", "max", "std"]


def run_etl_for_date(day: str, base_url: str | None = None, target_url: str | None = None) -> int:
    execution_date = datetime.strptime(day, "%Y-%m-%d")
    start_time = execution_date
    end_time = execution_date + timedelta(days=1) - timedelta(minutes=1)

    url = base_url or api_base_url()
    target = target_url or target_db_url()

    records = _fetch_source_records(url, start_time, end_time, VARIABLES)
    if not records:
        return 0

    transformed = _transform(records)
    if transformed.empty:
        return 0

    ensure_target_schema(target)
    return _load(transformed, target)


def _fetch_source_records(
    base_url: str,
    start_time: datetime,
    end_time: datetime,
    variables: list[str],
) -> list[dict]:
    with httpx.Client(timeout=30.0) as client:
        response = client.get(
            f"{base_url}/data",
            params={
                "start_time": start_time.isoformat(),
                "end_time": end_time.isoformat(),
                "variables": variables,
            },
        )
        response.raise_for_status()
    return response.json()


def _transform(records: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(records)
    if df.empty:
        return df

    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=False)
    df = df.set_index("timestamp")

    agg_map = {var: AGGREGATIONS for var in VARIABLES}
    grouped = df.resample("10min").agg(agg_map)
    grouped.columns = [f"{metric}_{agg}" for metric, agg in grouped.columns]
    grouped = grouped.reset_index()

    melted = grouped.melt(id_vars=["timestamp"], var_name="signal_name", value_name="value")
    melted = melted.dropna(subset=["value"])
    return melted


def _load(transformed: pd.DataFrame, target_url: str) -> int:
    engine = create_engine(target_url)

    with Session(engine) as session:
        signal_rows = session.execute(select(Signal.id, Signal.name)).all()
        signal_map = {name: signal_id for signal_id, name in signal_rows}

        transformed = transformed.copy()
        transformed["signal_id"] = transformed["signal_name"].map(signal_map)
        transformed = transformed.dropna(subset=["signal_id"])
        transformed["signal_id"] = transformed["signal_id"].astype(int)

        records = transformed[["timestamp", "signal_id", "value"]].to_dict(orient="records")
        if not records:
            return 0

        stmt = insert(TargetData).values(records)
        upsert_stmt = stmt.on_conflict_do_update(
            index_elements=["timestamp", "signal_id"],
            set_={"value": stmt.excluded.value},
        )
        result = session.execute(upsert_stmt)
        session.commit()
    return result.rowcount or 0
