# The World's Power Plants – Streamlit Dashboard

Interactive dashboard built on the Kaggle copy of the WRI **Global Power Plant Database v1.2**
(https://www.kaggle.com/datasets/mathurinache/global-power-plant-database).

## Run it
```
pip install -r requirements.txt
streamlit run app.py
```
Then open http://localhost:8501.

## Files
- `app.py` – the dashboard (5 tabs: Map, Energy mix, Countries, When plants were built, Data quality)
- `data/power_plants.csv` – cleaned data the app reads (29,910 plants)
- `prep_data.py` – turns the raw Kaggle CSV (`raw/`) into `data/power_plants.csv` (needs `pycountry-convert`)
- `screenshots/` – screenshots of every tab
