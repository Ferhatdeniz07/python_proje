import numpy as np
import pandas as pd

# Global hafıza: Önceki iyileşme oranını saklamak için
_prev_improvement = 0.0


def calculate_metrics(raw_series, processed_series):
    global _prev_improvement

    raw_s = pd.Series(raw_series)
    proc_s = pd.Series(processed_series)

    if len(raw_s) < 5:  # Çok az veri varken hesaplama yapma
        return 0.0, 0.0, 'neutral'

    # 1. MSE
    mse = np.mean((raw_s.fillna(0) - proc_s) ** 2)

    # 2. Standart Sapma Karşılaştırması
    raw_std = raw_s.std()
    proc_std = proc_s.std()

    if raw_std < 0.1:  # Payda çok küçükse sıfıra bölünmeyi engelle
        return mse, 0.0, 'neutral'

    # 3. Anlık İyileşme Oranı
    instant_improvement = ((raw_std - proc_std) / raw_std) * 100

    # 4. Sinyal Yumuşatma (Exponential Smoothing)
    # Alpha: 0.1 (Yavaş ve kararlı geçiş) | 0.9 (Hızlı tepki)
    alpha = 0.15
    smooth_improvement = (alpha * instant_improvement) + ((1 - alpha) * _prev_improvement)
    _prev_improvement = smooth_improvement

    # 5. Durum Tespiti (Eşik değerleri)
    if smooth_improvement > 2:
        status = 'improved'
    elif smooth_improvement < -2:
        status = 'degraded'
    else:
        status = 'neutral'

    return mse, smooth_improvement, status