# -*- coding: utf-8 -*-
"""
HEDEF ILCE AYARI

Tum analiz scriptleri hedef ilceyi buradan okur. Varsayilan Kadikoy; baska bir
ilce icin ortam degiskeni verilir:

    DEPREM_ILCE=Zeytinburnu python src/03_rota_analizi.py

ya da scriptlerin ortak --ilce argumani kullanilir (bkz. ilce_argumani()).
Dosya adlari ilcenin kisa adiyla (SLUG) baslar: kadikoy_..., zeytinburnu_...
Ilceye ozgu girdiler (toplanma alani kaynagi, iskeleler, tsunami tablosu,
siviliasma haritasi) AYARLAR sozlugunde tutulur; yeni bir ilce eklemek icin
buraya bir kayit eklemek ve 00 / 00b scriptlerini calistirmak yeterlidir.
"""

import os
import sys
from pathlib import Path

PROJE = Path(__file__).resolve().parent.parent
RAW = PROJE / "data" / "raw"
PROC = PROJE / "data" / "processed"

AYARLAR = {
    "Kadıköy": {
        "slug": "kadikoy",
        # 00b: toplanma alani listesinin kaynagi
        "toplanma_kaynak": "kaymakamlik_pdf",
        "toplanma_kaynak_adi": "Kadıköy Kaymakamlığı Toplanma Alanları Listesi "
                               "(18.10.2021)",
        # 05: deniz yoluyla takviye giris noktalari (OSM)
        #   Kadikoy (Besiktas) Iskelesi - way 45850306, Sehir Hatlari
        #   Bostanci Iskelesi           - node 12606510007, Sehir Hatlari
        "iskeleler": {"Kadıköy İskelesi": (40.991737, 29.021583),
                      "Bostancı İskelesi": (40.951563, 29.094256)},
        # 06: IBB-ODTU tsunami raporundan elle aktarilan mahalle tablosu
        "tsunami_kaynak": "IBB & ODTU, Kadikoy Ilcesi Tsunami Risk Analizi ve "
                          "Eylem Plani (Haziran 2020)",
        # Anadolu yakasi mikrobolgeleme sivilasma haritasi henuz sayisallastirilmadi
        "sivilasma": None,
        # 2 x ilce ici OSM arac yolu / IBB bina sayisi: 2*455.9 km / 25.210 = 36.2 m
        "bina_cephe_orani": 1.0,
    },
    "Zeytinburnu": {
        "slug": "zeytinburnu",
        "toplanma_kaynak": "zeytinburnu_belediye",
        "toplanma_kaynak_adi": "Zeytinburnu Belediyesi Afet ve Acil Durum Yönetim "
                               "Merkezi - Toplanma Alanları",
        # Zeytinburnu'nda yolcu iskelesi yok. Deniz yoluyla erisim icin ilcenin
        # kiyidaki tek liman tesisi (Zeytinburnu Limani / balikci barinagi) ile
        # en yakin yolcu iskelesi (IDO Bakirkoy) kullanilir. Konumlar OSM:
        #   Zeytinburnu Limani    - node 847516910 (leisure=marina)
        #   IDO Bakirkoy Iskelesi - way 162139998 (amenity=ferry_terminal)
        "iskeleler": {"Zeytinburnu Limanı": (40.980270, 28.895500),
                      "Bakırköy İDO İskelesi": (40.973027, 28.877825)},
        "tsunami_kaynak": "IBB & ODTU, Istanbul Ili Marmara Kiyilarinda Tsunami "
                          "Kaynakli Risk Arastirmasi, Sonuc Raporu (2020), Bolum 9.7",
        # IBB/OYO 2007 Avrupa Yakasi Guneyi sivilasma haritasi (src/00c)
        "sivilasma": "ibb_avrupa_guney_sivilasma.geojson",
        # 2*259.8 km / 16.000 bina = 32.5 m -> Kadikoy'e (36.2 m) oran
        "bina_cephe_orani": 32.5 / 36.2,
        # Belediyenin kendi arama kurtarma ekibi (ZAK). Kisi sayilari belediye
        # afet merkezi sitesinin ana sayfa sayaclarindan (2026): 40 kisi orta
        # seviye, 32 kisi hafif seviye kentsel arama kurtarma; 15 afet istasyonu
        # (konumlari yayimlanmamis). Ekipler merkezden cikar: Seyitnizam Mah.
        # Demirciler Sitesi 4. Yol No:53/1 (OSM'de en yakin: Demirciler Sitesi
        # duragi, node 13167972627). Yalnizca ilce icindeki binalara gider.
        "belediye_ekibi": {"ad": "Zeytinburnu Belediyesi Arama Kurtarma (ZAK)",
                           "konum": (41.031686, 28.908752),
                           "orta_kisi": 40, "hafif_kisi": 32,
                           "kaynak": "https://afet.zeytinburnu.bel.tr/"},
    },
}


def ilce_argumani(argv=None):
    """--ilce X komut satirindan verildiyse ortam degiskenine yazar (import'tan
    ONCE cagrilir ki alt scriptler ve modul sabitleri ayni ilceyi gorsun)."""
    argv = sys.argv if argv is None else argv
    for i, a in enumerate(argv):
        if a == "--ilce" and i + 1 < len(argv):
            os.environ["DEPREM_ILCE"] = argv[i + 1]
        elif a.startswith("--ilce="):
            os.environ["DEPREM_ILCE"] = a.split("=", 1)[1]


def _sec():
    ad = os.environ.get("DEPREM_ILCE", "").strip() or "Kadıköy"
    for k in AYARLAR:
        if k.casefold() == ad.casefold() or AYARLAR[k]["slug"] == ad.casefold():
            return k
    raise SystemExit(f"Bilinmeyen ilce '{ad}'. Tanimli ilceler: {list(AYARLAR)} "
                     f"(yeni ilce icin src/ilce.py AYARLAR'a kayit ekleyin)")


ilce_argumani()
ILCE = _sec()
AYAR = AYARLAR[ILCE]
SLUG = AYAR["slug"]

# Ilceye ozgu girdi dosyalari
YOL_AGI = RAW / "osm" / f"{SLUG}_yol_agi.graphml"
DEM = RAW / "dem" / f"{SLUG}_copernicus_dem30.tif"
TSUNAMI_TABLO = RAW / "ibb" / f"{SLUG}_tsunami_mahalle.csv"
SIVILASMA = (PROC / "sivilasma" / AYAR["sivilasma"]) if AYAR.get("sivilasma") else None


def ilce_dizini(yol):
    """Ilce-disi adli ciktilarin (dogrulama/, duyarlilik/, monte_carlo/, tsunami/)
    dizini. Kadikoy ilk ilce oldugu icin mevcut yollarini korur; diger ilceler
    ayni dizinin altinda kendi alt klasorlerine yazar (or. dogrulama/zeytinburnu)."""
    return yol if SLUG == "kadikoy" else yol / SLUG


def ornek_adi(ad):
    """examples/ altindaki ilce-onekisiz grafik adlari (Kadikoy icin degismez)."""
    return ad if SLUG == "kadikoy" else f"{SLUG}_{ad}"
