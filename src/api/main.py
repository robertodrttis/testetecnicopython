from datetime import datetime, timedelta

from fastapi import FastAPI, HTTPException, Query
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from src.api.schemas import SourceDataOut
from src.config import source_db_url
from src.db.setup import ensure_source_schema, seed_source_data
from src.db.source_models import SourceData

app = FastAPI(title="Source Database Connector API")
engine = create_engine(source_db_url())

ALLOWED_VARIABLES = {"wind_speed", "power", "ambient_temprature"}
SOURCE_START_DATE = datetime(2025, 1, 1, 0, 0, 0)


@app.on_event("startup")
def startup() -> None:
    ensure_source_schema(source_db_url())
    start_ts, end_ts = seed_source_data(source_db_url(), start=SOURCE_START_DATE, days=10)
    app.state.data_period = (start_ts, end_ts)


@app.get("/health")
def health() -> dict:
    start_ts, end_ts = app.state.data_period
    return {
        "status": "ok",
        "source_data_start": start_ts.isoformat(),
        "source_data_end": end_ts.isoformat(),
    }


@app.get("/data", response_model=list[SourceDataOut])
def get_data(
    start_time: datetime = Query(..., description="Inclusive start datetime"),
    end_time: datetime = Query(..., description="Inclusive end datetime"),
    variables: list[str] = Query(..., description="One or more variables"),
) -> list[SourceDataOut]:
    if end_time < start_time:
        raise HTTPException(status_code=400, detail="end_time must be greater than start_time")

    invalid = [v for v in variables if v not in ALLOWED_VARIABLES]
    if invalid:
        raise HTTPException(status_code=400, detail=f"Invalid variables: {invalid}")

    selected_columns = [SourceData.timestamp] + [getattr(SourceData, v) for v in variables]
    with Session(engine) as session:
        query = (
            session.query(*selected_columns)
            .filter(SourceData.timestamp >= start_time, SourceData.timestamp <= end_time)
            .order_by(SourceData.timestamp.asc())
        )
        rows = query.all()

    if not rows:
        return []

    results: list[SourceDataOut] = []
    for row in rows:
        row_dict = {"timestamp": row[0]}
        for idx, variable in enumerate(variables, start=1):
            row_dict[variable] = row[idx]
        results.append(SourceDataOut(**row_dict))
    return results


@app.get("/data/day/{day}")
def get_data_by_day(day: str, variables: list[str] = Query(...)) -> list[SourceDataOut]:
    target_day = datetime.strptime(day, "%Y-%m-%d")
    day_end = target_day + timedelta(days=1) - timedelta(minutes=1)
    return get_data(start_time=target_day, end_time=day_end, variables=variables)
