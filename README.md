# Washington EV Dashboard (Streamlit)

Interactive dashboard for the Kaggle "Electric Vehicle Population Data" set
(https://www.kaggle.com/datasets/ratikkakkar/electric-vehicle-population-data).
The CSV is already included in `data/ev_population.csv`.

## Run it
```
pip install -r requirements.txt
streamlit run app.py
```
Then open http://localhost:8501 in a browser.

## Files
- `app.py` – the dashboard
- `data/ev_population.csv` – dataset (112,634 rows, snapshot Dec 2022)
- `screenshots/` – screenshots of each tab used in the report
- `EV_Dashboard_Report.docx` – the 4-page APA report
- `build_report.py` – script that generated the report (optional)
