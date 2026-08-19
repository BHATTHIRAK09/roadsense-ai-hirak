from __future__ import annotations

import uuid
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .analyzer import RoadDamageAnalyzer
from .database import get_report, get_stats, init_db, insert_report, list_reports, update_status
from .scoring import calculate_priority, priority_label

BASE_DIR = Path(__file__).resolve().parents[1]
FRONTEND_DIR = BASE_DIR / "frontend"
UPLOAD_DIR = BASE_DIR / "uploads"
ORIGINAL_DIR = UPLOAD_DIR / "original"
ANALYZED_DIR = UPLOAD_DIR / "analyzed"
MAX_UPLOAD_BYTES = 12 * 1024 * 1024
ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp"}

app = FastAPI(
    title="Road Damage Detection & Repair Prioritization API",
    version="1.0.0",
    description="PBL-I web-first road damage analysis, mapping and repair-priority system.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

ORIGINAL_DIR.mkdir(parents=True, exist_ok=True)
ANALYZED_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")
app.mount("/assets", StaticFiles(directory=FRONTEND_DIR / "assets"), name="assets")

analyzer = RoadDamageAnalyzer()


class StatusUpdate(BaseModel):
    status: str


@app.on_event("startup")
def startup() -> None:
    init_db()


@app.get("/api/health")
def health() -> dict:
    return {
        "status": "ok",
        "project": "Road Damage Detection & Repair Prioritization",
        "yolo_model_available": (BASE_DIR / "models" / "best.pt").exists(),
    }


@app.get("/api/reports")
def reports(status: str | None = None, limit: int = Query(default=200, ge=1, le=500)) -> list[dict]:
    return list_reports(status=status, limit=limit)


@app.get("/api/reports/{report_id}")
def report_detail(report_id: str) -> dict:
    try:
        return get_report(report_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Report not found") from exc


@app.get("/api/stats")
def stats() -> dict:
    return get_stats()


@app.patch("/api/reports/{report_id}/status")
def change_status(report_id: str, body: StatusUpdate) -> dict:
    try:
        return update_status(report_id, body.status)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Status must be Pending, In Progress, or Repaired") from exc
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Report not found") from exc


@app.post("/api/analyze", status_code=201)
async def analyze_road(
    image: UploadFile = File(...),
    road_name: str = Form(..., min_length=2, max_length=120),
    latitude: float = Form(..., ge=-90, le=90),
    longitude: float = Form(..., ge=-180, le=180),
    traffic_density: int = Form(..., ge=1, le=10),
) -> dict:
    if image.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=415, detail="Only JPG, PNG, and WEBP images are supported")

    content = await image.read(MAX_UPLOAD_BYTES + 1)
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Image must be smaller than 12 MB")
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded image is empty")

    report_id = f"RDM-{uuid.uuid4().hex[:8].upper()}"
    extension = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}[image.content_type]
    original_name = f"{report_id}{extension}"
    analyzed_name = f"{report_id}-analyzed.jpg"
    original_path = ORIGINAL_DIR / original_name
    analyzed_path = ANALYZED_DIR / analyzed_name
    original_path.write_bytes(content)

    try:
        analysis = analyzer.analyze(content, analyzed_path)
    except ValueError as exc:
        original_path.unlink(missing_ok=True)
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        original_path.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail="Image analysis failed") from exc

    priority_score = calculate_priority(analysis["severity_score"], traffic_density)
    record = {
        "id": report_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "road_name": road_name.strip(),
        "latitude": latitude,
        "longitude": longitude,
        "traffic_density": traffic_density,
        "detection_count": analysis["detection_count"],
        "pothole_count": analysis["pothole_count"],
        "crack_count": analysis["crack_count"],
        "damage_area_percent": analysis["damage_area_percent"],
        "severity_score": analysis["severity_score"],
        "severity_label": analysis["severity_label"],
        "priority_score": priority_score,
        "priority_label": priority_label(priority_score),
        "confidence": analysis["confidence"],
        "analyzer": analysis["analyzer"],
        "status": "Pending",
        "original_image": f"/uploads/original/{original_name}",
        "analyzed_image": f"/uploads/analyzed/{analyzed_name}",
        "detections": analysis["detections"],
    }
    return insert_report(record)


@app.get("/api/export.csv")
def export_csv() -> FileResponse:
    import csv

    export_path = BASE_DIR / "data" / "road_damage_reports.csv"
    rows = list_reports(limit=500)
    columns = [
        "id", "created_at", "road_name", "latitude", "longitude", "traffic_density",
        "detection_count", "pothole_count", "crack_count", "damage_area_percent",
        "severity_score", "severity_label", "priority_score", "priority_label", "status", "analyzer",
    ]
    with export_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        for row in rows:
            writer.writerow({column: row.get(column) for column in columns})
    return FileResponse(export_path, media_type="text/csv", filename="road_damage_reports.csv")


@app.get("/")
def index() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/{path:path}")
def spa_fallback(path: str) -> FileResponse:
    requested = FRONTEND_DIR / path
    if requested.is_file() and FRONTEND_DIR in requested.resolve().parents:
        return FileResponse(requested)
    return FileResponse(FRONTEND_DIR / "index.html")
