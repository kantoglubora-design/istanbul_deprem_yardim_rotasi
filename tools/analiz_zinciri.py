# -*- coding: utf-8 -*-
"""
Bir ilcenin tum analiz ciktilarini sirayla yeniden uretir (03 -> 10).

Veri hazirligi (00, 00b, 00c, 01) bu zincirin disindadir; once onlar
calistirilmis olmalidir. Her adim ayri surec olarak calisir, ciktisi
logs/<ilce>_<adim>.log dosyasina yazilir; bir adim basarisiz olursa zincir durur.

Kullanim:
    python tools/analiz_zinciri.py --ilce Zeytinburnu
    python tools/analiz_zinciri.py --ilce Kadıköy --atla 08 09
    python tools/analiz_zinciri.py --ilce Zeytinburnu --yalniz 03 04 05
"""

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

PROJE = Path(__file__).resolve().parent.parent
LOG = PROJE / "logs"

TSU = ["PIN", "LSBC", "LSY"]
ADIMLAR = [
    ("03", [["src/03_rota_analizi.py"]]
     + [["src/03_rota_analizi.py", "--tsunami", s] for s in TSU]),
    ("04", [["src/04_kapasite_analizi.py"]]),
    ("05", [["src/05_dagitim_simulasyonu.py"]]),
    ("06", [["src/06_tsunami_taskin.py"]]),
    ("05t", [["src/05_dagitim_simulasyonu.py", "--tsunami", s] for s in TSU]
     + [["src/05_dagitim_simulasyonu.py", "--tsunami", s, "--tsunami-bina-yok"]
        for s in TSU]
     + [["src/05_dagitim_simulasyonu.py", "--tsunami", "LSY", "--kirilganlik", k]
        for k in ("dusuk", "yuksek")]),
    ("07", [["src/07_tsunami_karsilastirma.py"]]),
    ("10", [["src/10_model_dogrulama.py", "--yeniden", "--is", "3"]]),  # bellek: kosu basi ~1.5 GB
    ("08", [["src/08_duyarlilik_analizi.py", "--yeniden"]]),
    ("09", [["src/09_monte_carlo_yakinsama.py", "--bolum", "03"],
            ["src/09_monte_carlo_yakinsama.py", "--bolum", "05", "--n-05", "2000"],
            ["src/09_monte_carlo_yakinsama.py", "--bolum", "rapor"]]),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ilce", required=True)
    ap.add_argument("--yalniz", nargs="*", default=None)
    ap.add_argument("--atla", nargs="*", default=[])
    a = ap.parse_args()
    LOG.mkdir(exist_ok=True)
    env = {**os.environ, "DEPREM_ILCE": a.ilce, "PYTHONIOENCODING": "utf-8"}
    for k in ("DEPREM_PARAMETRE", "DEPREM_DUZEY", "DEPREM_SENARYO",
              "DEPREM_KAPANMA_MODELI", "DEPREM_ENKAZ_MODELI"):
        env.pop(k, None)
    etiket = a.ilce.casefold().translate(str.maketrans("çğıöşü", "cgiosu"))
    for ad, komutlar in ADIMLAR:
        if (a.yalniz and ad not in a.yalniz) or ad in a.atla:
            continue
        for i, komut in enumerate(komutlar):
            log = LOG / f"{etiket}_{ad}_{i}.log"
            t0 = time.time()
            print(f"[{time.strftime('%H:%M:%S')}] {a.ilce} {ad}: {' '.join(komut)}",
                  flush=True)
            with open(log, "w", encoding="utf-8") as f:
                r = subprocess.run([sys.executable, "-X", "utf8", *komut], cwd=PROJE,
                                   env=env, stdout=f, stderr=subprocess.STDOUT)
            print(f"           -> {'TAMAM' if r.returncode == 0 else 'HATA'} "
                  f"({(time.time() - t0) / 60:.1f} dk, {log.relative_to(PROJE)})",
                  flush=True)
            if r.returncode != 0:
                sys.exit(f"{ad} basarisiz; ayrinti: {log}")
    print("ZINCIR TAMAMLANDI", flush=True)


if __name__ == "__main__":
    main()
