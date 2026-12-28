import db as d
import pandas as pd
import pymysql
class data:

    conn = pymysql.connect(host="gateway01.ap-northeast-1.prod.aws.tidbcloud.com",
        user="47nsZx28FAvcUPP.root",
        password="O9m6ECck7Wr7vWdL",
        port=4000,
        database="streamlit",
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True
        )
    cur = conn.cursor()
d= data()

def delete_all_data():
    d.cur.execute("Delete From alerts")
    d.cur.execute("delete from price_history")
    d.cur.execute("delete from products")
    d.conn.commit()
    d.cur.close()
    d.conn.close()
    print("All Data Deleted")

def fetch():
    query =  "select * from price_history order by id desc;"
    d.cur.execute(query)
    data = d.cur.fetchall()
    # create Data Frame 
    df =  pd.DataFrame(data,columns = ["id" , "product_id" , "price" ,"Check_at"])
    return df

def avg_price():
    query = "select avg(price) from price_history"
    d.cur.execute(query)
    data = d.cur.fetchone()
    print(float(data["avg(price)"]))
    return float(data["avg(price)"])
avg_price()

def total_product():
    query =  "Select count(distinct product_id) from price_history;"
    d.cur.execute(query)
    data = d.cur.fetchone()
    print(data["count(distinct product_id)"])
    return float(data["count(distinct product_id)"])
    return float(data[0])
total_product()

def highest_price():
    query = "select max(price) from price_history"
    d.cur.execute(query)
    data = d.cur.fetchone()
    return float(data["max(price)"])

def lowest_price():
    query = "Select min(price) from price_history"
    d.cur.execute(query)
    data = d.cur.fetchone()
    return float(data["min(price)"])


def fetch_limit(limit):
    query = "Select count(*) from price_history"
    d.cur.execute(query)
    total_rows = d.cur.fetchone()[0]
    row = limit
    row_want = int((total_rows /100)*row)
    query =  f"select * from price_history limit {row_want}"
    d.cur.execute(query)
    data = d.cur.fetchall()
    df =  pd.DataFrame(data,columns = ["id" , "product_id" , "price" ,"Check_at"])
    return df

def delete_all_data():
    d.cur.execute("DELETE FROM alerts;")
    d.cur.execute("DELETE FROM price_history;")
    d.cur.execute("DELETE FROM products;")

    d.conn.commit()
    d.cur.close()

    print("All Data Deleted")


def product_tab():
    query = "select * from products"
    d.cur.execute(query)
    data = d.cur.fetchall()
    df = pd.DataFrame(data , columns = ["product_id", "title" , "category"])
    return df

def li(cat):
    query = """select pr.category , month(p.checked_at) as m , avg(price) from price_history as p inner join products as pr
    on p.product_id = pr.id group by pr.category , m;"""
    
    d.cur.execute(query)
    data =d.cur.fetchall()
    sb = pd.DataFrame(data, columns = ["Cat" , "Month" , "price"])
    sb["price"] = sb["price"].astype(float)
    d1 = sb[sb["Cat"]==f"{cat}"].sort_values("Month", ascending= True)
    return d1["Month"], d1["price"]

def data(f,f1):
    df = pd.DataFrame({"x":f , "y":f1})
    return df

def bar():
    query = """select pr.category , count(*) from price_history as p inner join products as pr
    on p.product_id = pr.id group by pr.category ;"""
    
    d.cur.execute(query)
    data =d.cur.fetchall()
    sb = pd.DataFrame(data, columns = ["Cat" , "Count" ])
    sb = sb.sort_values("Count", ascending= False)
    return sb["Cat"], sb["Count"]

def check_alert(per = 2):
    query = "select id, title from products"
    d.cur.execute(query)
    product_db = d.cur.fetchall()
    massage = []

    for product in product_db:
        pip = product[0]
        title = product[1]

        d.cur.execute("""select price from price_history where product_id = %s 
                order by checked_at desc, id desc limit 2 """ ,(pip))
        rows = d.cur.fetchall()
        print(rows)

        if len(rows)<2:
            continue


        new_price = float(rows[0][0])
        old_price = float(rows[1][0])
        percent = (new_price - old_price)/old_price *100

        if abs(percent) >= per:
            d.cur.execute("""insert into alerts (product_id , old_price , new_price , change_pct ,created_at) values(%s, %s , %s , %s , %s ) """ , (pip , old_price, new_price,round(percent,2),pd.Timestamp.now()))
        word = "Drop" if percent <0 else "rise"
        massage.append(f"{word} : {title[:35]} {old_price} --. {new_price}  ({percent:+.1f}%)")
    d.conn.commit()
    return massage

def alert_table():
    query = "select * from alerts id order by id desc"
    d.cur.execute(query)
    data = d.cur.fetchall()
    df = pd.DataFrame(data , columns = ["id","product_id", "old price", "new_price", "change_pct", "created at"]
                 )
    return df