
import os
import csv
import boto3
import io
from datetime import datetime
from urllib.parse import unquote_plus

# Initialize S3 client
s3 = boto3.client("s3")

BUCKET_NAME = os.environ["BUCKET_NAME"]
OUTPUT_PREFIX = os.environ["OUTPUT_PREFIX"]


# Lambda entry point
def lambda_handler(event, context):

    # Get uploaded file details
    record = event["Records"][0]

    bucket = record["s3"]["bucket"]["name"]
    key = unquote_plus(record["s3"]["object"]["key"])

    print(f"Received File: s3://{bucket}/{key}")

    # Process only files in the raw folder
    if not key.startswith("raw/"):
        print("File not in raw folder. Skipping...")

        return {
            "statusCode": 400,
            "body": "File not in raw folder, skipping..."
        }

    # Download CSV file from S3
    obj = s3.get_object(Bucket=bucket, Key=key)

    body = obj["Body"].read().decode("utf-8")

    input_stream = io.StringIO(body)

    reader = csv.DictReader(input_stream)

    processed_rows = []

    # Transform CSV records
    for row in reader:

        try:
            order_date_str = row.get("order_date")

            if order_date_str:
                dt = datetime.strptime(order_date_str, "%Y-%m-%d")
                row["order_date"] = dt.strftime("%Y-%m-%d")
                row["order_year"] = dt.year
                row["order_month"] = dt.month
                row["order_day"] = dt.day

            else:
                row["order_date"] = ""
                row["order_year"] = ""
                row["order_month"] = ""
                row["order_day"] = ""

            processed_rows.append(row)

        except Exception as e:
            print(f"Error processing row: {e}")
            continue

    # Check if records were processed
    if not processed_rows:

        print("No data to process")

        return {
            "statusCode": 400,
            "body": "No data to process"
        }

    # Create output CSV
    output_stream = io.StringIO()

    fieldnames = list(processed_rows[0].keys())

    writer = csv.DictWriter(
        output_stream,
        fieldnames=fieldnames
    )

    writer.writeheader()
    writer.writerows(processed_rows)

    # Generate output S3 key
    output_key = key.replace(
        "raw/",
        OUTPUT_PREFIX.rstrip("/") + "/",
        1
    )

    output_body = output_stream.getvalue()

    # Upload processed CSV to S3
    s3.put_object(
        Bucket=BUCKET_NAME,
        Key=output_key,
        Body=output_body.encode("utf-8"),
        ContentType="text/csv"
    )

    print(
        f"Processed file saved to: "
        f"s3://{BUCKET_NAME}/{output_key}"
    )

    return {
        "statusCode": 200,
        "body": f"Processed file saved to: s3://{BUCKET_NAME}/{output_key}"
    }
