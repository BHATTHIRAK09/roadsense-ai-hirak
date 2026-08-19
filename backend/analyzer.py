from __future__ import annotations

from pathlib import Path
from typing import Any

import cv2
import numpy as np

from .scoring import severity_label

BASE_DIR = Path(__file__).resolve().parents[1]
MODEL_PATH = BASE_DIR / "models" / "best.pt"


class RoadDamageAnalyzer:
    def __init__(self) -> None:
        self._yolo = None
        self._yolo_checked = False

    def analyze(self, image_bytes: bytes, output_path: Path) -> dict[str, Any]:
        image_array = np.frombuffer(image_bytes, dtype=np.uint8)
        image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
        if image is None:
            raise ValueError("Uploaded file is not a valid image")
        image = self._resize(image, 1280)

        yolo = self._load_yolo_if_available()
        if yolo is not None:
            detections = self._analyze_yolo(image, yolo)
            analyzer_name = "YOLO custom model"
        else:
            detections = self._analyze_opencv(image)
            analyzer_name = "OpenCV computer vision"

        result = self._summarize(image, detections, analyzer_name)
        annotated = self._draw(image, detections, result)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(output_path), annotated)
        return result

    def _load_yolo_if_available(self):
        if self._yolo_checked:
            return self._yolo
        self._yolo_checked = True
        if not MODEL_PATH.exists():
            return None
        try:
            from ultralytics import YOLO

            self._yolo = YOLO(str(MODEL_PATH))
        except Exception:
            self._yolo = None
        return self._yolo

    @staticmethod
    def _resize(image: np.ndarray, max_width: int) -> np.ndarray:
        height, width = image.shape[:2]
        if width <= max_width:
            return image
        ratio = max_width / width
        return cv2.resize(image, (max_width, int(height * ratio)), interpolation=cv2.INTER_AREA)

    def _analyze_yolo(self, image: np.ndarray, model) -> list[dict[str, Any]]:
        result = model.predict(source=image, conf=0.25, verbose=False)[0]
        detections: list[dict[str, Any]] = []
        names = result.names
        for box in result.boxes:
            x1, y1, x2, y2 = [int(value) for value in box.xyxy[0].tolist()]
            class_id = int(box.cls[0])
            label = str(names.get(class_id, "road damage")).lower()
            damage_type = "crack" if "crack" in label else "pothole"
            detections.append(
                {
                    "type": damage_type,
                    "confidence": round(float(box.conf[0]), 3),
                    "box": [x1, y1, x2, y2],
                    "area": max(1, (x2 - x1) * (y2 - y1)),
                }
            )
        return detections

    def _analyze_opencv(self, image: np.ndarray) -> list[dict[str, Any]]:
        height, width = image.shape[:2]
        # Use the full frame because citizen uploads may be close-up road photos
        # where the damage appears near the top, middle, or bottom.
        roi_start = 0
        roi = image[roi_start:, :]
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (5, 5), 0)
        enhanced = cv2.createCLAHE(clipLimit=2.2, tileGridSize=(8, 8)).apply(gray)

        kernel_large = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41))
        blackhat = cv2.morphologyEx(enhanced, cv2.MORPH_BLACKHAT, kernel_large)
        threshold_value = max(6.0, float(np.percentile(blackhat, 95)))
        dark_regions = np.where(blackhat >= threshold_value, 255, 0).astype(np.uint8)
        edges = cv2.Canny(enhanced, 55, 145)
        edges = cv2.dilate(edges, np.ones((3, 3), np.uint8), iterations=1)
        combined = cv2.morphologyEx(dark_regions, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8), iterations=1)
        combined = cv2.morphologyEx(combined, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8), iterations=1)

        contours, _ = cv2.findContours(combined, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        roi_area = float(roi.shape[0] * roi.shape[1])
        candidates: list[dict[str, Any]] = []
        for contour in contours:
            area = float(cv2.contourArea(contour))
            if area < roi_area * 0.00018 or area > roi_area * 0.16:
                continue
            x, y, w, h = cv2.boundingRect(contour)
            if w < 24 or h < 12:
                continue
            aspect = w / max(h, 1)
            if aspect > 8 or aspect < 0.12:
                continue
            hull_area = max(cv2.contourArea(cv2.convexHull(contour)), 1.0)
            solidity = area / hull_area
            if solidity < 0.12:
                continue

            patch = enhanced[y : y + h, x : x + w]
            edge_patch = edges[y : y + h, x : x + w]
            mean_darkness = 1.0 - float(np.mean(patch)) / 255.0
            edge_density = float(np.count_nonzero(edge_patch)) / max(1, patch.size)
            area_strength = min(1.0, area / (roi_area * 0.025))
            confidence = 0.43 + 0.16 * mean_darkness + 0.23 * min(1.0, edge_density * 5) + 0.18 * area_strength
            if confidence < 0.52:
                continue

            relative_area = area / roi_area
            damage_type = "pothole" if relative_area >= 0.004 and 0.30 <= aspect <= 2.6 else "crack"
            candidates.append(
                {
                    "type": damage_type,
                    "confidence": round(min(confidence, 0.91), 3),
                    "box": [x, y + roi_start, x + w, y + h + roi_start],
                    "area": int(area),
                }
            )

        candidates.sort(key=lambda item: item["confidence"] * item["area"], reverse=True)
        return self._non_max_suppression(candidates[:12])[:8]

    @staticmethod
    def _non_max_suppression(items: list[dict[str, Any]], threshold: float = 0.35) -> list[dict[str, Any]]:
        kept: list[dict[str, Any]] = []
        for item in items:
            x1, y1, x2, y2 = item["box"]
            discard = False
            for selected in kept:
                sx1, sy1, sx2, sy2 = selected["box"]
                ix1, iy1 = max(x1, sx1), max(y1, sy1)
                ix2, iy2 = min(x2, sx2), min(y2, sy2)
                intersection = max(0, ix2 - ix1) * max(0, iy2 - iy1)
                union = (x2 - x1) * (y2 - y1) + (sx2 - sx1) * (sy2 - sy1) - intersection
                if union and intersection / union > threshold:
                    discard = True
                    break
            if not discard:
                kept.append(item)
        return kept

    @staticmethod
    def _summarize(image: np.ndarray, detections: list[dict[str, Any]], analyzer: str) -> dict[str, Any]:
        image_area = image.shape[0] * image.shape[1]
        total_area = sum(item["area"] for item in detections)
        area_percent = min(100.0, total_area / max(image_area, 1) * 100)
        confidence = sum(item["confidence"] for item in detections) / len(detections) if detections else 0.0
        size_score = min(100.0, area_percent / 5.0 * 100)
        confidence_score = confidence * 100
        count_score = min(100.0, len(detections) / 5.0 * 100)
        severity = round(size_score * 0.55 + confidence_score * 0.25 + count_score * 0.20, 1) if detections else 0.0
        return {
            "detections": detections,
            "detection_count": len(detections),
            "pothole_count": sum(1 for item in detections if item["type"] == "pothole"),
            "crack_count": sum(1 for item in detections if item["type"] == "crack"),
            "damage_area_percent": round(area_percent, 2),
            "severity_score": severity,
            "severity_label": severity_label(severity),
            "confidence": round(confidence, 3),
            "analyzer": analyzer,
        }

    @staticmethod
    def _draw(image: np.ndarray, detections: list[dict[str, Any]], summary: dict[str, Any]) -> np.ndarray:
        canvas = image.copy()
        for index, item in enumerate(detections, 1):
            x1, y1, x2, y2 = item["box"]
            color = (59, 77, 228) if item["type"] == "pothole" else (110, 193, 246)
            cv2.rectangle(canvas, (x1, y1), (x2, y2), color, 3)
            label = f"{item['type'].upper()} {item['confidence']:.2f}"
            cv2.rectangle(canvas, (x1, max(0, y1 - 28)), (min(canvas.shape[1], x1 + 180), y1), color, -1)
            cv2.putText(canvas, label, (x1 + 6, max(18, y1 - 8)), cv2.FONT_HERSHEY_SIMPLEX, 0.58, (255, 255, 255), 2)
        banner = f"Damage: {summary['severity_label']} | Score: {summary['severity_score']:.1f} | Detected: {summary['detection_count']}"
        cv2.rectangle(canvas, (0, 0), (canvas.shape[1], 44), (7, 27, 46), -1)
        cv2.putText(canvas, banner, (18, 29), cv2.FONT_HERSHEY_SIMPLEX, 0.72, (255, 255, 255), 2)
        return canvas
