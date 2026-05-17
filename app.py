import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from saw_engine import normalize_matrix, calculate_saw_score, generate_trading_plan, run_backtest
import os

# --- Page Configuration ---
st.set_page_config(
    page_title="SAW Swing Trading Optimizer",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Custom CSS for Styling ---
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        color: #1E88E5;
        font-weight: 700;
        text-align: center;
        margin-bottom: 0px;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #424242;
        text-align: center;
        margin-bottom: 30px;
    }
    .metric-card {
        background-color: #f0f2f6;
        border-radius: 10px;
        padding: 15px;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .metric-value {
        font-size: 2rem;
        font-weight: bold;
        color: #0D47A1;
    }
    .metric-label {
        font-size: 1rem;
        color: #546E7A;
    }
    </style>
""", unsafe_allow_html=True)

st.markdown('<p class="main-header">Optimasi Portofolio Swing Trading</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">SPK Pemilihan Emiten Menggunakan Metode SAW pada BEI</p>', unsafe_allow_html=True)

# --- Sidebar: Input Data & Bobot ---
st.sidebar.header("⚙️ Control Center")

uploaded_file = st.sidebar.file_uploader("Unggah Data Saham (CSV)", type=["csv"])

st.sidebar.subheader("Penyesuaian Bobot Kriteria (W)")
st.sidebar.caption("Total bobot idealnya adalah 100% atau 1.0, namun SAW secara dinamis akan menormalkannya.")

w_rsi = st.sidebar.slider("C1: RSI (Benefit)", min_value=0.0, max_value=1.0, value=0.25, step=0.05)
w_atr = st.sidebar.slider("C2: Volatilitas/ATR (Benefit)", min_value=0.0, max_value=1.0, value=0.20, step=0.05)
w_vol = st.sidebar.slider("C3: Volume % Change (Benefit)", min_value=0.0, max_value=1.0, value=0.20, step=0.05)
w_pbv = st.sidebar.slider("C4: PBV (Cost)", min_value=0.0, max_value=1.0, value=0.15, step=0.05)
w_npm = st.sidebar.slider("C5: Net Profit Margin (Benefit)", min_value=0.0, max_value=1.0, value=0.20, step=0.05)

weights = [w_rsi, w_atr, w_vol, w_pbv, w_npm]

# --- Main Application Logic ---

# Check if data exists locally if not uploaded
data_path = 'saham_data.csv'

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
elif os.path.exists(data_path):
    df = pd.read_csv(data_path)
else:
    st.warning("Silakan unggah file saham_data.csv atau jalankan script generate_data.py terlebih dahulu.")
    st.stop()

# Ensure required columns exist
criteria_cols = ['RSI', 'ATR', 'Vol_Change', 'PBV', 'NPM']
criteria_types = ['benefit', 'benefit', 'benefit', 'cost', 'benefit']

if not all(col in df.columns for col in criteria_cols):
    st.error(f"Dataset harus memiliki kolom kriteria: {', '.join(criteria_cols)}")
    st.stop()

# Process Data
df_criteria = df[criteria_cols]
df_normalized = normalize_matrix(df_criteria, criteria_types)
scores = calculate_saw_score(df_normalized, weights)

df_result = df.copy()
df_result['Skor_V'] = scores
df_result = df_result.sort_values(by='Skor_V', ascending=False).reset_index(drop=True)

df_final = generate_trading_plan(df_result)

# --- Tabs for Output ---
tab1, tab2, tab3 = st.tabs(["📊 Data Preview", "🏆 Analysis & Trading Plan", "📈 Trading View & Backtest"])

with tab1:
    st.subheader("Data Mentah Emiten")
    st.dataframe(df, use_container_width=True)
    st.markdown("**Penjelasan:**")
    st.markdown("- **RSI (14 Days)**: Indikator momentum (Benefit). Area oversold (30-50) ideal untuk swing.")
    st.markdown("- **ATR**: Rata-rata volatilitas harga (Benefit). Semakin besar, potensi profit swing makin lebar.")
    st.markdown("- **Vol_Change**: Perubahan persentase volume perdagangan (Benefit).")
    st.markdown("- **PBV**: Valuasi harga terhadap nilai buku (Cost). Semakin rendah, semakin murah/aman.")
    st.markdown("- **NPM**: Net Profit Margin (Benefit). Persentase margin laba perusahaan.")

with tab2:
    st.subheader("Matriks Hasil Normalisasi")
    st.dataframe(df_normalized.head(), use_container_width=True)
    
    st.subheader("Professional Trading Plan (Top Recommendations)")
    
    # Menampilkan Top 3 dengan gaya khusus
    top_3 = df_final.head(3)
    cols = st.columns(3)
    
    for i, (index, row) in enumerate(top_3.iterrows()):
        with cols[i]:
            st.markdown(f'<div class="metric-card">', unsafe_allow_html=True)
            st.markdown(f"### #{i+1} {row['Nama_Emiten']}")
            st.markdown(f"<p class='metric-value'>Skor: {row['Skor_V']:.4f}</p>", unsafe_allow_html=True)
            st.markdown(f"**Aksi:** 🟢 {row['Rekomendasi']}")
            st.markdown(f"**Entry:** Rp {row['Price_Close']:,}")
            st.markdown(f"**TP:** Rp {row['Target_Profit']:,}")
            st.markdown(f"**SL:** Rp {row['Stop_Loss']:,}")
            st.markdown(f"**RRR:** {row['Risk_Reward_Ratio']}")
            st.markdown('</div>', unsafe_allow_html=True)
            st.write("")

    st.subheader("Peringkat Lengkap")
    cols_to_show = ['Nama_Emiten', 'Skor_V', 'Rekomendasi', 'Price_Close', 'Target_Profit', 'Stop_Loss']
    st.dataframe(df_final[cols_to_show].style.background_gradient(subset=['Skor_V'], cmap='Blues'), use_container_width=True)

with tab3:
    st.subheader("Simulasi Trading View (3 Minggu Terakhir)")
    
    top_emiten = df_final.iloc[0]['Nama_Emiten']
    entry_price = df_final.iloc[0]['Price_Close']
    target_price = df_final.iloc[0]['Target_Profit']
    stop_price = df_final.iloc[0]['Stop_Loss']
    
    # Generate dummy time series data for the plot (simulate 15 trading days)
    np.random.seed(int(df_final.iloc[0]['Price_Close'])) # pseudo-random based on price
    days = list(range(1, 16))
    
    # Create price path ending at current entry price
    start_sim_price = entry_price * 0.9 # started 10% lower
    price_path = np.linspace(start_sim_price, entry_price, 15) + np.random.normal(0, entry_price*0.01, 15)
    
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(days, price_path, marker='o', linestyle='-', color='b', label='Harga Historis')
    ax.axhline(y=entry_price, color='gray', linestyle='--', label=f'Entry (Rp {entry_price:,})')
    ax.axhline(y=target_price, color='g', linestyle='-', label=f'Target Profit (Rp {target_price:,})')
    ax.axhline(y=stop_price, color='r', linestyle='-', label=f'Stop Loss (Rp {stop_price:,})')
    
    ax.set_title(f"Pergerakan Harga: {top_emiten}")
    ax.set_xlabel("Hari Perdagangan")
    ax.set_ylabel("Harga (Rp)")
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    st.pyplot(fig)
    
    st.markdown("---")
    st.subheader("Validasi Hasil (Backtesting Out-of-Sample 3 Minggu)")
    st.info("Fitur ini mensimulasikan apakah rekomendasi Top 5 yang dihasilkan sistem SAW terbukti memberikan profit di realita setelah 3 minggu.")
    
    if 'Price_After_3_Weeks' in df_final.columns:
        df_backtest, avg_profit, is_success = run_backtest(df_final, top_n=5)
        
        st.dataframe(df_backtest[['Nama_Emiten', 'Price_Close', 'Price_After_3_Weeks', 'Real_Profit_%']].style.format({'Real_Profit_%': '{:.2f}%'}), use_container_width=True)
        
        if is_success:
            st.success(f"✅ **BERHASIL:** Rata-rata Profit Top 5 Emiten mencapai **{avg_profit:.2f}%** (> 5% Target Minimal). Strategi Bobot Kriteria berfungsi dengan baik.")
        else:
            st.error(f"❌ **EVALUASI:** Rata-rata Profit Top 5 Emiten hanya **{avg_profit:.2f}%**. Pertimbangkan untuk menyesuaikan bobot (W) di Control Center.")
    else:
        st.warning("Data 'Price_After_3_Weeks' tidak ditemukan dalam dataset untuk melakukan backtest.")
