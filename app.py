import streamlit as st
import function as f

st.title("Price Moniter")

# create Card 
col1 ,col2 , col3  ,col4 =  st.columns(4)

col1.metric("avrage price" ,f.avg_price())
col2.metric("highest price" ,f.highest_price())
col3.metric("lowest price" , f.lowest_price())
col4.metric("total product" , f.total_product())

st.sidebar.title("Data Filter")

per = st.sidebar.slider("percent data" , 0 , 100)

tab1,tab2,tab3,tab4 = st.tabs(["price_History","products" , "alerts" , "Charts"])
with tab1:
    st.title("Price Table overview")
    if per :
        st.header(f"Total Records found :- {len(f.fetch_limit(per))}")
    else:
        st.header(f"Total Records found :- {len(f.fetch())}")


    if st.sidebar.button("Fetch Data"):
        st.dataframe(f.fetch_limit(per))
    else:
        st.dataframe(f.fetch())

if st.sidebar.button("clear All Data"):
    f.delete_all_data()

with tab2:
    st.header("Product Overview")
    st.dataframe(f.product_tab())

with tab3:
    st.header("Alert Table overview")
    st.dataframe(f.alert_table())




with tab4:
    st.header("Charts")

    cat = st.selectbox("Category" , ["electronics", "jewelery", "men's clothing", "women's clothing"])

    st.title(f"{cat} Trends over Month")
    st.line_chart(f.data(f.li(cat)[0],f.li(cat)[1]) , x= "x", y = "y", x_label= "Month" , y_label="Price")

    #st.title("Womens Clothing Trends over Month")
    #st.line_chart(f.data(f.li("women's clothing")[0],f.li("women's clothing")[1]) , x= "x", y = "y", x_label= "Month" , y_label="Price")
    
    st.title("Orders Counts By Category")
    st.bar_chart(f.data(f.bar()[0], f.bar()[1]), x= "x", y = "y" , x_label="Category" , y_label="Counts")

alert = st.sidebar.slider("alerts percent",1,100)
if st.sidebar.button("Fetch Alerts"):
    st.sidebar.title(f.check_alert(alert))

