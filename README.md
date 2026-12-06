# Olist E-Commerce Dashboard

**Live app:** https://olist-ecommerce-dashboard.streamlit.app

**Report:** [Olist_Ecommerce_Dashboard_Report.docx](Olist_Ecommerce_Dashboard_Report.docx)

An interactive Streamlit dashboard built on the Kaggle **Brazilian E-Commerce Public Dataset by Olist**
(https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). It follows about 99,000 orders from
checkout to delivery, review and the next purchase, and asks what keeps customers coming back.

## Run it locally
```
pip install -r requirements.txt
streamlit run app.py
```
Then open http://localhost:8501.

## Files
- `app.py`: the dashboard (5 tabs: Map, Sales, Delivery and reviews, Repeat buyers, Data quality)
- `data/orders.parquet`: cleaned data the app reads, one row per order
- `data/brazil_states.geojson`: Brazil state outlines for the map
- `prep_data.py`: turns the raw Kaggle CSVs (put them in `raw/`) into `data/orders.parquet`
- `Olist_Ecommerce_Dashboard_Report.docx`: the APA report that explains the dashboard
- `screenshots/`: screenshots of every tab
