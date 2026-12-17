import streamlit as st
import pandas as pd
import pickle

st.title("Sabzi Price Prediction")

filled = pd.read_csv("filled.csv")
filled.columns = [c.strip().lower() for c in filled.columns]

date_col = [c for c in filled.columns if "date" in c][0]
price_col = [c for c in filled.columns if "price" in c][0]
temp_col = [c for c in filled.columns if "temp" in c][0]
rain_col = [c for c in filled.columns if "rain" in c][0]

with open("model.pkl", "rb") as f:
    m = pickle.load(f)

veg = st.selectbox("Which vegetable do you want?", ["Tomato", "Potato", "Onion", "Garlic"])
date_str = st.date_input("Which date price do you want?")

if st.button("Predict Price"):
    filled[date_col] = pd.to_datetime(filled[date_col])
    target_date = pd.to_datetime(date_str)
    last_date = filled[date_col].max()
    last_row = filled.iloc[-1]
    temp = float(last_row[temp_col])
    rain = int(last_row[rain_col])
    last_prices = filled.tail(3)[price_col].tolist()
    lag1 = float(last_prices[2])
    lag2 = float(last_prices[1])
    lag3 = float(last_prices[0])

    if target_date <= last_date:
        match = filled[filled[date_col] == target_date]
        if len(match) > 0:
            st.success(f"Actual Price on {date_str}: {round(float(match.iloc[0][price_col]), 2)}")
            st.stop()

    days_diff = (target_date - last_date).days
    for i in range(days_diff):
        month = (last_date + pd.Timedelta(days=i+1)).month
        change1 = lag1 - lag2
        roll3 = (lag1 + lag2 + lag3) / 3
        input_data = pd.DataFrame([{
            'lag1': lag1, 'lag2': lag2, 'lag3': lag3,
            'change1': change1, 'roll3': roll3,
            'month': month, 'temp': temp, 'rain': rain
        }])
        pred = float(m.predict(input_data)[0])
        lag3 = lag2
        lag2 = lag1
        lag1 = pred
    st.success(f"Forecast Price for {date_str}: {round(pred, 2)}")
