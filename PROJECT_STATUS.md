# PROJECT_STATUS.md — Proje durumu

Son güncelleme: 2026-12-24 (Codex). Kurallar: `AGENTS.md`, görevler: `TASKS.md`.

## Şu anki durum

- 03–10 analizleri iki ilçe için de çalıştırıldı (2026-12-22/23). README, teknik rapor ve PDF yayında.
- Panel yayında: https://istanbul-deprem.streamlit.app/ (`main` dalından güncellenir). 2026-12-24'te gönderilen değişiklikler siteye kendiliğinden ulaşmadı, share.streamlit.io'dan **Reboot** gerekti. Panel verisi ya da kodu `main`'e girince canlı siteyi kontrol et.
- X-02 için medyan ve grafik testleri eklendi. Çalıştırmak için `python -m unittest discover -s tests` kullanın. Genel test altyapısı X-01 kapsamında.
- X-02 Claude tarafından incelendi. Kodun geri kalanı bağımsız olarak incelenmedi (X-05).

## Ana sonuçlar

Çok ağır hasarlı binalara ilk 72 saatte ulaşma; "en ağır hasarlı önce", 100 tekrar. Kaynak: `data/processed/<ilce>_dagitim_ozet.csv`.

| Kapasite | Kadıköy | Zeytinburnu |
|---|---|---|
| Yalnız nöbetçi | %41 | %6 |
| + izinli personel | %84 | %12 |
| + 10 dış ekip, karayolu | %100 | %19 |
| + 10 dış ekip, deniz | %100 | %26 |
| izinli + belediye ekibi | – | %24 |

| Ölçü | Kadıköy | Zeytinburnu |
|---|---|---|
| İlçe içi yol parçalarında ortalama kapanma olasılığı | %3,9 | %7,3 |
| İndirilen tüm ağda ortalama kapanma olasılığı | %3,0 | %9,1 |
| Analizdeki doğrulanmış toplanma alanı | 138 | 17 |

## Bilinen hatalar

H-1, H-2 (belge kısmı), H-3 ve H-4 düzeltildi ve `main`'e alındı (2026-12-24). H-2'nin simülasyon kısmı X-03'te açık. Canlı panel H-4'ün doğru değerini (> 240 saat) gösteriyor (C-05).

| No | Hata | Etki | Görev |
|---|---|---|---|
| H-1 | Belgelerde "ilçe içi kapanma" için Kadıköy'ün tüm ağ değeri (%3,0) Zeytinburnu'nun ilçe içi değeriyle (%7,3) karşılaştırılmış | Fark 2,5 kat yazıyor, doğrusu 1,9 kat | C-02 |
| H-2 | Belgeler dış yardım ile belediye ekibinin birlikte etkisi hakkında sonuç yazıyor; bu birleşim hiç simüle edilmedi | Dayanaksız iddia | C-03, X-03 |
| H-3 | Teknik rapor kaynakçasında Korkmazyürek vd. (2025) için yazar adlarının baş harfleri ve başlık yanlış. Doğrusu: Burak Korkmazyürek, Sümeyye Kahraman, Erkan Polat, "Earthquake-Resilient Housing Setback Distances and Open Road Networks for Sustainable Urbanization: A Case Study in Elbistan (Türkiye)". Geosciences 14(11):312 künyesinde yazar ve başlık eksik: Petala ve Klimis, "Fragility of Highway Embankments Exposed to Permanent Deformations Due to Underlying Fault Rupture" | Hatalı künye (DOI'ler doğru) | C-04 |
| H-4 | X-02 ile medyan, güven aralığı, en kötü %5 süre hesabı ve grafik düzeltildi. Zeytinburnu’nda 2.000 tekrarın 1.919’unda medyan 240 saat içinde gözlenemedi. Önceki 230 saat yalnızca kalan 81 tekrara dayanıyordu. | Yerel Monte Carlo ekranında > 240 saat doğrulandı. 72 saatlik ortalama %11,9 olarak kaldı. | X-02, C-05 |

## Dikkat edilecekler

- Zeytinburnu'nun 33 toplanma alanından 13'ü konumlandırılamadı, 3'ü doğrulanamadı. 17 alanla hesaplanan oranlarda bir alan yaklaşık %6 eder.
- Zeytinburnu dağıtım Monte Carlo'su 2.000 tekrar: 700'ü ana rastgele akıştan, 1.300'ü beş ayrı akıştan (`akis` kolonu).
- İstasyon başına ekip sayıları resmî değil, İstanbul toplamından tahmin.
- Paralel koşularda sınır bellek: 05 ve 09 süreçleri yaklaşık 0,7–1,4 GB kullanıyor.

## Son değişiklikler

| Tarih | Araç | Değişiklik |
|---|---|---|
| 2026-12-24 | Claude | Panel, veri dosyaları değişince önbelleğini kendiliğinden boşaltıyor (C-05) |
| 2026-12-24 | Codex | Monte Carlo medyanı 240 saati aşan tekrarları da sayıyor (X-02) |
| 2026-12-24 | Claude | README ve teknik raporda kapanma karşılaştırması, simüle edilmemiş iddia ve kaynakça düzeltildi, `main`'e birleştirildi |
| 2026-12-24 | Claude | Ortak çalışma altyapısı `main`'e birleştirildi |
| 2026-12-23 | Claude | Zeytinburnu uygulaması, yeni enkaz modeli, canlı panel bağlantısı, README görselleri |
