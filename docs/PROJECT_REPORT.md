# PBL-I Project Report

## AI-Based Road Damage Detection & Repair Prioritization

### Project details

| Field | Detail |
|---|---|
| Group | Group-63 |
| Class | CSE-O |
| Department | Computer Science Engineering |
| Theme | Sustainable Cities & Smart Infrastructure (SDG 11) |
| Project Guide | Mr. Bhavesh Berani |
| Institute | Silver Oak University |

### Team members

| Enrollment number | Name |
|---|---|
| 2502031830043 | Bhatt Hirak Pinakinbhai |
| 2502031830077 | Parmar Rajan N |
| 2502031830071 | Devda Kalpeshnath Udaynath |
| 2502031830058 | Shubham Lad |

## 1. Abstract

Road potholes and surface cracks create safety risks, vehicle damage, traffic congestion and repeated maintenance costs. Manual surveys are slow and reports are often not prioritized using a consistent rule. This project provides a web-first system that accepts road images, detects visible road-damage candidates, calculates a severity score, combines the score with traffic density, saves the report in a database and displays its GPS location on an interactive GIS map. It does not require a mobile application, dashcam or dedicated hardware. The prototype includes an OpenCV-based analysis engine and an automatic integration point for a trained YOLO model.

## 2. Problem statement

Existing road complaint processes depend heavily on manual inspection and unstructured citizen reports. Two major problems result:

1. Damage is not measured in a consistent way.
2. Repair work is not always assigned according to safety impact and traffic importance.

The proposed system converts an uploaded road image and location into a measurable, ranked and trackable repair report.

## 3. Objectives

- Detect potholes and surface-crack candidates from road images.
- Estimate the visible damaged area and confidence.
- Classify damage severity as None, Low, Medium or High.
- Calculate repair priority using damage severity and traffic density.
- Store every inspection in an SQLite database.
- Show colour-coded reports on an interactive map.
- Track repair status: Pending, In Progress and Repaired.
- Export reports as CSV for engineering or municipal review.
- Keep the system easy to demonstrate without hardware.

## 4. Scope

### Included in PBL-I

- Image upload and validation.
- OpenCV-based candidate detection.
- YOLO-ready inference adapter.
- Scoring and priority engine.
- GIS map, database, dashboard and CSV export.
- Responsive desktop/mobile-browser interface.

### Proposed for PBL-II

- Train a custom YOLO detector on Indian road images.
- Add video-frame processing.
- Add role-based municipal login.
- Add repair cost and material estimation.
- Add before/after repair verification.
- Add notification and complaint integration.

## 5. System methodology

1. User uploads a road image.
2. Backend validates file type and size.
3. The analyzer resizes and preprocesses the image.
4. If `models/best.pt` exists, custom YOLO inference is used.
5. Otherwise, OpenCV detects dark, irregular, edge-rich road regions using CLAHE, black-hat morphology, Canny edges and contour filtering.
6. The system calculates damage area, mean confidence and detection count.
7. Severity and traffic density produce the priority score.
8. The report and detections are stored in SQLite.
9. The dashboard displays the result, GIS marker and repair queue.

## 6. Scoring model

```text
Damage Area Score = min(100, damaged image area ÷ 5% × 100)
Detection Count Score = min(100, number of detections ÷ 5 × 100)
Severity = 0.55 × Area Score + 0.25 × Confidence Score + 0.20 × Count Score
Traffic Impact = Traffic Density × 10
Priority = 0.70 × Severity + 0.30 × Traffic Impact
```

The formula is intentionally transparent. A reviewer can see why a road received its priority instead of trusting a hidden value.

## 7. Technology stack

| Layer | Technology | Reason |
|---|---|---|
| Frontend | HTML, CSS, JavaScript | Lightweight and easy to present |
| Map | Leaflet + OpenStreetMap | Open-source interactive GIS |
| Backend | Python FastAPI | Simple typed API and auto documentation |
| Image analysis | OpenCV; optional Ultralytics YOLO | Safe demo plus trained-model upgrade |
| Database | SQLite | Zero-configuration local database |
| Export | Python CSV | Easy sharing with authorities |

## 8. Database design

Main entity: `reports`

| Field group | Fields |
|---|---|
| Identity | id, created_at |
| Location | road_name, latitude, longitude |
| Context | traffic_density |
| Detection | detection_count, pothole_count, crack_count, detections_json |
| Measurement | damage_area_percent, confidence, analyzer |
| Decision | severity_score, severity_label, priority_score, priority_label |
| Workflow | status, original_image, analyzed_image |

## 9. Functional modules

### Image analysis module

Accepts JPG/PNG/WEBP files up to 12 MB and returns annotated image, bounding boxes, class, confidence, affected area and severity.

### Priority module

Combines severity with traffic impact and assigns Urgent, High, Medium or Low priority.

### GIS module

Displays all reports as colour-coded markers. Popup shows road name, priority, damage and workflow status.

### Repair workflow module

Allows each report to move from Pending to In Progress to Repaired.

### Reporting module

Shows a priority-ranked table and exports consistent CSV data.

## 10. Testing strategy

- Unit-test priority changes when traffic or severity changes.
- Verify score remains between 0 and 100.
- Verify severity and priority labels at boundaries.
- Verify database creation, seed records and status update.
- Test valid and invalid image formats.
- Test small, large, bright, dark and no-damage road images.
- Compare predictions with manually labelled pothole boxes.

## 11. Expected result

The system should let a reviewer upload a road image and receive a report in a few seconds. The final output includes the analyzed image, number of detections, visible damage area, severity score, traffic input, priority score, location marker and repair status.

## 12. Limitations

- The OpenCV fallback is sensitive to shadows, water patches and complex road texture.
- GPS coordinates are user-provided unless browser permission is available.
- Traffic density is currently a manual 1–10 value.
- A trained model needs a labelled dataset for reliable field accuracy.
- The prototype is local and does not yet include municipal authentication.

## 13. Future work

- Custom YOLO training and evaluation using precision, recall, mAP and confusion matrix.
- Automated traffic-density integration.
- Video processing and duplicate report matching.
- Ward-wise heatmaps and repair-cost prediction.
- Cloud deployment with PostgreSQL and object storage.
- Citizen complaint portal and authority dashboard.

## 14. Conclusion

RoadSense AI demonstrates that road inspection can be converted from an unstructured visual complaint into a measurable and prioritized maintenance workflow. Its web-first design keeps deployment simple, while the optional YOLO path makes it suitable for research and PBL-II expansion.
