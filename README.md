# Proyek Analisis Data: E-Commerce Public Dataset ✨
Dashboard ini dibuat untuk menganalisis data E-Commerce Public Dataset (Brazilian E-Commerce). Dashboard ini mencakup berbagai metrik bisnis penting seperti tren pesanan, kinerja pengiriman, demografi pelanggan, dan analisis RFM.

## Link Dashboard
Silakan kunjungi dashboard yang telah di-*deploy* di sini:
**[Klik di sini untuk melihat *Dashboard*](https://nadya-ecommerce-dashboard.streamlit.app/)**

## Struktur File
```text
submission
├── dashboard
│   ├── dashboard.py							# File utama untuk menjalankan dashboard Streamlit
│   ├── main_data.csv							# Data bersih (cleaned) yang digunakan dashboard
│   └── requirements.txt						# Daftar library Python yang dibutuhkan
├── data										# Folder berisi data mentah (raw data)
│   ├── customers_dataset.csv
│   ├── geolocation_dataset.csv
│   ├── order_items_dataset.csv
│   ├── order_payments_dataset.csv
│   ├── order_reviews_dataset.csv
│   ├── orders_dataset.csv
│   ├── product_category_name_translation.csv
│   ├── products_dataset.csv
│   └── sellers_dataset.csv
├── notebook.ipynb								# File Notebook proses analisis data lengkap
├── README.md									# Panduan menjalankan proyek ini
└── url.txt										# Tautan ke dashboard Streamlit
```

## Setup Environment - Anaconda
```
conda create --name main-ds python=3.9 
conda activate main-ds 
pip install -r requirements.txt
```

## Setup Environment - Shell/Terminal
```
mkdir dashboard 
cd dashboard 
pip install -r requirements.txt
```

## Run Streamlit App
```
streamlit run dashboard.py
```