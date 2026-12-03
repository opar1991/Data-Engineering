
import snowflake.connector

conn = snowflake.connector.connect(
    account="HTAUYSQ-LWC63332",
    user="POPAR",
    password="Com/005/121991",
    role="ACCOUNTADMIN",
    warehouse="RETAIL_WH",
    database="RETAIL_DB",
    schema="PUBLIC"
)

cur = conn.cursor()

try:
    print("Connection established successfully!")

    # Check connection details
    cur.execute("""
        SELECT CURRENT_USER(), CURRENT_ROLE(),
               CURRENT_DATABASE(), CURRENT_SCHEMA()
    """)

    result = cur.fetchone()

    print(
        f"User: {result[0]}, "
        f"Role: {result[1]}, "
        f"Database: {result[2]}, "
        f"Schema: {result[3]}"
    )

    # Create table
    create_table_query = """
    CREATE TABLE IF NOT EXISTS RETAIL_SALES_CLEANED (
        ORDER_ID VARCHAR(50),
        ORDER_DATE DATE,
        CUSTOMER_ID VARCHAR(50),
        CUSTOMER_REGION VARCHAR(100),
        PRODUCT_NAME VARCHAR(255),
        CATEGORY VARCHAR(100),
        QUANTITY NUMBER(10,2),
        UNIT_PRICE NUMBER(12,2),
        DISCOUNT NUMBER(5,2),
        PAYMENT_METHOD VARCHAR(50),
        TOTAL_REVENUE NUMBER(14,2),
        YEAR NUMBER(4,0),
        MONTH NUMBER(2,0),
        DAY NUMBER(2,0)
    )
    """

    cur.execute(create_table_query)
    print("Table RETAIL_SALES_CLEANED is ready!")

    # Upload CSV to Snowflake user stage
    file_path = "C:/Users/user/Downloads/retail_sales_cleaned (2).csv"

    upload_query = (
        f"PUT 'file://{file_path}' @~ AUTO_COMPRESS=TRUE"
    )

    cur.execute(upload_query)

    upload_results = cur.fetchall()

    for row in upload_results:
        print("Upload result:", row)

    # Load CSV data into the table
    copy_query = """
    COPY INTO RETAIL_SALES_CLEANED
    FROM @~
    FILE_FORMAT = (
        TYPE = CSV
        SKIP_HEADER = 1
        FIELD_OPTIONALLY_ENCLOSED_BY = '"'
    )
    ON_ERROR = 'ABORT_STATEMENT'
    """

    cur.execute(copy_query)

    for row in cur.fetchall():
        print("Load result:", row)

    # Verify records loaded
    cur.execute("SELECT COUNT(*) FROM RETAIL_SALES_CLEANED")

    count = cur.fetchone()[0]

    print(f"Total records in table: {count}")

finally:
    cur.close()
    conn.close()




