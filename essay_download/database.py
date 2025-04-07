import pymysql
import json
import os
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "yourpassword")
DB_NAME = os.getenv("DB_NAME", "yourdb")

def get_db_connection():
    return pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME
    )

def insert_paper_to_db(title: str, content: str, vector):
    conn = get_db_connection()
    cursor = conn.cursor()

    sql = "INSERT INTO essays (title, content, vector) VALUES (%s, %s, %s)"
    cursor.execute(sql, (title, content, json.dumps(vector)))

    conn.commit()
    conn.close()
    print("论文已存入数据库")
