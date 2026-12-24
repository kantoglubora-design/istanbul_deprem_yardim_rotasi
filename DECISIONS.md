# DECISIONS.md — Karar kaydı

Kalıcı kararlar burada tutulur. Yeni karar en alta eklenir. Eski karar silinmez; geçersizse durumu `K-xx ile değişti` yapılır.

| No | Tarih | Karar | Gerekçe | Karar veren | Durum |
|---|---|---|---|---|---|
| K-01 | 2026-12 | Model ilçeden bağımsız; ilçe ayarları `src/ilce.py`'de | Kadıköy modelini Zeytinburnu'na uygulamak | Kullanıcı istedi, yapıyı Claude kurdu | Geçerli |
| K-02 | 2026-12 | Varsayılan enkaz modeli bina yüksekliği ve yol genişliğine dayalı yayılma modeli; eskisi `DEPREM_ENKAZ_MODELI=sinif` | Elbistan 2023 saha ölçümleri | Kullanıcı onayladı | Geçerli |
| K-03 | 2026-12 | Zeytinburnu'nda zemin etkisi İBB sıvılaşma haritasından; Kadıköy'de boru hasarı göstergesi | Kadıköy için sayısallaştırılmış harita yok | Kullanıcı istedi | Geçerli |
| K-04 | 2026-12 | Belediye arama kurtarma ekibi (ZAK) ayrı kapasite senaryosu, ana senaryoya katılmaz | Yerel kaynağın etkisini ayrı görmek | Kullanıcı onayladı | Geçerli |
| K-05 | 2026-12-23 | Dağıtım Monte Carlo'su iki ilçede de 2.000 tekrar | İlçeler aynı tekrar sayısıyla karşılaştırılsın | Kullanıcı | Geçerli |
| K-06 | 2026-12 | Çoklu deprem senaryosu seti ertelendi | Kullanıcı "şimdilik değil" dedi | Kullanıcı | Ertelendi |
| K-07 | 2026-12-24 | Claude ve Codex birlikte çalışır: Claude dashboard, arayüz, harita, veri hazırlama; Codex algoritma, simülasyon, doğrulama, test, inceleme | Ortak çalışma | Kullanıcı | Geçerli |
| K-08 | 2026-12-24 | Ayrı dallarda çalışılır, `main`'de doğrudan değişiklik yapılmaz | Mevcut çalışmaları korumak | Kullanıcı | Geçerli |
| K-09 | 2026-12-24 | Ortak kuralların tek kaynağı `AGENTS.md`; `CLAUDE.md` onu içeri alır | Aynı kuralın iki kopyası zamanla ayrışır | Claude önerdi | Birleştirmeyle onaylanır |
| K-10 | 2026-12-24 | Dosya bazında sorumluluk tablosu (`AGENTS.md`) | K-07'yi dosyalara indirmek | Claude önerdi | Birleştirmeyle onaylanır |
