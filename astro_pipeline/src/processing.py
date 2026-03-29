# ZIRHLI HİBRİT FİLTRE SİSTEMİ
# Veriyi matematiksel yöntemlerle temizleyerek pürüzsüz bir hale getirir.
import pandas as pd
import numpy as np
import os
from sklearn.linear_model import RANSACRegressor

history_raw = []  # Ham veri arşivi
x_hat = 22.0  # Kalman Filtresi'nin "En İyi Tahmini" (Başlangıç değeri)
P = 1.0  # Tahmin Belirsizliği (Hata Payı)
Q = 0.01  # Süreç Gürültüsü (Sistemin doğal değişim hızı)
R = 0.5  # Ölçüm Gürültüsü (Sensörün/NASA API'nin hata payı)


def clean_telemetry(df_single):
    global history_raw, x_hat, P

    # Ham veriyi DataFrame içinden sayı olarak çekiyoruz
    raw_val = df_single['temp'].iloc[0]
    history_raw.append(raw_val)       # Gelen her yeni veriyi ham veri listesine ekliyoruz

    # Listenin sonsuza kadar uzayıp RAM'i bitirmemesi için son 60 veride sabitliyoruz
    if len(history_raw) > 60:
        history_raw.pop(0)

    # KATMAN 1 & 2: ROBUST FILTER (RANSAC) & POLYNOMIAL PREDICT
    # Bu katman "Zırh" görevi görür; kaba hataları ve radyasyon zıplamalarını ayıklar.
    if len(history_raw) < 10:
        # Sistem henüz öğrenme aşamasında (ilk 10 veri), filtreleme yapmadan ham veriyi kullan
        clean_val = raw_val
    else:
        # X: Zaman ekseni (0,1,2...), y: Ham sıcaklık değerleri
        X = np.arange(len(history_raw)).reshape(-1, 1)
        y = np.array(history_raw)

        # RANSAC Modeli: 10 birimden fazla sapan her veriyi "Hatalı" işaretler (Zırh etkisi)
        ransac = RANSACRegressor(residual_threshold=10, random_state=42)
        ransac.fit(X, y)

        # Eğer son gelen veri (raw_val) bir "Outlier" (Aykırı/Hatalı) ise...
        if not ransac.inlier_mask_[-1]:
            # ...Polinom tahmini yaparak olması gereken "Mantıklı" değeri oluştur (Onarım)
            clean_val = ransac.predict(X[-1].reshape(1, -1))[0]
        else:
            # Veri sağlamsa olduğu gibi kabul et
            clean_val = raw_val

    # KATMAN 3: KALMAN FİLTRESİ (HİBRİT ÇEKİRDEK)
    # RANSAC'tan geçen veriyi olasılıksal olarak en doğru noktaya çeker.
    x_hat_minus = x_hat  # Önceki tahmini hatırla
    P_minus = P + Q  # Belirsizliği güncelle
    K = P_minus / (P_minus + R)  # Kalman Kazancını (Güven Oranı) hesapla
    x_hat = x_hat_minus + K * (clean_val - x_hat_minus)  # Yeni "En Gerçekçi" tahmini yap
    P = (1 - K) * P_minus  # Bir sonraki adım için hata payını küçült

    # KATMAN 4: SPLINE / SMOOTHING (HAREKETLİ ORTALAMA)
    # Kalman'dan çıkan veriyi bir kez daha ütüleyerek pürüzsüzleştirir.
    if not hasattr(clean_telemetry, 'kalman_history'):
        clean_telemetry.kalman_history = []

    clean_telemetry.kalman_history.append(x_hat)

    # Son 10 Kalman çıktısını baz alarak yumuşatma yapar
    if len(clean_telemetry.kalman_history) > 10:
        clean_telemetry.kalman_history.pop(0)

    # Nihai pürüzsüz değer (Grafikte göreceğimiz ana veri)
    smoothed_val = np.mean(clean_telemetry.kalman_history)

    # KATMAN 5: ANOMALİ ALARM VE HAZIRLIK (İSTATİSTİKSEL KONTROL)
    # Sistemin "Normal" tanımını yaptığı ve şaşırtıcı durumları yakaladığı yer.
    if not hasattr(clean_telemetry, 'baseline'):
        clean_telemetry.baseline = []

    clean_telemetry.baseline.append(smoothed_val)

    # Son 30 saniyelik veriyi "Normal Referans" olarak sakla (Şaşırtma Eşiği)
    if len(clean_telemetry.baseline) > 30:
        clean_telemetry.baseline.pop(0)

    alarm = 'NORMAL'

    # İstatistiki analiz için en az 10 veri birikmiş olmalı
    if len(clean_telemetry.baseline) >= 10:
        mean = np.mean(clean_telemetry.baseline)  # Ortalama değer
        std = np.std(clean_telemetry.baseline)  # Standart Sapma (Yayılım)

        # 3-Sigma kuralı: Ortalama + 3*Sapma değerini aşan her şey tehlikelidir
        threshold = max(3 * std, 2.0)

        if abs(smoothed_val - mean) > threshold:
            alarm = 'ALARM'
            print(f"🚨 ANOMALİ! Değer: {smoothed_val:.2f} | Limit: {threshold:.2f}")

    # --- ÇIKTI OLUŞTURMA ---
    df_clean = df_single.copy()
    df_clean['temp'] = smoothed_val  # Tabloya en temiz değeri yaz
    df_clean['alarm'] = alarm  # Tabloya alarm durumunu ekle

    return df_clean  # Filtrelenmiş ve zırhlanmış veriyi ana programa gönder


def save_to_history(df_clean, improvement=0.0, status='neutral'):
    """Veriyi her koşulda CSV'ye yazan garantici fonksiyon."""
    folder = "data"
    file_path = os.path.join(folder, "telemetry_history.csv")

    # Klasör yoksa otomatik oluştur (Hata önleyici)
    if not os.path.exists(folder):
        os.makedirs(folder)

    df_clean = df_clean.copy()
    # İyileşme oranını 2 basamağa yuvarla ve tabloya ekle
    df_clean['improvement'] = round(improvement, 2)
    df_clean['filter_status'] = status  # improved / degraded / neutral (Filtre kalitesi)

    # Dosya varsa üstüne ekle (append), yoksa başlıklarla beraber oluştur
    file_exists = os.path.isfile(file_path)
    df_clean.to_csv(file_path, mode='a', index=False, header=not file_exists)