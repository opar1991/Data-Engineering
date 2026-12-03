
import pandas as pd
import psycopg2
from psycopg2 import sql
from psycopg2.extras import execute_values
import os

# =====================================
# 1. EXTRACT
# =====================================

file_path = r"C:\Users\user\Downloads\retail_sales_warehouse.csv"

df = pd.read_csv(file_path)

print("Original rows:", len(df))

# =====================================
# 2. TRANSFORM
# =====================================

# Remove duplicate records
df = df.drop_duplicates()

# Keep only the required columns
required_cols = [
    "order_id",
    "order_date",
    "product_name",
    "quantity",
    "unit_price",
    "discount",
    "customer_region"
]

missing_cols = [col for col in required_cols if col not in df.columns]

if missing_cols:
    raise ValueError(f"Missing CSV columns: {missing_cols}")

df = df[required_cols].copy()

# Remove records with missing critical values
df = df.dropna(
    subset=["order_date", "product_name", "order_id", "customer_region"]
)

# Convert order_date to datetime
df["order_date"] = pd.to_datetime(
    df["order_date"], errors="coerce"
)

# Remove invalid dates
df = df.dropna(subset=["order_date"])

# Convert numeric columns
numeric_cols = ["quantity", "unit_price", "discount"]

for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Remove rows where numeric conversion failed
df = df.dropna(subset=numeric_cols)

# Remove negative values
df = df[(df[numeric_cols] >= 0).all(axis=1)]

# Ensure quantity is a whole number
df = df[df["quantity"] % 1 == 0]
df["quantity"] = df["quantity"].astype(int)

# Convert dates to Python date objects
df["order_date"] = df["order_date"].dt.date

# Remove duplicate order IDs because order_id is the primary key
df = df.drop_duplicates(subset=["order_id"])

print("Cleaned rows:", len(df))

# =====================================
# 3. LOAD
# =====================================

conn = psycopg2.connect(
    host="localhost",
    database="superstore",
    user="postgres",
    password="Com/005/12",
    port=5432
)

print("Connected to PostgreSQL database!")

cursor = conn.cursor()

table_name = "retail_sales_warehouse"

# Create table
create_table_query = sql.SQL("""
CREATE TABLE IF NOT EXISTS {} (
    order_id VARCHAR PRIMARY KEY,
    order_date DATE,
    product_name VARCHAR,
    quantity INT,
    unit_price NUMERIC,
    discount NUMERIC,
    customer_region VARCHAR
)
""").format(sql.Identifier(table_name))

cursor.execute(create_table_query)

# Prepare records in the correct column order
records = list(
    df.itertuples(index=False, name=None)
)

# Batch insert
insert_query = sql.SQL("""
INSERT INTO {} (
    order_id,
    order_date,
    product_name,
    quantity,
    unit_price,
    discount,
    customer_region
)
VALUES %s
ON CONFLICT (order_id) DO NOTHING
""").format(sql.Identifier(table_name))

execute_values(
    cursor,
    insert_query.as_string(conn),
    records,
    page_size=500
)

# Commit transaction
conn.commit()

print(f"Successfully processed {len(records)} records.")

# Close database connections
cursor.close()
conn.close()

print("Database connection closed.")
