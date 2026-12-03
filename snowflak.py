import pandas as pd
import sqlite3

conn = sqlite3.connect('warehouse.db')

dim_region = pd.DataFrame({
    "region_id": ["R001", "R002", "R003", "R004", "R005", "R006"],
    "region_name": ["Abuja", "Enugu", "Ibadan", "Kano", "Lagos", "Port Harcourt"],
    "country": ["Nigeria"] * 6})
dim_region.to_sql("dim_region", conn, if_exists="replace", index=False) 

dim_city = pd.DataFrame({
    "city_id": ["C001", "C002", "C003", "C004", "C005", "C006"],
    "city_name": ["Abuja", "Enugu", "Ibadan", "Kano", "Lagos", "Port Harcourt"],
    "region_id": ["R001", "R002", "R003", "R004", "R005", "R006"]})
dim_city.to_sql("dim_city", conn, if_exists="replace", index=False)

dim_customes = pd.read_sql("SELECT * FROM dim_customer", conn)
dim_branch= pd.read_sql("SELECT * FROM dim_branch", conn)

print("\n===Reading Region Dimension Table===")
dim_region_read = pd.read_sql("SELECT * FROM dim_region", conn)
print(dim_region_read)
print("\n===Reading City Dimension Table===")
dim_city_read = pd.read_sql("SELECT * FROM dim_city", conn) 
print(dim_city_read)  

dim_customes["region_id"] = dim_customes["region"].map({
    "Abuja": "R001",
    "Enugu": "R002",
    "Ibadan": "R003",
    "Kano": "R004",
    "Lagos": "R005",
    "Port Harcourt": "R006"
})

dim_branch["city_id"] = dim_branch["branch_name"].map({
    "Abuja": "C001",
    "Enugu": "C002",
    "Ibadan": "C003",
    "Kano": "C004",
    "Lagos": "C005",
    "Port Harcourt": "C006"
})

#what is the total transaction amount by region and branch
query = """
SELECT 
    r.region_name,
    b.branch_name,
    SUM(t.amount) AS total_transaction_amount
FROM 
    fact_transactions t
JOIN 
    dim_branch b ON t.branch_id = b.branch_id
JOIN 
    dim_city c ON b.city_id = c.city_id
JOIN 
    dim_region r ON c.region_id = r.region_id
GROUP BY 
    r.region_name, b.branch_name
"""

result = pd.read_sql(query, conn)
print("\n===Total Transaction Amount by Region and Branch===")
print(result)