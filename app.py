import streamlit as st
import pandas as pd
import pickle

st.title("Sabzi Price Prediction - AI Model")

filled = pd.read_csv("filled.csv", index_col=0)
filled.index = pd.to_datetime(filled.index)
filled.columns = [c.strip() for c in filled.columns]

with open("model.pkl", "rb") as f:
    models = pickle.load(f)

# صرف 2 input
veg = st.selectbox("Sabzi kaunsi hai?", ["Tomato", "Potato", "Onion", "Garlic"])
date_str = st.date_input("Kis din ki price chahiye?")

if st.button("Predict Price"):
    m = models[veg]
    prices = filled[veg].tolist()
    lag1 = float(prices[-1])
    lag2 = float(prices[-2])
    lag3 = float(prices[-3])
    last_date = filled.index.max()
    target_date = pd.to_datetime(date_str)

    if target_date <= last_date:
        if target_date in filled.index:
            st.success(f"Actual Price of {veg} on {date_str}: {round(float(filled.loc[target_date, veg]), 2)}")
            st.stop()
        else:
            st.info(f"Last available price: {round(lag1, 2)}")
            st.stop()

    # موسم تاریخ سے خود نکلے گا، آپ سے نہیں پوچھا جائے گا
    days_diff = (target_date - last_date).days
    for i in range(days_diff):
        next_date = last_date + pd.Timedelta(days=i+1)
        month = next_date.month
        # مہینے کے حساب سے موسم
        if month in [12, 1, 2]:
            temp = 15.0
            rain = 5
            weather = "Sard / Thanda"
        elif month in [3, 4, 5]:
            temp = 28.0
            rain = 2
            weather = "Garam / Khushk"
        elif month in [6, 7, 8]:
            temp = 32.0
            rain = 15
            weather = "Barsaat / Humid"
        else:
            temp = 24.0
            rain = 3
            weather = "Normal / Khushgawar"

        change1 = lag1 - lag2
        roll3 = (lag1 + lag2 + lag3) / 3
        input_data = [[lag1, lag2, lag3, change1, roll3, month, temp, rain]]
        pred = float(m.predict(input_data)[0])
        lag3 = lag2
        lag2 = lag1
        lag1 = pred

    st.info(f"Weather Forecast on {date_str}: {weather}, Temp: {temp}°C, Rain: {rain}mm")
    st.success(f"AI Forecast Price of {veg} for {date_str}: {round(pred, 2)}")

          
   

        




   
