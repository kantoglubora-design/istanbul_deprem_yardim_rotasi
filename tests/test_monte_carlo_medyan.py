"""Dağıtım simülasyonunda süre ufkunun medyanlara etkisi (X-02)."""
import importlib.util
from pathlib import Path
import unittest

import numpy as np
import pandas as pd

DOSYA = Path(__file__).resolve().parents[1] / "src" / "09_monte_carlo_yakinsama.py"
spec = importlib.util.spec_from_file_location("yakinsama", DOSYA)
mc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mc)


class MedyanTesti(unittest.TestCase):
    def olc(self, sureler):
        d = pd.DataFrame({
            "cok_agir_medyan_saat": sureler,
            "cok_agir_72s": 0.25,
            "cok_agir_ort_saat": 60.0,
            "olay_cok_agir": 4,
            "cok_agir_ulasilamaz": 0.25,
        })
        return mc.bolum_b_olcumler(d, len(d), np.random.default_rng(2))

    def test_ufku_asan_cogunluk(self):
        o = self.olc([61.] + [np.inf] * 19)
        for alan in ("ilk_ulasma_medyan_saat", "ilk_ulasma_med_ga_alt",
                     "ilk_ulasma_med_ga_ust", "en_kotu5_medyan_ulasma_saat"):
            self.assertEqual(o[alan], np.inf)
        self.assertEqual(o["cok_agir_72s_ort"], 0.25)

    def test_az_sayida_sonsuz_ust_siniri_etkiler(self):
        o = self.olc([10., 20., 30., np.inf, np.inf])
        self.assertEqual(o["ilk_ulasma_medyan_saat"], 30.)
        self.assertEqual(o["ilk_ulasma_med_ga_ust"], np.inf)
        self.assertEqual(o["en_kotu5_medyan_ulasma_saat"], np.inf)

    def test_sonlu_sureler(self):
        o = self.olc([10., 20., 30., 40.])
        self.assertEqual(o["ilk_ulasma_medyan_saat"], 25.)
        self.assertEqual(o["en_kotu5_medyan_ulasma_saat"], 40.)

    def test_hicbir_tekrarda_hedefe_ulasilmiyor(self):
        o = self.olc([np.inf] * 5)
        self.assertEqual(o["ilk_ulasma_medyan_saat"], np.inf)
        self.assertEqual(o["ilk_ulasma_med_ga_alt"], np.inf)
        self.assertEqual(o["ilk_ulasma_med_ga_ust"], np.inf)

    def test_eksik_veri_sonsuz_sureden_farklidir(self):
        o = self.olc([np.nan, 10., 20., np.inf])
        self.assertEqual(o["ilk_ulasma_medyan_saat"], 20.)
        self.assertEqual(mc.saat_metni(o["en_kotu5_medyan_ulasma_saat"]), "> 240")

    def test_sonsuz_medyan_grafigi(self):
        from tempfile import TemporaryDirectory
        from unittest.mock import patch

        y = pd.DataFrame([self.olc([np.inf] * 10)])
        with TemporaryDirectory() as dizin:
            with patch.object(mc, "PROJE", Path(dizin)), patch.object(mc, "ORNEK", Path(dizin)):
                mc.ciz(None, None, y, None)
                self.assertTrue(any(Path(dizin).glob("*.png")))
