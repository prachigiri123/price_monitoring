
import pymysql

# ------- Connection -------
conn = pymysql.connect(host="gateway01.ap-northeast-1.prod.aws.tidbcloud.com",
        user="47nsZx28FAvcUPP.root",
        password="O9m6ECck7Wr7vWdL",
        port=4000,
        database="streamlit",
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True
        )
cur = conn.cursor()

# ------- Tables Create -------

# 1. Products Table
cur.execute("""
CREATE TABLE IF NOT EXISTS products (
    id INT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    category VARCHAR(100)
)
""")

# 2. Price History Table
cur.execute("""
CREATE TABLE IF NOT EXISTS price_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    checked_at DATETIME NOT NULL,
    FOREIGN KEY (product_id) REFERENCES products(id)
)
""")

# 3. Alerts Table
cur.execute("""
CREATE TABLE IF NOT EXISTS alerts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT NOT NULL,
    old_price DECIMAL(10,2),
    new_price DECIMAL(10,2),
    change_pct DECIMAL(6,2),
    created_at DATETIME NOT NULL,
    FOREIGN KEY (product_id) REFERENCES products(id)
)
""")

conn.commit()

print("Tables Created Successfully!")

