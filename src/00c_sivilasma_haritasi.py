# -*- coding: utf-8 -*-
"""
00c - IBB SIVILASMA TEHLIKE HARITASINI SAYISALLASTIR (Avrupa Yakasi Guneyi)

Kaynak: IBB Deprem ve Zemin Inceleme Mudurlugu / OYO International (2007),
"Mikrobolgeleme Rapor ve Haritalarinin Yapilmasi - Avrupa Yakasi (Guney)",
Sek. 8.2.2.1 "Sivilasma Tehlike Haritasi" (raporun 41. sayfasi).
https://depremzemin.ibb.istanbul/uploads/prefix-4-avrupa-yakasi-guneyi-i.pdf

Harita 250 m x 250 m'lik hucrelerden olusur; her hucrede SPT/CPT'den
hesaplanan sivilasma potansiyel indeksi (PL, Iwasaki 1982) uc sinifa ayrilmis
(Rapor Tablo 8.2.1.1):
    AL  PL > 15        yuksek   (kirmizi)
    BL  5 <= PL <= 15  orta     (sari)
    CL  PL < 5         dusuk    (mavi)
Renksiz hucre = o hucrede sivilasma analizi yapilmamis (veri yok).
IBB haritayi vektor olarak yayimlamadigi icin rapordaki resimden uretilir:

  1. PDF sayfasi yuksek olcekte cizilir.
  2. Haritadaki dort enlem/boylam kesisim isareti (41°00'N x 28°40'/45'/50'/55'E)
     bulunur; WGS84 UTM 35N'e benzerlik donusumu (olcek+donme+oteleme)
     uydurulur (artik ~10 m).
  3. Haritanin datumu belirtilmemis (muhtemelen ED50). Oteleme, haritadaki ilce
     sinir cizgileri ile OSM ilce sinirlarinin cakismasini en iyileyerek
     duzeltilir (Chamfer mesafesi; tipik duzeltme ~80 m).
  4. Hucre renkleri HSV esikleriyle siniflanir, kucuk gurultu temizlenir,
     siniflar poligona cevrilir.

Sinirlamalar: resmin kendi cozunurlugu dusuk (hucre ~5 piksel); hucre
sinirlarinda +-1 piksel (~40 m) kayma olabilir. Ozgun 1/2000 olcekli harita
(Ek-11) yayimlanmamistir. Yalnizca projenin kapsadigi alan (Avcilar-Eminonu
arasi guney kiyi kusagi) vardir; Kadikoy bu haritada yoktur.

Ciktilar:
  data/processed/sivilasma/ibb_avrupa_guney_sivilasma.geojson  sinif poligonlari
  data/processed/sivilasma/sayisallastirma.json                donusum + kontrol
  examples/sivilasma_sayisallastirma_kontrol.png               OSM sinirlariyla ust uste

Kullanim:
    python src/00c_sivilasma_haritasi.py
"""

import json
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import requests
from PIL import Image, ImageDraw
from rasterio import features
from rasterio.transform import Affine
from scipy import ndimage, optimize
from shapely.geometry import shape

PROJE = Path(__file__).resolve().parent.parent
RAW = PROJE / "data" / "raw"
CIKTI = PROJE / "data" / "processed" / "sivilasma"
ORNEK = PROJE / "examples"
PDF_URL = "https://depremzemin.ibb.istanbul/uploads/prefix-4-avrupa-yakasi-guneyi-i.pdf"
PDF = RAW / "ibb" / "ibb_mikrobolgeleme_avrupa_guney_2007.pdf"
SAYFA = 43            # 0 tabanli; raporun 41. sayfasi (Sek. 8.2.2.1)
OLCEK = 6             # cizim olcegi (72 dpi x 6)
UTM = 32635

# Kesisim isaretlerinin yaklasik piksel konumu (OLCEK=6 icin) ve koordinatlari.
# Tam konum isaretin cevresinde aranir.
KESISIMLER = [((815, 1733), (28 + 40 / 60, 41.0)),
              ((1693, 1743), (28 + 45 / 60, 41.0)),
              ((2576, 1753), (28 + 50 / 60, 41.0)),
              ((3456, 1768), (28 + 55 / 60, 41.0))]

# Hakim renk tonuna gore siniflar (HSV; ton derece, doygunluk 0-1)
SINIFLAR = {"AL": {"kod": 3, "ton": [(0, 18), (340, 360)], "doygunluk": 0.30,
                   "aciklama": "Yüksek (PL > 15)"},
            "BL": {"kod": 2, "ton": [(40, 70)], "doygunluk": 0.30,
                   "aciklama": "Orta (5 ≤ PL ≤ 15)"},
            "CL": {"kod": 1, "ton": [(195, 235)], "doygunluk": 0.25,
                   "aciklama": "Düşük (PL < 5)"}}
MIN_PIKSEL = 60       # bundan kucuk renk lekeleri (yazi, cizgi) atilir
                      # (bir hucre ~30x30 = 900 piksel)

# Chamfer kontrolu icin kullanilan ilceler (haritanin kapsadigi alan)
SINIR_ILCELERI = ["Zeytinburnu", "Bakırköy", "Fatih", "Güngören", "Esenler",
                  "Bayrampaşa", "Eyüpsultan", "Bahçelievler", "Küçükçekmece",
                  "Avcılar"]


def log(msg):
    print(msg, flush=True)


def pdf_indir():
    if PDF.exists():
        return
    log("   IBB mikrobolgeleme raporu indiriliyor (~27 MB)...")
    PDF.parent.mkdir(parents=True, exist_ok=True)
    r = requests.get(PDF_URL, timeout=300,
                     headers={"User-Agent": "istanbul-deprem-yardim-rotasi/1.0"})
    r.raise_for_status()
    PDF.write_bytes(r.content)


def sayfayi_ciz():
    import pypdfium2 as pdfium
    doc = pdfium.PdfDocument(str(PDF))
    return np.asarray(doc[SAYFA].render(scale=OLCEK).to_pil().convert("RGB"))


def kesisim_bul(gri, x0, y0, r=25):
    """Kesisim isaretinin merkezi: pencerede en uzun koyu satir ve sutun."""
    w = gri[y0 - r:y0 + r, x0 - r:x0 + r] < 80
    return x0 - r + int(w.sum(0).argmax()), y0 - r + int(w.sum(1).argmax())


# Benzerlik donusumu (y asagi): E = a*x + c*y + tx ;  N = c*x - a*y + ty
def piksel_utm(p, x, y):
    a, c, tx, ty = p
    return a * x + c * y + tx, c * x - a * y + ty


def utm_piksel(p, E, N):
    a, c, tx, ty = p
    det = a * a + c * c
    dx, dy = E - tx, N - ty
    return (a * dx + c * dy) / det, (c * dx - a * dy) / det


def donusum_uydur(gri):
    from pyproj import Transformer
    t = Transformer.from_crs(4326, UTM, always_xy=True)
    A, b, noktalar = [], [], []
    for (x0, y0), (lon, lat) in KESISIMLER:
        x, y = kesisim_bul(gri, x0, y0)
        E, N = t.transform(lon, lat)
        A += [[x, y, 1, 0], [-y, x, 0, 1]]
        b += [E, N]
        noktalar.append((x, y))
    p, *_ = np.linalg.lstsq(np.array(A, float), np.array(b), rcond=None)
    E, N = piksel_utm(p, *np.array(noktalar, float).T)
    hedef = np.array(b).reshape(-1, 2)
    artik = float(np.sqrt(np.mean((E - hedef[:, 0]) ** 2 + (N - hedef[:, 1]) ** 2)))
    return p, artik, noktalar


def datum_duzelt(p, rgb):
    """Haritadaki siyah ilce sinirlarini OSM sinirlariyla cakistiran oteleme."""
    L = rgb.mean(2)
    koyu = (L < 70) & (np.ptp(rgb, axis=2) < 40)
    uzaklik = ndimage.distance_transform_edt(~koyu)
    il = gpd.read_file(RAW / "osm" / "istanbul_ilceler.geojson").to_crs(UTM)
    hat = il[il["ilce"].isin(SINIR_ILCELERI)].boundary.union_all()
    pts = np.array([hat.interpolate(f, normalized=True).coords[0]
                    for f in np.linspace(0, 1, 8000)])

    def maliyet(q):
        x, y = utm_piksel(p + np.array([0, 0, q[0], q[1]]), pts[:, 0], pts[:, 1])
        m = (x > 0) & (y > 0) & (x < rgb.shape[1] - 1) & (y < rgb.shape[0] - 1)
        return float(np.mean(np.minimum(uzaklik[y[m].astype(int), x[m].astype(int)], 15)))

    izgara = [(maliyet((dx, dy)), dx, dy) for dx in range(-400, 401, 25)
              for dy in range(-400, 401, 25)]
    _, dx, dy = min(izgara)
    r = optimize.minimize(maliyet, [dx, dy], method="Nelder-Mead",
                          options={"xatol": 2, "fatol": 1e-3})
    return (p + np.array([0, 0, r.x[0], r.x[1]]), r.x, maliyet((0, 0)), float(r.fun))


def siniflandir(rgb):
    import colorsys  # noqa: F401  (yalnizca belge: HSV donusumu asagida vektorel)
    r, g, b = [rgb[..., i] / 255 for i in range(3)]
    mx, mn = np.max(rgb, 2) / 255, np.min(rgb, 2) / 255
    fark = np.where(mx - mn == 0, 1e-9, mx - mn)
    ton = np.select([mx == r, mx == g], [(g - b) / fark % 6, (b - r) / fark + 2],
                    (r - g) / fark + 4) * 60
    doy = np.where(mx == 0, 0, (mx - mn) / np.where(mx == 0, 1, mx))
    sinif = np.zeros(rgb.shape[:2], np.uint8)
    for s in SINIFLAR.values():
        m = np.zeros_like(sinif, bool)
        for a, b_ in s["ton"]:
            m |= (ton >= a) & (ton < b_)
        sinif[m & (doy >= s["doygunluk"]) & (mx > 0.35)] = s["kod"]
    # Gurultu temizligi: her sinifta kucuk lekeleri at, sonra kucuk delikleri kapat
    temiz = np.zeros_like(sinif)
    for s in SINIFLAR.values():
        m = ndimage.binary_opening(sinif == s["kod"], iterations=2)
        etiket, n = ndimage.label(m)
        if n:
            boyut = ndimage.sum(m, etiket, range(1, n + 1))
            m = np.isin(etiket, 1 + np.flatnonzero(boyut >= MIN_PIKSEL))
        m = ndimage.binary_closing(m, iterations=2)
        temiz[m & (temiz == 0)] = s["kod"]
    return temiz


def poligonlar(sinif, p):
    a, c, tx, ty = p
    # piksel (sutun, satir) -> UTM: E = a*x + c*y + tx ; N = c*x - a*y + ty
    tr = Affine(a, c, tx, c, -a, ty)
    kod_ad = {v["kod"]: k for k, v in SINIFLAR.items()}
    kayit = [{"sinif": kod_ad[int(v)], "aciklama": SINIFLAR[kod_ad[int(v)]]["aciklama"],
              "geometry": shape(g)}
             for g, v in features.shapes(sinif, mask=sinif > 0, transform=tr)]
    g = gpd.GeoDataFrame(kayit, crs=UTM)
    g["geometry"] = g.buffer(0)
    g = g.dissolve("sinif", as_index=False, aggfunc="first").explode(index_parts=False)
    g["alan_m2"] = g.area.round()
    return g.to_crs(4326)


def kontrol_resmi(rgb, p, g):
    im = Image.fromarray(rgb.copy())
    dr = ImageDraw.Draw(im)
    mah = gpd.read_file(RAW / "osm" / "istanbul_mahalleler.geojson").to_crs(UTM)
    z = mah[mah["ilce"] == "Zeytinburnu"]
    for geom in z.geometry:
        for poly in getattr(geom, "geoms", [geom]):
            x, y = utm_piksel(p, *np.array(poly.exterior.coords).T)
            dr.line(list(zip(x, y)), fill=(0, 140, 255), width=3)
    for geom in g.to_crs(UTM).geometry:
        for poly in getattr(geom, "geoms", [geom]):
            x, y = utm_piksel(p, *np.array(poly.exterior.coords).T)
            dr.line(list(zip(x, y)), fill=(0, 0, 0), width=1)
    b = z.total_bounds
    x0, y0 = utm_piksel(p, b[0], b[3])
    x1, y1 = utm_piksel(p, b[2], b[1])
    k = im.crop((int(min(x0, x1)) - 250, int(min(y0, y1)) - 150,
                 int(max(x0, x1)) + 450, int(max(y0, y1)) + 120))
    yol = ORNEK / "sivilasma_sayisallastirma_kontrol.png"
    k.save(yol)
    return yol


def main():
    CIKTI.mkdir(parents=True, exist_ok=True)
    log("1/4 - IBB raporu ve harita sayfasi...")
    pdf_indir()
    rgb = sayfayi_ciz()
    gri = rgb.mean(2)
    log("2/4 - Kesisim isaretlerinden donusum uyduruluyor...")
    p, artik, noktalar = donusum_uydur(gri)
    log(f"   kesisimler (piksel): {noktalar}; artik {artik:.1f} m; "
        f"olcek {np.hypot(p[0], p[1]):.2f} m/piksel")
    p, oteleme, once, sonra = datum_duzelt(p, rgb.astype(float))
    log(f"   datum/oteleme duzeltmesi: dE {oteleme[0]:+.0f} m, dN {oteleme[1]:+.0f} m "
        f"(ilce sinirlari Chamfer: {once:.1f} -> {sonra:.1f} piksel)")
    log("3/4 - Renk siniflandirma ve poligonlastirma...")
    g = poligonlar(siniflandir(rgb), p)
    yol = CIKTI / "ibb_avrupa_guney_sivilasma.geojson"
    g.to_file(yol, driver="GeoJSON")
    ozet = g.to_crs(UTM).assign(a=lambda d: d.area).groupby("sinif")["a"].sum() / 1e6
    log("   " + ", ".join(f"{k}: {v:.2f} km2" for k, v in ozet.items()))
    log("4/4 - Kontrol resmi...")
    resim = kontrol_resmi(rgb, p, g)
    (CIKTI / "sayisallastirma.json").write_text(json.dumps({
        "kaynak": PDF_URL, "sayfa": SAYFA + 1, "olcek": OLCEK,
        "donusum_utm35n": {"a": p[0], "c": p[1], "tx": p[2], "ty": p[3],
                           "aciklama": "E = a*x + c*y + tx ; N = c*x - a*y + ty"},
        "kesisim_artigi_m": round(artik, 1),
        "datum_otelemesi_m": [round(float(v), 1) for v in oteleme],
        "chamfer_piksel": [round(once, 2), round(sonra, 2)],
        "alan_km2": {k: round(float(v), 3) for k, v in ozet.items()}},
        ensure_ascii=False, indent=2), encoding="utf-8")
    log(f"\nTAMAM: {yol.relative_to(PROJE)}  |  kontrol: {resim.relative_to(PROJE)}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
