import psycopg2
import sys

try:
    conn = psycopg2.connect(
        dbname='narendra_db',
        user='postgres',
        password='root',
        host='localhost',
        port='5432'
    )
    cur = conn.cursor()
    cur.execute("SELECT tablename FROM pg_catalog.pg_tables WHERE schemaname = 'public'")
    tables = cur.fetchall()
    print(f"Tables found: {tables}")
    with open('db_tables.txt', 'w') as f:
        f.write(str(tables))
except Exception as e:
    print(f"Error: {e}")
    with open('db_error.txt', 'w') as f:
        f.write(str(e))
finally:
    if 'conn' in locals():
        conn.close()
