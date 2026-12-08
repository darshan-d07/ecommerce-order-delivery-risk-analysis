
import pandas as pd
import os

os.makedirs("cleaned_data", exist_ok=True)

files = {
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
    "products": "olist_products_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv"
}

for table_name, file_name in files.items():

    df = pd.read_csv(f"Data/{file_name}")

    df = df.drop_duplicates()

    missing_values = df.isnull().sum().sum()
    missing_by_column = df.isnull().sum()

print("\nMissing values by column:")
print(missing_by_column[missing_by_column > 0])

for column in df.columns:
        if "date" in column or "timestamp" in column:
            df[column] = pd.to_datetime(df[column], errors="coerce")

df.to_csv(f"cleaned_data/{table_name}.csv", index=False)

print(f"\nDataset: {table_name}")
print(f"Rows saved: {df.shape[0]}")
print(f"Missing values: {missing_values}")

print("\nAll datasets processed successfully!")
