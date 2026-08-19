# Viva Questions and Short Answers

## 1. AI ક્યાં use કર્યું છે?

Imageમાંથી pothole/crack candidates detect કરવા computer vision use કર્યું છે. Prototypeમાં OpenCV pipeline છે અને custom YOLO `best.pt` માટે direct support છે.

## 2. OpenCV અને YOLOમાં difference શું છે?

OpenCV version rules અને image features—dark regions, edges, contours—પર કામ કરે છે. YOLO labelled data પરથી patterns શીખે છે અને general conditionsમાં વધુ accurate થઈ શકે છે.

## 3. Mobile app કેમ નથી?

Project web-first છે. કોઈ પણ laptop અથવા mobile browserથી image upload કરી શકાય છે, એટલે separate Android/iOS development અને hardware integrationની જરૂર નથી.

## 4. Priority કેવી રીતે calculate થાય છે?

70% damage severity અને 30% traffic impact. Severityમાં visible area, confidence અને number of detections આવે છે.

## 5. Traffic density ક્યાંથી આવે છે?

PBL-Iમાં user 1–10 scale આપે છે. Future versionમાં traffic API અથવા historical municipal data connect કરી શકાય.

## 6. Database કયું છે?

SQLite. Local prototype માટે zero configuration, portable અને reliable છે. Cloud versionમાં PostgreSQL use કરી શકાય.

## 7. GPS location કેવી રીતે મળે છે?

User latitude/longitude આપી શકે છે અથવા browser permissionથી current location લઈ શકાય છે.

## 8. GIS map કઈ technologyથી બનાવ્યો?

Leaflet.js અને OpenStreetMap tiles. Marker colour priority પ્રમાણે બદલાય છે.

## 9. False positive શું છે?

Actual damage ન હોવા છતાં system damage detect કરે તેને false positive કહેવાય—જેમ કે shadow, water patch અથવા manhole.

## 10. Accuracy કેટલી છે?

“Current OpenCV prototype માટે અમે fixed accuracy claim કરતા નથી. Custom labelled test set પર evaluation કરવાનું છે. YOLO versionમાં precision, recall અને mAP report કરીશું.” આ honest answer આપવો; number invent ન કરવો.

## 11. Severity અને priorityમાં difference શું છે?

Severity ફક્ત damage કેટલું છે તે બતાવે છે. Priority damage સાથે traffic importance જોડીને repair urgency બતાવે છે.

## 12. Image ક્યાં store થાય છે?

Original image `uploads/original` અને bounding-box result `uploads/analyzed`માં store થાય છે; report metadata SQLiteમાં રહે છે.

## 13. System secure કેવી રીતે છે?

Accepted image types restrict છે, 12 MB size limit છે, numeric inputs validate થાય છે અને SQL values parameterized queriesથી save થાય છે.

## 14. PBL-IIમાં શું કરશો?

Indian road dataset collect/annotate, custom YOLO train, metrics evaluate, video support, heatmap, auth અને repair cost add કરીશું.

## 15. SDG 11 સાથે connection શું છે?

Safer roads, faster maintenance decisions અને accountable urban infrastructure Sustainable Cities goalને support કરે છે.

## 16. Existing system કરતાં novelty શું છે?

અમારું project detection પર stop નથી થતું; priority, map, database, status tracking અને CSV workflow એક સાથે આપે છે.

## 17. Algorithm steps કહો.

Upload → validate → preprocess → detect → measure → severity → traffic-based priority → database → map/dashboard.

## 18. No damage image upload કરીએ તો?

Significant candidate ન મળે તો detection count 0, severity None અને low repair priority આવે છે.

## 19. YOLO model કેવી રીતે activate થાય?

`requirements-yolo.txt` install કરીને trained checkpoint `models/best.pt` નામે મૂકો અને server restart કરો.

## 20. Project live demo fail થાય તો શું બતાવવું?

Seeded dashboard records, saved screenshots, CSV export અને API docs બતાવો. Demo પહેલાં 3 test images locally ready રાખો.
