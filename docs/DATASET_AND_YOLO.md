# Dataset and YOLO Training Guide

## What data you should collect

For PBL-II, aim for **1,500–3,000 road images**. A smaller first experiment can use 300–500 images.

Recommended balance:

| Class | Suggested share | Examples |
|---|---:|---|
| Pothole | 40% | small, medium, deep, water-filled |
| Crack | 35% | longitudinal, transverse, alligator cracks |
| No damage | 25% | normal road, shadows, patches, manholes |

Capture variation in:

- daylight, cloudy conditions and evening;
- dry and wet roads;
- asphalt and concrete surfaces;
- near, medium and far camera distance;
- low, medium and heavy traffic roads;
- shadows, repaired patches and manholes as hard negative examples.

Do not capture readable faces or vehicle number plates when avoidable. Blur personal information before sharing the dataset.

## Minimum record for every image

Keep a CSV with:

```text
image_name, road_name, latitude, longitude, capture_date,
traffic_density_1_to_10, weather, surface_type, reviewer_name
```

## Annotation

Use Roboflow, CVAT or Label Studio. Draw a tight bounding box around each visible damage region and use only these class names:

```text
pothole
crack
```

Include no-damage images with empty label files. They reduce false positives.

## Dataset split

```text
70% train
20% validation
10% test
```

Do not place frames from the same short video in different splits; that can make evaluation appear better than it really is.

## YOLO folder format

```text
dataset/
├── images/
│   ├── train/
│   ├── val/
│   └── test/
├── labels/
│   ├── train/
│   ├── val/
│   └── test/
└── data.yaml
```

Example `data.yaml`:

```yaml
path: /absolute/path/to/dataset
train: images/train
val: images/val
test: images/test
names:
  0: pothole
  1: crack
```

## Training command

Install optional dependencies:

```bash
pip install -r requirements-yolo.txt
```

Train a small model first:

```bash
yolo detect train data=dataset/data.yaml model=yolo11n.pt epochs=60 imgsz=640 batch=8 project=runs name=road_damage
```

After training, copy:

```text
runs/road_damage/weights/best.pt
```

to:

```text
models/best.pt
```

Restart the server. The dashboard should show **Custom YOLO model active**.

## Evaluation values to show in review

- Precision: among predicted damages, how many were correct?
- Recall: among real damages, how many were found?
- mAP@50: overall detection quality at IoU 0.50.
- Inference time: average milliseconds per image.
- False positives: shadows/manholes wrongly detected.

Never invent results. Fill these values from the actual YOLO validation output.

## Data to take to the review

Prepare one folder with:

1. 10 clear pothole images.
2. 5 crack images.
3. 5 no-damage images.
4. One CSV containing road name, GPS and traffic value.
5. Three screenshots: upload, result, GIS map.
6. If trained: confusion matrix and mAP chart from the run folder.
