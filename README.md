# RoadSense AI

AI-Based Road Damage Detection & Repair Prioritization — PBL-I, Group-63, CSE-O, Silver Oak University.

Project Guide: **Mr. Bhavesh Berani**  
Department: **Computer Science Engineering**  
Theme: **Sustainable Cities & Smart Infrastructure (SDG 11)**

## What is already built

- Responsive web dashboard—no mobile app or hardware required.
- Road image upload with JPG/PNG/WEBP validation and preview.
- OpenCV damage candidate detection with annotated bounding boxes.
- Optional custom YOLO model support through `models/best.pt`.
- Severity score based on affected area, confidence and detection count.
- Repair priority score combining damage severity and traffic density.
- Leaflet/OpenStreetMap GIS pins with four priority colours.
- SQLite report database, repair status workflow and CSV export.
- Seeded Ahmedabad demo records so the dashboard is never empty.
- Unit tests, dataset guide, project report, viva answers and Gujarati script.

## One-click Windows setup

Requirements: Windows 10/11, Python 3.10–3.13 and internet for the first package installation.

1. Extract this project ZIP.
2. Open the extracted folder.
3. Double-click `run.bat`.
4. Wait for package installation.
5. Open `http://127.0.0.1:8000` if it does not open automatically.

The first run creates `.venv`, installs dependencies and starts the server. Future runs use the same environment.

## Manual setup

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
python -m uvicorn backend.main:app --reload
```

Then visit:

- Web app: `http://127.0.0.1:8000`
- API documentation: `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/api/health`

## Demo flow for college review

1. Open the dashboard and show the four summary numbers.
2. Scroll to **Analyze**.
3. Upload a clear pothole/cracked-road image.
4. Enter road name and choose traffic density.
5. Use Ahmedabad coordinates or click **Use my location**.
6. Click **Run AI analysis**.
7. Explain the annotated image and severity metrics.
8. Scroll to the GIS map and show the new colour-coded pin.
9. Change status from **Pending** to **In Progress**.
10. Export the repair queue as CSV.

## Priority formula

```text
Severity Score = 55% damage area + 25% confidence + 20% detection count
Priority Score = 70% severity score + 30% traffic impact
Traffic Impact = traffic density (1–10) × 10
```

Priority bands:

| Score | Priority | Suggested action |
|---:|---|---|
| 70–100 | Urgent | Inspect within 24 hours |
| 45–69.9 | High | Schedule within one week |
| 20–44.9 | Medium | Next maintenance cycle |
| 0–19.9 | Low | Monitor and re-scan |

## Architecture

```mermaid
flowchart LR
    A[Road image + location] --> B[FastAPI upload API]
    B --> C{best.pt available?}
    C -->|Yes| D[Custom YOLO inference]
    C -->|No| E[OpenCV analysis]
    D --> F[Severity + priority engine]
    E --> F
    F --> G[(SQLite reports)]
    G --> H[Dashboard + GIS map + CSV]
```

## Project folders

```text
road-damage-ai/
├── backend/               FastAPI, database, scoring and image analysis
├── frontend/              Responsive dashboard
├── models/                Optional best.pt custom model
├── tests/                 Unit tests
├── docs/                  Report, viva, data and presentation guides
├── sample_data/           Instructions for demo images
├── data/                  SQLite database and generated CSV
├── uploads/               Original and analyzed images
├── requirements.txt       Core packages
├── requirements-yolo.txt  Optional YOLO package
├── run.bat                Windows one-click launcher
└── run.sh                 macOS/Linux launcher
```

## Upgrade to a trained YOLO model

The included OpenCV mode makes the project immediately demonstrable. For a real trained detector:

1. Prepare a YOLO-format dataset using the guide in `docs/DATASET_AND_YOLO.md`.
2. Install `pip install -r requirements-yolo.txt`.
3. Train and copy the resulting `best.pt` into `models/best.pt`.
4. Restart the server.

No code change is required; the backend automatically selects the custom model.

## Test

```bash
pip install -r requirements-dev.txt
pytest -q
```

## Important academic note

OpenCV mode detects **visual damage candidates** through texture, dark-region and contour analysis. It is suitable as a safe prototype fallback, but accuracy should be evaluated on a labelled local road dataset. A custom YOLO checkpoint is the intended PBL-II upgrade.

## Technical references

- [FastAPI file uploads](https://fastapi.tiangolo.com/tutorial/request-files/)
- [OpenCV contour features](https://docs.opencv.org/5.0/py_tutorials/py_imgproc/py_contours/py_contour_features.html)
- [Leaflet map and markers](https://leafletjs.com/reference.html)
- [Ultralytics prediction](https://docs.ultralytics.com/modes/predict/)
