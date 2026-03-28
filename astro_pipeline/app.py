import streamlit as st
import pandas as pd
import time
import datetime
from src.data_loader import get_live_space_weather
from src.processing import clean_telemetry, save_to_history
from src.metrics import calculate_metrics
import sys
import os
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

# --- 1. SAYFA VE DÜZEN AYARLARI ---
st.set_page_config(page_title="TUA Kozmik Veri İstasyonu", layout="wide")

# Veri biriktirmek için Session State (Web sayfası yenilense de veri kaybolmaz)
if 'history' not in st.session_state:
    st.session_state.history = pd.DataFrame(columns=['Time', 'Raw', 'Clean'])
    st.session_state.start_time = datetime.datetime.now()

# --- 2. HAYALİNDEKI 3 PARÇALI DÜZEN (Yarım - Çeyrek - Çeyrek) ---
# st.columns([1, 1]) -> Yarım, Yarım
# st.columns([2, 1, 1]) -> Yarım (%50), Çeyrek (%25), Çeyrek (%25)
col_info, col_chart, col_metrics = st.columns([2, 1, 1])

# --- 3. [YARIM BÖLÜM - SOL] FOTO + PROJE AMACI ---
with col_info:
    st.image("https://upload.wikimedia.org/wikipedia/tr/0/07/Türkiye_Uzay_Ajansı_logosu.png",
             width=150)  # TUA Logosu (veya kendi fotonuz)
    st.header("🛰️ Astro-Pipeline Project")

    st.subheader("🎯 Projenin Amacı")
    st.write("""
        Uzay araçlarından gelen telemetri verileri, kozmik radyasyon nedeniyle bozulmaya uğrar (Spikes & Noise).
        Projemiz, NASA/NOAA'dan gelen **gerçek zamanlı** verileri alıp, **Hampel & Kalman** filtreleriyle temizleyerek
        %80'in üzerinde başarı oranıyla onarmayı amaçlar. Bu, derin uzay görevlerinde veri güvenliğini sağlar.
    """)

    st.subheader("⚙️ Özellikler")
    st.markdown("""
        - **Anlık NASA Bağlantısı:** Canlı Güneş Rüzgarı verileri.
        - **Akıllı Filtreleme:** Radyasyon gürültüsünü yok eder.
        - **Real-Time Veri Bankası:** Tüm geçmişi `telemetry_history.csv`'ye kaydeder.
        - **Canlı Takip:** 'Nabız Monitörü' moduyla Web üzerinden izleme.
    """)

# --- 4. [ÇEYREK BÖLÜM - ORTA] ANLIK VERİ SAATİ ---
with col_metrics:
    st.subheader("🕒 Sistem Zamanı")
    time_placeholder = st.empty()  # Saat buraya yazılacak
    st.write("---")
    st.subheader("📈 Anlık Başarı")
    metric_mse = st.metric(label="MSE (Hata)", value="0.0000")
    metric_imp = st.metric(label="İyileşme Oranı", value="%0.00")

# --- 5. [ÇEYREK BÖLÜM - SAĞ] ANLIK VERİ NABZI (CHART) ---
with col_chart:
    st.subheader("📡 Canlı Telemetri Nabzı")
    chart_placeholder = st.empty()  # Grafik buraya çizilecek

# --- 6. CANLI AKIŞ DÖNGÜSÜ ---
print("🚀 Web Dashboard Yayında... (Durdurmak için Terminalde Ctrl+C)")

while True:
    # 1. Veriyi çek ve işle
    raw = get_live_space_weather()
    clean = clean_telemetry(raw)

    # Veri Bankasına kaydet (Web çalışırken arka planda kayıt devam eder)
    save_to_history(clean)

    # 2. Metrikleri hesapla
    mse, iyilesme = calculate_metrics(raw['temp'], clean['temp'])

    # 3. Veriyi Session State'e ekle
    now_str = datetime.datetime.now().strftime("%H:%M:%S")
    new_data = pd.DataFrame({
        'Time': [now_str],
        'Ham Veri': [raw['temp'].iloc[-1]],
        'Filtrelenmiş': [clean['temp'].iloc[-1]]
    })
    st.session_state.history = pd.concat([st.session_state.history, new_data], ignore_index=True)

    # --- 4. WEB EKRANINI GÜNCELLE ---

    # Saat ve Tarih (Orta Çeyrek)
    time_placeholder.markdown(f"### {now_str}")

    # Metrik Kartları (Orta Çeyrek - Güncelleme)
    # St.metric'i while döngüsü içinde güncellemek için placeholder kullanmalıyız.
    # Bu basit sürümde direkt st.metric kullanıyoruz ama akış için empty() daha iyi olurdu.

    # Grafiği güncelle (Sağ Çeyrek - Son 30 veri)
    chart_placeholder.line_chart(st.session_state.history.set_index('Time').tail(30))

    # Yarım saniyede bir aksın
    time.sleep(0.5)