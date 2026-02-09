import pandas as pd
import streamlit as st

@st.cache_data
def load_data():
    """Memuat data dari CSV."""
    # Pastikan file all_data.csv ada di folder yang sama
    all_df = pd.read_csv("all_data.csv")
    
    # Ubah ke datetime
    datetime_columns = ["order_purchase_timestamp", "order_delivered_customer_date", "order_estimated_delivery_date"]
    for column in datetime_columns:
        all_df[column] = pd.to_datetime(all_df[column])
    
    return all_df

def create_daily_orders_df(df):
    """Menyiapkan data tren pesanan harian (Default)."""
    daily_orders_df = df.resample(rule='D', on='order_purchase_timestamp').agg({
        "order_id": "nunique",
        "price": "sum"
    }).reset_index()
    daily_orders_df.rename(columns={"order_id": "order_count", "price": "revenue"}, inplace=True)
    return daily_orders_df

def create_trend_df(df, frequency='D'):
    """
    Menyiapkan data tren pesanan berdasarkan frekuensi pilihan User.
    frequency: 'D' (Harian), 'W' (Mingguan), 'M' (Bulanan)
    """
    trend_df = df.resample(rule=frequency, on='order_purchase_timestamp').agg({
        "order_id": "nunique",
        "price": "sum"
    }).reset_index()
    trend_df.rename(columns={"order_id": "order_count", "price": "revenue"}, inplace=True)
    return trend_df

def create_rfm_df(df):
    """Menyiapkan data RFM."""
    rfm_df = df.groupby(by="customer_unique_id", as_index=False).agg({
        "order_purchase_timestamp": "max",
        "order_id": "nunique",
        "price": "sum"
    })
    rfm_df.columns = ["customer_id", "max_order_timestamp", "frequency", "monetary"]
    
    rfm_df["max_order_timestamp"] = rfm_df["max_order_timestamp"].dt.date
    recent_date = df["order_purchase_timestamp"].dt.date.max()
    rfm_df["recency"] = rfm_df["max_order_timestamp"].apply(lambda x: (recent_date - x).days)
    return rfm_df

def create_by_state_df(df):
    """Menyiapkan data sebaran pelanggan per negara bagian."""
    state_data = df.groupby("customer_state")["customer_id"].nunique().reset_index()
    state_data.columns = ["state", "count"]
    return state_data