# Global Power Plants Dashboard

**Live app:** https://global-power-plants-dashboard.streamlit.app

**Report:** [Power_Plants_Dashboard_Report.docx](Power_Plants_Dashboard_Report.docx)

An interactive Streamlit dashboard built on the Kaggle copy of the WRI **Global Power Plant Database v1.2**
(https://www.kaggle.com/datasets/mathurinache/global-power-plant-database). It covers 29,910 power plants in 164 countries.

## Run it locally
```
pip install -r requirements.txt
streamlit run app.py
```
Then open http://localhost:8501.

## Files
- `app.py`: the dashboard (5 tabs: Map, Energy mix, Countries, Build timeline, Data quality)
- `data/power_plants.csv`: cleaned data the app reads
- `prep_data.py`: turns the raw Kaggle CSV (`raw/`) into `data/power_plants.csv` (needs `pycountry-convert`)
- `Power_Plants_Dashboard_Report.docx`: the APA report that explains the dashboard
- `screenshots/`: screenshots of every tab
