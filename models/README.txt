OPTIONAL YOLO MODEL

Place your trained pothole/crack model here using this exact filename:

    best.pt

Then install the optional package:

    pip install -r requirements-yolo.txt

Restart the server. The API health endpoint and dashboard will show
"Custom YOLO model active". Without best.pt, the project automatically uses
the included OpenCV analysis mode, so the demo remains functional.
