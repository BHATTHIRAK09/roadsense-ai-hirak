# Reviewમાં બોલવાની Gujarati + English Script

## Opening — 30 seconds

“Good morning sir. અમારો project **AI-Based Road Damage Detection and Repair Prioritization** છે. અમે Group-63, CSE-O, Department of Computer Science Engineeringમાંથી છીએ અને અમારા Project Guide **Mr. Bhavesh Berani** છે. આ project SDG 11—Sustainable Cities and Smart Infrastructure સાથે જોડાયેલો છે.”

## Problem — 35 seconds

“હાલમાં pothole અથવા crack report કરવાની process ઘણી વખત manual હોય છે. Road damage ક્યાં છે, કેટલું serious છે અને પહેલા કયો road repair કરવો જોઈએ તેની consistent priority નથી મળતી. આથી inspection slow થાય છે અને critical road delay થઈ શકે છે.”

## Solution — 45 seconds

“અમારો solution web-first છે, એટલે mobile app અથવા hardwareની જરૂર નથી. User road image upload કરે છે, road name, GPS location અને traffic density આપે છે. System image analyze કરીને pothole અને crack candidates detect કરે છે, severity score બનાવે છે અને traffic impact સાથે repair priority calculate કરે છે. પછી report databaseમાં save થાય છે અને GIS map પર colour-coded pin દેખાય છે.”

## Technology — 35 seconds

“Frontend માટે HTML, CSS, JavaScript; backend માટે Python FastAPI; image analysis માટે OpenCV અને optional custom YOLO; database માટે SQLite; map માટે Leaflet અને OpenStreetMap use કર્યું છે. `best.pt` model add કરીએ તો system automatically YOLO use કરે છે. Model ન હોય ત્યારે OpenCV safe demo mode use થાય છે.”

## Live demo — step by step

1. “હવે હું dashboard બતાવું છું. અહીં total, urgent, in-progress અને repaired reports દેખાય છે.”
2. “અહીં road image upload કરું છું.”
3. “Road name અને traffic density select કરું છું.”
4. “Latitude/longitude manual અથવા browser locationથી લઈ શકાય છે.”
5. “Run AI Analysis click કર્યા પછી backend image preprocess કરે છે અને damage candidates શોધે છે.”
6. “Resultમાં bounding boxes, confidence, damage area, severity અને final priority જોવા મળે છે.”
7. “Priority formula 70% damage severity અને 30% traffic impact છે, એટલે decision explainable છે.”
8. “આ report map પર colour pin સાથે આવી ગઈ છે.”
9. “Repair શરૂ થાય ત્યારે status Pendingથી In Progress અને પછી Repaired કરી શકાય છે.”
10. “Authority માટે આખી repair queue CSVમાં export પણ થઈ શકે છે.”

## Why this project is different — 30 seconds

“આ ફક્ત pothole detection model નથી. Detection પછી real maintenance decision આપે છે—કયા roadને પહેલા repair કરવો, map પર ક્યાં છે, અને એની repair status શું છે. એટલે AI, GIS અને civic workflow ત્રણેય એક systemમાં આવે છે.”

## Limitation — honestly say this

“Current PBL-I versionમાં OpenCV fallback shadows અથવા water patchesને damage candidate માની શકે છે. Reliable field accuracy માટે PBL-IIમાં local labelled dataset પર custom YOLO train કરીશું અને precision, recall તથા mAPથી evaluate કરીશું.”

## Future scope — 25 seconds

“PBL-IIમાં video analysis, trained YOLO model, ward-wise heatmap, repair cost estimation, before-after verification અને municipal login add કરવાનું છે.”

## Closing — 15 seconds

“આ project manual road complaintને measurable, mapped અને priority-based repair workflowમાં convert કરે છે. Thank you sir. We are ready for questions.”

## One-line answer if sir asks “Project exactly શું કરે છે?”

“Sir, road imageમાંથી damage detect કરીને એની severity અને traffic પ્રમાણે repair priority બનાવે છે, location map પર બતાવે છે અને repair status track કરે છે.”
