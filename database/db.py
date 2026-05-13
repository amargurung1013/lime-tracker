from __future__ import annotations

import os
import sqlite3
from pathlib import Path
from typing import Iterable

from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = Path(os.getenv("DATABASE_PATH", ROOT / "database" / "expense_tracker.db"))
if not DB_PATH.is_absolute():
    DB_PATH = ROOT.parent / DB_PATH
SCHEMA_PATH = ROOT / "database" / "schema.sql"


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    with get_connection() as conn, open(SCHEMA_PATH, "r", encoding="utf-8") as schema:
        conn.executescript(schema.read())


def query(sql: str, params: Iterable = ()) -> list[sqlite3.Row]:
    with get_connection() as conn:
        return conn.execute(sql, tuple(params)).fetchall()


def execute(sql: str, params: Iterable = ()) -> int:
    with get_connection() as conn:
        cur = conn.execute(sql, tuple(params))
        conn.commit()
        return int(cur.lastrowid)


def execute_many(sql: str, rows: list[Iterable]) -> None:
    with get_connection() as conn:
        conn.executemany(sql, rows)
        conn.commit()
