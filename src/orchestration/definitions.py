from datetime import datetime

from dagster import (
    AssetExecutionContext,
    DailyPartitionsDefinition,
    Definitions,
    RunRequest,
    ScheduleEvaluationContext,
    ScheduleDefinition,
    asset,
    define_asset_job,
    resource,
)

from src.config import source_db_url, target_db_url
from src.etl.pipeline import run_etl_for_date


@resource
def source_db_resource(_context):
    return source_db_url()


@resource
def target_db_resource(_context):
    return target_db_url()


partitions_def = DailyPartitionsDefinition(start_date="2025-01-01")


@asset(
    name="daily_etl_asset",
    partitions_def=partitions_def,
    required_resource_keys={"source_db", "target_db"},
)
def daily_etl_asset(context: AssetExecutionContext) -> int:
    partition_key = context.partition_key
    rows = run_etl_for_date(partition_key)
    context.log.info(f"ETL executado para {partition_key} com {rows} linhas afetadas.")
    return rows


etl_job = define_asset_job(name="daily_etl_job", selection=["daily_etl_asset"])


def _today_partition(_context: ScheduleEvaluationContext) -> RunRequest:
    return RunRequest(partition_key=datetime.utcnow().strftime("%Y-%m-%d"))


daily_schedule = ScheduleDefinition(
    job=etl_job,
    cron_schedule="0 1 * * *",
    execution_fn=_today_partition,
)


defs = Definitions(
    assets=[daily_etl_asset],
    jobs=[etl_job],
    schedules=[daily_schedule],
    resources={"source_db": source_db_resource, "target_db": target_db_resource},
)
