import argparse

from src.etl.pipeline import run_etl_for_date


def main() -> None:
    parser = argparse.ArgumentParser(description="Run ETL for a given date (YYYY-MM-DD)")
    parser.add_argument("--date", required=True, help="Date in YYYY-MM-DD format")
    args = parser.parse_args()

    affected_rows = run_etl_for_date(day=args.date)
    print(f"ETL finalizado para {args.date}. Linhas afetadas: {affected_rows}")


if __name__ == "__main__":
    main()
