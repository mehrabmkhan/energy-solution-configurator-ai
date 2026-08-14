from __future__ import annotations

import json
import os
import sqlite3
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path

from .models import ApplicationRequirements, RecommendationResult


DEFAULT_DB = Path("data/gridselect.db")


def db_path() -> Path:
    return Path(os.getenv("GRIDSELECT_DB", str(DEFAULT_DB)))


def connect() -> sqlite3.Connection:
    path = db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_store() -> None:
    with connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                customer_name TEXT NOT NULL,
                status TEXT NOT NULL,
                recommended_product TEXT,
                requirements_json TEXT NOT NULL,
                result_json TEXT NOT NULL
            )
            """
        )
        conn.commit()


def _product_to_dict(item):
    if item is None:
        return None
    return asdict(item)


def result_to_dict(result: RecommendationResult) -> dict:
    return {
        "requirements": asdict(result.requirements),
        "validation": asdict(result.validation),
        "recommended": _product_to_dict(result.recommended),
        "alternatives": [_product_to_dict(item) for item in result.alternatives],
        "scored_products": [
            {**item, "product": _product_to_dict(item["product"])}
            for item in result.scored_products
        ],
        "ct_recommendation": result.ct_recommendation,
        "bom": result.bom,
        "explanation": result.explanation,
        "customer_summary": result.customer_summary,
        "implementation_notes": result.implementation_notes,
    }


def save_result(result: RecommendationResult) -> int:
    initialize_store()
    result_dict = result_to_dict(result)
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO applications (created_at, customer_name, status, recommended_product, requirements_json, result_json)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                datetime.now(UTC).isoformat(timespec="seconds").replace("+00:00", "Z"),
                result.requirements.customer_name,
                result.validation.status,
                result.recommended.name if result.recommended else None,
                json.dumps(asdict(result.requirements)),
                json.dumps(result_dict),
            ),
        )
        conn.commit()
        return int(cursor.lastrowid)


def list_applications(limit: int = 25) -> list[dict]:
    initialize_store()
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT id, created_at, customer_name, status, recommended_product
            FROM applications
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]


def load_result(application_id: int) -> dict:
    initialize_store()
    with connect() as conn:
        row = conn.execute("SELECT result_json FROM applications WHERE id = ?", (application_id,)).fetchone()
    if row is None:
        raise KeyError(application_id)
    return json.loads(row["result_json"])
