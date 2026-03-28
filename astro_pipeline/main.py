import os
import sys
from dotenv import load_dotenv

# Proje dizinini sisteme tanıt (Modüllerin okunması için şart)
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 1. KENDİ MODÜLLERİMİZ
from src.data_loader import get_live_space_weather
from src.processing import clean_telemetry
from src.visualization import start_live_monitor


def main():
    # .env dosyasını yükle
    load_dotenv()

    # Veri klasörü yoksa oluştur (os burada kullanılıyor)

    if not os.path.exists('data'):
        os.makedirs('data')

    print("🚀 KOZMİK VERİ İSTASYONU: CANLI NASA VERİSİ AKTİF")

    try:
        # Canlı izlemeyi başlat
        start_live_monitor(get_live_space_weather, clean_telemetry)
    except KeyboardInterrupt:
        print("\n🛑 Sistem kullanıcı tarafından kapatıldı.")


if __name__ == "__main__":
    main()