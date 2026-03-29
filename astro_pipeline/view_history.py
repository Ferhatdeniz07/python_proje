#geçmişe dönük izleme" ve "kayıt kontrol" dosyası
import pandas as pd
import matplotlib.pyplot as plt
import os

def show_history():
    file_path = "data/telemetry_history.csv"  #Verilerin saklandığı CSV dosyasının adresidir.

    if not os.path.exists(file_path):
        print("❌ Henüz kayıtlı veri bulunamadı! Lütfen önce main.py'ı bir süre çalıştırın.")
        return

    df = pd.read_csv(file_path)  #Pandasla tabloya dönüştürme.
    print(f"📊 Toplam {len(df)} adet geçmiş veri görselleştiriliyor...")

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10), sharex=True)    #Grafik düzeni

    ax1.plot(df['temp'], label='Filtreli Telemetri', color='#00ffcc', linewidth=1.5)  # ÜST GRAFİK: Sıcaklık akışı
    ax1.axhline(y=df['temp'].mean(), color='red', linestyle='--', label='Genel Ortalama')

    # SAFE_MODE anlarını kırmızı nokta ile işaretle
    if 'source_status' in df.columns:
        safe_mode = df[df['source_status'] == 'SAFE_MODE']
        ax1.scatter(safe_mode.index, safe_mode['temp'],
                    color='red', s=20, zorder=5, label='SAFE_MODE (NASA bağlantı kesildi)')

    ax1.set_title(f" Kozmik Veri Bankası Analizi (Toplam Paket: {len(df)})", fontsize=14)
    ax1.set_ylabel("Sıcaklık (°C)", fontsize=12)
    ax1.legend(loc='upper left')
    ax1.grid(True, alpha=0.2)

    if 'improvement' in df.columns:
        # Pozitif = yeşil, negatif = kırmızı
        colors = df['improvement'].apply(lambda x: '#00ff88' if x >= 0 else '#ff4444')
        ax2.bar(df.index, df['improvement'], color=colors, width=1.0, label='İyileşme %')
        ax2.axhline(y=0, color='white', linewidth=0.8, linestyle='--')

        # Degraded anlarını etiketler.
        if 'filter_status' in df.columns:
            degraded = df[df['filter_status'] == 'degraded']
            ax2.scatter(degraded.index, degraded['improvement'],
                        color='orange', s=30, zorder=5, label=' Filtre Kötüleşti')

        ax2.set_ylabel("Filtre İyileşme Oranı (%)", fontsize=12)
        ax2.set_xlabel("Zaman Serisi (Paket Sırası)", fontsize=12)
        ax2.legend(loc='upper left')
        ax2.grid(True, alpha=0.2)

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    show_history()