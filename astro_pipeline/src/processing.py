import pandas as pd
import numpy as np
import os
from sklearn.linear_model import RANSACRegressor

# --- GLOBAL HAFIZA ---
history_raw = []
x_hat = 22.0
P = 1.0
Q = 0.01
R = 0.5


def clean_telemetry(df_single):
    global history_raw, x_hat, P
    raw_val = df_single['temp'].iloc[0]
    history_raw.append(raw_val)

    if len(history_raw) > 60:
        history_raw.pop(0)

    # ── KATMAN 1: RANSAC ──
    if len(history_raw) < 10:
        clean_val = raw_val
    else:
        X = np.arange(len(history_raw)).reshape(-1, 1)
        y = np.array(history_raw)
        ransac = RANSACRegressor(residual_threshold=10, random_state=42)
        ransac.fit(X, y)

        # ── KATMAN 2: Outlier Onarımı ──
        if not ransac.inlier_mask_[-1]:
            clean_val = ransac.predict(X[-1].reshape(1, -1))[0]
        else:
            clean_val = raw_val

    # ── KATMAN 3: KALMAN FİLTRESİ ──
    x_hat_minus = x_hat
    P_minus = P + Q
    K = P_minus / (P_minus + R)
    x_hat = x_hat_minus + K * (clean_val - x_hat_minus)
    P = (1 - K) * P_minus

    # ── KATMAN 4: HAREKETLİ ORTALAMA (Son 10 Kalman çıktısı) ──
    if not hasattr(clean_telemetry, 'kalman_history'):
        clean_telemetry.kalman_history = []
    clean_telemetry.kalman_history.append(x_hat)
    if len(clean_telemetry.kalman_history) > 10:
        clean_telemetry.kalman_history.pop(0)
    smoothed_val = np.mean(clean_telemetry.kalman_history)

    # ── KATMAN 5: ANOMALI ALARM VE HAZIRLIK ──
    if not hasattr(clean_telemetry, 'baseline'):
        clean_telemetry.baseline = []
    clean_telemetry.baseline.append(smoothed_val)
    if len(clean_telemetry.baseline) > 30:
        clean_telemetry.baseline.pop(0)

    # Değişkenleri varsayılan değerlerle if bloklarının dışında tanımlıyoruz
    alarm = 'NORMAL'

    if len(clean_telemetry.baseline) >= 10:
        mean = np.mean(clean_telemetry.baseline)
        std = np.std(clean_telemetry.baseline)

        # Eşik değerine taban (2.0) ekleyerek aşırı hassasiyeti önlüyoruz
        threshold = max(3 * std, 2.0)

        if abs(smoothed_val - mean) > threshold:
            alarm = 'ALARM'
            print(f"🚨 ANOMALİ! Değer: {smoothed_val:.2f} | Limit: {threshold:.2f}")

    # --- ÇIKTI OLUŞTURMA (Hizalama Düzeltildi) ---
    df_clean = df_single.copy()
    df_clean['temp'] = smoothed_val
    df_clean['alarm'] = alarm

    return df_clean


def save_to_history(df_clean, improvement=0.0, status='neutral'):
    """Veriyi her koşulda CSV'ye yazan garantici fonksiyon."""
    folder = "data"
    file_path = os.path.join(folder, "telemetry_history.csv")

    if not os.path.exists(folder):
        os.makedirs(folder)

    df_clean = df_clean.copy()
    df_clean['improvement'] = round(improvement, 2)
    df_clean['filter_status'] = status  # improved / degraded / neutral

    file_exists = os.path.isfile(file_path)
    df_clean.to_csv(file_path, mode='a', index=False, header=not file_exists)