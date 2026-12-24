# TASKS.md — Görev listesi

Kurallar: `AGENTS.md`. Durumlar: `Bekliyor` · `Devam ediyor` · `İncelemede` · `Tamamlandı` · `Engellendi`.

- Kimlikler: `C-..` Claude, `X-..` Codex. Yeni görev kendi tablonun sonuna eklenir, kimlik yeniden kullanılmaz.
- `İncelemede`: iş bitti ve dal gönderildi, `main`'e birleştirilmedi. `Tamamlandı`: `main`'de.
- Bekleyen görevler öneridir; sırayı kullanıcı belirler.

## Claude — dashboard, arayüz, haritalar, veri hazırlama

| No | Görev | Durum | Dal | Bitti sayılması için |
|---|---|---|---|---|
| C-01 | Ortak çalışma altyapısı (bu dosyalar) | Tamamlandı | `claude/ortak-calisma-altyapisi` | Beş dosya `main`'de |
| C-02 | README ve teknik raporda ilçe içi yol kapanma karşılaştırmasını düzelt: Kadıköy %3,0 değil **%3,9**, fark 2,5 değil **1,9 kat** (PROJECT_STATUS, H-1) | Tamamlandı | `claude/belge-duzeltmeleri` | Tüm geçişler düzeltildi, PDF yenilendi |
| C-03 | "Dış yardım ve belediye ekibi birlikte bile yetmiyor" ifadesini kaldır ya da X-03 sonucuna bağla (H-2) | Tamamlandı | `claude/belge-duzeltmeleri` | Belgelerde simüle edilmemiş senaryo iddiası yok |
| C-04 | Kaynakçayı düzelt: Korkmazyürek vd. adları ve başlığı, Geosciences künyesi (H-3) | Tamamlandı | `claude/belge-duzeltmeleri` | Künyeler DOI kaydıyla aynı |
| C-05 | X-02'den sonra panelde Zeytinburnu Monte Carlo medyanını "> 240 saat" göster (H-4) | Tamamlandı (X-02 ile; panel kodu değişmedi) | `claude/x-02-birlestirme` | Panel ve README tutarlı |
| C-06 | Belgelerdeki eski depo adresini yenile (README, teknik rapor) | Bekliyor | – | Eski ad geçmiyor |
| C-07 | Zeytinburnu'nun konumlandırılamayan 13 toplanma alanını tamamla | Bekliyor | – | Alanlar kaynağıyla konumlandırıldı; X-04 için bildirildi |
| C-08 | Panelin Harita sekmesindeki "ortalama kapanan yol payı" ilçe + 700 m çevreyi kapsıyor (Kadıköy %3,6, Zeytinburnu %9,2); belgelerdeki ilçe içi değerlerle (%3,9 / %7,3) uyumlu hale getir ya da kapsamını yaz | Bekliyor | – | Panel ve belgeler aynı tanımı kullanıyor |
| C-09 | `docs/README.pdf` ve `docs/README.html` Zeytinburnu öncesinden kalma; yenile ya da kaldır | Bekliyor | – | PDF güncel README ile aynı ya da depoda yok |

## Codex — algoritmalar, simülasyonlar, doğrulama, testler, inceleme

| No | Görev | Durum | Dal | Bitti sayılması için |
|---|---|---|---|---|
| X-01 | Test altyapısı kur (`tests/`, pytest): kapanma olasılığı, enkaz yayılma, sıvılaşma ve ekip dağıtımı için küçük, hızlı testler | Bekliyor | – | Testler tek komutla geçiyor, komut AGENTS.md'de |
| X-02 | `src/09` medyan ilk ulaşma hesabını düzelt: sonsuz değerler atılıyor (H-4) | Tamamlandı | `codex/x-02-monte-carlo-medyan` | Sonsuz medyan doğru raporlanıyor, testi var, `05_yakinsama.csv` yenilendi |
| X-03 | "Belediye ekibi + dış takviye" kapasite senaryosunu değerlendir (H-2) | Bekliyor | – | Senaryo çalıştırıldı ya da gerekçesiyle reddedildi |
| X-04 | C-07 sonrası Zeytinburnu erişilebilirliğini yeniden hesapla | Engellendi (C-07) | – | 03 ve 09 çıktıları yenilendi |
| X-05 | Bağımsız inceleme: enkaz yayılma modeli, sıvılaşma hesabı, `simule_et` | Bekliyor | – | Bulgular görev olarak yazıldı |
| X-06 | `src/10_model_dogrulama.py` satır 291'deki yorumda makale numarası yanlış: Byun & D'Ayala 2022, Sci Rep 12:8231 değil **12:8188** | Bekliyor | – | Yorum DOI kaydıyla aynı |
