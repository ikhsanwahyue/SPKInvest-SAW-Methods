import pandas as pd
import numpy as np
import os

def generate_dummy_data():
    np.random.seed(42) # Untuk hasil yang konsisten
    
    emitens = [
        "BBCA", "BBRI", "BMRI", "BBNI", "TLKM",
        "ASII", "UNVR", "ICBP", "INDF", "GOTO",
        "ADRO", "PTBA", "ITMG", "PGAS", "ANTM",
        "MDKA", "BRIS", "ARTO", "KLBF", "AMRT",
        "UNTR", "CPIN", "INKP", "TKIM", "EXCL"
    ]
    
    n = len(emitens)
    
    # Generate current prices between 500 and 10000
    current_prices = np.random.randint(500, 10000, n)
    
    # RSI (14 Days) - Area oversold (30-50) is good, random between 20 to 80
    rsi = np.random.uniform(20, 80, n).round(2)
    
    # ATR - Volatilitas, random between 10 to 300
    atr = np.random.randint(10, 300, n)
    
    # Vol_Change - Percentage change in volume, random between -50% to +150%
    vol_change = np.random.uniform(-50, 150, n).round(2)
    
    # PBV - Valuasi, random between 0.5 to 5.0
    pbv = np.random.uniform(0.5, 5.0, n).round(2)
    
    # NPM - Net Profit Margin, random between -5% to 40%
    npm = np.random.uniform(-5, 40, n).round(2)
    
    # Generate prices after 3 weeks (for backtesting)
    # Simulate -10% to +20% change
    price_changes = np.random.uniform(-0.10, 0.20, n)
    price_after_3_weeks = (current_prices * (1 + price_changes)).astype(int)
    
    data = {
        "Nama_Emiten": emitens,
        "Price_Close": current_prices,
        "RSI": rsi,
        "ATR": atr,
        "Vol_Change": vol_change,
        "PBV": pbv,
        "NPM": npm,
        "Price_After_3_Weeks": price_after_3_weeks
    }
    
    df = pd.DataFrame(data)
    
    # Simpan ke CSV
    file_path = "saham_data.csv"
    df.to_csv(file_path, index=False)
    print(f"Data berhasil dibuat dan disimpan di {file_path}")

if __name__ == "__main__":
    generate_dummy_data()
