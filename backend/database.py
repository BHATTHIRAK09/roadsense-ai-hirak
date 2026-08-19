from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

BASE_DIR = Path(__file__).resolve().parents[1]
DB_PATH = BASE_DIR / "data" / "road_damage.db"


@contextmanager
def connection() -> Iterator[sqlite3.Connection]:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    with connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS reports (
                id TEXT PRIMARY KEY,
                created_at TEXT NOT NULL,
                road_name TEXT NOT NULL,
                latitude REAL NOT NULL,
                longitude REAL NOT NULL,
                traffic_density INTEGER NOT NULL,
                detection_count INTEGER NOT NULL,
                pothole_count INTEGER NOT NULL,
                crack_count INTEGER NOT NULL,
                damage_area_percent REAL NOT NULL,
                severity_score REAL NOT NULL,
                severity_label TEXT NOT NULL,
                priority_score REAL NOT NULL,
                priority_label TEXT NOT NULL,
                confidence REAL NOT NULL,
                analyzer TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Pending',
                original_image TEXT,
                analyzed_image TEXT,
                detections_json TEXT NOT NULL DEFAULT '[]'
            )
            """
        )
        count = conn.execute("SELECT COUNT(*) FROM reports").fetchone()[0]
        if count == 0:
            _seed_demo_rows(conn)


def _seed_demo_rows(conn: sqlite3.Connection) -> None:
    now = datetime.now(timezone.utc).isoformat()
    rows = [
        ("DEMO-A1", now, "SG Highway, Ahmedabad", 23.0734, 72.5132, 9, 3, 2, 1, 4.8, 82.0, "High", 84.4, "Urgent", 0.86, "Demo seed", "Pending"),
        ("DEMO-B2", now, "Jivraj Park Road", 23.0011, 72.5284, 6, 2, 2, 0, 2.2, 57.0, "Medium", 57.9, "High", 0.78, "Demo seed", "In Progress"),
        ("DEMO-C3", now, "Maninagar Cross Road", 22.9952, 72.6031, 4, 1, 0, 1, 0.8, 29.0, "Low", 32.3, "Medium", 0.69, "Demo seed", "Repaired"),
    ]
    conn.executemany(
        """
        INSERT INTO reports (
            id, created_at, road_name, latitude, longitude, traffic_density,
            detection_count, pothole_count, crack_count, damage_area_percent,
            severity_score, severity_label, priority_score, priority_label,
            confidence, analyzer, status
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        rows,
    )


def insert_report(report: dict[str, Any]) -> dict[str, Any]:
    payload = dict(report)
    payload["detections_json"] = json.dumps(payload.pop("detections", []))
    columns = ", ".join(payload.keys())
    placeholders = ", ".join("?" for _ in payload)
    with connection() as conn:
        conn.execute(f"INSERT INTO reports ({columns}) VALUES ({placeholders})", tuple(payload.values()))
    return get_report(report["id"])


def _row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    item = dict(row)
    item["detections"] = json.loads(item.pop("detections_json") or "[]")
    return item


def list_reports(status: str | None = None, limit: int = 200) -> list[dict[str, Any]]:
    query = "SELECT * FROM reports"
    params: list[Any] = []
    if status and status != "All":
        query += " WHERE status = ?"
        params.append(status)
    query += " ORDER BY priority_score DESC, created_at DESC LIMIT ?"
    params.append(max(1, min(limit, 500)))
    with connection() as conn:
        return [_row_to_dict(row) for row in conn.execute(query, params).fetchall()]


def get_report(report_id: str) -> dict[str, Any]:
    with connection() as conn:
        row = conn.execute("SELECT * FROM reports WHERE id = ?", (report_id,)).fetchone()
    if not row:
        raise KeyError(report_id)
    return _row_to_dict(row)


def update_status(report_id: str, status: str) -> dict[str, Any]:
    allowed = {"Pending", "In Progress", "Repaired"}
    if status not in allowed:
        raise ValueError("Invalid status")
    with connection() as conn:
        cursor = conn.execute("UPDATE reports SET status = ? WHERE id = ?", (status, report_id))
        if cursor.rowcount == 0:
            raise KeyError(report_id)
    return get_report(report_id)


def get_stats() -> dict[str, Any]:
    with connection() as conn:
        row = conn.execute(
            """
            SELECT COUNT(*) AS total,
                   SUM(CASE WHEN status = 'Pending' THEN 1 ELSE 0 END) AS pending,
                   SUM(CASE WHEN status = 'In Progress' THEN 1 ELSE 0 END) AS in_progress,
                   SUM(CASE WHEN status = 'Repaired' THEN 1 ELSE 0 END) AS repaired,
                   SUM(CASE WHEN priority_label = 'Urgent' THEN 1 ELSE 0 END) AS urgent,
                   ROUND(AVG(priority_score), 1) AS average_priority,
                   SUM(detection_count) AS total_detections
            FROM reports
            """
        ).fetchone()
    result = dict(row)
    return {key: (value if value is not None else 0) for key, value in result.items()}
