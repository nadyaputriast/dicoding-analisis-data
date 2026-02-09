import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st
import folium
from streamlit_folium import st_folium
from babel.numbers import format_currency

# Set Style Global
sns.set(style='darkgrid')

# ==============================================================================
# 1. TREN PESANAN (Line Chart)
# ==============================================================================
def plot_daily_orders(daily_orders_df):
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Total Orders", value=daily_orders_df.order_count.sum())
    with col2:
        st.metric("Total Revenue", value=format_currency(daily_orders_df.revenue.sum(), "BRL", locale='pt_BR'))

    fig, ax = plt.subplots(figsize=(16, 8))
    ax.plot(
        daily_orders_df["order_purchase_timestamp"], 
        daily_orders_df["order_count"], 
        marker='o', 
        linewidth=2, 
        color="#90CAF9"
    )
    ax.set_title("Orders Trend", fontsize=20)
    ax.tick_params(axis='y', labelsize=20)
    ax.tick_params(axis='x', labelsize=15)
    st.pyplot(fig)
    
    # Insight Dinamis
    if not daily_orders_df.empty:
        max_idx = daily_orders_df["order_count"].idxmax()
        max_date = daily_orders_df.loc[max_idx, "order_purchase_timestamp"]
        max_val = daily_orders_df.loc[max_idx, "order_count"]
        
        with st.expander("See Insight (Dynamic)"):
            st.write(f"Puncak pesanan tertinggi dalam periode ini terjadi pada tanggal **{max_date.strftime('%d %B %Y')}** dengan total **{max_val}** pesanan.")

# ==============================================================================
# 2. RFM ANALYSIS (Bar Charts)
# ==============================================================================
def plot_rfm(rfm_df):
    st.subheader("Best Customer Based on RFM Parameters")
    
    col1, col2, col3 = st.columns(3)
    avg_recency = rfm_df.recency.mean()
    avg_frequency = rfm_df.frequency.mean()
    avg_monetary = rfm_df.monetary.mean()

    with col1: st.metric("Avg Recency (days)", value=round(avg_recency, 1))
    with col2: st.metric("Avg Frequency", value=round(avg_frequency, 2))
    with col3: st.metric("Avg Monetary", value=format_currency(avg_monetary, "BRL", locale='pt_BR'))

    fig, ax = plt.subplots(nrows=1, ncols=3, figsize=(35, 15))
    colors = ["#90CAF9"] * 5

    sns.barplot(y="recency", x="customer_id", data=rfm_df.sort_values(by="recency", ascending=True).head(5), palette=colors, ax=ax[0])
    ax[0].set_title("By Recency (Days)", fontsize=50)
    
    sns.barplot(y="frequency", x="customer_id", data=rfm_df.sort_values(by="frequency", ascending=False).head(5), palette=colors, ax=ax[1])
    ax[1].set_title("By Frequency", fontsize=50)
    
    sns.barplot(y="monetary", x="customer_id", data=rfm_df.sort_values(by="monetary", ascending=False).head(5), palette=colors, ax=ax[2])
    ax[2].set_title("By Monetary", fontsize=50)

    for a in ax:
        a.tick_params(axis='x', rotation=90, labelsize=30)
        a.set_ylabel(None)
        
    st.pyplot(fig)

# ==============================================================================
# 3. PETA GEOGRAFIS (Folium Map)
# ==============================================================================
def plot_map(state_data):
    st.subheader("Geospatial Analysis: Customer Distribution")
    
    # Bagi layar jadi 2 kolom
    col1, col2 = st.columns([2, 1]) # Kolom kiri (Peta) lebih lebar dikit
    
    # ==========================
    # BAGIAN 1: PETA (Di Kiri)
    # ==========================
    with col1:
        # Koordinat Hardcoded Brazil
        coords = {
            'AC': [-8.77, -70.55], 'AL': [-9.62, -36.82], 'AM': [-3.65, -64.75], 'AP': [1.41, -51.77],
            'BA': [-12.96, -38.51], 'CE': [-3.71, -38.54], 'DF': [-15.83, -47.86], 'ES': [-19.19, -40.34],
            'GO': [-16.64, -49.31], 'MA': [-2.55, -44.30], 'MG': [-18.10, -44.38], 'MS': [-20.51, -54.54],
            'MT': [-12.64, -55.42], 'PA': [-5.53, -52.29], 'PB': [-7.06, -35.55], 'PE': [-8.28, -35.07],
            'PI': [-8.28, -43.68], 'PR': [-24.89, -51.55], 'RJ': [-22.84, -43.15], 'RN': [-5.22, -36.52],
            'RO': [-11.22, -62.80], 'RR': [1.89, -61.22], 'RS': [-30.01, -51.22], 'SC': [-27.33, -49.44],
            'SE': [-10.90, -37.07], 'SP': [-23.55, -46.64], 'TO': [-10.25, -48.25]
        }

        # Tambah lat/lon ke data
        state_data['lat'] = state_data['state'].map(lambda x: coords.get(x, [0,0])[0])
        state_data['lon'] = state_data['state'].map(lambda x: coords.get(x, [0,0])[1])

        # Buat Map dasar
        m = folium.Map(location=[-14.2350, -51.9253], zoom_start=4)

        # Loop markers
        for i in range(0, len(state_data)):
            folium.CircleMarker(
                location=[state_data.iloc[i]['lat'], state_data.iloc[i]['lon']],
                radius=state_data.iloc[i]['count'] / 2000, # Atur ukuran lingkaran
                color='#1E88E5', # Warna biru tua biar kontras
                fill=True,
                fill_color='#1E88E5',
                fill_opacity=0.6,
                popup=f"{state_data.iloc[i]['state']}: {state_data.iloc[i]['count']}",
                tooltip=f"{state_data.iloc[i]['state']}"
            ).add_to(m)
        
        # Tampilkan Map
        st_folium(m, width=500, height=500)

    # ==========================
    # BAGIAN 2: TOP 10 (Di Kanan)
    # ==========================
    with col2:
        st.markdown("#### Top 10 States")
        
        # Ambil Top 10 Data
        top_10 = state_data.sort_values(by="count", ascending=False).head(10)
        
        # Buat Bar Chart Horizontal
        fig, ax = plt.subplots(figsize=(6, 8))
        
        # Warna: Juara 1 Biru Tua, sisanya Biru Muda
        colors = ["#1E88E5" if x == top_10['count'].max() else "#90CAF9" for x in top_10['count']]
        
        sns.barplot(
            x="count", 
            y="state", 
            data=top_10, 
            palette=colors,
            ax=ax
        )
        
        # Rapikan visual
        ax.set_ylabel(None)
        ax.set_xlabel("Number of Customers")
        sns.despine(left=True, bottom=True) # Hilangkan garis pinggir
        
        # Tampilkan angka di sebelah bar
        for i, v in enumerate(top_10['count']):
            ax.text(v + 100, i, str(v), color='black', va='center', fontsize=10)

        st.pyplot(fig)

    # ==========================
    # BAGIAN 3: INSIGHT
    # ==========================
    if not state_data.empty:
        top_state = state_data.sort_values(by="count", ascending=False).iloc[0]
        other_state = state_data.sort_values(by="count", ascending=False).iloc[1]
        gap = top_state['count'] - other_state['count']
        
        with st.expander("See Insight (Dynamic)"):
            st.write(f"1. **Dominasi Wilayah:** Negara bagian **{top_state['state']}** memiliki pelanggan terbanyak ({top_state['count']} pelanggan).")
            st.write(f"2. **Gap Besar:** Ada selisih **{gap}** pelanggan antara juara 1 ({top_state['state']}) dan juara 2 ({other_state['state']}). Ini menunjukkan ketimpangan distribusi yang besar (terpusat).")

# ==============================================================================
# 4. DELIVERY VS REVIEW (Bar Chart)
# ==============================================================================
def plot_delivery_review(df):
    st.subheader("Correlation: Delivery Time vs Review Score")
    
    avg_delivery = df.groupby("review_score")["delivery_time"].mean().reset_index()
    
    fig, ax = plt.subplots(figsize=(12, 6))
    sns.barplot(x="review_score", y="delivery_time", data=avg_delivery, palette="coolwarm", ax=ax)
    
    plt.xlabel("Review Score (Bintang)")
    plt.ylabel("Rata-rata Waktu Pengiriman (Hari)")
    plt.title("Rata-rata Lama Pengiriman berdasarkan Rating")
    
    # Anotasi Angka
    for p in ax.patches:
        ax.annotate(f'{p.get_height():.1f} Hari', 
                    (p.get_x() + p.get_width() / 2., p.get_height()), 
                    ha = 'center', va = 'center', 
                    xytext = (0, 10), textcoords = 'offset points')
                    
    st.pyplot(fig)
    
    if not df.empty:
        score_1 = avg_delivery[avg_delivery['review_score'] == 1]['delivery_time'].values[0]
        score_5 = avg_delivery[avg_delivery['review_score'] == 5]['delivery_time'].values[0]
        with st.expander("See Insight (Dynamic)"):
            st.write(f"- Rating 1 (Buruk) rata-rata barang sampai dalam **{score_1:.1f} hari**.")
            st.write(f"- Rating 5 (Sempurna) rata-rata barang sampai dalam **{score_5:.1f} hari**.")
            st.write("Kesimpulan: Keterlambatan pengiriman berkorelasi kuat dengan kepuasan pelanggan.")

# ==============================================================================
# 5. PAYMENT TYPE (Bar Chart)
# ==============================================================================
def plot_payment_type(df):
    st.subheader("Payment Method Analysis")
    
    # 1. Siapkan Data (Fokus ke Total Revenue biar kelihatan bedanya)
    sum_order_items_df = df.groupby("payment_type").payment_value.sum().sort_values(ascending=False).reset_index()
    
    # 2. Buat Canvas
    fig, ax = plt.subplots(figsize=(10, 6)) # Ukuran compact
    
    # 3. Plot Horizontal Bar (Lebih enak dibaca)
    # Gunakan satu warna dominan, highlight yang paling tinggi
    colors = ["#90CAF9" if val < sum_order_items_df["payment_value"].max() else "#1E88E5" for val in sum_order_items_df["payment_value"]]
    
    sns.barplot(
        x="payment_value", 
        y="payment_type", 
        data=sum_order_items_df, 
        palette=colors, # Highlight juara 1 dengan warna lebih tua
        ax=ax
    )
    
    # 4. Styling Minimalis (Data-Ink Ratio)
    ax.set_title("Total Revenue by Payment Type", loc="center", fontsize=18, pad=20)
    ax.set_xlabel("Total Revenue (R$)", fontsize=12)
    ax.set_ylabel(None) # Hilangkan label Y karena sudah jelas dari teks kategori
    
    # Hilangkan border atas dan kanan biar bersih
    sns.despine() 
    
    # 5. Tambahkan Label Angka (Jutaan) di samping bar
    for i in range(len(sum_order_items_df)):
        val = sum_order_items_df.iloc[i]['payment_value']
        # Format angka jadi Juta (M) biar ringkas
        formatted_val = f"R$ {val/1_000_000:.1f}M" 
        
        ax.text(
            val + 50000, # Posisi X (sedikit di kanan bar)
            i,           # Posisi Y
            formatted_val, 
            va='center', 
            fontsize=12, 
            color='#333333',
            weight='bold' # Tebalkan biar terbaca
        )

    st.pyplot(fig)
    
    # Insight
    top_method = sum_order_items_df.iloc[0]['payment_type']
    with st.expander("See Insight (Dynamic)"):
        st.write(f"Metode pembayaran **{top_method}** adalah penyumbang pendapatan terbesar bagi perusahaan. Grafik di atas menunjukkan dominasi total nilai transaksi dibandingkan metode lainnya.")