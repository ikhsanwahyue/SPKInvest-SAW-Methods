import pandas as pd
import numpy as np

def normalize_matrix(df, criteria_types):
    """
    Normalisasi matriks keputusan (Metode SAW).
    df: DataFrame yang hanya berisi kolom kriteria
    criteria_types: list/dict yang mendefinisikan 'benefit' atau 'cost' untuk tiap kriteria
    """
    normalized_df = df.copy()
    
    for i, col in enumerate(df.columns):
        if criteria_types[i] == 'benefit':
            normalized_df[col] = df[col] / df[col].max()
        elif criteria_types[i] == 'cost':
            normalized_df[col] = df[col].min() / df[col]
            
    return normalized_df

def calculate_saw_score(normalized_df, weights):
    """
    Menghitung skor preferensi (V) akhir dengan mengalikan matriks normalisasi dan bobot.
    """
    # Pastikan bobot adalah array numpy
    weights = np.array(weights)
    
    # Hitung skor: dot product dari baris DataFrame dengan vektor bobot
    scores = normalized_df.dot(weights)
    
    return scores

def generate_trading_plan(df_ranked, entry_col='Price_Close'):
    """
    Menambahkan kolom Trading Plan (TP, SL, RRR) untuk rekomendasi.
    """
    df_result = df_ranked.copy()
    
    # Rekomendasi: 3 Teratas BUY, sisanya WATCHLIST
    df_result['Rekomendasi'] = ['BUY' if i < 3 else 'WATCHLIST' for i in range(len(df_result))]
    
    # Target Profit (12%)
    df_result['Target_Profit'] = (df_result[entry_col] * 1.12).astype(int)
    
    # Stop Loss (5%)
    df_result['Stop_Loss'] = (df_result[entry_col] * 0.95).astype(int)
    
    # Risk Reward Ratio
    df_result['Risk_Reward_Ratio'] = "1:2.4" # (12% / 5%)
    
    return df_result

def run_backtest(df_ranked, top_n=5):
    """
    Memvalidasi hasil Top N emiten dengan membandingkan harga T-0 dan T-3 Weeks.
    """
    top_emitens = df_ranked.head(top_n).copy()
    
    # Hitung persentase profit riil
    top_emitens['Real_Profit_%'] = ((top_emitens['Price_After_3_Weeks'] - top_emitens['Price_Close']) / top_emitens['Price_Close']) * 100
    
    avg_profit = top_emitens['Real_Profit_%'].mean()
    is_success = avg_profit > 5.0
    
    return top_emitens, avg_profit, is_success
