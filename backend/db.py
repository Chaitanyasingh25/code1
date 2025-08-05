# db.py
import os
from dotenv import load_dotenv
import pymysql
from pymysql.cursors import DictCursor

load_dotenv()

print("ENV USER:", os.getenv("MYSQL_USER"))
print("ENV PASS:", os.getenv("MYSQL_PASSWORD"))

def get_db_connection():
    return pymysql.connect(
        host=os.getenv("MYSQL_HOST"),
        user=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD"),
        database=os.getenv("MYSQL_DB"),
        cursorclass=DictCursor  # ✅ This is the correct way for pymysql
    )

print("✅ Connection successful!")

