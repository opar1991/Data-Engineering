import pandas as pd
import rds

connection = rds.get_connection()

file_path = r"C:\Users\user\Downloads\retail_sales_warehouse_(1).csv"

print("Reading CSV file...")
df = pd.read_csv(file_path)
print("CSV file read successfully!")

print("Preview of the DataFrame:")
print(df.head(10))
print("\n number of rows in the DataFrame:", len(df))

#ensure numeric colums are of numeric type
numeric_columns = ["quantity", "unit_price", "discount"]
for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors='coerce')

#if discounmt is missing asume it is 0
df['discount'] = df['discount'].fillna(0)

#convert order_date to datetime
df['order_date'] = pd.to_datetime(df['order_date'], errors='coerce')

#create total_price column
df['total_price'] = df['quantity'] * df['unit_price'] * (1 - df['discount'])

#clean text colums strip spaces and convert to lower case
text_columns = ["customer_region", "product_name", "category", "payment_method"]
for col in text_columns:
    df[col] = df[col].str.strip().str.lower()
df["customer_region"]=df["customer_region"].str.title()
df["product_name"]=df["product_name"].str.title()
df["category"]=df["category"].str.title()
df["payment_method"]=df["payment_method"].str.title()

#remove invalid rows

before_rows = len(df)
df = df[df["quantity"] > 0]
df = df[df["unit_price"] > 0]
df = df[df["order_date"].notnull()]
df=df[df["unit_price"].notnull()]
after_rows = len(df)

print(f"Removed {before_rows - after_rows} invalid rows. Remaining rows: {after_rows}")

#remove rows with missing values in critical columns
df = df.dropna(subset=["order_id", "order_date"])

#drop duplicates based on order_id
df = df.drop_duplicates(subset=["order_id"])

after_rows = len(df)
print(f"After dropping duplicates and rows with missing critical values, remaining rows: {after_rows}")

#save data as csv file
output_file_path = r"C:\Users\user\Downloads\retail_sales_warehouse_cleaned1.csv"
df.to_csv(output_file_path, index=False)

print(f"Cleaned data saved to {output_file_path}")



