# AGENTS.md — Ortak proje kuralları

Bu dosya **Claude ve OpenAI Codex için ortak kuralların tek kaynağıdır**. Codex bu dosyayı doğrudan okur; Claude `CLAUDE.md` üzerinden içeri alır. Ortak bir kural değişecekse yalnızca burada değiştirilir.

Depo: https://github.com/kantoglubora-design/istanbul_deprem_yardim_rotasi (eski adı `Kadik-y_deprem_yardim_rotasi`; eski adres yönleniyor)

## Proje

Olası İstanbul depreminde itfaiye ve sağlık ekiplerinin toplanma alanlarına ve hasarlı binalara ne kadar sürede ulaşabileceğini modelleyen Python projesi. Uygulanan ilçeler: Kadıköy, Zeytinburnu. Ayrıntı: `README.md`, `docs/teknik_rapor.md`.

## Her görevde izlenecek sıra

1. `git fetch origin` çalıştır.
2. `TASKS.md` ve `PROJECT_STATUS.md` dosyalarını oku. Model davranışını etkileyen işlerde `DECISIONS.md`'yi de oku.
3. `git branch -r` ile diğer aracın açık dallarına bak. Aynı görev ya da aynı dosyalar üzerinde açık dal varsa başlama, kullanıcıya bildir.
4. Güncel `origin/main`'den yeni dal aç.
5. `TASKS.md`'de görevi `Devam ediyor` yap, dal adını yaz.
6. İşi yap ve doğrula.
7. `TASKS.md`'de durumu güncelle. Projenin durumu değiştiyse `PROJECT_STATUS.md`'yi, kalıcı bir karar alındıysa `DECISIONS.md`'yi güncelle.
8. Commit et, dalı gönder, kullanıcıya dal adını ve doğrulama sonucunu bildir.

## Görev dağılımı

| Alan | Sorumlu |
|---|---|
| Dashboard, arayüz, haritalar, veri hazırlama | **Claude** |
| Algoritmalar, simülasyonlar, matematiksel doğrulama, testler, kod inceleme | **Codex** |

Dosya karşılığı:

| Dosyalar | Sorumlu |
|---|---|
| `app/`, `tools/`, `docs/img/`, `src/00*.py`, `src/01*.py`, `data/raw/`, `data/manual/` | Claude |
| `src/03*.py` – `src/10*.py`, `src/parametreler.py`, `data/parametreler.csv`, `tests/` | Codex |
| `src/ilce.py`, `README.md`, `docs/teknik_rapor.md`, `requirements.txt` ve ortak kural dosyaları | Ortak; değişiklik `TASKS.md`'de belirtilir |

- `src/03`–`07` hem hesap yapar hem harita üretir. Hesap kısmı Codex'in, yalnızca görünümü etkileyen harita kodu Claude'undur.
- Diğer aracın alanında hata bulursan düzeltme; `TASKS.md`'ye görev olarak ekle. Kullanıcı açıkça isterse düzeltebilirsin.

## Git kuralları

- **`main` dalında doğrudan değişiklik yapma, `main`'e doğrudan gönderme.** Birleştirme kararı kullanıcınındır.
- Dal adları: `claude/<konu>` ve `codex/<konu>`. Bir dal, bir görev.
- Diğer aracın dalına commit atma, dalını silme veya yeniden yazma. `push --force` kullanma.
- Sana ait olmayan, commit edilmemiş değişiklikleri geri alma, silme ya da kendi commit'ine katma.
- Yalnızca görevle ilgili dosyaları ekle; `git add -A` öncesi `git status` ile kontrol et.
- **İki araç aynı klasörde aynı anda çalışmaz**: biri dal değiştirince diğerinin dosyaları da değişir. Aynı anda çalışılacaksa ayrı klasör kullanılır:

  ```powershell
  git worktree add ../istanbul-deprem-codex -b codex/<konu> origin/main
  ```

- `TASKS.md`'de yalnızca kendi görev satırlarını değiştir; bu, birleştirme çakışmalarını azaltır.
- Şifre, anahtar ve kişisel bilgi (e-posta dahil) commit etme.

## Kod ve veri kuralları

- Kod yorumları ve belgeler Türkçe. Dosyalar UTF-8. Windows'ta `python -X utf8 ...` kullan.
- Hedef ilçe `src/ilce.py`'den gelir (`DEPREM_ILCE` ya da `--ilce`). Koda ilçe adı, alan sayısı gibi değerleri sabit yazma.
- Model parametreleri `data/parametreler.csv`'dedir ve `P("AD")` ile okunur. Yeni parametre kaynak türü, kaynak, gerekçe ve düşük/orta/yüksek değerle eklenir.
- `data/processed/` ve `examples/` betiklerle üretilir; elle düzenleme.
- Betiklerin çıktı dosya adları ve kolonları dashboard tarafından okunur. Bunları değiştiren görev, `TASKS.md`'ye diğer araç için bir uyum görevi ekler.
- `main`'e giren her değişiklik canlı panele yansır: https://istanbul-deprem.streamlit.app/

## Doğruluk kuralları

- Belgelere yazılan her sayı bir çıktı dosyasından ya da günlükten gelmeli. İki ilçe karşılaştırılırken aynı tanım (ilçe içi / tüm ağ) kullanılmalı.
- Çalıştırılmamış bir senaryo hakkında sonuç yazma.
- Kaynakçaya yalnızca DOI ya da asıl yayından kontrol edilmiş künye ekle.
- Hedef ufkunda (240 saat) ulaşılamayan değerler sonsuzdur; sessizce atma, ortalama ve medyanda nasıl ele alındığını belirt.
- Test veya doğrulama yapılmadıysa "yapılmadı" diye yaz.

## Kontrol komutları

```powershell
python -m compileall -q src tools app                    # sözdizimi
python -m streamlit run app/dashboard.py                 # panel: http://localhost:8501
python tools/analiz_zinciri.py --ilce Kadıköy --yalniz 03 04
```

Otomatik test henüz yok (`TASKS.md`, X-01). Tam analiz zinciri saatler sürer ve bellek yoğundur; kullanıcıya sormadan başlatma.
