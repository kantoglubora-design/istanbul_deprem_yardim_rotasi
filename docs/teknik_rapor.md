<div class="kapak">
<p class="ust">Teknik rapor</p>
<h1 class="baslik">İstanbul Deprem Yardım Rota Analizi — Kadıköy ve Zeytinburnu</h1>
<p class="alt">Deprem sonrası itfaiye erişimi, kapasitesi ve ekip dağıtımı için açık veriye dayalı bir model: yöntem, tasarım kararları, literatür kullanımı, modelin gelişimi ve bulgular</p>
<p class="kaynak">Kod ve veri işleme adımları: github.com/kantoglubora-design/Kadik-y_deprem_yardim_rotasi</p>
</div>

## Özet

Bu rapor, olası bir İstanbul depreminden sonra itfaiye ekiplerinin Kadıköy'deki toplanma alanlarına ve kurtarma gerektiren binalara ne kadar sürede ve ne kadar güvenilir ulaşabileceğini inceleyen modelin teknik belgesidir. Yalnızca sonuçları değil, her adımda **neyi neden yaptığımızı**, hangi seçenekler arasından neden birini seçtiğimizi, literatürden nasıl yararlandığımızı ve modelin bir prototipten bugünkü haline nasıl geliştiğini anlatır.

Model dört katmandan oluşur:

1. **Yol kapanma modeli:** OpenStreetMap yol ağındaki 41.991 yol parçasının her birine, İBB Mw 7,5 deprem senaryosunun mahalle hasar verisinden türetilen bir kapanma olasılığı.
2. **Monte Carlo erişilebilirlik analizi:** yolların rastgele kapandığı 1.000 senaryoda itfaiyeden 138 doğrulanmış toplanma alanına ulaşım süresi dağılımı.
3. **Olay bazlı dağıtım simülasyonu:** ekiplerin kurtarma gerektiren binalara zaman içinde nasıl dağıldığı; iki öncelik kuralı ve dört kapasite senaryosu.
4. **Tsunami katmanı:** İBB–ODTÜ raporuna kalibre edilmiş su basma alanı; yol, iskele ve bina hasarı.

Bu katmanların üzerine parametre kaynaklandırma, duyarlılık analizi, Monte Carlo yakınsama analizi, üç aşamalı model doğrulaması ve interaktif bir karar destek paneli eklenmiştir.

**Ana bulgu:** Kadıköy'ün sık sokak ağı deprem sonrası yol kapanmalarına dayanıklıdır; 138 alanın tamamına kötü durumda bile 10 dakika içinde ulaşılır. Kaç binaya zamanında ulaşılacağını yollar değil **ekip kapasitesi, öncelik kuralı ve izinli personelin ne kadar hızlı çağrıldığı** belirler. Tsunami bu tabloyu kıyı mahallelerinde belirgin biçimde kötüleştirir.

**İkinci ilçe:** Model ilçeden bağımsız hale getirilip **Zeytinburnu**'na uygulandı (bölüm 9). Zeytinburnu'nda yıkılma oranı Kadıköy'ün dört katı, ilçede tek itfaiye istasyonu var. Toplanma alanlarına yine dakikalar içinde ulaşılıyor, ama çok ağır hasarlı binaların yalnızca **%12**'sine ilk 72 saatte ulaşılabiliyor (Kadıköy %84). Belediye arama kurtarma ekibi bunu %24'e çıkarıyor. Bu sürümde ayrıca enkaz modeli Elbistan 2023 saha ölçümlerine dayalı bir yayılma modeliyle değiştirildi ve Zeytinburnu için İBB sıvılaşma haritası sayısallaştırılıp modele eklendi.

---

## 1. Amaç, sorular ve kapsam

### 1.1 Problem

Deprem sonrası acil müdahale planlamasında sık yapılan örtük varsayım, normal günün en kısa yolunun deprem sonrasında da kullanılabileceğidir. Oysa dar sokaklar yıkılan binaların enkazıyla, köprü ve viyadükler yapısal hasarla kapanabilir. Yollar açık olsa bile ekip sayısı yüzlerce eşzamanlı kurtarma olayına yetmeyebilir. Bu iki sorunun (erişim ve kapasite) birbirinden ayrılması, hangisinin gerçek darboğaz olduğunu görmek için gereklidir.

### 1.2 Araştırma soruları

| # | Soru | Cevaplayan bileşen |
|---|---|---|
| S1 | Hangi yol parçasının depremde kapanma olasılığı ne kadar? | Yol kapanma modeli (`03`) |
| S2 | Her resmî toplanma alanına itfaiye **kötü durumda** kaç dakikada ulaşır? Hiç ulaşılamama ihtimali var mı? | Monte Carlo erişilebilirlik (`03`) |
| S3 | İstasyonların kapasitesi kurtarma gereken binalara yetiyor mu? | Statik kapasite analizi (`04`) |
| S4 | Hangi dağıtım kuralı ve takviye ilk 72 saatte daha çok binaya ulaşır? | Olay bazlı dağıtım simülasyonu (`05`) |
| S5 | Tsunami ve deniz yoluyla takviye tabloyu nasıl değiştirir? | Tsunami katmanı (`06`, `07`) |
| S6 | Sonuçlar hangi varsayımlara ne kadar duyarlı, simülasyon sayısı yeterli mi, model güvenilir mi? | Duyarlılık (`08`), yakınsama (`09`), doğrulama (`10`) |

### 1.3 Neden Kadıköy?

- **Veri zenginliği:** İBB–ODTÜ'nün ilçeye özel tsunami risk raporu (2020) yalnızca birkaç kıyı ilçesi için var; Kadıköy bunlardan biri. Kaymakamlığın toplanma alanı listesi de erişilebilir durumda.
- **Deniz erişimi:** AFAD tahliye planında yer alan Kadıköy ve Bostancı iskeleleri, deniz yoluyla takviye sorusunu somut olarak incelemeye izin veriyor.
- **Karşıt özellikler:** Merkezde dar ve eski sokaklar, doğuda istasyonlara uzak geniş bölgeler; bu da hem yol hem kapasite etkisini görmeyi mümkün kılıyor.

Yöntem ilçeden bağımsız yazıldı; hedef ilçe tek bir ayarla değiştirilebilir. Projenin ilk prototipi Zeytinburnu için yapılmıştı (bölüm 2).

### 1.4 Ölçüt seçimi: neden p90 ve 72 saat?

- **Erişim için p90 (kötü durum) süre:** Ortalama süre, planlamada önemli olan kötü senaryoları gizler. Senaryoların %90'ında aşılmayan süre (p90), "kötü ama makul" durumun ölçüsüdür. Ayrıca en kötü %5 senaryonun ortalaması (CVaR95) raporlanır.
- **10 dakika eşiği:** Kentsel itfaiye müdahalesinde kullanılan yaygın hedef sürelerin üst ucu olarak seçildi; ayrıntılı bir hedef süre analizi bu çalışmanın kapsamı dışındadır.
- **Kapasite için "72 saatte ilk ekibin ulaştığı pay":** Kurtarma literatüründe canlı kurtarmaların büyük kısmı ilk 24–72 saatte gerçekleşir; Ermenistan 1988'de canlı kurtarılanların %89'u ilk 24 saatte çıkarıldı ve 72 saatten sonra hayatta kalma hızla düştü (Macintyre vd. 2006). Bu yüzden ölçüt, ortalama süre değil bu kritik pencere içinde ulaşılan pay olarak seçildi.

---

## 2. Modelin gelişim süreci

Model tek seferde tasarlanmadı; her aşamada bir önceki sürümün zayıflığı ya da yeni bir soru bir sonraki adımı belirledi. Bu bölüm, sürecin kronolojisini ve her değişikliğin gerekçesini özetler.

| Aşama | Ne değişti | Neden |
|---|---|---|
| 0. Prototip (Zeytinburnu) | Mesafe bazlı en kısa yol; risk skoru en yüksek %15 yol deterministik olarak kapalı; tek kaynak → tek hedef | İlk fikir denemesi |
| 1. Veriyi sıfırdan yeniden çekme | İBB senaryosu doğru karakter kodlamasıyla (cp1254) okundu; bina stoku UAVT koduyla birleştirildi; risk skoru ilçe içi min-max yerine İstanbul geneli yüzdelik sıra | Prototipte Türkçe karakter bozulmaları yüzünden bulanık eşleştirme gerekiyor ve "Telsiz → Bestelsiz", "Erenköy → Merdivenköy" gibi hatalı eşleşmeler oluşuyordu; mutlak hasar sayısı büyük mahalleleri yapay olarak riskli gösteriyordu |
| 2. Kadıköy rota modeli | Mesafe yerine **seyahat süresi**; her yol parçasına fiziksel bir **kapanma olasılığı**; deterministik senaryo yerine **Monte Carlo**; tüm istasyonlardan tüm alanlara erişim; "en güvenilir rota" | "%15 kapalı" varsayımı keyfiydi ve hangi yolun neden kapandığını açıklamıyordu; tek senaryo belirsizliği göstermiyordu |
| 3. Toplanma alanları ve tesisler | Kaymakamlığın 153 alanlık listesi konumlandırıldı (97 otomatik, 55 elle); eksik tesisler eklendi | Listede koordinat yoktu; alan bazlı erişim sorusu (S2) için gerekliydi |
| 4. İstasyon kapasitesi (statik) | Mahalleler sorumluluk bölgelerine atandı; talep ve ekip sayısı karşılaştırıldı | "Yollar açık olsa ekipler yeter mi?" sorusu; erişim analizinin tek başına eksik kaldığı görüldü |
| 5. Olay bazlı dağıtım simülasyonu | Zaman, ekip hareketi, öncelik kuralları ve takviyeler eklendi | Statik oran ekiplerin binalar arası yolculuğunu ve sıralama kararlarını göremiyordu |
| 6. Deniz yoluyla takviye | Kadıköy ve Bostancı iskelelerinden giriş senaryosu | Literatürde deniz yolu İstanbul için temel alternatif olarak öne çıkıyordu (bölüm 4.8) |
| 7. Tsunami: yol ve iskele | İBB'ye kalibre su basma alanı; derinliğe bağlı yol ve iskele kapanması | Deniz yolunun değeri tsunamide sorgulanmalıydı |
| 8. Tsunami: bina hasarı | Su basan binalarda kırılganlık eğrisiyle ek kurtarma talebi | Yol etkisinin dağıtım sonucunu değiştirmediği görüldü; asıl etki bina hasarından gelebilirdi |
| 9. Parametre kaynaklandırma | 25 parametre tek tabloya taşındı; her birinin kaynağı, türü ve düşük/orta/yüksek değeri belirlendi | Varsayımlar kodun içine dağılmıştı ve gerekçeleri görünmüyordu |
| 10. Literatürle düzeltilen iki varsayım | Bina cephe aralığı 12 m → **34 m** (veriden); ekiplerin günlük çalışması 24 → **18 saat** (literatürden) | 12 m enkaz kapanmalarını ~3 kat abartıyordu; 2023 depreminde ağır kurtarma ekipleri fiilen günde 12–14 saat çalışabildi |
| 11. Duyarlılık analizi | Her parametre tek tek uç değerlere çekildi; tüm parametreler birlikte kötümser/iyimser uca | Hangi varsayımın sonucu belirlediğini görmek |
| 12. Monte Carlo yakınsaması | N = 300 / 500 / 1.000 / 2.000 / 5.000 karşılaştırıldı; varsayılan 300 → **1.000** | Ortalama 300'de kararlıydı ama nadir olaylar ve en kötü durum değildi |
| 13. Model doğrulaması | Stres testleri, kapanma mekanizması senaryoları, gerçek depremlerle örüntü kontrolü | Kadıköy için gözlem verisi olmadığından güvenilirliğin dolaylı yollarla gösterilmesi gerekiyordu |
| 14. Karar destek paneli | Streamlit paneli; canlı rota karşılaştırması ve Monte Carlo | Sonuçları teknik olmayan kullanıcıya açmak |
| 15. Senaryo seti (öneri) | İBB–Kandilli 2019 raporundaki 15 kırılma benzetimi ve olasılıksal düzeyler incelendi | Tek bir Mw 7,5 senaryosunun belirsizliği temsil etmemesi (bölüm 12) |
| 16. İlçeden bağımsız kod | Tüm scriptler ilçeyi `src/ilce.py`'den okuyor; çıktılar ilçe kısa adıyla; ilçeye özgü girdiler tek sözlükte | Prototipin başladığı Zeytinburnu'nu aynı modelle çalıştırmak ve iki ilçeyi karşılaştırmak |
| 17. Enkaz yayılma modeli | Yol sınıfı tablosu yerine bina yüksekliği ve sokak genişliğinden kapanma olasılığı (bölüm 4.3) | Elbistan 2023'te 176 yıkılmış binada ölçülen enkaz mesafeleri bulundu; tablo değerleri varsayımdı |
| 18. Sıvılaşma ve ana arter tıkanması | İBB mikrobölgeleme haritası sayısallaştırıldı (Zeytinburnu); Hazus kalıcı zemin deformasyonu eğrileri; sivil trafikle ana yol tıkanması senaryosu | Zeytinburnu literatür taramasında zemin sıvılaşması ve ilk saatlerdeki trafik öne çıktı |
| 19. Belediye ekibi senaryosu | Zeytinburnu Belediyesi arama kurtarma ekibi (ZAK) ayrı kapasite senaryosu | Zeytinburnu'nda itfaiye kapasitesinin çok yetersiz çıkması; yerel kaynakların değerini ölçmek |
| 20. Tsunami yol düzeltmesi ve Fikirtepe doğrulaması | Taşkındaki yol uzunluğu yalnızca taşkın içindeki kısımla ölçülüyor; Byun ve D'Ayala (2022) Fikirtepe çalışmasıyla karşılaştırma | Uzun yol parçaları tamamen sayılıyordu (Kadıköy'de 22–34 km yerine 12–19 km); Kadıköy'e özgü bağımsız bir çalışmayla kıyas |

Bu sürecin önemli bir dersi şudur: **modelin en çok değişen kısmı yol modeli değil, kapasite ve kurtarma varsayımları oldu.** Literatürle yapılan iki düzeltme (cephe aralığı ve çalışma saati) yol kapanmalarını azaltırken kapasite sonuçlarını kötüleştirdi ve ana bulguyu güçlendirdi. Enkaz yayılma modeli de Kadıköy'de kapanmaları biraz azalttı (tüm ağda ortalama %3,5 → %3,0) ama saatlik dağıtım sonuçlarını değiştirmedi.

---

## 3. Veri ve hazırlık

### 3.1 Veri kaynakları

| Veri | Kaynak | Kullanım |
|---|---|---|
| Deprem senaryosu (Mw 7,5; 959 mahalle: hasar kademeleri, can kaybı, boru hasarı) | İBB Açık Veri; İBB–Kandilli 2019 projesi | Risk skoru, yol kapanması, kurtarma talebi |
| Mahalle bina stoku (2017) | İBB Açık Veri | Hasarı oran olarak ölçmek; cephe aralığı |
| Yol ağı (16.847 kavşak, 41.991 yol parçası) | OpenStreetMap (OSMnx), ilçe + 4,5 km tampon | Rota ve seyahat süresi |
| İtfaiye istasyonları (2025), sağlık kurumları | İBB Açık Veri | Kaynak ve hedef noktalar |
| 1. derece acil ulaşım yolları (UKOME 2024/2-1) | İBB Açık Veri | Kapanma olasılığını azaltma |
| İtfaiye araç, personel, istasyon sayıları (İstanbul toplamı) | İBB Açık Veri | Ekip sayısı tahmini |
| Toplanma alanları listesi | Kadıköy Kaymakamlığı (2021, 153 alan); Zeytinburnu Belediyesi (33 alan) | Erişim hedefleri |
| Tsunami su basma tabloları (PIN, LSBC, LSY) | İBB–ODTÜ Kadıköy Tsunami Risk Analizi (2020); İBB–ODTÜ Marmara Kıyıları Tsunami Risk Araştırması (2020), Zeytinburnu bölümü | Taşkın kalibrasyonu, bina maruziyeti |
| Sıvılaşma tehlike haritası (250 m grid) | İBB/OYO (2007) Avrupa Yakası Güneyi Mikrobölgeleme Raporu | Zeytinburnu'nda zemin kaynaklı yol hasarı |
| Enkaz yayılma mesafeleri (176 bina) | Korkmazyürek, Kahraman ve Polat (2025), Elbistan 2023 | Enkaz yayılma modeli |
| Belediye arama kurtarma ekibi | Zeytinburnu Belediyesi Afet Portalı (ZAK) | Belediye ekibi senaryosu |
| Yükseklik modeli (30 m) | Copernicus GLO-30 | Taşkın alanı |
| Tahliye iskeleleri | AFAD İstanbul tahliye planı; konumlar OSM (Zeytinburnu Limanı, Bakırköy İDO) | Deniz takviyesi |

### 3.2 Hazırlık kararları

- **Karakter kodlaması:** İBB CSV'si Windows-1254 kodlamalı. Doğru okunduğunda mahalle adları OSM poligonlarıyla birebir eşleşti; bulanık eşleştirmeye gerek kalmadı. İstanbul'da 14 mahallenin OSM'de poligonu yok; Kadıköy'de eksik yok.
- **Hasar oranı:** Bina stoku UAVT mahalle koduyla birleştirildi. Böylece hasar mutlak sayı değil oran olarak ölçüldü; büyük bir mahalle yalnızca büyük olduğu için riskli görünmüyor.
- **4,5 km tampon:** Yol ağı ilçe sınırının 4,5 km dışına kadar indirildi. Böylece komşu ilçelerdeki istasyonlar da ağa girdi ve Kadıköy'ün sınır mahallelerine gerçekten en yakın istasyon bulunabildi. Bostancı ve Kozyatağı için komşu istasyonlar eklendiğinde de en yakın istasyonun Erenköy kaldığı görüldü.
- **Toplanma alanları:** Listede koordinat yoktu. 97 alan OSM ve İBB nesneleriyle isim, mahalle ve tip kontrolüyle otomatik eşleştirildi; 55 alan elle konumlandırılıp kontrol edildi. Şüpheli 14 alan "doğrulanmamış" olarak işaretlendi: haritada gösteriliyor ama analize girmiyor. 1 alan konumlandırılamadı. Analizde 138 doğrulanmış alan var.

---

## 4. Yöntem ve tasarım kararları

### 4.1 Mahalle risk skoru

**Formül:** Üç bileşen İstanbul genelindeki 959 mahalle içinde yüzdelik sıraya (0–1) çevrilir:

`risk = 0,45 × bina + 0,35 × insan + 0,20 × altyapı`

- **bina** = (çok ağır + ağır hasarlı bina) / toplam bina
- **insan** = (can kaybı + ağır yaralı) / km²
- **altyapı** = (doğal gaz + içme suyu + atık su boru hasarı) / km². Kadıköy için indirilebilir sıvılaşma verisi bulunamadığı için zemin deformasyonunun dolaylı göstergesi olarak kullanıldı.

**Neden yüzdelik sıra, neden min-max değil?** İlçe içi min-max ölçekleme, her ilçenin en az riskli mahallesine otomatik olarak 0 verir ve ilçeleri karşılaştırılamaz yapar. İstanbul geneli yüzdelik sıra hem uç değerlere dayanıklıdır hem de Kadıköy'ün İstanbul içindeki yerini gösterir: Kadıköy mahalleleri 959 mahalle içinde 191. ile 554. sıra arasında, yani orta sıralardadır.

**Ağırlıkların gerekçesi:** Ağırlıklar bir uzman yargısıdır; bu yüzden duyarlılık analizinde beş farklı ağırlık seti (eşit, bina ağırlıklı, insan ağırlıklı, altyapı ağırlıklı ve temel) denendi. Kadıköy mahalle sıralaması neredeyse hiç değişmedi (Spearman ≥ 0,94); ilk beş mahallenin en az dördü her sette aynı (Fikirtepe, Zühtüpaşa, Dumlupınar, Hasanpaşa).

Risk skoru rota modelinde doğrudan kullanılmaz; rota modeli için ayrıca mahalle bazında bir **bina yıkılma olasılığı** üretilir: `q = (çok ağır + 0,5 × ağır) / toplam bina`.

### 4.2 Seyahat süresi

Prototipte mesafe kullanılıyordu. Deprem sonrası bir ana cadde ile bir ara sokağın aynı uzunluktaki parçaları aynı sürede geçilmez; bu yüzden ölçüt **seyahat süresi** oldu.

| Yol sınıfı (OSM) | Taban hız (km/s) |
|---|---|
| motorway / trunk | 60 / 50 |
| primary / secondary / tertiary | 40 / 35 / 30 |
| unclassified / residential | 25 / 20 |
| service / living_street | 15 / 10 |

Bağlantı rampaları ana yoldan 10 km/s daha yavaş kabul edilir. Hızlar normal limitlerin belirgin altında seçildi; çünkü deprem sonrasında enkaz, panik trafiği ve hasarlı yollar hızı düşürür. İstanbul için deprem sonrası acil araç hızına dair sayısal bir değer bulunamadı; HAZTURK çalışması (Bakioğlu ve Karaman 2018) trafik sıkışıklığını yalnızca nitel olarak tarif ediyor. Bu yüzden tüm hızlar bir `HIZ_CARPANI` (0,6 / 1,0 / 1,3) ile ölçeklenir ve duyarlılık analizinde denenir. Duyarlılık analizi, dakika ölçeğindeki erişimde tek etkili parametrenin bu olduğunu gösterdi (bölüm 6).

### 4.3 Yol kapanma olasılığı

Her yol parçası için kapanma olasılığı dört bileşenden kurulur:

**1. Enkaz.** Yol boyunca `n` bina varsa ve her biri `q` olasılıkla yıkılıp, yıkılırsa yolu `k` olasılıkla tamamen kapatıyorsa:

`p_enkaz = 1 − (1 − q · k)^n`,  `n = 2 × uzunluk / cephe aralığı`

- **q:** mahallenin bina yıkılma olasılığı (bölüm 4.1).
- **k:** yıkılan bir binanın yolu tamamen kapatma olasılığı. İlk sürümde yol sınıfına göre bir tabloydu (ara sokak 0,50, ana yol 0,08; yöntem Castro vd. 2021, Yu ve Gardoni 2022). Bu sürümde **enkaz yayılma modeliyle** hesaplanıyor:

`k = ön cephe payı × Σₕ wₕ · P( r · H − çekme > W − geçiş )`

- **H:** bina yüksekliği = kat × 3 m. Kat dağılımı mahallenin İBB verisinden (1–4 / 5–9 / 9–19 kat; temsilî 3 / 6 / 12 kat), wₕ bu sınıfların payı.
- **r:** enkaz yayılma mesafesi / bina yüksekliği, log-normal (medyan 0,72, β 0,45). Elbistan 2023'te 176 yıkılmış binada ön cephe enkaz mesafesi 3 / 4 / 5 / 6 katta 7,8 / 8,7 / 10,6 / 11,3 m ölçüldü (Korkmazyürek vd. 2025); bu, H'nin %63–87'si.
- **Ön cephe payı (0,55):** aynı çalışmada binaların yarıdan fazlası ön cepheye (sokağa) yıkıldı.
- **W:** cepheden cepheye yol genişliği. OSM `width` etiketi + 4 m kaldırım; yoksa şerit × 3,25 m + 4 m; yoksa yol sınıfına göre tipik değer (ara sokak 8, mahalle yolu 12, cadde 16, arter 22 m). Otoyol, BRT ve bağlantı rampalarında k = 0.
- **Geçiş (3 m):** acil aracın geçebilmesi için kalması gereken en az genişlik; **çekme (2 m):** bina ile yol sınırı arasındaki tipik boşluk.

Model ortalamada eski tabloya yakın (Kadıköy'de ara sokak 0,42 / eski 0,50; ana cadde 0,18 / eski 0,08), ama artık mahallenin bina yüksekliğine ve sokağın gerçek genişliğine bağlı. Eski tablo karşılaştırma için `DEPREM_ENKAZ_MODELI=sinif` ile çalışır. Tüm k değerleri `ENKAZ_CARPANI` ile ölçeklenir.

**Cephe aralığı (34 m):** veriden hesaplandı: Kadıköy'de 25.210 bina ve 456 km araç yolu var, iki yan için `2 × 456.000 / 25.210 ≈ 36 m`; tsunami raporundaki 28.043 bina ile ≈ 33 m. İlk sürümde 12 m varsayılıyordu; bu, yol boyunca bina sayısını ve dolayısıyla enkaz kapanmalarını yaklaşık 3 kat abartıyordu.

**2. Yapı.** Köprü, viyadük ve üst geçitler %5, tünel ve alt geçitler %2 olasılıkla kapanır. Çerçeve HAZUS köprü kırılganlık yaklaşımından alındı; 1999 İzmit depreminde viyadüklerde günlerce trafik kesildi. İstanbul köprüleri için kırılganlık değeri bulunamadığından sayılar varsayımdır. Köprü ve tünellerde enkaz bileşeni sıfırdır.

**3. Zemin.** İlçenin sıvılaşma haritası varsa (Zeytinburnu): AL ya da BL hücresindeki yol için `p_zemin = P(sıvılaşma | sınıf) × Φ(ln(DH / medyan) / 0,7)`. Yanal yayılma DH İBB raporundan (AL ort. 0,75 m, BL ort. 0,40 m), yol hasar eğrisi Hazus kalıcı zemin deformasyonu eğrisinden (ağır/tam hasar medyanı: ana yol 60 in = 1,52 m, kent içi yol 24 in = 0,61 m; β 0,7). Sıvılaşma olasılıkları (AL %70, BL %35) varsayım ve duyarlılık analizine girdi. Harita yoksa (Kadıköy): İBB boru hasarı yoğunluğu × 0,01, üst sınır %10, zemin deformasyonunun dolaylı göstergesi olarak.

**Ana arter tıkanması (senaryo).** İlk saatlerde sivil trafiğin ana yolları tıkadığı durum için otoyol, birincil ve ikincil yolların hızı `ANA_YOL_TIKANMA_CARPANI` ile çarpılır. Temel senaryoda 1 (giriş kısıtlaması uygulanmış), duyarlılık analizinde 0,4.

**4. Acil ulaşım yolu.** İBB 1. derece acil ulaşım yolu üzerindeki parçalarda (uzunluğunun en az %70'i 15 m tampon içinde) enkaz ve yapı olasılığı ×0,5 (sıvılaşma ve tsunami payına uygulanmaz). UKOME kararı bu yollarda park yasağı getiriyor ve yollar kapanma riskine göre seçilmiş; etki büyüklüğü ise varsayımdır.

**Birleştirme:** Bileşenler bağımsız kabul edilir: `p = 1 − (1 − p_enkaz)(1 − p_yapı)(1 − p_zemin)`, sonra acil yol çarpanı.

**Neden kenarlar arası bağımsızlık?** En basit ve şeffaf varsayım budur. Gerçekte hasar mekânsal olarak ilişkilidir (Jayaram ve Baker 2009). Bu yüzden bağımsızlık varsayımı doğrulama aşamasında açıkça sınandı: mahalle bazında kümelenmiş hasar senaryosu ortalamayı değiştirmedi ama ulaşılamama olasılığını 6 kat artırdı (bölüm 7).

**Sonuç:** İlçe içindeki yol parçalarının ortalama kapanma olasılığı Kadıköy'de %3,9, Zeytinburnu'nda %7,3 (bölüm 9). Analiz edilen tüm ağda (ilçe + 4,5 km) bu değerler %3,0 ve %9,1. Kadıköy ağında kapanma olasılığı %30'u aşan 24 parçanın yalnızca 2'si ilçe içinde: Bahçem Sokağı (Dumlupınar) ve Yıldız Rona Sokağı (Zühtüpaşa); diğerleri komşu ilçelerde. İlçe içinde %20'yi aşan 9 parça Zühtüpaşa, Rasimpaşa, Dumlupınar ve Hasanpaşa'da.

### 4.4 Monte Carlo erişilebilirlik

**Neden Monte Carlo?** Prototipteki "en riskli %15 kapalı" yaklaşımı tek bir senaryo üretiyor, hangi yolun neden kapandığını açıklamıyor ve belirsizliği hiç göstermiyordu. Monte Carlo'da her senaryoda her yol kendi olasılığıyla, bağımsız bir Bernoulli çekilişiyle kapanır. N senaryo sonunda her nokta için bir **ulaşım süresi dağılımı** elde edilir; ortalama, medyan, p90, ulaşılamama olasılığı ve en kötü durum bu dağılımdan okunur.

**Hesaplama:** Her senaryoda kapalı kenarlar çıkarılır ve tüm itfaiyelerden çok kaynaklı Dijkstra çalıştırılır (scipy `csgraph`). Ayrıca her noktadan en yakın hastaneye süre hesaplanır.

**100 m yarıçap:** Bir toplanma alanı, 100 m içindeki herhangi bir yol noktasına araç ulaşabiliyorsa erişilebilir sayılır. Gerekçe: ekip son metreleri yürüyebilir ve bir parkın tek bir giriş noktasına bağlı kalmak gereğinden kötümser olur. Değer 50 / 100 / 200 m aralığında duyarlılık analizine girdi.

**İyimser varsayım:** Bu analiz ekibin hangi yolların kapalı olduğunu önceden bildiğini varsayar. Bu varsayımın etkisi aşağıdaki "gerçekçi rota simülasyonu" ile ayrıca ölçüldü.

### 4.5 En güvenilir rota

**Formül:** Her kenarın maliyetine kapanma riskinin bir süre karşılığı eklenir:

`maliyet = süre + λ · (−ln(1 − p))`

**Neden −ln(1 − p)?** Bir rotanın baştan sona açık kalma olasılığı, kenarların açık kalma olasılıklarının çarpımıdır: `Π(1 − pᵢ)`. Logaritması alındığında çarpım toplama dönüşür: `−ln Π(1 − pᵢ) = Σ −ln(1 − pᵢ)`. Böylece en kısa yol algoritması (Dijkstra) toplam maliyeti en aza indirirken rotanın açık kalma olasılığını da en çoğa çıkarır. `λ`, bir birim "risk" için kaç saniye fazladan yol göze alındığını belirler; `λ = 0` en hızlı rotadır.

**Gerçekçi rota simülasyonu:** Karşılaştırmanın adil olması için ekip kapanmaları önceden bilmez: planlanan rotayı izler, kapalı bir yola geldiğinde 60 saniye kaybeder (geri dönüş ve manevra) ve oradan açık yollarla devam eder. Böylece "en hızlı" ve "en güvenilir" rotanın **gerçek varış süreleri** karşılaştırılır.

**Bulgu:** Fikirtepe örneğinde `λ = 600 sn` ile güvenilir rota normal koşulda 3,0 yerine 3,5 dakika sürüyor ama tamamen açık kalma olasılığını %52'den %63'e çıkarıyor. Ancak Kadıköy'de kapalı bir yolu dolaşmak yalnızca 1–2 dakika sürdüğü için önceden riskten kaçınmak **gerçek varış süresini kısaltmıyor**. Varsayılan `λ` bu nedenle düşük tutuldu (120 sn). Pratik çıkarım: Kadıköy gibi sık ağlarda rota seçiminden çok **anlık yol durumu bilgisi** ve **tek erişimli alanların** önceden belirlenmesi önemlidir.

### 4.6 İstasyon kapasitesi (statik analiz)

1. Her mahalle, normal koşuldaki seyahat süresine göre en yakın istasyona atanır (sorumluluk bölgesi).
2. **Talep** = %90 × çok ağır hasarlı + %25 × ağır hasarlı bina.
  - %90: Coburn–Spence modelinde çöken binada sakinlerin ortalama ~%74'ü mahsur kalır; bina boş olabileceği için değer 0,7–1,0 aralığında denendi.
  - %25: So ve Spence modeli ağır hasar için ayrı bir oran kullanıyor ama sayısal değer bulunamadı; bu yüzden varsayım (0,1–0,5).
3. **Ekip sayısı:** İBB istasyon başına kaynak yayımlamıyor; yalnızca İstanbul toplamları var (403 yangın + 173 kurtarma aracı; 33 grup + 68 müfreze amirliği). Bu toplamlar "grup amirliği = 2 × müfreze" varsayımıyla dağıtıldı. Ekip sayısı hem araçla hem **nöbetteki** personelle sınırlandı: Belediye İtfaiye Yönetmeliği'ne göre 24 saat çalışma / 48 saat dinlenme, yani deprem anında üç vardiyadan biri görevde. Ekip 5 kişi. Yangın araçlarının yarısı deprem sonrası yangınlar için ayrıldı.
4. **Bitirme süresi** = talep × bina başına çalışma süresi / ekip sayısı.

**Neden önce statik analiz?** Darboğazın büyüklüğünü basit bir oranla görmek. Bu adım "asıl sorun yol değil kapasite" bulgusunu ilk kez ortaya çıkardı: Kadıköy istasyonu (tahmini 5 ekip) ~219 kurtarma gerektiren binayla karşı karşıya; hepsine bir kez ulaşmak ~14 gün sürüyor, ilk 72 saatte yalnızca %21'ine ulaşılabiliyor.

### 4.7 Olay bazlı dağıtım simülasyonu

Statik oran, ekiplerin binalar arası yolculuğunu, öncelik kararlarını ve sonradan gelen takviyeleri göremiyordu. Bu yüzden zaman içinde ilerleyen bir simülasyon kuruldu.

**Her tekrarda:**
1. Yollar kapanma olasılıklarıyla rastgele kapanır.
2. Kurtarma gerektiren binalar mahalle bazında üretilir: çok ağır hasarlı ~ Poisson (İBB beklenen sayısı, %90'ı kurtarma ister) → öncelik 1; ağır hasarlı ~ Binom (İBB sayısı, %25) → öncelik 2. Her bina mahalledeki rastgele bir yol noktasına yerleşir.
3. Çalışma süresi log-normal dağılımlıdır (ortalama 6 saat, değişim katsayısı 0,5). Ekipler günde 18 saat fiilen çalıştığı için takvim süresi ×24/18 uzar.
4. Ekipler istasyonlarından çıkar; boşalan ekip dağıtım kuralına göre sıradaki binaya gider, çalışır, oradan bir sonrakine geçer. Kapalı yolları araçla değil, enkaz üzerinden yaya (1 m/s) geçer.
5. Kayıt: her binaya **ilk** ekibin varış zamanı.

**Karşılaştırılanlar:**
- **Politika:** "en yakın önce" (boş ekip en yakın bekleyen binaya) ve "en ağır hasarlı önce" (önce çok ağır hasarlılar, aralarında en yakını).
- **Kapasite:** yalnız nöbetçi vardiya; + 6. saatte izinli personel (ekip sayısı ×2); + 24. saatte 10 dış ekip karayoluyla; + aynı 10 ekip aynı saatte denizden. Zeytinburnu'nda ayrıca + izinli personel + belediye arama kurtarma ekibi: ZAK'ın 40 kişilik orta ve 32 kişilik hafif seviye ekibinin %60'ı 3. saatte belediye merkezinden çıkar; hafif ekibin ağır betonarme göçükte verimi yarım sayılır (~6,7 itfaiye ekibi eşdeğeri). Belediye ekipleri yalnızca kendi ilçesindeki binalara gider.

**Neden ortak rastgele sayılar?** Tüm politika × kapasite kombinasyonları aynı rastgele çekimlerle (aynı kapanmalar, aynı çöken binalar) çalıştırılır. Böylece farklar şanstan değil, karşılaştırılan karardan kaynaklanır ve az tekrarla bile anlamlı karşılaştırma yapılabilir.

**Neden "ilk ulaşma"?** Hayatta kalma eğrisi olmadan "kurtarılan can" hesaplanamaz; ilk ekibin varışı ölçülebilir, karşılaştırılabilir ve karar açısından anlamlı bir ara ölçüttür. Bu bilinçli bir sınırlamadır (bölüm 11).

**Kapsam:** Kadıköy mahallelerine hizmet eden istasyonların tüm sorumluluk bölgesi modellenir (komşu ilçedeki mahalleler dahil), çünkü ekipler orayı da karşılamak zorunda. Sonuçlar Kadıköy için ayrıca raporlanır.

### 4.8 Deniz yoluyla takviye

**Literatür:** Kara yolu tıkandığında deniz İstanbul için temel alternatif olarak görülüyor (Ozkapici vd. 2016). 2023 Kahramanmaraş depremlerinde yaralı tahliyesi ve yüzer hastane olarak gemiler kullanıldı. Öte yandan aynı depremlerde liman ve iskele arka alanlarındaki zemin oturmaları erişimi kısıtladı (ASCE saha raporu). AFAD'ın İstanbul tahliye planı Kadıköy ve Bostancı iskelelerini içeriyor.

**Modelleme kararı:** Deniz yolu ayrı bir kapasite değil, **aynı 10 dış ekibin farklı bir giriş noktası** olarak modellendi. Böylece "deniz yolu toplam kapasiteyi mi, yoksa dağılımı mı değiştiriyor?" sorusu temiz biçimde cevaplanabildi. Her iskele %30 olasılıkla kullanılamaz (2023'teki iskele hasarlarından esinlenen bir varsayım; Kadıköy ve Bostancı iskeleleri için hasar verisi yok). Kapalı iskelenin ekipleri diğerine, ikisi de kapalıysa karayoluna yönlenir.

### 4.9 Tsunami

**Su basma alanı.** İBB–ODTÜ raporundaki taşkın haritaları yalnızca resim olarak var; ama mahalle bazında su basma alanı, ortalama ve maksimum derinlik tabloları var. Dalga dinamiği modeli kurmak yerine bu tablolara **kalibre edilmiş bir küvet yaklaşımı** seçildi:
1. Copernicus 30 m yükseklik modelinde her kara pikseli için denizden o piksele ulaşmak için aşılması gereken en yüksek kot hesaplanır (öncelikli taşkın, priority-flood).
2. Her etkilenen mahalle için su seviyesi, taşkın alanı İBB'nin verdiği alana **eşit** olacak şekilde seçilir.
3. Derinlikler mahallenin İBB ortalama derinliğine ölçeklenir.

Neden bu yaklaşım? Dalga modeli için gereken batimetri ve kaynak parametreleri elimizde yoktu; buna karşılık mahalle düzeyinde güvenilir kalibrasyon hedefleri vardı. Sonuç mahalle düzeyinde İBB'ye uyuyor, sokak ölçeğinde kesin değil.

**Yol ve iskele.** Taşkındaki yollara (yol parçasının taşkın alanı içindeki uzunluğu kadar) derinliğe bağlı log-normal bir kapanma olasılığı eklenir (medyan 1 m, β = 0,5). Yöntem Williams vd. (2020) yol tsunami kırılganlık çalışmasından (Tohoku ve Illapel saha verisi) alındı. İskeleler için medyan 2 m (β = 0,6); bu olasılık depremden kaynaklanan %30'luk payla birleştirilir.

**Bina hasarı.** İBB'nin mahalle bazında "suyla temas eden bina" sayıları (Kadıköy PIN 751, LSBC 1.222, LSY 1.374; Zeytinburnu 22 / 122 / 142) kullanılır. Her binaya mahallenin derinlik dağılımından bir derinlik atanır ve log-normal kırılganlık eğrileriyle yıkılma ve ağır hasar olasılıkları hesaplanır. Depremde zaten ağır hasar görmüş binalar düşülür (çift sayım olmaz). Eğrilerin biçimi literatürle uyumludur: betonarme ve 2 kattan yüksek binalar belirgin şekilde daha dayanıklıdır (Suppasri vd. 2013) ve Kadıköy binalarının %63'ü 5 kat ve üstüdür. Sayısal değerler kaynaktan doğrulanamadığı için üç düzeyde çalıştırıldı:

| Kırılganlık | Yıkılma medyan derinliği | Ağır hasar medyan derinliği |
|---|---|---|
| Düşük | 9 m | 4 m |
| Orta | 6 m | 2,5 m |
| Yüksek | 4 m | 1,5 m |

---

## 5. Parametreler ve literatür kullanımı

### 5.1 Yaklaşım

Projenin bir aşamasında tüm fiziksel ve davranışsal parametreler kodun içinden çıkarılıp tek bir tabloya (`data/parametreler.csv`) taşındı. Her parametre için şu sorular soruldu:

1. Değer nereden geliyor?
2. Literatürde karşılığı var mı?
3. Gerçek veri yoksa bu açıkça varsayım olarak belirtildi mi?
4. Düşük, orta ve yüksek değer ne, ve hangi yön kötümser?
5. Sonuç bu değer değiştiğinde nasıl etkileniyor?

Her parametre dört kaynak türünden birine ayrıldı:

| Tür | Anlamı | Sayı |
|---|---|---|
| veri | Değer doğrudan veriden hesaplandı | 4 |
| literatür | Değer yayımlanmış bir çalışmadan ya da saha raporundan | 7 |
| literatür yöntemi | Yöntem literatürden, sayısal değer varsayım | 8 |
| varsayım | Kaynak bulunamadı; gerekçesiyle birlikte varsayım | 18 |

Toplam 37 model parametresi. Ayrıca 4 doğrulama test parametresi var (normal koşulda etkisiz). Scriptler değerleri tablodan okur; kodu değiştirmeden herhangi bir parametre ya da tümü birlikte kötümser/iyimser uca çekilebilir.

### 5.2 Literatürün modeli değiştirdiği yerler

| Parametre | Önceki | Şimdiki | Kaynak ve gerekçe |
|---|---|---|---|
| Günlük fiilî çalışma | 24 saat (kesintisiz) | **18 saat** (12–24) | 2023'te 24/7 için tasarlanmış Ürdün ağır kurtarma ekibi gece durdurmalar nedeniyle fiilen 12–14 saat/gün çalıştı; INSARAG ağır ekipleri 2 × 12 saat vardiya kullanıyor |
| Bina cephe aralığı | 12 m | **34 m** (20–45) | İBB bina sayısı / OSM yol uzunluğu (veri); eski değer enkaz kapanmalarını ~3 kat abartıyordu |
| Bina başına kurtarma süresi | — | **6 saat** (3–12) | Tek kurtarma 5–18 saat (İngiltere ve Kanada ekipleri, 2023); Marmara 1999 ortalama mahsur kalma 6,7 ± 5,7 saat; Haiti 2010 medyan çıkarma 2,1 gün |
| Çok ağır hasarlıda kurtarma payı | — | **%90** (70–100) | Coburn–Spence: çöken binada sakinlerin ~%74'ü mahsur kalır |
| İzinli personel katılımı | — | **×2** (1,5–3) | Japonya 2011: bir belediyenin itfaiye personelinin %83'ü depremden etkilendi; personelin kendi aile ve konut sorunları katılımı azaltır |
| Dış takviye zamanı | — | **24 saat** (12–48) | INSARAG 2023 Türkiye: ekipler saatler içinde mobilize oldu, bölgeye varış 1–2 gün |
| Enkaz yol kapatma | Yol sınıfı tablosu (varsayım) | **Yayılma modeli**: r ~ log-normal (medyan 0,72), ön cephe payı 0,55 | Korkmazyürek vd. 2025: Elbistan 2023, 176 yıkılmış binada ön cephe enkaz mesafesi |
| Sıvılaşmada yol hasarı | — (boru hasarı vekili) | Hazus kalıcı zemin deformasyonu eğrileri; yanal yayılma İBB raporundan | Hazus Teknik Kılavuzu; medyanlar Petala ve Klimis (2024) Tablo 3'teki Hazus hasar eşikleriyle uyumlu; İBB/OYO 2007 Tablo 8.4.4.1 |
| Tsunami yol kırılganlığı | — | log-normal, medyan 1 m | Williams vd. 2020 |
| Tsunami bina kırılganlığı | — | log-normal, üç düzey | Biçim Suppasri vd. 2013; değerler varsayım |

### 5.3 Kaynak bulunamayan başlıca varsayımlar

Araç hızları, tünel hasarı, zemin katsayısı, acil yol etkisinin büyüklüğü, erişim yarıçapı, grup/müfreze kaynak oranı, yangın araçlarının kurtarma payı, ekip büyüklüğü, ağır hasarlıda kurtarma payı, kurtarma süresinin değişkenliği, izinli personelin geliş saati, ilçeye ayrılan dış ekip sayısı, enkaz üzerinde yürüme hızı, bina çekme mesafesi, ana yol tıkanması, belediye ekibinin katılım oranı ve çıkış saati. Bunların hepsi duyarlılık analizine girdi; hangilerinin sonucu gerçekten etkilediği bölüm 6'da.

---

## 6. Belirsizlik analizi

### 6.1 Duyarlılık analizi

**Yöntem:** Her parametre sırayla düşük ve yüksek değerine çekildi, diğerleri orta değerde tutuldu (tek seferde bir faktör). Ayrıca tüm parametreler birlikte kötümser ve iyimser uca çekildi. Tüm koşular aynı rastgele tohumla yapıldı (ortak rastgele sayılar); böylece farklar yalnızca parametreden kaynaklanır.

**Neden tek seferde bir faktör?** 37 parametre için hangi varsayımın sonucu belirlediğini şeffaf biçimde göstermek amaçtı; varyans tabanlı küresel yöntemler (ör. Sobol) çok daha fazla model koşusu gerektirir ve bu aşamada sıralama bilgisi yeterliydi. Etkileşimler kısmen "tümü kötümser / tümü iyimser" koşularıyla yakalandı.

![Duyarlılık analizi (tornado)](examples/duyarlilik_tornado.png)

**Çok ağır hasarlılara 72 saatte ulaşma** (Kadıköy; izinli personel + en ağır önce; orta değer %84; tümü kötümser %16,5, tümü iyimser %100):

| Parametre | Düşük değerde | Yüksek değerde |
|---|---|---|
| Bina başına kurtarma süresi (3 / 6 / 12 sa) | %100 | %43 |
| Günlük fiilî çalışma (12 / 18 / 24 sa) | %56 | %99 |
| İzinli personel katılımı (×1,5 / ×2 / ×3) | %62 | %100 |
| Çok ağır hasarlıda kurtarma payı (%70 / %90 / %100) | %99 | %73 |
| Ekip büyüklüğü (4 / 5 / 6 kişi) | %93 | %69 |
| Yangın araçlarının kurtarma payı (%30 / %50 / %70) | %74 | %84 |

**Çıkarımlar:**
- Sonucu **kurtarma süresi, çalışma saati ve izinli personel** belirliyor. Üçü de literatüre dayanıyor ama aralıkları geniş. Belirsizliği en çok azaltacak veri: 2023 depremindeki bina başına ekip-saat ve ekiplerin fiilî çalışma düzeni.
- **Yol parametreleri** saatlik dağıtım sonucunu neredeyse hiç etkilemiyor (±1 puan).
- **Dakika ölçeğindeki erişimde** en etkili parametre araç hızı: toplanma alanlarına p90 süresi düşük hızda 7,2 dk, yüksek hızda 3,3 dk (orta 4,3). İkinci sırada ana arter tıkanması (6,3 dk). Enkaz yayılma parametrelerinin etkisi ±0,2 dk.
- Zeytinburnu'nda sıralama aynı; ama tümü iyimser uçta bile sonuç %60'ta kalıyor (bölüm 9).

### 6.2 Monte Carlo yakınsaması

**Soru:** Simülasyon sayısı arttıkça sonuçlar kararlı hale geliyor mu? İlk sürümdeki 300 senaryo yeterli mi?

**Yöntem:** Tek bir 5.000'lik zincir koşuldu ve N = 300, 500, 1.000, 2.000, 5.000 için ilk N senaryo değerlendirildi (iç içe örnekler: yakınsama eğrisi). Ayrıca 5.000 senaryo N büyüklüğünde **ayrık gruplara** bölündü (ör. 16 × 300); gruplar arası fark, o N'de tahminin gerçekte ne kadar oynadığını gösterir. Güven aralıkları: ortalama için merkezi limit teoremi, medyan için yeniden örnekleme, olasılıklar için Wilson aralığı; en kötü durum için VaR95 ve CVaR95.

![Monte Carlo yakınsaması](examples/monte_carlo_yakinsama.png)

**Sonuçlar:**
- **Ortalama ve medyan 300'de zaten kararlı:** toplanma alanlarına ortalama ulaşım 4,040 dk (N = 300) ile 4,039 dk (N = 5.000); fark üçüncü ondalıkta.
- **Nadir olaylar ve en kötü durum 300'de güvenilir değil:** 16 bağımsız 300'lük grupta ulaşılamama olasılığı %0,002 ile %0,027 arasında (10 kattan fazla fark). 1.000'de bu aralık %0,010–0,023'e daralıyor. 300 senaryoda 2 toplanma alanının harita rengi 5.000'lik sonuçtan farklı; daha büyük N'de yalnızca sınırdaki 1 alan.
- **Karar:** rota analizinin varsayılan senaryo sayısı 300'den **1.000**'e çıkarıldı (5.000 senaryo ~1 dk sürüyor, yani maliyet düşük).
- **Dağıtım simülasyonu:** 100 tekrarlık tahmin (%83,8) 2.000 tekrarın sonucundan (%84,2) yarım puan farklı. Senaryolar arası farklar (ör. nöbetçi %41 ↔ izinli %84) bu belirsizliğin çok üzerinde; bu yüzden karşılaştırmalar için 100–300 tekrar yeterli, en kötü %5 raporlanacaksa en az 1.000 tekrar gerekli.

---

## 7. Model doğrulaması

Kadıköy için deprem sonrası gözlenmiş yol kapanması ya da kurtarma verisi yok; doğrudan "tahmin ile gerçek" karşılaştırması mümkün değil. Model değerlendirme literatüründeki ayrıma uygun olarak üç tamamlayıcı kontrol ve Kadıköy'e özgü bir çalışmayla karşılaştırma yapıldı. Aynı kontroller Zeytinburnu için de çalıştırıldı (bölüm 9.6).

![Model doğrulaması](examples/model_dogrulama.png)

### 7.1 A — Stres testleri

Model değişikliklere beklenen yönde ve makul büyüklükte tepki veriyor mu?

| Değişiklik | 72 saatte ulaşma | Medyan ilk ulaşma | Alanlara p90 |
|---|---|---|---|
| Temel | %83,2 | 44,8 sa | 4,25 dk |
| Yol kapanması +5 puan | %83,3 | 44,9 sa | 4,78 dk |
| Ekip ×2 | %100 | 21,4 sa | – |
| Ekip ×0,5 | %40,0 | 92,4 sa | – |
| Kurtarma süresi 3 sa | %100 | 23,9 sa | – |
| Kurtarma süresi 9 sa | %55,5 | 65,7 sa | – |

- Tüm tepkiler beklenen yönde. Medyan ilk ulaşmanın kurtarma süresine esnekliği ≈ 0,93: sistem kapasite sınırlı. Yol kapanmalarındaki artış yalnızca dakika ölçeğini etkiliyor (esneklik ≈ 0).
- **İç tutarlılık:** ekip sayısını yarıya indirmek ile kurtarma süresini iki katına çıkarmak kapasiteyi aynı oranda düşürür; model ikisinde de yakın sonuç veriyor (%40 ve %43). Küçük fark, daha az ekibin binalar arasında daha uzun yol gitmesinden kaynaklanıyor.

### 7.2 B — Kapanma mekanizması senaryoları

Aynı depremde kapanmaların nasıl oluştuğu ne kadar fark yaratıyor? Mekanizmalar literatürden alındı: rastgele arıza ve hedefli saldırı ayrımı (Albert, Jeong ve Barabási 2000), hasarın mekânsal korelasyonu (Jayaram ve Baker 2009).

| Senaryo | Alanlara p90 ort. | p90 > 7 dk alan | Ulaşılamama | 72 saatte ulaşma |
|---|---|---|---|---|
| Normal yol ağı (kapanma yok) | 3,94 dk | %10,1 | %0 | %84,9 |
| **Model: risk bazlı kapanma** | 4,25 dk | %12,3 | %0,02 | %83,2 |
| Rastgele kapanma (aynı beklenen sayı) | 4,31 dk | %13,8 | %0,00 | %83,4 |
| Mahalle bazında kümelenmiş hasar | 4,27 dk | %13,0 | %0,10 | %85,0 |
| Kritik yolların kapanması | 5,99 dk | %31,9 | %0 | %85,2 |
| Yüksek hasar (bina hasarı ×2) | 4,42 dk | %15,2 | %0,06 | %39,2 |

- **Dakika ölçeğinde kapanmaların sayısı değil, hangi yolların kapandığı önemli.** Aynı sayıda yol kapandığında kritik yolların kapanması kötü durum süresini 4,3'ten 6,0 dakikaya çıkarıyor.
- **Kümelenmiş hasar ortalamayı değil kuyruğu değiştiriyor:** ulaşılamama olasılığı 6 kat artıyor. Bu, bağımsızlık varsayımının en kötü durumu hafife alabileceğini gösteriyor.
- **Saatlik dağıtımı hasar düzeyi belirliyor:** tüm kapanma senaryoları %83–85 arasında; bina hasarı iki katına çıkınca %39.

### 7.3 C — Gerçek olaylarla örüntü kontrolü

Örüntü odaklı doğrulama (Grimm vd. 2005): model, başka depremlerde gözlenen örüntüleri, o yerin hasar düzeyi verildiğinde üretebiliyor mu?

- **Kobe 1995 (Ieda vd.):** yol tıkanmasını yıkılma oranı ve yol genişliği belirledi; en ağır bölgelerde sokak bağlantılarının yaklaşık yarısı tıkalıydı. Model aynı örüntüyü üretiyor: ağır hasarlı bir bölgede (%20–30 yıkılma) ara sokaklarda %40–54 tıkanma; %30 yıkılmada ara sokak / mahalle yolu / cadde / arter %54 / %40 / %29 / %17.
- **Antakya 2023 (Awan vd. 2024):** olay noktalarının %80'inde acil durum rotası değişti. Kadıköy ağında model %80'e yaklaşık %4 yıkılma oranında ulaşıyor; Hatay il genelinde yıkılan bina oranı ~%6,7. Zeytinburnu ağında hasar ×2 (%6,4 yıkılma) ile %82. Model yüksek hasarda kapanmaları hafife almıyor, varsa biraz abartıyor.
- **Kurtarma zamanlaması:** model (izinli personel) çok ağır hasarlı binalara medyan 44 saatte ulaşıyor; Haiti 2010'da kurtarılanların medyan çıkarılma süresi 50 saat. Aynı büyüklük sırasında. Ancak ilk 24 saatte model literatürün çok gerisinde (%27'ye karşı %89), çünkü erken kurtarmaların çoğunu komşular yapıyor ve model yalnızca itfaiye ekiplerini içeriyor.

- **Fikirtepe (Byun ve D'Ayala 2022):** Kadıköy'ün Fikirtepe bölgesi için yapılan yol tıkanması çalışmasında yola 16 m'den yakın, tamamen yıkılan bir bina yolu 0,625 olasılıkla tam kapatıyor (kural tabanlı varsayım). Aynı bölgede modelin bina başına kapatma olasılığı ara yollarda 0,36 (ara sokak 0,45, mahalle yolu 0,38). Fark büyük ölçüde enkazın yalnızca ~%55'inin sokağa yıkılmasından geliyor; Byun ve D'Ayala'da yön ayrımı yok. Onların sonuç metrikleri (çok haftalık toparlanma ufkunda dayanıklılık kaybı) 72 saatlik metriklerle doğrudan karşılaştırılamadığı için yalnızca kapatma kuralı karşılaştırıldı.

### 7.4 Doğrulamanın sonucu

- **Güvenilen:** modelin değişikliklere tepkisi beklenen yönde ve iç tutarlı; senaryolar arası karşılaştırmalar model belirsizliğinin çok üzerinde; yol tıkanma mekanizması gerçek depremlerdeki örüntüleri ve büyüklükleri üretiyor.
- **Dikkat edilmesi gereken:** mutlak değerler (ör. "%84") kurtarma süresi, çalışma saati ve ekip sayısı varsayımlarına çok duyarlı; ilk 24 saat kötümser.

---

## 8. Bulgular ve bulguların nasıl seçildiği

### 8.1 Seçim ölçütleri

Modelin ürettiği yüzlerce sayı arasından raporlanacak bulgular üç ölçütle seçildi:

1. **Karar değeri:** Bir planlamacının yapabileceği bir şeyi (öncelik kuralı, personel çağırma, ekip konuşlandırma, iskele kullanımı) değiştiriyor mu?
2. **Belirsizliğe dayanıklılık:** Fark, Monte Carlo güven aralıklarının ve duyarlılık analizindeki oynamanın üzerinde mi? Örneğin nöbetçi ↔ izinli personel farkı (%41 ↔ %84) güven aralığının (±1,8 puan) çok üzerinde, bu yüzden raporlandı.
3. **Karşılaştırma önceliği:** Mutlak değerler varsayımlara duyarlı olduğundan bulgular mümkün olduğunca **senaryolar arası karşılaştırma** olarak ifade edildi.

### 8.2 Yol ağı ve erişilebilirlik

![Mahalle özeti](docs/img/sonuc_mahalle_ozeti.png)

- 138 doğrulanmış toplanma alanının **tamamına** itfaiye kötü durumda (p90) bile 10 dakika içinde ulaşabiliyor; ortalama ~4 dk, en kötü %5 senaryoda en kötü alan ~9 dk.
- **23 Nisan Parkı (Zühtüpaşa)** en kırılgan alan: senaryoların %1,2'sinde araçla 100 m içine ulaşılamıyor; iki erişim sokağının ikisi de dar ve yüksek riskli.
- **Bostancı ve Kozyatağı** en uzak bölgeler (normal koşulda ~7 dk).

![Toplanma alanlarına erişim](docs/img/sonuc_toplanma_erisim.png)

### 8.3 Kapasite ve dağıtım

Kadıköy'deki çok ağır hasarlı binaların ilk 72 saatte ilk ekibin ulaştığı payı:

| Kapasite | En yakın önce | En ağır hasarlı önce |
|---|---|---|
| Yalnız nöbetçi vardiya | %25 | %41 |
| + izinli personel (6. saat) | %48 | **%84** |
| + 10 dış ekip (24. saat) | %66 | %100 |

![Dağıtım eğrileri](examples/kadikoy_dagitim_egrileri.png)

- **Öncelik kuralı tek başına çok etkili:** çok ağır hasarlılara öncelik vermek, toplam ilerlemeyi düşürmeden bu binalarda kapsamayı %25'ten %41'e çıkarıyor.
- **En büyük kaldıraç izinli personelin hızlı çağrılması:** dış yardım olmadan çok ağır hasarlıların ~%84'üne 72 saatte ulaşılabiliyor.
- **Bedeli:** öncelik kuralı ağır hasarlı binaları bekletiyor (72 saatte %0–19). Hangi kuralın daha çok can kurtaracağı hayatta kalma eğrisine bağlı ve model bunu içermiyor.
- **Mekânsal eşitsizlik:** istasyona uzak Bostancı ve Kozyatağı'nda medyan ilk ulaşma ~74–76 saat (72 saatte %34–36), istasyona yakın Göztepe ve Osmanağa'da ~18 saat.
- **Deniz yolu toplamı değil dağılımı değiştiriyor:** Bostancı 60 → 38 saat, Kozyatağı 57 → 46, Suadiye 47 → 39; buna karşılık istasyonlara yakın mahalleler biraz geç kalıyor. Değerli olan Bostancı iskelesi.

### 8.4 Tsunami

![Tsunami karşılaştırması](docs/img/sonuc_tsunami_karsilastirma.png)

| | İzinli personel | + 10 dış ekip |
|---|---|---|
| Tsunami yok | %84 | %100 |
| PIN | %76 | %98 |
| LSBC | %62 | %87 |
| LSY | **%47** (%65 – %33) | %67 (%91 – %46) |

- Tsunami ~1,6–2,3 km²'yi su altında bırakıyor; taşkında 12–19 km yol var ve 9–16 km'nin kapanması bekleniyor.
- **Yalnızca yol etkisi dağıtım sonucunu değiştirmiyor** (%84 → %84); asıl etki bina hasarından geliyor. LSY'de beklenen tsunami yıkılması orta kırılganlıkta 163 bina (61–333).
- **Deniz takviyesinin avantajı kayboluyor:** Bostancı iskelesinin kullanılamama olasılığı tsunamide %92–97'ye çıkıyor.
- Tsunamide yıkılan binalara ilk 72 saatte ulaşma yalnızca %13; hasar en düşük kapasiteli Erenköy istasyonunun bölgesine düşüyor.

---

## 9. İkinci ilçe: Zeytinburnu

### 9.1 Neden Zeytinburnu ve ne değişti?

Projenin prototipi Zeytinburnu için yapılmıştı (bölüm 2, aşama 0). Kadıköy modeli olgunlaştıktan sonra aynı model, kod değiştirmeden ikinci bir ilçeye uygulanabilsin diye ilçeden bağımsız hale getirildi: bütün scriptler ilçeyi `src/ilce.py`'den okuyor, ilçeye özgü girdiler (toplanma alanı kaynağı, deniz giriş noktaları, tsunami tablosu, sıvılaşma haritası, bina cephe oranı, belediye ekibi) tek bir sözlükte. Kadıköy çıktıları bu değişiklikten sonra birebir aynı üretildi.

Zeytinburnu iki açıdan iyi bir karşılaştırma: Avrupa yakasında, Kadıköy'den çok daha yüksek hasar beklenen bir ilçe; ve İBB'nin sıvılaşma haritası olan bir bölgede. Zeytinburnu için yapılan literatür taraması üç ekleme getirdi:
1. **Zemin sıvılaşması** (İBB mikrobölgeleme haritası),
2. **İlk saatlerde ana arterlerin sivil trafikle tıkanması** (Kobe 1995 ve Kahramanmaraş 2023 gözlemleri),
3. **Enkaz yayılma modeli** (Elbistan 2023 ölçümleri; iki ilçeye de uygulandı, bölüm 4.3).

Ayrıca kapasitenin çok yetersiz çıkması üzerine belediye arama kurtarma ekibi (ZAK) ayrı bir senaryo olarak eklendi.

### 9.2 İlçeye özgü veri

| Girdi | Kaynak ve işleme |
|---|---|
| Toplanma alanları | Zeytinburnu Belediyesi afet portalı (33 alan, sayfalı liste otomatik okundu). 20'si OSM/İBB nesneleriyle ya da elle konumlandırıldı, **17'si doğrulandı**; 13'ü konumlandırılamadı. |
| Tsunami | İBB–ODTÜ Marmara kıyıları raporu, Zeytinburnu bölümü (Kazlıçeşme, Sümer, Veliefendi). PIN satırları rapordaki PIN/YAN birleşik senaryosu. Bir tablodaki kaymış alan sütunu kaynak notunda düzeltildi. |
| Deniz giriş noktaları | Zeytinburnu Limanı ve Bakırköy İDO iskelesi (OSM). |
| Sıvılaşma | İBB/OYO (2007) Avrupa Yakası Güneyi Mikrobölgeleme Raporu, Şekil 8.2.2.1 (aşağıda). |
| Belediye ekibi | ZAK: 40 kişilik orta seviye + 32 kişilik hafif seviye ekip; merkez konumu belediye portalından. |

### 9.3 Sıvılaşma haritasının sayısallaştırılması

Rapordaki sıvılaşma tehlike haritası (250 m grid; AL: PL > 15, BL: 5 ≤ PL ≤ 15, CL: PL < 5) yalnızca görsel olarak yayımlanmış. `src/00c_sivilasma_haritasi.py` şu adımlarla poligon üretiyor:
1. PDF sayfası 6 kat ölçekte işleniyor (~8 m/piksel).
2. Haritadaki dört koordinat kesişimi (41°00'K × 28°40'/45'/50'/55'D) ile UTM 35K'ye benzerlik dönüşümü; artık hata 16,3 m.
3. OSM ilçe sınırlarıyla kenar hizalaması (chamfer eşleştirme): 46 m doğu, 69 m güney kayma düzeltildi.
4. Renk uzayında sınıflandırma ve poligonlaştırma. Haritanın tamamında AL 9,7 km², BL 14,9 km², CL 6,0 km².

**Bulgu:** Zeytinburnu'nun içinde AL hücresi neredeyse yok (tek yol parçası); ~150 yol parçası (~9 km) BL hücresinde. Yoğun AL şeridi doğudaki Fatih kıyısında (Yedikule–Samatya). Basında yer alan "Zeytinburnu'nun büyük kısmı sıvılaşabilir" ifadesi İBB'nin grid haritasıyla desteklenmiyor. BL'deki yollarda sıvılaşma kaynaklı kapanma olasılığı ortalama %5 (en fazla %10), AL parçasında %30.

**Yol hasarına geçiş:** Yanal yayılma raporun Tablo 8.4.4.1'inden (AL 0,30–1,19 m, ort. 0,75; BL 0,29–0,46 m, ort. 0,40; oturma 2–10 cm). Hazus kalıcı zemin deformasyonu eğrilerinin ağır/tam hasar medyanları (ana yol 60 in = 1,52 m, kent içi yol 24 in = 0,61 m; β 0,7) Hazus 5.1 kılavuzunun bir kopyasından alındı. Medyanlar Petala ve Klimis (2024) Tablo 3'teki Hazus hasar eşikleriyle (ana yol 1,50 m, kent içi yol 0,60 m) uyumlu; β değeri ikinci bir kaynaktan teyit edilmedi.

### 9.4 Erişilebilirlik ve kapasite

![Zeytinburnu mahalle özeti](docs/img/zeytinburnu_sonuc_mahalle_ozeti.png)

- **Hasar düzeyi:** 510 çok ağır ve 1.025 ağır hasarlı bina; 16.000 binanın %3,2'si çok ağır hasarlı (Kadıköy %0,8). Tahmini can kaybı 668 (Kadıköy 190). En riskli mahalleler Çırpıcı, Telsiz, Nuripaşa, Veliefendi, Gökalp.
- **Yollar:** ilçe içi ortalama kapanma olasılığı %7,3 (Kadıköy %3,9; 1,9 kat).
- **Toplanma alanları:** 17 doğrulanmış alanın tamamına itfaiye kötü durumda bile ≥%90 olasılıkla 10 dk içinde ulaşıyor; p90 ortalaması 3,3 dk, en kötü alan 6,0 dk. Mahallelere itfaiye medyan süresi 1,3–4,8 dk.
- **Kapasite:** ilçede tek istasyon var. Zeytinburnu İtfaiyesi (müfreze, tahmini 2,5 ekip) 13 mahallenin 11'ine bakıyor; sorumluluk bölgesinde ~757 kurtarma gerektiren bina. Hepsine bir kez ulaşmak ~2.400 saat (~100 gün), 72 saatte %3.

### 9.5 Dağıtım simülasyonu

Çok ağır hasarlı binaların ilk 72 saatte ilk ekibin ulaştığı payı (100 tekrar):

| Kapasite | En yakın önce | En ağır hasarlı önce |
|---|---|---|
| Yalnız nöbetçi vardiya | %4 | %6 |
| + izinli personel (6. saat) | %8 | %12 |
| + 10 dış ekip (24. saat, karayolu) | %12 | %19 |
| + 10 dış ekip (24. saat, deniz) | %17 | **%26** |
| + izinli + belediye ekibi (3. saat) | %16 | **%24** |

![Zeytinburnu dağıtım eğrileri](examples/zeytinburnu_dagitim_egrileri.png)

- Kadıköy'de %84 olan sonuç Zeytinburnu'nda **%12**. Çok ağır hasarlı binaların yarısına ilk ekibin ulaşması 240 saati aşıyor; yalnızca istasyonun yanındaki Gökalp'te 72 saatte %85.
- **Belediye ekibi** dış yardım beklemeden sonucu ikiye katlıyor (%12 → %24); 24. saatte karayoluyla gelen 10 dış ekipten (%19) fazla, çünkü 21 saat erken sahada. Duyarlılığı: personel katılımı %40 / %80 ile %20 / %29; çıkış saati 1 / 6 ile %25 / %24; hafif ekip verimi %30 / %70 ile %23 / %26. Sonucu en çok kaç kişinin gelebildiği belirliyor.
- **Deniz yolu Zeytinburnu'nda karayolundan iyi** (%19 → %26); Kadıköy'de fark yoktu. Tek istasyonun yükü çok ağır; denizden gelen ekipler o bölgeye girmeden işe başlıyor ve komşu istasyonlara düşen mahallelerde (Maltepe, Merkezefendi, Seyitnizam) ilk ulaşmayı 10 günün altına indiriyor.
- **Tsunami etkisi küçük:** LSY'de beklenen yıkılma 17 bina (8–31), 72 saatlik sonuç %12 → %12. Kazlıçeşme'de ≤10 dk erişim %97'den %62'ye düşüyor; Zeytinburnu Limanı heyelan tsunamilerinde 5–6 m su altında ve deniz takviyesinin avantajı azalıyor (%26 → %24).
- **Duyarlılık:** sıralama Kadıköy'le aynı (kurtarma süresi %23 / %6,5; izinli personel %10 / %18; çalışma saati %8 / %16), ama tümü iyimser uçta bile sonuç %60. Dakika ölçeğinde tümü kötümser uçta toplanma alanlarına p90 ortalaması 36 dk (Kadıköy 12,7): dar sokak ağı bazı alanları fiilen kopartıyor.

### 9.6 Doğrulama

- **Stres testleri:** ekip ×2 / ×0,5 ile %24 / %6; kurtarma süresi 3 / 9 saat ile %23 / %8. Sonuç ekip sayısıyla neredeyse doğrusal (esneklik ≈ 0,94–1,03); Kadıköy'deki doyma yok.
- **Kapanma senaryoları:** kritik yollar kapanınca p90 3,3 → 5,0 dk ve **alanların %5,9'u ulaşılamaz** (Kadıköy %0); kümelenmiş hasarda ulaşılamama %0,5 (Kadıköy %0,1). Zeytinburnu ağı daha az yedekli.
- **Antakya örüntüsü:** İBB hasarıyla rotaların %64'ü bozuluyor; hasar ×2'de (%6,4 yıkılma, Hatay il geneline yakın) %82, gözlenen %80'e çok yakın.
- **Zamanlama:** ilk 24 saatte çok ağır hasarlı binaların yalnızca %4'üne ulaşılıyor; vatandaş ve mahalle ölçeğinde kurtarma kapasitesi belirleyici.
- **Monte Carlo yakınsaması:** 2.000 tekrarda 72 saatlik sonuç %11,9 [11,8–12,0]; 100 tekrarlık ana tahminden (%12,3) yarım puan farklı. En kötü %5 tekrarda ~%8. Çok ağır hasarlı binaların ~%62'sine 10 günlük simülasyon ufkunda hiç ulaşılamıyor. Süreyi kısaltmak için tekrarlar paralel üretildi: ilk 700'ü ana rastgele akıştan, kalan 1.300'ü beş bağımsız akıştan.

### 9.7 İki ilçenin karşılaştırması

![İki ilçenin karşılaştırması](docs/img/ilce_karsilastirma.png)

| Ölçü | Kadıköy | Zeytinburnu |
|---|---|---|
| Çok ağır hasarlı bina (oran) | 208 (%0,8) | 510 (%3,2) |
| İlçe içi ortalama yol kapanma olasılığı | %3,9 | %7,3 |
| Toplanma alanlarına p90 ortalaması | 4,3 dk | 3,3 dk |
| Kritik yollar kapanınca ulaşılamayan alan | %0 | %5,9 |
| İlçedeki istasyon (tahmini ekip) | 2 (~7,6) | 1 (2,5) |
| 72 saatte ulaşma (izinli + en ağır önce) | **%84** | **%12** |
| + 10 dış ekip (karayolu / deniz) | %100 / %100 | %19 / %26 |
| + belediye ekibi | – | %24 |
| LSY tsunamisinde 72 saatlik sonuç | %84 → %47 | %12 → %12 |

**Sonuç:** İki ilçede de yol erişimi dakikalar ölçeğinde iyi; asıl fark kapasitede. Zeytinburnu'nda 2,5 kat fazla çok ağır hasarlı bina üçte bir ekiple karşılanıyor; dış yardım da belediye ekibi de tek başına açığı kapatmıyor (en iyi senaryo: deniz yoluyla 10 dış ekip, %26). İkisinin birlikte etkisi simüle edilmedi. Zeytinburnu için en değerli adımlar ekip sayısını artırmak (belediye ekibinin büyütülmesi, ikinci istasyon, deniz yoluyla erken takviye planı) ve mahalle ölçeğinde gönüllü kurtarma kapasitesi; Kadıköy için doğu Kadıköy ve tsunamiye hazırlık.

---

## 10. Yazılım ve karar destek paneli

- **Yapı:** `src/00`–`src/10` arası her adım ayrı bir script; hedef ilçe `src/ilce.py`'den (`DEPREM_ILCE` / `--ilce`); `tools/analiz_zinciri.py` bir ilçenin tüm analizlerini sırayla yeniden üretir; ara çıktılar `data/processed/` altında. Parametreler `src/parametreler.py` üzerinden tablodan okunur; ortam değişkenleriyle kod değiştirmeden değiştirilebilir.
- **Hesaplama:** yol ağı scipy seyrek matrisine çevrilir; Dijkstra `scipy.sparse.csgraph` ile, en yakın düğüm eşleştirmesi `cKDTree` ile yapılır. 500 senaryoluk Monte Carlo panel içinde ~1 saniyede çalışır.
- **Panel (Streamlit):** ilçe, mahalle ve senaryo seçimi, yol kapanma olasılığı haritası, istasyonlar, en kısa ve en güvenilir rotanın canlı karşılaştırması, erişilebilirlik tabloları, ekip dağıtım senaryoları ve "ya olursa?" hesaplayıcısı. 4 senaryo × 2 mahalle × 7 bölümden oluşan 56 kombinasyonda otomatik test edildi.

![Karar destek paneli](docs/img/dashboard_genel_bakis.png)

---

## 11. Sınırlamalar

- **Doğrulama dolaylı:** iki ilçe için de gözlem verisi yok; karşılaştırmalarda ölçüler birebir aynı değil.
- **Parametreler:** 37 parametrenin 18'i varsayım; sonucu en çok belirleyen üç parametre literatüre dayanıyor ama aralıkları geniş. Sonuçlar mutlak tahmin değil, senaryolar arası karşılaştırma için uygundur.
- **Tek deprem senaryosu:** tüm analiz İBB'nin Mw 7,5 deterministik senaryosuna dayanıyor.
- **Bağımsız kapanmalar:** kümelenmiş hasar en kötü durumu kötüleştiriyor (bölüm 7.2).
- **Dağıtım:** hayatta kalma eğrisi yok; bir binaya tek ekip gider; yol açma çalışmaları ve zamanla açılan yollar yok; olay konumları bina değil, mahalledeki rastgele yol noktaları.
- **Kapasite:** istasyon başına araç ve personel resmî değil; deprem sonrası yangınlar ayrı modellenmedi; vatandaşların ilk saatlerdeki kurtarması yok.
- **Tsunami:** dalga dinamiği içermeyen küvet yaklaşımı; yüzey modeli (DSM) bina ve ağaç yüksekliklerini içeriyor; yalnızca hedef ilçenin kıyı mahalleleri için kalibrasyon verisi var (komşu ilçe kıyıları taşkınsız); bina kırılganlık değerleri varsayım; tahliye ve can kaybı modellenmedi.
- **Deniz:** iskele hasar olasılığı varsayım; deniz ekiplerinin varış zamanı karayoluyla aynı alındı.
- **Veri:** Kadıköy toplanma alanı listesi 2021 tarihli; Zeytinburnu'nda 33 alanın 13'ü konumlandırılamadı; 112 istasyonları açık veride yok.
- **Sıvılaşma:** Kadıköy için sayısallaştırılmış harita yok (boru hasarı vekili). Zeytinburnu haritası 2007 tarihli bir rapor görselinden sayısallaştırıldı (~16 m konum hatası, 250 m grid); sıvılaşma olasılıkları varsayım; oturma ve altyapı hasarı ayrıca modellenmedi.
- **Belediye ekibi:** katılım oranı, çıkış saati ve hafif ekip verimi varsayım; ekipman ve araç kısıtı yok.

---

## 12. Gelecek çalışmalar: literatüre dayalı deprem senaryo seti

En önemli sınırlamalardan biri tek bir deprem senaryosu kullanılması. Bu yüzden literatür tarandı. Verimizin kaynağı olan **İBB–Kandilli 2019** projesi ("İstanbul İli Olası Deprem Kayıp Tahminlerinin Güncellenmesi") Mw 7,5 deterministik senaryonun yanında 15 kırılma benzetimi ve 72, 475, 2.475 yıllık olasılıksal yer hareketleri için de hasar hesaplamış. Rapor, Mw 7,5 senaryosunu İstanbul'a yakın kırılmamış tüm fay parçalarının bir kerede kırıldığı bir "en kötü durum" olarak niteliyor ve hasar düzeyinin yaklaşık 250–300 yıllık tekrar periyoduna karşılık geldiğini belirtiyor.

İstanbul geneli çok ağır hasarlı bina sayıları:

| Senaryo | Çok ağır | Mw 7,5'e göre |
|---|---|---|
| En hafif benzetim (Mw 6,4) | 1.331 | ×0,1 |
| 72 yıllık yer hareketi | 4.728 | ×0,35 |
| **Mw 7,5 deterministik (mevcut model)** | **13.495** | **×1** |
| Benzetimlerin ortalaması | 21.221 | ×1,6 |
| En kötü benzetim (Mw 7,25, doğudan batıya) | 46.520 | ×3,4 |
| 475 yıllık yer hareketi | 57.468 | ×4,3 |

Önemli bir bulgu: aynı büyüklükteki (Mw 7,25) sentetik kırılmalar, kırılmanın konumuna ve yönüne göre 7,5 senaryosunun 0,2 ile 3,4 katı arasında hasar veriyor; yani büyüklük tek başına belirleyici değil. JICA (2002) çalışmasında da Mw 7,7 (tüm fayın kırılması) senaryosu Mw 7,5'ten yalnızca %16 daha fazla ağır hasar veriyor. Olasılık çalışmalarına göre İstanbul'da 30 yılda M > 7,3 deprem olasılığı %35, zamana bağlılık ve gerilme aktarımıyla %47 (Murru vd. 2016).

**Önerilen aktarım yöntemi:** Raporda bu senaryoların ilçe bazında ayrı sayıları yok. Her mahallenin elimizdeki beş kademeli hasar dağılımından o mahallenin kırılganlığı tahmin edilip, her senaryo için İstanbul genelindeki dört hasar kademesini tutturan tek bir sarsıntı çarpanı ayarlanabilir. Tek bir sayının dört rakamı birden tutturması aynı zamanda yöntemin bir sınamasıdır.

Diğer adımlar:
- En etkili parametreleri (bina başına ekip-saat, fiilî çalışma düzeni, izinli personel katılımı) 2023 Kahramanmaraş depremi raporlarıyla kalibre etmek.
- İstasyon başına gerçek araç ve personel verisini İBB İtfaiyesi'nden talep etmek.
- Ek ekiplerin en iyi konumunu bulmak (maksimum kapsama / p-medyan); Kadıköy'de parklar ve Bostancı iskelesi, Zeytinburnu'nda ikinci istasyon ya da belediye ekibi için aday noktalar.
- Kadıköy için İBB Anadolu Yakası mikrobölgeleme raporlarındaki sıvılaşma haritasını aynı yöntemle sayısallaştırmak; Zeytinburnu'nun eksik 13 toplanma alanını belediyeden koordinatla almak.
- Hayatta kalma eğrisi ekleyerek öncelik kurallarını kurtarılan can sayısı üzerinden karşılaştırmak; yangın olaylarını eklemek.

---

## Kaynakça

**Veri ve kurumsal raporlar**
- İBB ve Boğaziçi Üniversitesi Kandilli Rasathanesi ve Deprem Araştırma Enstitüsü (2019). *İstanbul İli Olası Deprem Kayıp Tahminlerinin Güncellenmesi Projesi.*
- İBB ve ODTÜ (2020). *Kadıköy İlçesi Tsunami Risk Analizi ve Eylem Planı Raporu.*
- İBB ve ODTÜ (2020). *İstanbul İli Marmara Kıyılarında Tsunami Kaynaklı Risk Araştırması — Sonuç Raporu* (Bölüm 9.7, Zeytinburnu).
- İBB ve OYO International (2007). *İstanbul Mikrobölgeleme Projesi — Avrupa Yakası Güneyi Raporu* (sıvılaşma tehlike haritası, Şekil 8.2.2.1; yanal yayılma, Tablo 8.4.4.1).
- FEMA. *Hazus Earthquake Model Technical Manual* (kalıcı zemin deformasyonu yol kırılganlık eğrileri).
- Zeytinburnu Belediyesi Afet Portalı: toplanma alanları ve arama kurtarma ekibi (afet.zeytinburnu.bel.tr).
- JICA ve İBB (2002). *The Study on a Disaster Prevention / Mitigation Basic Plan in Istanbul including Seismic Microzonation.*
- İBB Açık Veri Portalı: deprem senaryosu analiz sonuçları, mahalle bina analiz verisi, itfaiye istasyonları, sağlık kurumları, 1. derece acil ulaşım yolları, itfaiye araç / personel / istasyon sayıları.
- Kadıköy Kaymakamlığı, AFAD toplanma alanları listesi (2021).
- Copernicus GLO-30 Sayısal Yükseklik Modeli; OpenStreetMap.
- Belediye İtfaiye Yönetmeliği; UKOME 2024/2-1 kararı.

**Yol kapanması ve ağ dayanıklılığı**
- Albert, R., Jeong, H. ve Barabási, A.-L. (2000). Error and attack tolerance of complex networks. *Nature*, 406, 378–382.
- Castro vd. (2021); Yu, S. ve Gardoni, P. (2022). Enkaz kaynaklı yol kapanması modelleri. *Reliability Engineering & System Safety.*
- Jayaram, N. ve Baker, J. W. (2009). Correlation model for spatially distributed ground-motion intensities. *Earthquake Engineering & Structural Dynamics*, 38.
- Ieda, H. vd. Kobe 1995 depreminde yol tıkanması analizi.
- Awan vd. (2024). 2023 Kahramanmaraş depremlerinde acil durum rotalarının değişimi. *International Journal of Disaster Risk Reduction.*
- Bakioğlu, G. ve Karaman, H. (2018). HAZTURK ile İstanbul deprem sonrası trafik değerlendirmesi. *International Journal of Disaster Risk Reduction.*
- FEMA HAZUS köprü kırılganlık çerçevesi.
- Korkmazyürek, B., Kahraman, S. ve Polat, E. (2025). Earthquake-Resilient Housing Setback Distances and Open Road Networks for Sustainable Urbanization: A Case Study in Elbistan (Türkiye). *Sustainability*, 17(3), 1254. https://doi.org/10.3390/su17031254
- Byun, J.-E. ve D'Ayala, D. (2022). Urban seismic resilience mapping: a transportation network in Istanbul, Turkey. *Scientific Reports*, 12, 8188.
- Petala, E. ve Klimis, N. (2024). Fragility of Highway Embankments Exposed to Permanent Deformations Due to Underlying Fault Rupture. *Geosciences*, 14(11), 312. https://doi.org/10.3390/geosciences14110312 (Hazus yol hasar eşikleri, Tablo 3).

**Kurtarma, kapasite ve deniz**
- Macintyre, A. G. vd. (2006). Rescue time and survival in earthquakes. *Prehospital and Disaster Medicine.*
- Macintyre, A. G. vd. (2011). Haiti 2010 kentsel arama kurtarma deneyimi.
- Coburn, A. ve Spence, R. *Earthquake Protection* (mahsur kalma oranları).
- Ürdün USAR ekibi, 2023 Türkiye deprem müdahalesi saha çalışması (PMC).
- INSARAG (2023). Türkiye depremi sonrası değerlendirme raporu.
- Ozkapici vd. (2016). Deniz yolu ile afet lojistiği, İstanbul. *Natural Hazards.*
- ASCE (2023). Kahramanmaraş depremleri liman ve kıyı yapıları saha raporu.

**Tsunami**
- Williams, J. H. vd. (2020). Tsunami fragility functions for road and utility pole assets. *Natural Hazards and Earth System Sciences*, 20, 451–470.
- Suppasri, A. vd. (2013). Building damage characteristics based on surveyed data and fragility curves of the 2011 Great East Japan tsunami. *Natural Hazards*, 66.

**Yöntem ve doğrulama**
- Grimm, V. vd. (2005). Pattern-oriented modeling of agent-based complex systems. *Science*, 310, 987–991.
- Murru, M. vd. (2016). Marmara için M ≥ 7 kırılma tahmini ve zamana bağlı olasılık. *Journal of Geophysical Research.*
- Parsons, T. (2004). Recalculated probability of M ≥ 7 earthquakes beneath the Sea of Marmara. *Journal of Geophysical Research.*

Tüm bağlantılar ve her parametrenin kaynağı `data/parametreler.csv` ve projenin README dosyasında yer almaktadır.
