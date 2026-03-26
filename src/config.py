import os


def _get_env(name: str, default: str) -> str:
    return os.getenv(name, default)


def source_db_url() -> str:
    return (
        "postgresql+psycopg2://"
        f"{_get_env('SOURCE_DB_USER', 'postgres')}:"
        f"{_get_env('SOURCE_DB_PASSWORD', 'postgres')}@"
        f"{_get_env('SOURCE_DB_HOST', 'localhost')}:"
        f"{_get_env('SOURCE_DB_PORT', '5433')}/"
        f"{_get_env('SOURCE_DB_NAME', 'source_db')}"
    )


def target_db_url() -> str:
    return (
        "postgresql+psycopg2://"
        f"{_get_env('TARGET_DB_USER', 'postgres')}:"
        f"{_get_env('TARGET_DB_PASSWORD', 'postgres')}@"
        f"{_get_env('TARGET_DB_HOST', 'localhost')}:"
        f"{_get_env('TARGET_DB_PORT', '5434')}/"
        f"{_get_env('TARGET_DB_NAME', 'target_db')}"
    )


def api_base_url() -> str:
    return _get_env("API_BASE_URL", "http://localhost:8000")
