import random
from datetime import datetime, timedelta
import pandas as pd
import requests
import db as d

# Api Calling
Api = "https://fakestoreapi.com/products"
response = requests.get(Api)
data = response.json()


# Data Frame Createw
df = pd.DataFrame(data)
df

# Data   cleaning Start :---

# clean column rate.
#create columns rate and count :- 
df["rate"] = None
df["count"] = None

for i in df["rating"].index:
    df["rate"][i]=df["rating"][i]["rate"]

for i in df["rating"].index:
    df["count"][i]=df["rating"][i]["count"]

# Drop Column rating
df.drop("rating" , axis = 1  , inplace = True)

# strip the column title
df["title"] = df["title"].str.strip()

df["category"].unique()

# create Column check_at
df["check_at"] = None

# insert Date and Time into Check_at column
import random
from datetime import datetime, timedelta

start_date = pd.to_datetime(datetime(2026, 1, 12))
end_date = pd.to_datetime(pd.Timestamp.now().date())
for i in range(len(df)):
    
    random_seconds = random.randint(
        0, int((end_date - start_date).total_seconds())
    )
    
    random_date = start_date + timedelta(seconds=random_seconds)
    
    df["check_at"][i] = random_date


# Correct Data Type to DataTime

df["check_at"] = pd.to_datetime(df["check_at"])



# insert Data into product table :----

for i in range(len(df)):

    query = """
    INSERT INTO products (id, title, category)
    VALUES (%s, %s, %s)
    """

    values = (
        int(df["id"][i]),
        df["title"][i],
        df["category"][i]
    )

    d.cur.execute(query, values)

d.conn.commit()

print("Data inserted successfully!")

# insert Data Into price_history Table

for i in range(len(df)):

    query = """
    INSERT INTO price_history (product_id, price ,checked_at)
    VALUES (%s, %s ,%s)
    """

    values = (
        int(df["id"][i]),
        int(df["price"][i]),
        df["check_at"][i]
    )

    d.cur.execute(query, values)

d.conn.commit()

print("Data inserted successfully!")


# Upload More Date in Table Price_history



start_date = pd.to_datetime(datetime(2024, 1, 1))
end_date = pd.to_datetime(datetime(2024, 12, 31))
for i in range(len(df)):
    
    random_seconds = random.randint(
        0, int((end_date - start_date).total_seconds())
    )
    random_id = random.randint(1, 20)
    random_price = random.randint(int(min(df["price"])) , int(max(df["price"])))
    
    random_date = start_date + timedelta(seconds=random_seconds)

    query = """
    INSERT INTO price_history (product_id, price ,checked_at)
    VALUES (%s, %s ,%s)
    """
    value = (random_id  , random_price  , random_date)
    d.cur.execute(query , value)
d.conn.commit()
print("Data Upload Successfully")
