# verileri alıp,operatörün anlayabileceği görsel bir panele dönüştürür.
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import datetime
import pandas as pd
from src.processing import save_to_history
from src.metrics import calculate_metrics


def start_live_monitor(data_generator_func, cleaning_func):
    fig, ax = plt.subplots(figsize=(10, 5))

    x_data = []
    y_raw = []
    y_clean = []

    ln_raw, = ax.plot([], [], 'r-', alpha=0.5, linewidth=1, label='Ham Telemetri (NASA)', zorder=1)
    ln_clean, = ax.plot([], [], 'b-', linewidth=2, label='5-Layer Hybrid (TUA)', zorder=2)

    def init():
        ax.set_xlim(0, 100)
        ax.set_autoscaley_on(True)
        return ln_raw, ln_clean

    def update(frame):
        # 1. Veriyi çek
        df_raw = data_generator_func()
        if df_raw is None:
            return ln_raw, ln_clean

        # 2. Veriyi işle (RANSAC + Kalman + Moving Average)
        df_clean = cleaning_func(df_raw)

        # 3. Listelere ekle
        val_raw = float(df_raw['temp'].iloc[-1])
        val_clean = float(df_clean['temp'].iloc[-1])

        y_raw.append(val_raw)
        y_clean.append(val_clean)
        # x_data için liste uzunluğunu baz alıyoruz
        x_data.append(len(y_raw) if not x_data else x_data[-1] + 1)

        # --- RAM KORUMA KATMANI ---
        # Liste 500 kaydı geçerse en eskiyi atarak belleği korur
        if len(y_raw) > 500:
            y_raw.pop(0)
            y_clean.pop(0)
            x_data.pop(0)

        # 4. Metrikleri hesapla (Yumuşatılmış iyileşme oranı dahil)
        mse, imp, status = 0.0, 0.0, 'neutral'
        if len(y_raw) > 2:
            mse, imp, status = calculate_metrics(y_raw, y_clean)

        # 5. Veriyi CSV'ye kaydet
        save_to_history(df_clean, improvement=imp, status=status)

        # 6. Terminale bilgi yazdır
        icons = {'improved': '✅', 'degraded': '⚠️', 'neutral': '➡️'}
        icon = icons.get(status, '➡️')
        simdi = datetime.datetime.now().strftime("%H:%M:%S")
        print(f"🕒 {simdi} | 🚀 Ham: {val_raw:.2f} | 🛡️ Filtre: {val_clean:.2f} | {icon} İyileşme: %{imp:.2f}")

        # 7. Grafik eksenlerini ve veriyi güncelle
        if len(x_data) > 0:
            # Kayan pencere efekti (Son 100 veri gösterilir)
            ax.set_xlim(x_data[0], x_data[-1] + 20)

            ln_raw.set_data(x_data, y_raw)
            ln_clean.set_data(x_data, y_clean)

            ax.relim()
            ax.autoscale_view(scalex=False, scaley=True)

        return ln_raw, ln_clean

    # Animasyonu başlat
    ani = FuncAnimation(fig, update, init_func=init, interval=500, blit=True, cache_frame_data=False)

    plt.title("Astro-Pipeline: 5 Katmanlı Canlı Veri Onarımı")
    plt.xlabel("Zaman (Paket Sırası)")
    plt.ylabel("Sıcaklık / Hız Değeri")
    plt.legend(loc='upper left')
    plt.grid(True, alpha=0.2)
    plt.tight_layout()
    plt.show()