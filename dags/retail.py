
import pandas as pd
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)

DATA_DIR = Path(r"C:\Users\user\Downloads\retail_orders_data")
INPUT_FILE = DATA_DIR / "retail_orders_data.csv"


def extract_data(input_file):
    try:
        df = pd.read_csv(input_file)

        logging.info("Data extracted successfully; proceeding to cleaning...")
        logging.info("Total rows extracted: %s", len(df))
        logging.info(df.head(10))
        return df

    except Exception:
        logging.exception("An error occurred during extraction")
        return None
raw_data = extract_data(INPUT_FILE)

if raw_data is not None:
    print(raw_data.head(10))
    print("\nShape (row, cols): raw_data.shape\n")
    print("\nColumns: ", raw_data.columns.to_list())

def transform_data(df):
    try:
        #normalize column names
        df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')
        logging.info("Data transformed successfully...")
        #cast colums
        int_cols = ['order_id', 'customer_id', 'product_id', 'quantity']
        for col in int_cols:
            df[col] = pd.to_numeric(df[col], errors='coerce').astype('Int64')
        #number columns that deals with money
        num_cols = ['unit_price', 'total_price','discount',
                     'tax', 'shipping_cost', 'total_amount', 'profit', 'total_cost']
        for col in num_cols:
            df[col] = pd.to_numeric(df[col], errors='coerce')  

        #date columns
        date_cols = ['order_date', 'ship_date', 'order_datetime', 'delivered_date']
        for col in date_cols:
            df[col] = pd.to_datetime(df[col], errors='coerce') 

        #bool columns
        bool_cols = ['is_returned', 'is_gift', 'is_refunded', 'is_high_valuue', 'is_first_order']    
        for col in bool_cols:
            df[col] = df[col].astype('bool')
        #text columns
        text_columns = [
                        'order_id',
                        'order_status',
                        'customer_id',
                        'customer_name',
                        'customer_email',
                        'customer_segment',
                        'customer_country',
                        'customer_city',
                        'product_id',
                        'product_category',
                        'product_subcategory',
                        'product_name',
                        'payment_method',
                        'payment_status',
                        'sales_channel',
                        'shipping_method',
                        'currency',
                        'promo_code'
                    ]
        for col in text_columns:
            df[col] = df[col].astype('str').str.strip()
        return df
    except Exception:
        logging.exception("An error occurred during transformation")
        return None

def load_data():
    pass
