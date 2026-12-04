
import pandas as pd
import rds
import io

# 1. Extract
file_path = r"C:\Users\user\Downloads\retail_sales_warehouse_(1).csv"

print("Reading CSV file...")

df = pd.read_csv(file_path)

print("CSV file read successfully!")
print(df.head(10))
print("Total rows:", len(df))


# 2. Transform

# Convert numeric columns
numeric_columns = ["order_id", "quantity", "unit_price", "discount"]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Missing discounts assumed to be zero
df["discount"] = df["discount"].fillna(0)

# Convert order date
df["order_date"] = pd.to_datetime(
    df["order_date"], errors="coerce"
)

# Clean text columns
text_columns = [
    "customer_id",
    "customer_region",
    "product_name",
    "category",
    "payment_method"
]

for col in text_columns:
    df[col] = df[col].astype("string").str.strip()

# Standardise text casing
for col in ["customer_region", "product_name",
            "category", "payment_method"]:
    df[col] = df[col].str.title()

# Remove invalid records
before_rows = len(df)

df = df.dropna(subset=[
    "order_id",
    "order_date",
    "quantity",
    "unit_price"
])

df = df[
    (df["quantity"] > 0) &
    (df["unit_price"] > 0) &
    (df["discount"] >= 0) &
    (df["discount"] <= 100)
]

# Remove duplicates
df = df.drop_duplicates(subset=["order_id"])

# Convert numeric columns to database-compatible types
df["order_id"] = df["order_id"].astype("int64")
df["quantity"] = df["quantity"].astype("int64")

# Calculate total price (discount expressed as percentage)
df["total_price"] = (
    df["quantity"] *
    df["unit_price"] *
    (1 - df["discount"] / 100)
).round(2)

# Format date
df["order_date"] = df["order_date"].dt.strftime("%Y-%m-%d")

after_rows = len(df)

print(f"Removed {before_rows - after_rows} invalid/duplicate rows.")
print(f"Remaining rows: {after_rows}")


# 3. Save cleaned CSV
output_file_path = (
    r"C:\Users\user\Downloads\retail_sales_warehouse_cleaned1.csv"
)

df.to_csv(output_file_path, index=False)

print("Cleaned CSV saved successfully!")


# 4. Load into PostgreSQL
print("Connecting to PostgreSQL...")

connection = None
cursor = None

try:
    connection = rds.get_connection()
    cursor = connection.cursor()

    print("Loading cleaned data...")

    # Explicitly define column order
    columns = [
        "order_id",
        "order_date",
        "customer_id",
        "customer_region",
        "product_name",
        "category",
        "quantity",
        "unit_price",
        "discount",
        "payment_method",
        "total_price"
    ]

    # Prepare in-memory CSV buffer
    buffer = io.StringIO()

    df[columns].to_csv(
        buffer,
        index=False,
        header=False,
        na_rep="\\N"
    )

    buffer.seek(0)

    # PostgreSQL COPY command
    cursor.copy_expert("""
        COPY retail_sales_warehouse_cleaned (
            order_id,
            order_date,
            customer_id,
            customer_region,
            product_name,
            category,
            quantity,
            unit_price,
            discount,
            payment_method,
            total_price
        )
        FROM STDIN
        WITH (FORMAT CSV, NULL '\\N')
    """, buffer)

    connection.commit()

    print("Data loaded successfully!")
    print(f"Total records loaded: {len(df)}")

except Exception as e:

    if connection:
        connection.rollback()

    print("ETL loading failed:", e)

finally:

    if cursor:
        cursor.close()

    if connection:
        connection.close()

    print("Database connection closed.")
