# zeytinburnu_tsunami_mahalle.csv — kaynak notu

Kaynak: İBB & ODTÜ (2020), *İstanbul İli Marmara Kıyılarında Tsunami Kaynaklı Risk
Araştırması — Sonuç Raporu*, Bölüm 9.7 (Zeytinburnu), Tablo 9.38–9.43.
https://depremzemin.ibb.istanbul/uploads/prefix-istanbul-ili-marmara-kiyilarinda-tsunami-kaynakli-risk-arastirmasi-sonuc-raporu-66866e4d3981a.pdf

Rapordan elle aktarıldı (Kadıköy tablosuyla aynı kolonlar):

- **PIN satırları = rapordaki "PIN/YAN" birleşik senaryosu.** Rapor, Zeytinburnu için
  Prens Adaları Fayı (PIN) ve Yalova Normal Fayı (YAN) benzetimlerinin her pikselde
  büyüğünü alarak tek tablo veriyor (Tablo 9.38). Kadıköy'deki PIN senaryosuyla aynı
  adla tutuldu ki scriptler iki ilçede de `PIN / LSBC / LSY` ile çalışsın.
- **LSBC su basma alanı düzeltildi.** Tablo 9.40'ta "Su basma alanı (m²)" sütunu bir
  satır kaymış basılmış (Kazlıçeşme 2.575 / Sümer 721.525 / Veliefendi 37.875).
  Aynı satırlardaki yüzde × mahalle alanı ve metindeki 0,76 km² toplamı doğru
  sıralamanın Kazlıçeşme 721.525, Sümer 37.875, Veliefendi 2.575 m² olduğunu
  gösteriyor (31,99 % × 2,255 km² = 721.400 m² vb.); düzeltilmiş değerler kullanıldı.
- **etkilenen_bina_mk:** Tablo 9.39 / 9.41 / 9.43'teki "Etkilenen birimler — Mah.
  Toplamı" (mesken, okul, resmi, fabrika, ticari, trafo; tüm yapı grupları). PIN/YAN
  tablosunda Sümer satırı yok (su basma alanı 900 m²) → 0.
- İlçede rapora göre 16.703 yapı var.
