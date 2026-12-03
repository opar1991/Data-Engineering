import psycopg2
from psycopg2 import sql

host="popar.c3e8soca03lf.eu-north-1.rds.amazonaws.com"
dbname="sales"
user="postgres"
password="Mist_2026%$"
port=5432

def get_connection():
    try:
        connection = psycopg2.connect(
            host=host,
            dbname=dbname,
            user=user,
            password=password,
            port=port,
            sslmode='require'
        )
        print("Connected to the database successfully!")
        return connection
    except Exception as e:
        print(f"Error connecting to the database: {e}")
        return None




