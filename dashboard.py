import streamlit as st
import data_processing as dp
import view

# --- Konfigurasi Halaman ---
st.set_page_config(page_title="E-Commerce Dashboard", layout="wide")

# --- Load Data ---
all_df = dp.load_data()

# ==============================================================================
# SIDEBAR (Navigasi)
# ==============================================================================
with st.sidebar:
    st.header("📌 Navigasi")
    page = st.radio(
        label="Pilih Halaman:",
        options=[
            "🏠 Dashboard Overview",
            "1️⃣ Korelasi Pengiriman (Delivery)",
            "2️⃣ Peta Sebaran (Geospatial)",
            "3️⃣ Segmentasi Pelanggan (RFM)",
            "4️⃣ Tren Pesanan (Daily Orders)",
            "5️⃣ Tipe Pembayaran (Payment)",
        ],
        index=0
    )
    st.markdown("---")
    st.caption('Dicoding Project Analisis Data © 2026 (Putu Nadya Putri Astina)')

# ==============================================================================
# FILTER TANGGAL (Global)
# ==============================================================================
st.markdown("### 📅 Filter Rentang Waktu")
min_date = all_df["order_purchase_timestamp"].min()
max_date = all_df["order_purchase_timestamp"].max()

col_filter1, col_filter2 = st.columns(2)
with col_filter1:
    start_date, end_date = st.date_input(
        label='Tentukan periode analisis:',
        min_value=min_date,
        max_value=max_date,
        value=[min_date, max_date]
    )

# Filter Data Utama
main_df = all_df[(all_df["order_purchase_timestamp"] >= str(start_date)) & 
                 (all_df["order_purchase_timestamp"] <= str(end_date))]

st.markdown("---")

# ==============================================================================
# MAIN CONTENT
# ==============================================================================

if page == "🏠 Dashboard Overview":
    st.title("📊 Executive Summary")
    
    # Metrics
    daily_df = dp.create_daily_orders_df(main_df)
    rfm_df = dp.create_rfm_df(main_df)
    
    total_order = daily_df['order_count'].sum()
    total_revenue = daily_df['revenue'].sum()
    total_customer = rfm_df['customer_id'].nunique()
    avg_rating = main_df['review_score'].mean()
    top_product = main_df['product_category_name_english'].mode()[0] if not main_df.empty else "-"
    
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1: st.metric("Total Orders", value=total_order)
    with col2: st.metric("Total Revenue", value=f"R$ {total_revenue:,.0f}")
    with col3: st.metric("Active Customers", value=total_customer)
    with col4: st.metric("Avg Rating", value=f"{avg_rating:.2f}⭐")
    with col5: st.metric("Top Category", value=f"{top_product}")

    st.markdown("###")
    st.subheader("📈 Tren Performa pada Periode Terpilih")
    view.plot_daily_orders(daily_df)

elif page == "1️⃣ Korelasi Pengiriman (Delivery)":
    st.header("🚚 Analisis Lama Pengiriman vs Rating")
    view.plot_delivery_review(main_df)

elif page == "2️⃣ Peta Sebaran (Geospatial)":
    st.header("🗺️ Analisis Geografis Pelanggan")
    state_df = dp.create_by_state_df(main_df)
    view.plot_map(state_df)

elif page == "3️⃣ Segmentasi Pelanggan (RFM)":
    st.header("👥 Segmentasi Pelanggan (RFM)")
    rfm_df = dp.create_rfm_df(main_df)
    view.plot_rfm(rfm_df)

elif page == "4️⃣ Tren Pesanan (Daily Orders)":
    st.header("📈 Detail Tren Pertumbuhan Pesanan")
    
    # Pilihan Frekuensi
    col_freq, _ = st.columns([1, 3])
    with col_freq:
        freq_choice = st.radio(
            "Pilih Frekuensi Waktu:",
            ["Harian (Daily)", "Mingguan (Weekly)", "Bulanan (Monthly)"]
        )
    
    # Logic Frekuensi
    rule_map = {"Harian (Daily)": 'D', "Mingguan (Weekly)": 'W', "Bulanan (Monthly)": 'M'}
    rule = rule_map[freq_choice]
    
    trend_df = dp.create_trend_df(main_df, frequency=rule)
    view.plot_daily_orders(trend_df)

elif page == "5️⃣ Tipe Pembayaran (Payment)":
    st.header("💳 Analisis Tipe Pembayaran")
    view.plot_payment_type(main_df)