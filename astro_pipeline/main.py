import os  #İşletim sistemiyle ilgili işlemler  yapmak için kullanılır.
import sys  #Python'un çalışma ortamına müdahale etmek için kullanılır.
from dotenv import load_dotenv  #.env dosyasındaki gizli ayarları sisteme yüklemek için kullanılır.

sys.path.append(os.path.dirname(os.path.abspath(__file__)))  #Proje Dizini Tanımlama

from src.data_loader import get_live_space_weather  #Veriyi çeken fonksiyon.
from src.processing import clean_telemetry          #Veriyi temizleyen fonksiyon.
from src.visualization import start_live_monitor    #Ekranda canlı izleme başlatan fonksiyon.


def main():
    load_dotenv()  #.env dosyasını yükler.

    if not os.path.exists('data'):
        os.makedirs('data')      # Veri klasörü yoksa oluştur.

    print("🚀 Kozmik Veri Ayıklama ve İşleme Hattı: CANLI NASA VERİSİ AKTİF") #Kullanıcıya sistem mesajı.

    try:
        start_live_monitor(get_live_space_weather, clean_telemetry)   # Canlı izlemeyi başlat.
    except KeyboardInterrupt:
        print("\n Sistem kullanıcı tarafından kapatıldı.")   #Kullanıcıya sistem mesajı.


if __name__ == "__main__":  # main() fonksiyonunu başlatır.
    main()