import random
from datetime import datetime, timedelta
import requests
from db import connect

# Api Calling
API_URL = "https://fakestoreapi.com/products"

OFFLINE_SAMPLE = [
    {"id": 1, "title": "Fjallraven Backpack", "price": 109.95, "category": "men's clothing"},
    {"id": 2, "title": "T-Shirt", "price": 22.30, "category": "men's clothing"},
    {"id": 3, "title": "Jacket", "price": 55.99, "category": "men's clothing"},
    {"id": 4, "title": "Slim Fit", "price": 15.99, "category": "men's clothing"},
    {"id": 5, "title": "Bracelet", "price": 695.00, "category": "jewelery"},
    {"id": 6, "title": "Gold Ring", "price": 168.00, "category": "jewelery"},
    {"id": 7, "title": "Princess Ring", "price": 9.99, "category": "jewelery"},
    {"id": 8, "title": "Earrings", "price": 10.99, "category": "jewelery"},
    {"id": 9, "title": "Hard Drive", "price": 64.00, "category": "electronics"},
    {"id": 10, "title": "SSD 1TB", "price": 109.00, "category": "electronics"},
    {"id": 11, "title": "SSD 256GB", "price": 109.00, "category": "electronics"},
    {"id": 12, "title": "PS4 Drive", "price": 114.00, "category": "electronics"},
    {"id": 13, "title": "Monitor 21.5", "price": 599.00, "category": "electronics"},
    {"id": 14, "title": "Gaming Monitor", "price": 999.99, "category": "electronics"},
    {"id": 15, "title": "Snowboard Jacket", "price": 56.99, "category": "women's clothing"},
    {"id": 16, "title": "Leather Jacket", "price": 29.95, "category": "women's clothing"},
    {"id": 17, "title": "Windbreaker", "price": 39.99, "category": "women's clothing"},
    {"id": 18, "title": "V-Neck Top", "price": 9.85, "category": "women's clothing"},
    {"id": 19, "title": "Moisture Tee", "price": 7.95, "category": "women's clothing"},
    {"id": 20, "title": "Cotton T-Shirt", "price": 12.99, "category": "women's clothing"},
]

def fetch_products():
    try:
        r = requests.get(API_URL, timeout=15)
        r.raise_for_status()
        return r.json()

    except requests.exceptions.RequestException as e:
        print("API error:", e)
        print("Using offline sample data.")
        return OFFLINE_SAMPLE

    except ValueError as e:
        print("Invalid API response:", e)
        return OFFLINE_SAMPLE

def clean(raw):
    cleaned = []

    for p in raw:
        try:
            product = {
                "id": int(p["id"]),
                "title": str(p["title"]).strip(),
                "category": str(p.get("category", "unknown")).strip(),
                "price": round(float(p["price"]), 2)
            }

            if product["price"] < 0 or not product["title"]:
                continue

            cleaned.append(product)

        except (KeyError, TypeError, ValueError):
            continue

    return cleaned

def simulate_price_changes(products):
    updated = []

    for p in products:
        product = p.copy()
        product["price"] = round(
            product["price"] * random.uniform(0.92, 1.08), 2
        )
        updated.append(product)

    return updated

def store_prices(products):
    conn = connect()

    try:
        cur = conn.cursor()
        now = datetime.now()

        for p in products:
            cur.execute(
                "INSERT IGNORE INTO products (id, title, category) "
                "VALUES (%s, %s, %s)",
                (p["id"], p["title"], p["category"])
            )

            cur.execute(
                "INSERT INTO price_history "
                "(product_id, price, checked_at) "
                "VALUES (%s, %s, %s)",
                (p["id"], p["price"], now)
            )

        conn.commit()
        print("Prices stored successfully!")

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def backfill(products, days=14):
    conn = connect()

    try:
        cur = conn.cursor()
        random.seed(42)

        # Step 1: Ensure products exist
        for p in products:
            cur.execute(
                "INSERT IGNORE INTO products (id, title, category) "
                "VALUES (%s, %s, %s)",
                (p["id"], p["title"], p["category"])
            )

        # Step 2: Insert historical prices
        for day in range(1, days + 1):
            dt = datetime.now() - timedelta(days=day)

            for p in products:
                cur.execute(
                    "SELECT id FROM price_history "
                    "WHERE product_id = %s AND DATE(checked_at) = DATE(%s) "
                    "LIMIT 1",
                    (p["id"], dt)
                )

                if not cur.fetchone():
                    price = round(
                        p["price"] * random.uniform(0.95, 1.05), 2
                    )

                    cur.execute(
                        "INSERT INTO price_history "
                        "(product_id, price, checked_at) "
                        "VALUES (%s, %s, %s)",
                        (p["id"], price, dt)
                    )

        conn.commit()

    finally:
        conn.close()