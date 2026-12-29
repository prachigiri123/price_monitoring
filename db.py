
import pymysql
from decimal import Decimal

# ------- Connection -------
def connect():
    return pymysql.connect(
        host="gateway01.ap-northeast-1.prod.aws.tidbcloud.com",
        user="47nsZx28FAvcUPP.root",
        password="O9m6ECck7Wr7vWdL",
        port=4000,
        database="streamlit",
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True
        )


# ------- Tables Create -------

def create_tables():
    conn=connect()
    cur=conn.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS products (
        id INT PRIMARY KEY,
        title VARCHAR(255) NOT NULL,
        category VARCHAR(100))""")

# 2. Price History Table
    cur.execute("""CREATE TABLE IF NOT EXISTS price_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    checked_at DATETIME NOT NULL,
    FOREIGN KEY (product_id) REFERENCES products(id))""")

# 3. Alerts Table
    cur.execute("""CREATE TABLE IF NOT EXISTS alerts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT NOT NULL,
    old_price DECIMAL(10,2),
    new_price DECIMAL(10,2),
    change_pct DECIMAL(6,2),
    created_at DATETIME NOT NULL,
    FOREIGN KEY (product_id) REFERENCES products(id))""")
    cur.close()
    conn.close()

def run_query(sql, params=()):
    conn = connect()
    try:
        cur = conn.cursor()
        try:
            cur.execute(sql, params)
            rows = cur.fetchall()

            for row in rows:
                for key in row:
                    if isinstance(row[key], Decimal):
                        row[key] = float(row[key])

            return rows

        finally:
            cur.close()

    finally:
        conn.close()

def delete_all_data():
    conn = connect()

    try:
        conn.begin()
        cur = conn.cursor()

        cur.execute("DELETE FROM alerts")
        cur.execute("DELETE FROM price_history")
        cur.execute("DELETE FROM products")

        conn.commit()
        print("All data deleted successfully!")

    except Exception as e:
        conn.rollback()
        print("Delete failed:", e)
        raise

    finally:
        cur.close()
        conn.close()
