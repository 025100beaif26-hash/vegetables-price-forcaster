import streamlit as st
import pandas as pd
import pickle
from datetime import datetime

st.title("Sabzi Price Prediction")

filled = pd.read_csv("filled.csv", index_col=0)
filled.index = pd.to_datetime(filled.index)
filled.columns = [c.strip() for c in filled.columns]

with open("model.pkl", "rb") as f:
    m = pickle.load(f)

veg = st.selectbox("Which vegetable do you want?", ["Tomato", "Potato", "Onion", "Garlic"])
date_str = st.date_input("Which date price do you want?")

if st.button("Predict Price"):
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
    days_diff = (target_date - last_date).days
    temp = 25.0
    rain = 0
    for i in range(days_diff):
        month = (last_date + pd.Timedelta(days=i+1)).month
        change1 = lag1 - lag2
        roll3 = (lag1 + lag2 + lag3) / 3
        input_data = pd.DataFrame([{
            'lag1': lag1, 'lag2': lag2, 'lag3': lag3,
            'change1': change1, 'roll3': roll3,
            'month': month, 'temp': temp, 'rain': rain
        }])
        pred = float(m.predict(input_data.values)[0])
        lag3 = lag2
        lag2 = lag1
        lag1 = pred
    st.success(f"Forecast Price of {veg} for {date_str}: {round(pred, 2)}")


         
        




   
