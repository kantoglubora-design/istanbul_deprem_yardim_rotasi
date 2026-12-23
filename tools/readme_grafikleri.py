# -*- coding: utf-8 -*-
"""
README icin ozet sonuc grafikleri -> docs/img/

    python tools/readme_grafikleri.py

Her ilce icin (Kadikoy: sonuc_*.png, diger ilceler: <slug>_sonuc_*.png):
  - mahalle ozeti (risk, itfaiye erisimi, 72 saatte kurtarma)
  - toplanma alanlarina itfaiye erisim suresi
  - tsunami senaryolari karsilastirmasi
Ayrica iki ilcenin karsilastirmasi: ilce_karsilastirma.png

Girdi: data/processed/ altindaki 03 / 05 / 07 ciktilari.
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.ticker import PercentFormatter  # noqa: E402

PROJE = Path(__file__).resolve().parent.parent
PROC = PROJE / "data" / "processed"
CIKTI = PROJE / "docs" / "img"
CIKTI.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(PROJE / "src"))
from ilce import AYARLAR  # noqa: E402

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.alpha": 0.25, "axes.axisbelow": True})
MAVI, KIRMIZI, GRI, TURUNCU, YESIL, MOR = ("#2b6cb0", "#c53030", "#a0aec0", "#dd6b20",
                                           "#2f855a", "#6b46c1")
NOT_RENK = "#4a5568"


def kaydet(fig, ad):
    yol = CIKTI / ad
    fig.savefig(yol, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("kaydedildi:", yol)


def dosya_adi(slug, ad):
    """Kadikoy eski adlari korur; diger ilceler slug onekiyle."""
    return ad if slug == "kadikoy" else f"{slug}_{ad}"


def tsunami_dizini(slug):
    return PROC / "tsunami" if slug == "kadikoy" else PROC / "tsunami" / slug


def saat_metni(s):
    return "medyan > 240 sa" if not np.isfinite(s) else f"medyan {s:.0f} sa"


# ---------------------------------------------------------------- 1) Mahalle ozeti
def mahalle_ozeti(ilce, slug):
    e = pd.read_csv(PROC / f"{slug}_mahalle_erisim.csv", encoding="utf-8-sig")
    d = pd.read_csv(PROC / f"{slug}_dagitim_mahalle.csv", encoding="utf-8-sig")
    m = e.merge(d[["mahalle", "cok_agir_72s", "cok_agir_medyan"]], on="mahalle")
    m = m.sort_values("risk_skoru")
    y = np.arange(len(m))

    fig, ax = plt.subplots(1, 3, figsize=(13, 0.3 * len(m) + 1.8), sharey=True)
    ax[0].barh(y, m["risk_skoru"], color=MAVI)
    ax[0].set_title("Risk skoru (0–1)")
    ax[0].set_yticks(y, m["mahalle"])

    ax[1].barh(y, m["itf_p90_dk"], color=TURUNCU, label="p90 (kötü durum)")
    ax[1].scatter(m["itf_medyan_dk"], y, color="black", s=14, zorder=3, label="medyan")
    ax[1].axvline(10, color=KIRMIZI, ls="--", lw=1)
    ax[1].text(10, len(m) - 0.3, " 10 dk eşiği", color=KIRMIZI, fontsize=8, va="top")
    ax[1].set_title("İtfaiye ulaşım süresi (dk)")
    ax[1].legend(loc="center right", fontsize=8, frameon=False)

    renk = [KIRMIZI if v < 0.5 else TURUNCU if v < 0.8 else YESIL for v in m["cok_agir_72s"]]
    ax[2].barh(y, m["cok_agir_72s"], color=renk)
    for yi, (o, s) in enumerate(zip(m["cok_agir_72s"], m["cok_agir_medyan"])):
        ax[2].text(o + 0.01, yi, saat_metni(s), va="center", fontsize=7.5, color=NOT_RENK)
    ax[2].set_xlim(0, 1.35)
    ax[2].set_xticks([0, 0.25, 0.5, 0.75, 1.0])
    ax[2].xaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
    ax[2].set_title("72 saatte ulaşılan çok ağır hasarlı bina")
    fig.suptitle(f"{ilce} mahalleleri: risk, itfaiye erişimi ve kurtarma "
                 "(İBB Mw 7.5, izinli personel + en ağır bina önce)", fontsize=12, x=0.02, ha="left")
    fig.text(0.02, -0.01, "Kaynak: src/03 (1.000 senaryo) ve src/05 (100 tekrar) çıktıları. "
             "Yollar dakikalar düzeyinde gecikme yaratır; asıl darboğaz ekip sayısıdır.",
             fontsize=8, color=NOT_RENK)
    fig.tight_layout()
    kaydet(fig, dosya_adi(slug, "sonuc_mahalle_ozeti.png"))


# ---------------------------------------------------------------- 2) Toplanma alanlari
def toplanma_erisim(ilce, slug):
    fig, ax = plt.subplots(figsize=(10, 4.2))
    kutular = np.arange(0, 10.5, 0.5)
    n_alan = 0
    for ek, ad, renk in [("", "Deprem (tsunami yok)", MAVI),
                         ("_tsunami_LSY", "Deprem + tsunami LSY", KIRMIZI)]:
        t = pd.read_csv(PROC / f"{slug}_toplanma_erisim{ek}.csv", encoding="utf-8-sig")
        t = t[t["dogrulandi"] == True]  # noqa: E712
        n_alan = len(t)
        s90 = t["itf_p90_dk"].replace([np.inf, -np.inf], np.nan)
        sonlu = s90.dropna()
        ek_not = f", {s90.isna().sum()} alan p90'da ulaşılamaz" if s90.isna().any() else ""
        ax.hist(s90.fillna(10).clip(upper=10), bins=kutular, alpha=0.6, color=renk,
                label=f"{ad} — ort. {sonlu.mean():.1f} dk, en kötü {sonlu.max():.1f} dk{ek_not}")
    ax.axvline(7, color=GRI, ls="--", lw=1)
    ax.set_xlabel("İtfaiyenin toplanma alanına ulaşma süresi, p90 (dk)  —  son sütun: 10 dk üstü / ulaşılamaz")
    ax.set_ylabel("Toplanma alanı sayısı")
    ax.set_title(f"{ilce}: {n_alan} doğrulanmış toplanma alanının itfaiye erişim süresi "
                 "(senaryoların %90'ında bu süre veya daha kısa)", fontsize=10.5, loc="left")
    ax.legend(frameon=False, fontsize=9, loc="upper right")
    fig.tight_layout()
    kaydet(fig, dosya_adi(slug, "sonuc_toplanma_erisim.png"))


# ---------------------------------------------------------------- 3) Tsunami karsilastirmasi
def tsunami_karsilastirma(ilce, slug):
    k = pd.read_csv(tsunami_dizini(slug) / "karsilastirma_dagitim.csv", encoding="utf-8-sig")
    k = k[k["politika"] == "en_agir_once"]
    sira = ["tsunami yok", "PIN yol", "PIN yol+bina", "LSBC yol", "LSBC yol+bina", "LSY yol",
            "LSY yol+bina (düşük kırılg.)", "LSY yol+bina", "LSY yol+bina (yüksek kırılg.)"]
    kap = [("nobetci", "Yalnız nöbetçi", GRI), ("izinli_cagrisi", "İzinli personel çağrılır", MAVI),
           ("dis_takviye", "Dış takviye (karayolu)", YESIL),
           ("deniz_takviye", "Dış takviye (deniz)", TURUNCU)]
    p = k.pivot(index="varyant", columns="kapasite", values="cok_agir_72s").reindex(sira)
    xmax = min(1.05, max(0.35, float(np.nanmax(p.values)) * 1.25))
    fig, ax = plt.subplots(figsize=(11, 5.5))
    y = np.arange(len(sira))
    h = 0.2
    for i, (kod, ad, renk) in enumerate(kap):
        ax.barh(y + (i - 1.5) * h, p[kod], height=h, color=renk, label=ad)
    ax.set_yticks(y, [s.replace("kırılg.", "kırılganlık") for s in sira])
    ax.invert_yaxis()
    ax.xaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
    ax.set_xlim(0, xmax)
    ax.set_xlabel("72 saatte ulaşılan çok ağır hasarlı bina oranı")
    baslik = ("Tsunami senaryoları: yol + iskele kaybı tek başına küçük, bina hasarı eklenince büyük etki"
              if slug == "kadikoy" else
              f"{ilce} tsunami senaryoları: etki deprem hasarının yanında küçük; "
              "liman taşkında kalınca deniz takviyesi zayıflıyor")
    ax.set_title(baslik, fontsize=11, loc="left")
    ax.legend(frameon=False, fontsize=8.5, loc="lower right")
    fig.text(0.01, -0.02, "Politika: en ağır hasarlı bina önce. 'yol' = taşkın yolları ve iskeleleri kapatır; "
             "'yol+bina' = su basan binalarda ek kurtarma talebi. Kaynak: src/07_tsunami_karsilastirma.py",
             fontsize=8, color=NOT_RENK)
    fig.tight_layout()
    kaydet(fig, dosya_adi(slug, "sonuc_tsunami_karsilastirma.png"))


# ---------------------------------------------------------------- 4) Iki ilce karsilastirmasi
def ilce_karsilastirma(ilceler):
    kap = [("nobetci", "Yalnız nöbetçi"), ("izinli_cagrisi", "+ izinli personel"),
           ("belediye_ekibi", "+ izinli + belediye ekibi"),
           ("dis_takviye", "+ 10 dış ekip (karayolu)"), ("deniz_takviye", "+ 10 dış ekip (deniz)")]
    renk = {"Kadıköy": MAVI, "Zeytinburnu": KIRMIZI}
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.8), gridspec_kw={"width_ratios": [1.5, 1]})

    y = np.arange(len(kap))
    h = 0.38
    for i, (ilce, slug) in enumerate(ilceler):
        o = pd.read_csv(PROC / f"{slug}_dagitim_ozet.csv", encoding="utf-8-sig")
        o = o[o["politika"] == "en_agir_once"].set_index("kapasite")
        deg = [o.loc[k, f"{slug}_cok_agir_72s_oran_ort"] if k in o.index else np.nan for k, _ in kap]
        cub = ax[0].barh(y + (i - 0.5) * h, deg, height=h, color=renk.get(ilce, GRI), label=ilce)
        for c, v in zip(cub, deg):
            if np.isfinite(v):
                ax[0].text(v + 0.01, c.get_y() + c.get_height() / 2, f"%{100 * v:.0f}",
                           va="center", fontsize=8.5, color=NOT_RENK)
            else:
                ax[0].text(0.01, c.get_y() + c.get_height() / 2, "senaryo yok",
                           va="center", fontsize=7.5, color=GRI)
    ax[0].set_yticks(y, [a for _, a in kap])
    ax[0].invert_yaxis()
    ax[0].set_xlim(0, 1.12)
    ax[0].xaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
    ax[0].set_title("Çok ağır hasarlı binalara ilk 72 saatte ulaşma\n(en ağır hasarlı bina önce)",
                    fontsize=10.5, loc="left")
    ax[0].legend(frameon=False, fontsize=9, loc="lower right")

    # Hasar ve yol olcutleri (Kadikoy = 1'e gore degil, mutlak degerler etiketli)
    olcu = []
    for ilce, slug in ilceler:
        r = pd.read_csv(PROC / "istanbul_mahalle_risk.csv", encoding="utf-8-sig")
        r = r[r["ilce"] == ilce]
        t = pd.read_csv(PROC / f"{slug}_toplanma_erisim.csv", encoding="utf-8-sig")
        t = t[t["dogrulandi"] == True]  # noqa: E712
        olcu.append({"ilce": ilce,
                     "Çok ağır hasarlı bina oranı": r["cok_agir_hasarli_bina_sayisi"].sum()
                     / r["toplam_bina"].sum(),
                     "Toplanma alanlarına p90 (dk)": t["itf_p90_dk"].replace(np.inf, np.nan).mean()})
    olcu = pd.DataFrame(olcu).set_index("ilce")
    x = np.arange(len(olcu.columns))
    for i, ilce in enumerate(olcu.index):
        deg = olcu.loc[ilce].to_numpy(float)
        oran = deg / olcu.max().to_numpy(float)
        cub = ax[1].bar(x + (i - 0.5) * h, oran, width=h, color=renk.get(ilce, GRI), label=ilce)
        for c, v, ad in zip(cub, deg, olcu.columns):
            etiket = f"%{100 * v:.1f}" if "oranı" in ad else f"{v:.1f} dk"
            ax[1].text(c.get_x() + c.get_width() / 2, c.get_height() + 0.02, etiket,
                       ha="center", fontsize=8.5, color=NOT_RENK)
    ax[1].set_xticks(x, olcu.columns)
    ax[1].set_yticks([])
    ax[1].set_ylim(0, 1.2)
    ax[1].set_title("Hasar 4 kat fazla, yol erişimi ise iki ilçede de dakikalar ölçeğinde",
                    fontsize=10.5, loc="left")
    fig.text(0.01, -0.03, "Kaynak: İBB Mw 7.5 senaryosu; src/03 (1.000 senaryo), src/05 (100 tekrar). "
             "Belediye ekibi senaryosu yalnızca Zeytinburnu için tanımlı.", fontsize=8, color=NOT_RENK)
    fig.tight_layout()
    kaydet(fig, "ilce_karsilastirma.png")


if __name__ == "__main__":
    ilceler = [(ad, a["slug"]) for ad, a in AYARLAR.items()
               if (PROC / f"{a['slug']}_dagitim_mahalle.csv").exists()]
    for ilce, slug in ilceler:
        mahalle_ozeti(ilce, slug)
        toplanma_erisim(ilce, slug)
        tsunami_karsilastirma(ilce, slug)
    if len(ilceler) > 1:
        ilce_karsilastirma(ilceler)
