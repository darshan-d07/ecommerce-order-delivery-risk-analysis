import pandas as pd
orders = pd.read_csv("cleaned_data/orders.csv")
order_items = pd.read_csv("cleaned_data/order_items.csv")
sellers = pd.read_csv("cleaned_data/sellers.csv")
customers = pd.read_csv("cleaned_data/customers.csv")
payments = pd.read_csv("cleaned_data/payments.csv")
products = pd.read_csv("cleaned_data/products.csv")
reviews = pd.read_csv("cleaned_data/reviews.csv")

print(orders.head())
print(orders.head())
print(orders.info())
print(orders.isnull().sum())

print(orders["order_status"].value_counts())

print(orders["order_status"].value_counts(normalize=True) * 100)
orders["order_purchase_timestamp"] = pd.to_datetime(orders["order_purchase_timestamp"])

print(orders["order_purchase_timestamp"].dtype)
orders["order_approved_at"] = pd.to_datetime(orders["order_approved_at"])
orders["order_delivered_carrier_date"] = pd.to_datetime(orders["order_delivered_carrier_date"])
orders["order_delivered_customer_date"] = pd.to_datetime(orders["order_delivered_customer_date"])
orders["order_estimated_delivery_date"] = pd.to_datetime(orders["order_estimated_delivery_date"])
delivered_orders = orders[orders["order_status"] == "delivered"]

print(delivered_orders.shape)
delivered_orders["delivery_delay_days"] = (
    delivered_orders["order_delivered_customer_date"] -
    delivered_orders["order_estimated_delivery_date"]
).dt.days

print(delivered_orders[["order_id", "delivery_delay_days"]].head())
late_orders = delivered_orders[delivered_orders["delivery_delay_days"] > 0]

on_time_orders = delivered_orders[delivered_orders["delivery_delay_days"] <= 0]

print("Total delivered:", len(delivered_orders))
print("Late orders:", len(late_orders))
print("On-time or early:", len(on_time_orders))

print("Average delay:", round(late_orders["delivery_delay_days"].mean(), 2), "days")

pending_orders = orders[orders["order_status"] != "delivered"]

print("Total not delivered:", len(pending_orders))

print("\nOrder status breakdown:")
print(pending_orders["order_status"].value_counts())

order_items = pd.read_csv("Data/olist_order_items_dataset.csv")
sellers = pd.read_csv("Data/olist_sellers_dataset.csv")
customers = pd.read_csv("Data/olist_customers_dataset.csv")
payments = pd.read_csv("Data/olist_order_payments_dataset.csv")
products = pd.read_csv("Data/olist_products_dataset.csv")
reviews = pd.read_csv("Data/olist_order_reviews_dataset.csv")
print(order_items.head())
seller_orders = pd.merge(
    delivered_orders,
    order_items,
    on="order_id",
    how="inner"
)

print(seller_orders[["order_id", "seller_id", "delivery_delay_days"]].head())

seller_orders_unique = seller_orders.drop_duplicates(
    subset=["order_id", "seller_id"]
)

seller_performance = seller_orders_unique.groupby("seller_id").agg(
    total_orders=("order_id", "nunique"),
    late_orders=("delivery_delay_days", lambda x: (x > 0).sum()),
    average_delay=("delivery_delay_days", "mean")
)

seller_performance["late_rate"] = (
    seller_performance["late_orders"] /
    seller_performance["total_orders"] * 100
)

seller_performance = seller_performance.sort_values(
    by="late_rate", ascending=False
)

print(seller_performance.head(10))



import sqlite3

conn = sqlite3.connect("database/ecommerce.db")

orders.to_sql("orders", conn, if_exists="replace", index=False)
order_items.to_sql("order_items", conn, if_exists="replace", index=False)
sellers.to_sql("sellers", conn, if_exists="replace", index=False)
customers.to_sql("customers", conn, if_exists="replace", index=False)
payments.to_sql("payments", conn, if_exists="replace", index=False)
products.to_sql("products", conn, if_exists="replace", index=False)
reviews.to_sql("reviews", conn, if_exists="replace", index=False)

print("Tables successfully saved in SQLite database!")

cursor = conn.cursor()

cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")

print(cursor.fetchall())
cursor.execute("SELECT COUNT(*) FROM orders")

print("Total orders:", cursor.fetchone()[0])

cursor.execute("""
SELECT COUNT(*)
FROM orders
WHERE order_status = 'delivered'
""")

print("Delivered orders:", cursor.fetchone()[0])

cursor.execute("""
SELECT COUNT(*)
FROM orders
WHERE order_status = 'delivered'
AND DATE(order_delivered_customer_date)
> DATE(order_estimated_delivery_date)
""")

print("Late orders:", cursor.fetchone()[0])
cursor.execute("SELECT COUNT(*) FROM sellers")
print("Total sellers:", cursor.fetchone()[0])
cursor.execute("SELECT COUNT(*) FROM customers")
print("Total customers:", cursor.fetchone()[0])

for table in ["payments", "products", "reviews"]:
    cursor.execute(f"SELECT COUNT(*) FROM {table}")
    print(f"Total {table}:", cursor.fetchone()[0])
conn.close()
