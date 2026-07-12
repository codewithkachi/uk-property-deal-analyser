"""Thin wrapper around DuckDB that executes the project's .sql files.

The SQL lives in sql/*.sql as plain, reviewable files rather than strings
buried in Python. Files may contain {{PLACEHOLDER}} tokens that are
substituted before execution so constants stay in config.py.
"""

from __future__ import annotations

import duckdb

from . import config


def connect(db_path=None) -> duckdb.DuckDBPyConnection:
    return duckdb.connect(str(db_path or config.DB_PATH))


def render_sql(text: str, params: dict[str, object]) -> str:
    for key, value in params.items():
        text = text.replace("{{" + key + "}}", str(value))
    if "{{" in text:
        start = text.index("{{")
        raise ValueError(f"Unsubstituted placeholder near: {text[start:start + 40]!r}")
    return text


def run_sql_file(con: duckdb.DuckDBPyConnection, name: str, params: dict[str, object] | None = None) -> None:
    text = (config.SQL_DIR / name).read_text(encoding="utf-8")
    con.execute(render_sql(text, params or {}))


def default_params() -> dict[str, object]:
    return {
        "RAW_GLOB": (config.DATA_RAW / "pp-*.csv").as_posix(),
        "PRICE_MIN": config.PRICE_MIN,
        "PRICE_MAX": config.PRICE_MAX,
        "BASE_YEAR": config.BASE_YEAR,
        "LATEST_FULL_YEAR": config.LATEST_FULL_YEAR,
    }
