# ForestEye MVP — Wildlife Detection & Population Monitoring

**ForestEye** is a rapid-triage wildlife detection and population monitoring web application built for forest beat officers, researchers, and community safety coordinators operating in the **Sehore–Ratapani Tiger Reserve corridor (Madhya Pradesh)**.

---

## Features (Phase 1 – 40% Milestone)
1. **Live Evidence Upload & Species Recognition:** Drag-and-drop support for camera-trap images (`.jpg`, `.png`) and short video clips (`.mp4`), automatic YOLOv8 object detection with bounding boxes, confidence scoring, regional species mapping, and instant database logging.
2. **Population & Activity Analytics:** KPI summary strip and interactive Plotly charts showing species population distributions, 24-hour circadian/nocturnal activity curves, and zone-wise risk breakdowns across the 4 Sehore–Ratapani zones.
3. **Early-Warning Alert Log:** Real-time active alert banner for critical apex predators detected in buffer zones, filterable incident log tables, and one-click CSV report export.
4. **Offline Resilience & Auto-Seeding:** Automatically generates 180+ realistic historical records spanning 30 days across the 4 zones on first launch. Runs 100% offline.

---

## Quick Start & Installation

### Prerequisites
- Python 3.9 or higher installed on your system.

### 1. Install Dependencies
Open your terminal in the project directory and run:
```bash
pip install -r requirements.txt
```

### 2. Run the Application
Start the Streamlit local web server:
```bash
streamlit run app.py
```

The application will open automatically in your web browser at `http://localhost:8501`.

---

## Monitored Camera-Trap Zones
1. `Zone A – Delawadi Buffer (Sehore Fringe)`
2. `Zone B – Jhiri Gate Corridor`
3. `Zone C – Bhimbetka Forest Edge`
4. `Zone D – Budhni Railway & Riverine Belt`

## Target Regional Species Roster
- **Critical Risk (Apex Predators):** Tiger (*Panthera tigris*), Indian Leopard (*Panthera pardus fusca*)
- **Moderate Risk (Conflict / Large Mammals):** Sloth Bear (*Melursus ursinus*), Wild Boar (*Sus scrofa*), Nilgai (*Boselaphus tragocamelus*)
- **Low Risk (Prey / Biodiversity Indicators):** Spotted Deer / Chital (*Axis axis*), Sambar Deer (*Rusa unicolor*), Dhole / Indian Wild Dog (*Cuon alpinus*), Striped Hyena (*Hyaena hyaena*)
