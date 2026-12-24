"""Load: write the tidy tables to SQLite and create the SQL views."""
import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

from pipeline.config import DATABASE, VIEWS_SQL

SCHEMA = """
DROP TABLE IF EXISTS generation;
DROP TABLE IF EXISTS yearly;
CREATE TABLE yearly (
    country          TEXT    NOT NULL,
    year             INTEGER NOT NULL,
    generation_twh   REAL    NOT NULL,
    demand_twh       REAL    NOT NULL,
    net_imports_twh  REAL    NOT NULL,
    carbon_intensity REAL    NOT NULL,  -- g CO2-equivalent per kWh
    PRIMARY KEY (country, year)
);
CREATE TABLE generation (
    country TEXT    NOT NULL,
    year    INTEGER NOT NULL,
    source  TEXT    NOT NULL,
    twh     REAL    NOT NULL CHECK (twh >= 0),
    PRIMARY KEY (country, year, source),
    FOREIGN KEY (country, year) REFERENCES yearly (country, year)
);
"""


def load(yearly: pd.DataFrame, generation: pd.DataFrame, database: Path = DATABASE) -> None:
    """Rebuild the database, so running the pipeline twice gives the same result."""
    database.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(database)) as con:
        con.executescript(SCHEMA)
        yearly.to_sql("yearly", con, if_exists="append", index=False)
        generation.to_sql("generation", con, if_exists="append", index=False)
        con.executescript(VIEWS_SQL.read_text(encoding="utf-8"))
        con.commit()


def query(sql: str, database: Path = DATABASE) -> pd.DataFrame:
    with closing(sqlite3.connect(database)) as con:
        return pd.read_sql_query(sql, con)
