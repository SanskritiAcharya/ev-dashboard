"""Builds data/orders.parquet (one row per order) from the raw Olist CSVs in raw/."""
import json

import pandas as pd

raw = "raw/"
dates = ["order_purchase_timestamp", "order_delivered_customer_date", "order_estimated_delivery_date"]
orders = pd.read_csv(raw + "olist_orders_dataset.csv", parse_dates=dates)
customers = pd.read_csv(raw + "olist_customers_dataset.csv")
items = pd.read_csv(raw + "olist_order_items_dataset.csv")
payments = pd.read_csv(raw + "olist_order_payments_dataset.csv")
reviews = pd.read_csv(raw + "olist_order_reviews_dataset.csv", parse_dates=["review_answer_timestamp"])
products = pd.read_csv(raw + "olist_products_dataset.csv")
names = pd.read_csv(raw + "product_category_name_translation.csv")
sellers = pd.read_csv(raw + "olist_sellers_dataset.csv")

# 2016 and Sep-Oct 2018 only have a handful of orders, so they would make fake dips in the trend
orders = orders[(orders.order_purchase_timestamp >= "2017-01-01") & (orders.order_purchase_timestamp < "2018-09-01")]

df = orders.merge(customers[["customer_id", "customer_unique_id", "customer_state"]], on="customer_id")

# items -> order value, freight, item count, main category and seller state
items = items.merge(products[["product_id", "product_category_name"]], on="product_id", how="left")
items = items.merge(names, on="product_category_name", how="left")
items["category"] = items.product_category_name_english.fillna(items.product_category_name).fillna("unknown")
items["category"] = items.category.str.replace("_", " ")
items = items.merge(sellers[["seller_id", "seller_state"]], on="seller_id", how="left")
per_order = items.groupby("order_id").agg(
    items_value=("price", "sum"), freight=("freight_value", "sum"), n_items=("order_item_id", "count"))
# the order's main category is the one of its most expensive item
top_item = items.sort_values("price", ascending=False).drop_duplicates("order_id")
per_order = per_order.join(top_item.set_index("order_id")[["category", "seller_state"]])
df = df.merge(per_order, left_on="order_id", right_index=True, how="left")
df["order_value"] = df.items_value + df.freight

main_pay = payments.sort_values("payment_value", ascending=False).drop_duplicates("order_id")
df = df.merge(main_pay[["order_id", "payment_type", "payment_installments"]], on="order_id", how="left")

# a few orders have more than one review, keep the latest answer
last_review = reviews.sort_values("review_answer_timestamp").drop_duplicates("order_id", keep="last")
df = df.merge(last_review[["order_id", "review_score"]], on="order_id", how="left")

delivered_day = df.order_delivered_customer_date.dt.normalize()
df["delivery_days"] = (df.order_delivered_customer_date - df.order_purchase_timestamp).dt.total_seconds() / 86400
df["days_late"] = (delivered_day - df.order_estimated_delivery_date).dt.days
df["late"] = (df.days_late > 0).astype("boolean")
df.loc[df.order_delivered_customer_date.isna(), "late"] = pd.NA

# repeat buying: did the customer order again within 180 days of their first order?
real = df[~df.order_status.isin(["canceled", "unavailable"])].sort_values("order_purchase_timestamp")
first = real.groupby("customer_unique_id").order_purchase_timestamp.transform("min")
df["first_order"] = df.order_id.isin(real.loc[real.order_purchase_timestamp == first, "order_id"])
later = real[real.order_purchase_timestamp > first]
gap = (later.order_purchase_timestamp - first[later.index]).dt.days
returned = set(later.loc[gap <= 180, "customer_unique_id"])
df["came_back"] = df.customer_unique_id.isin(returned)
# data stops at the end of Aug 2018, so only first orders up to Feb 2018 had a full 180 days to come back
df["full_window"] = df.order_purchase_timestamp < "2018-03-01"

out = pd.DataFrame({
    "order_id": df.order_id,
    "customer_id": df.customer_unique_id,
    "state": df.customer_state,
    "seller_state": df.seller_state,
    "purchase_date": df.order_purchase_timestamp,
    "status": df.order_status,
    "category": df.category,
    "order_value": df.order_value.round(2),
    "freight": df.freight.round(2),
    "n_items": df.n_items,
    "payment_type": df.payment_type.str.replace("_", " "),
    "installments": df.payment_installments,
    "review_score": df.review_score,
    "delivery_days": df.delivery_days.round(1),
    "days_late": df.days_late,
    "late": df.late.astype("boolean"),
    "first_order": df.first_order,
    "came_back": df.came_back,
    "full_window": df.full_window,
})
out.to_parquet("data/orders.parquet", index=False)
print(len(out), "orders,", out.customer_id.nunique(), "customers")

# round the state outlines to about 1 km so the map loads fast
geo = json.load(open("raw/brazil_states.geojson"))
small = {"type": "FeatureCollection", "features": []}
for f in geo["features"]:
    polys = [[[[round(x, 2), round(y, 2)] for x, y in ring] for ring in poly] for poly in f["geometry"]["coordinates"]]
    small["features"].append({"type": "Feature", "id": f["properties"]["sigla"],
                               "properties": {"name": f["properties"]["name"]},
                               "geometry": {"type": "MultiPolygon", "coordinates": polys}})
json.dump(small, open("data/brazil_states.geojson", "w"), separators=(",", ":"))
