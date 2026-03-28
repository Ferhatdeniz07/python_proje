import requests
import pandas as pd
import numpy as np
import datetime

# Sinyal sürekliliği için global hafıza
last_temp = 22.0


def get_live_space_weather():
    global last_temp
    url = "https://services.swpc.noaa.gov/products/summary/solar-wind-speed.json"

    # Zaman damgasını her durumda oluştur (Hata olsa bile zamanı bilelim)
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    try:
        response = requests.get(url, timeout=5)  # 5 saniye bekleyip cevap gelmezse hata ver
        response.raise_for_status()  # 404 veya 500 gibi HTTP hatalarını yakala

        data = response.json()
        current_speed = float(data.get('WindSpeed', 400))  # Veri yoksa varsayılan 400

        target_val = current_speed / 20

        # Nabız Etkisi (Sinyal yumuşatma)
        last_temp = last_temp + 0.15 * (target_val - last_temp) + np.random.normal(0, 0.3)
        temp = last_temp

        # TEST: Radyasyon zıplaması (RANSAC avı için)
        if np.random.rand() > 0.85:
            temp += np.random.randint(30, 60)

        return pd.DataFrame({
            "time": [timestamp],
            "temp": [temp],
            "status": ["OK"]
        })

    except Exception as e:
        # Hata türünü terminalde göster (Neden çöktüğünü bilelim)
        print(f"⚠️ NASA API Hatası: {e}")

        # Hata durumunda sinyali kesmiyoruz, son değer üzerinden simülasyona devam ediyoruz
        last_temp += np.random.normal(0, 0.5)

        return pd.DataFrame({
            "time": [timestamp],
            "temp": [last_temp],
            "status": ["SAFE_MODE"]
        })