# API Reference

Interactive Swagger documentation is available at `http://127.0.0.1:8000/docs` while the server is running.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Server and YOLO-model status |
| POST | `/api/analyze` | Upload image and create analyzed report |
| GET | `/api/reports` | Priority-ranked reports |
| GET | `/api/reports/{id}` | One report with detections |
| PATCH | `/api/reports/{id}/status` | Update repair workflow status |
| GET | `/api/stats` | Dashboard summary |
| GET | `/api/export.csv` | Export report queue |

## Analyze form fields

| Field | Type | Rule |
|---|---|---|
| image | file | JPG, PNG or WEBP; maximum 12 MB |
| road_name | string | 2–120 characters |
| latitude | number | -90 to 90 |
| longitude | number | -180 to 180 |
| traffic_density | integer | 1 to 10 |

## Example status update

```json
{
  "status": "In Progress"
}
```
