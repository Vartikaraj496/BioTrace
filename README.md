# BioTrace — Biodegradation Monitoring and Analysis System

**EVS Mini Project:** *Rate of Biodegradation of Paper vs Plastic vs Organic Waste*

BioTrace is a local, offline-ready Python & Streamlit dashboard designed for monitoring, analyzing, and presenting short-term (~7-day) biodegradation studies for college Environmental Studies (EVS) demonstrations.

## Key Features & Scientific Integrity
- **Complete 7-Day Presentation-Ready Demo Dataset:** Includes editable illustrative records across all 7 days for **Organic Waste**, **Paper**, and **Plastic**, 7 days of simulated environmental readings, and illustrative sample visuals—all clearly labelled as **DEMONSTRATION DATA**.
- **Strict Database Isolation:**
  - **Demo Mode** reads and persists edits in `data/biotrace_demo.db` and `uploads_demo/`.
  - **Actual Experiment Mode** reads and persists genuine records in `data/biotrace.db` and `uploads/`.
  - Demo data **never** overwrites or mixes with genuine experimental records.
- **Fully Editable Through the UI:** Edit observation dates, colour, texture, physical appearance, mass measurements, environmental readings, and replace/remove photographs directly from the dashboard—every change immediately updates charts, tables, comparisons, and reports, and persists across restarts.
- **Demo Data Management Panel:** Located in the sidebar to **Load**, **Edit**, **Reset**, or **Clear** demonstration data, and switch cleanly between **Demo Mode** and **Actual Experiment Mode**.
- **7 Complete Modules:** Home / Overview, Experiment Setup, Daily Observation Tracker & Photo Gallery, Interactive Data Analytics (Plotly), Material Comparison, Environmental Impact (including SDGs 12, 13, 14, 15), and Results & Conclusion.
- **Presentation Mode & Exports:** Toggle *Presentation Mode* for a clean faculty-facing view; export observations or environmental readings to CSV and download a multi-page PDF summary report.

---

## Project Structure

```text
BioTrace/
├── app.py                  # Main Streamlit application & Demo Data Management sidebar
├── requirements.txt        # Python dependencies
├── start.bat               # Windows one-click launcher
├── README.md               # Documentation
├── .streamlit/config.toml  # Local theme & telemetry-off settings
├── assets/
│   ├── logo.svg            # Leaf-inspired BioTrace logo
│   └── style.css           # Green, white & earthy theme styling
├── data/
│   ├── biotrace.db         # Actual experimental SQLite database
│   └── biotrace_demo.db    # Isolated editable 7-day demonstration SQLite database
├── uploads/                # Genuine uploaded experimental photographs
├── uploads_demo/           # Illustrative & replaceable demonstration images
├── modules/                # 7 dashboard page modules
│   ├── home.py
│   ├── setup.py
│   ├── tracker.py
│   ├── analytics_page.py
│   ├── comparison.py
│   ├── impact.py
│   └── results.py
└── utils/                  # Persistence, constants, analytics & export helpers
    ├── analytics.py
    ├── constants.py
    ├── database.py
    ├── export.py
    └── ui.py
```

---

## 1. Installing Dependencies

Ensure Python 3.10+ is installed on your Windows laptop. Open Command Prompt or PowerShell inside the `BioTrace` folder and run:

```powershell
pip install -r requirements.txt
```

## 2. Starting the Application

**Option A (Windows Shortcut):** Double-click `start.bat` inside the `BioTrace` folder.

**Option B (Command Line):**
```powershell
python -m streamlit run app.py --browser.gatherUsageStats false
```
Your default web browser will open `http://localhost:8501` in presentation-ready Demo Mode.

## 3. Using Demo Data Management & Editing Observations

1. **Sidebar → Demo Data Management:**
   - Switch between **Demo Mode (Illustrative)** and **Actual Experiment Mode**.
   - Click **Load Demo**, **Edit Demo**, **Reset Demo**, or **Clear Demo** at any time without affecting your genuine records in `data/biotrace.db`.
2. **Editing Observations & Photos (`📝 Daily Observation Tracker`):**
   - Expand **✏️ Edit or Delete an Observation Entry** to modify dates, colour, texture, physical appearance, mass, or remarks, or add/delete entries.
   - Expand **Replace / Remove Photo** on any gallery card to swap a sample image with your own photo.
3. **Editing Environmental Readings (`🧪 Experiment Setup`):**
   - Add, edit, or delete Temperature (°C), Moisture (%), Microbial Activity, and Soil Condition readings.
4. **Faculty Presentation (`Presentation Mode`):**
   - Toggle **Presentation Mode** in the sidebar to hide editing forms and enlarge layout cards for live projection.

## 4. Exporting Reports

- From the **Sidebar** (under *Export Reports*) or **📑 Results & Conclusion**:
  - **Observations (CSV)** / **Env Readings (CSV):** Downloads tabular records for Excel.
  - **Summary Report (PDF):** Generates a multi-page PDF summary clearly tagged as Demo or Actual Experiment data.
