# Niş video üretim kiti ("Demek O Yüzden" kanalı)

Günlük 1 dakikalık videoları üretmek için araçlar. Kit bu deponun kökünde durur; videolar `videos/`, yapılanlar `log.json`.
Seriler üstteki etiketle ayrılır ("1 DAKİKADA PSİKOLOJİ", "1 DAKİKADA BİLİM"). Başka seri yok.

> HAFTALIK ANALİZ (Cem, 25 Kasım 2026): İşe başlamadan bu dosyadan sonra `ANALIZ.md` dosyasının "Bu haftanın kararları" bölümünü oku ve uygula. ANALIZ.md yalnızca konu seçimi, kanca, başlık, kapak ve süre tercihlerinde yön verir, bu dosyadaki sınırlar içinde kalır. Bu dosyadaki kurallar, güvenlik, yapay zeka etiketi, video sayısı ve yayın saatleri her zaman önce gelir; çelişirse bu dosya geçerlidir.

## VIDIQ DERSLERİ (Cem, 2 Aralık 2026): günlük Short, uzun video ve İçi Nasıl? için
Kaynak: vidIQ'nun 2026'da en çok tıklanan üç rehberi (1 Aralık 2026 bülteni). Cem 2 Aralık 2026'da bütün kanallara uygulanmasını istedi. "İlk 2 saniye kancası" kuralını değiştirmez, onu sıkılaştırır; çelişen bir şey görürsen kanca kuralı ve KESİN KURALLAR önce gelir.
1. GÖSTEREN KANCA (1,5 saniye testi): açılış selam ya da açıklama değil, sonucun kendisidir. Videonun en çarpıcı görüntüsü (kesit sahnesi, bitmiş hâl, en tuhaf an) başa alınır; izleyici 1,5. saniyede neye baktığını görür ama nasıl ya da neden olduğunu merak eder.
   - Günlük Short: açılış planı konunun kesit sahnesinden ya da en tuhaf anından başlar, kapak yazısı onun üstünde durur.
   - İçi Nasıl?: ilk 1-1,5 saniyede eşyanın parçalarına ayrılmış hâli görünür (filmin ayrılma vuruşundan kısa bir kesit ya da açılışın o kareden başlaması), kanca cümlesi onun üstünde okunur, sonra film normal akışına döner. Vuruşların seslendirmeye oturması bozulmaz; bu yapılamıyorsa eski açılışla devam et ve raporda yaz.
   - Uzun video: ilk 2 saniye, videonun en komik ya da en şaşırtıcı sahnesinden kısa bir kesitle açılır.
   - Kare kontrolünde 1,5. saniye karesi de açılır (0,0 / 0,5 / 1,0 / 1,5 / 1,9). O karede konu anlaşılmıyorsa ya da merak uyandıran bir şey yoksa açılış planını değiştir.
2. TEK SORU, TEK DUYGU: senaryo yazılmadan önce videonun cevapladığı tek soru (ya da izleyiciye bırakacağı tek duygu) tek cümleyle belirlenir. Her satır ona hizmet eder; soruyla ilgisi olmayan satır çıkar.
3. TAM HİKÂYE VE KÖPRÜ: video kendi içinde biter, kancanın sözü karşılanır. Ayrıca kanaldaki başka bir videoya merak bırakır: açıklamanın son cümlesi aynı merak türünden daha önce yayınlanmış bir videoya gönderme yapar (örnek: "Venedik'in altını merak ettiysen o video da kanalda."). Gönderme log.json'daki gerçek bir videoya olur, uydurulmaz. Kapanıştaki tek cümlelik vuruş kuralı aynen kalır; "abone ol" yalvarması yok.
4. TELEFON TESTİ: kapak ve ilk kare telefonda küçük görünür. Kare kontrolünde ilk kareyi `ffmpeg -i kare.png -vf scale=240:-1 telefon.png` ile (uzun video kapağında `scale=360:-1`) küçültüp Read ile aç. Dev kelime okunmuyorsa ya da ana nesne seçilmiyorsa düzelt.
5. BÖLÜNMÜŞ KAPAK (uzun video): konu bir değişim ya da karşılaştırma ise (önce/sonra, dışı/içi, normal/aşırı) 1280x720 kapak ikiye bölünür: solda karakter ya da yer önceki hâliyle, sağda sonraki hâliyle, üstlerinde en fazla birer kelime (küçük harf kuralı geçerli, örnek "önce" / "sonra"). İki yarının farkı yazı olmadan, telefon boyutunda bir bakışta anlaşılmalı; anlaşılmıyorsa başka kare seç. Konu bir değişim değilse eski kapak yöntemi geçerli. Aynı kapak kalıbını art arda iki uzun videoda kullanma.

## ÇİZGİ STİLİ (Cem, 6 Aralık 2026): günlük Short'lar artık bu stilde, aşağıdaki YUMURTA STİLİ bölümünün görsel kısmının yerine geçer
- Cem 4 Aralık'taki sivrisinek denemesini (cizgi/ornek/2026-12-04-sivrisinek) izleyip onayladı: "Onaylıyorum artık o şekilde yap".
  Günlük Short'ların (12:00 ve 19:00) hepsi bundan sonra ÇİZGİ STİLİNDE üretilir: ChatGPT'nin (gpt-image) çizdiği 2B, kalın
  konturlu, düz renkli karakterler ve resimli mekânlar; ağız (Rhubarb), göz kırpma, nefes, kahkaha, yürüme/uçma, kamera, efekt
  ve altyazı `cizgi/motor.py` ile kodla canlandırılır. Üretim yöntemi baştan sona `cizgi/README.md` "Günlük Short akışı"
  bölümündedir; önce onu oku. Haftalık İçi Nasıl? şimdilik eski yöntemiyle devam eder.
- UZUN VİDEOLAR DA ÇİZGİ STİLİNDE (Cem, 7 Aralık 2026: Pisa ve yüzük parmağı Short'larını izleyip "bu kaliteyi yatay uzun
  videolara da taşıyalım"). Yatay 7-10 dk videolar yumurta motoruyla DEĞİL, `cizgi/motor.py`'nin 16:9 kipiyle üretilir;
  akış `cizgi/README.md` "Uzun yatay video akışı" bölümündedir, takvim/konu/format/yükleme kuralları `uzun/README.md`'de kalır.
- Değişmeyenler: konu, senaryo iskeleti, ses (`yumurta/tools/ses.py`), WhisperX hizalama, CC0 müzik ve miks, kapak yazısı
  kuralları (küçük harf, dev kelime, yüzde 15-85 güvenli alan), konuya özel dünya, kesit sahnesi, kaynak kartı yüzde 45-65,
  altyazı yüzde 70, ilk 2 saniye kancası, döngü sonu, yapay zeka etiketi, dosya adı `videos/<YYYY-MM-DD>-<slug>-dikey.mp4`.
  Hikâye klasörü yine `yumurta/stories/<YYYY-MM-DD>-<slug>/` (ses ve müzik araçları bu yolu bekler); sahne dosyası story.js
  değil `cizgi.py`dir. Render bulutta yerelde yapılır (36 sn yaklaşık 1,5 dk); `yumurta-render.yml` Short için kullanılmaz.
- Kadro: "sen" her zaman Emre'dir (`karakter/emre/`, sarı kapüşonlu). Komik yan karakter konunun yerlisi ya da ilgili kişidir
  (teyze, rehber, garson, usta...): kadroda uygun olan varsa yeniden kullan, yoksa yeni karakter çizdir. Gerçek kişi, marka,
  logo ve telifli karakter çizdirme.
- ANLATIM (Cem, 6 Aralık 2026, Pisa'nın ilk sürümünü izleyip: "videoda sürekli birinin gülmesi gerekmiyor, daha açıklayıcı,
  güzel, sürükleyici bir video olmalı"). Bu kural görev talimatındaki VİRAL SENARYO İSKELETİ'nin "üçlü tırmanma" ve "yan
  karakterin tepkisi her seferinde büyür" maddelerinin ve bu dosyadaki "her videoda komik yan karakter" maddesinin yerine geçer:
  - Video konuyu adım adım ve görsel kanıtla anlatır: ne oldu, neden oldu, nasıl çözüldü / nasıl çalışıyor. Her satır bir
    öncekinin sorusunu açar ya da cevaplar (sürükleyicilik buradan gelir); dolgu ve şaka satırı yok.
  - Gülme, kahkaha ve "rehber gülüyor" türü tepki satırları yok. Yan karakter gerekiyorsa sessiz, yerinde ve kısa durur.
  - ARADA KOMİKLİK (Cem, 6 Aralık 2026: "arada komiklikler katarsın ama bilgi verici de olsun"): videoda 1-2 kısa komik an olur,
    ama bilgiyi taşıyan anlar: ilk çözüm denemesinin komik başarısızlığı (kuyu çöker, kova taşar), Emre'nin şaşkın ya da
    beceriksiz deneyi, görsel abartı (muz gibi kule, muz kabuğu). Şaka için ayrı satır yazılmaz; bilgi satırı esprili söylenir.
  - Anlatımı görselle destekle: kesit, ok, açı göstergesi, vurgu çerçevesi, rakam ve kaynak kartı (`ef_ok`, `ef_aci`, `ef_vurgu`,
    `kartlar`). Rakamlar ekranda kartla görünür. Örnek: `yumurta/stories/2026-12-07-pisa/` (ikinci sürüm).
  - Kanca, döngü sonu ve 2 saniye kuralı aynen geçerli. Kelime sınırı ANALIZ.md'deki süreye göre (30-40 sn için en fazla 100).
- Görsel bütçesi: bir Short için en fazla 8 yeni ChatGPT görseli (OpenAI hesabından ücretlendirilir). Önce kadrodaki pozları ve
  `arkaplan/` klasöründeki mekânları yeniden kullanmayı düşün; aynı mekân art arda iki videoda kullanılmaz.

## VİRAL FORMAT ANALİZİ (Cem, 6 Aralık 2026: "Instagram ve YouTube'daki videolara bak, en çok izlenenlerden analiz yap, o mantıklarda daha çok video yap")
vidIQ ile son 3 ayda Türkçe Reels/TikTok'ta ve dünyada YouTube Shorts'ta en çok izlenen animasyonlu açıklama videolarına bakıldı
(örnekler: nasilmisizle "10. kata su nasıl çıkıyor?" 6,5 milyon, became.tr kapı pervazı kol deneyi 4 milyon, nasilcalisiyorya
"bacak sallamak" 4 milyon, tuhafmevzular cıvata ucu 2,3 milyon, nasiloluyor.3d kuyu 2,1 milyon, mahalleceosu "Baba neden haftada 5 gün"
2,6 milyon; YouTube'da Zack D. Films "How A Canary Trap Works" 8,8 milyon). Ortak noktalar:
1. KONU İZLEYİCİNİN KENDİSİDİR. Üç kalıp tuttu; her konu birine uymalı:
   A) "Şu an sen de yapıyorsun / deneyebilirsin": bedenin, alışkanlığın ya da algının videoyu izlerken denenebilen bir yanı.
      Kanca doğrudan sorar ("Şu an bacağın sallanıyor mu?"), video izleyiciye küçük bir deney yaptırır, sonra nedenini gösterir.
      İzleyici kendinden bir şey katar: dener, sonucu yorumda yazar. 19:00 dilimi bu kalıptır.
   B) "Her gün görüyorsun ama nasıl çalışıyor?": gündelik mühendislik (su, asansör, sifon, cıvata, kuyu, köprü). Yapı: basit sorun →
      ilk çözüm denemesi başarısız olur (komik an burada) → bir üst çözüm → bir üst çözüm → bugünkü sistem → başa dönen döngü.
      Kesit ve simülasyon görüntüsü, adımları gösteren kısa ekran etiketleri. 12:00 dilimi bu kalıptır (yer konuları da bu yapıyla anlatılır).
   C) "Eğer ... olsaydın / olsaydı": izleyiciyi bir tarihe ya da duruma koyan senaryo ("Eğer 1963'te Derinkuyu'da evini tamir ediyor
      olsaydın"). Haftada en fazla 1-2 kez, A ya da B diliminin yerine.
2. KANCA: ilk karede eylem sürüyor (musluk açılıyor, bacak sallanıyor), ilk cümle izleyiciye soru ya da onun yaptığı şey, ikinci tekil kişi.
   Kapak yazısı da bu soru (yine küçük harf, dev kelime kuralı).
3. ANLATIM: her cümle bir öncekinin açtığı soruyu cevaplar ya da yenisini açar; "peki neden?" ritmi. Kısa ekran etiketleri ve oklar
   adımları gösterir (ef_ok, ef_vurgu, ef_aci, kartlar). Gerçek rakam ekranda kartla görünür.
4. SÜRE: kazananların çoğu 30-45 sn. ANALIZ.md'deki süre testi sürerken onun aralığına uy.
5. BİTİŞ: döngü (son kare ilk kareye bağlanır). Açıklamada izleyiciye kendi deneyimini soran tek soru
   ("Sen denedin mi, parmağın kalktı mı?"); videonun içinde "yorumlara yaz" denmez.
6. Konu ve başlık kopyalanmaz: bu kanalların yaptığı konuyu aynen yapma, kalıbı kendi konunla kullan.
7. KENDİ VERİMİZ (6 Aralık 2026, YouTube ve Instagram herkese açık sayılar; YouTube / Instagram):
   Saçın neden beyazlar? "Aslında hiç beyazlamıyor" 169 bin / 226 bin; Amsterdam "Evler bu yüzden bilerek eğik" 18 bin / 26,5 bin;
   Dubai "çöl kumunun nesi eksik?" 14 bin / 35,7 bin; Kellik "Ensedeki saç neden dökülmez?" 4,9 bin / 32,4 bin; Sivrisinek "Kanın tatlı
   olduğu için değil" 26 bin / 7,1 bin (2 günlük). Zayıflar: Venedik 1,1 bin / 2,4 bin, Kapadokya 2,3 bin / 3,3 bin, Yemekten sonra uyku
   2,4 bin / 2 bin. Ders: kazananların hepsi herkesin bildiği bir inancı ya da gördüğü bir tuhaflığı TERS ÇEVİRİYOR ve başlığın ikinci
   yarısında bunu söylüyor ("Aslında hiç beyazlamıyor", "bilerek eğik", "kanın tatlı olduğu için değil"). Zaten bilinen bilgi (Venedik
   kazıkları, Kapadokya yeraltı şehri) tutmuyor. Bu yüzden: her başlık "soru + ters köşe" iki parçalı yazılır, konu seçerken "izleyici
   şu an neye inanıyor, biz neyi tersine çeviriyoruz?" sorusunun cevabı yoksa konu seçilmez. Not: Burj Khalifa Instagram'da 31 izlenmede
   kaldı (YouTube'da 14 bin); Buffer'da o gönderinin Reel olarak gidip gitmediği kontrol edilmeli.

## YUMURTA STİLİ (Cem, 24 Kasım 2026): bu bölüm aşağıdaki görsel, akış ve sayı kurallarının yerine geçer
- (6 Aralık 2026'dan beri günlük Short'lar ÇİZGİ STİLİNDE, yukarıdaki bölüm.) Uzun videolar yumurta kafa stilinde üretilir: 3B dünya, 2B
  yumurta kafalı komik karakterler, `yumurta/` klasöründeki motorla. Eski çizgi adam motoru (`render.py`, `build.sh`,
  `script.py`, `voice_google.py`, `sync.py`) ARTIK KULLANILMAZ; dosyalar arşiv olarak durur. Cem: "bundan sonraki tüm
  çöp adam animasyonlarını bu şekilde yap" (24 Kasım 2026).
- Üretim yöntemi baştan sona `yumurta/README.md` dosyasındadır; önce onu oku. Ses `yumurta/tools/ses.py`, sahneler
  `yumurta/stories/<YYYY-MM-DD>-<slug>/story.js`, tam render GitHub Actions'ta (`yumurta-render.yml`, paralel parçalar).
- GÜNDE 2 SHORT (Cem, 24 Kasım 2026; eski "günde 3" kuralının yerine). Saatler: 12:00 ve 19:00 (Europe/Istanbul).
  Her Short 30-60 sn (Cem'in beğendiği örnek 27 sn), dikey 1080x1920, 30 fps. Boş saat dilimi kuralı aynen geçerli (Buffer'da dolu dilime ekleme).
- Karakterler komik ve abartılı olur; Cem'in beğendiği örnek `yumurta/stories/dus-fikri` içindeki patron (büyük kafa,
  bıyık, düğmeli ceket, kahkaha ve sinsi bakış). Her videoda en az bir böyle "komik yan karakter" (patron, komşu,
  öğretmen, anne, garson...) olur; anlatılan kişi izleyicinin kendisidir ("sen").
- YENİ GÖRÜNÜM (Cem, 29 Kasım 2026; örnek videoyu izleyip "işle" dedi). Rakip bir kanalda patlayan videolara bakıldı:
  farkı konu türü, kapak ve konuya özel dünya yapıyor. Bundan sonra her Short'ta:
  - KAPAK YAZISI `yumurta/lib/kapak.js` ile (eski `kanca.js` artık kullanılmaz): üç katlı başlık, konunun anahtar kelimesi
    DEV, sorunun geri kalanı altında küçük. HEPSİ KÜÇÜK HARF (Cem: "kapakta büyük harf kullanma, hepsi küçük harf olsun");
    kapak.js metni kendisi tr-TR küçük harfe çevirir. Örnek: `kapakYazisi(g, t, ctx.W, ctx.H, { dev: 'venedik', alt: 'suyun üstünde nasıl duruyor?' })`,
    gerekirse `ust: 'sokakların altından'` gibi kısa bir giriş satırı. Dev kelime tek kelime ve konuyu tek başına anlatır
    (yer adı, organ, nesne: venedik, dubai, kapadokya, saçlar). Yazı yüz ve ana nesneyle çakışıyorsa `y: .55` ile aşağı alınır;
    o zaman kanca altyazısı story.js `overlay` içinde yüzde 46,5'e çizilir ve motorun altyazısı kanca bitene kadar kapatılır
    (`captions: t > hookEnd`; örnek `yumurta/stories/2026-11-30-venedik`).
  - KONUYA ÖZEL DÜNYA: her video konunun geçtiği yerde kurulur (Venedik'te kanal, köprü, kubbe, gondolcu; Dubai'de çöl ve
    kum gemisi; uyku konusunda yatak odası). Önceki iki videonun setini aynen tekrar etme; aynı mor iç mekân arka arkaya gelmez.
  - KESİT SAHNESİ: konunun içi varsa (temel, boru, toprak altı, beden içi, makine) en az bir planda kesit görünümüyle
    içini göster (örnek: suyun altındaki kazık ormanı). Kapak için en iyi kare çoğunlukla budur.
  - Kapak karesi "bu ne şimdi?" dedirtir: dev kelime + konunun en tuhaf görüntüsü. Kaynak, sayı gibi kartlar ekran
    yüksekliğinin yüzde 45-65'inde, altyazının (yüzde 70) üstünde durur.
  - Rakip kanalların konu ve kapaklarını birebir kopyalama, kendi açımızla anlat.
  - "BAKIN" KURALI (Cem, 29 Kasım 2026): "Bakın" her videoda ikinci satırda geçiyordu. Artık en fazla bir kez, çoğu videoda hiç;
    dönüş sözü her videoda değişir ya da hiç olmaz. Ayrıntı `yumurta/README.md` 1. bölüm 2. adım. Uzun videolar ve İçi Nasıl? için de geçerli.
  - Yer konularında görev talimatındaki senaryo iskeleti aynen geçerli: "sen" oraya giden ziyaretçidir ("Venedik'te bir
    gondoldasın..."), komik yan karakter oranın yerlisidir (gondolcu, komşu, işçi).
- KAPAK GÜVENLİ ALANI (Cem, 24 Kasım 2026: "Kapak fotoğrafı tam görünmüyor. Bundan sonrakileri sığacak şekilde ayarla").
  Instagram ve TikTok profil ızgarası dikey kapağın yalnızca ortadaki 3:4 bölümünü gösterir: üstten ve alttan yüzde 12,5
  kesilir. İlk karede (kapak) kapak yazısının tamamı, yüz ve ana nesne ekran yüksekliğinin yüzde 15-85 aralığında durur.
  `kapak.js` yazıyı varsayılan olarak yüzde 17'den başlatır; `y` değerini 0,15'in altına, alt satırın bitişini 0,85'in
  altına indirme. Kafa, şapka ve kartlar yazıyla üst üste binmesin; gerekirse açılış planında kamerayı geri çek ya da
  yazıyı aşağı al. Kare kontrolünde ilk kareyi 3:4'e kırpıp ayrıca aç:
  `ffmpeg -i kare.png -vf "crop=iw:iw*4/3" kapak.png`. Yazı kesiliyorsa ya da yüze biniyorsa düzelt, sonra render'a gönder.
  Seri etiketi ("1 DAKİKADA PSİKOLOJİ") ve video boyu duran `HOOK` satırı bu stilde YOK.
- Ses: Achird, `gemini-3.1-flash-tts-preview`, `ses.py tts` (senaryo tek istekte okunur, satırlara bölünür),
  `ses.py check` (sorunlu satır yeniden üretilir), `ses.py build --tempo 1.2-1.3 --kanca 1.1`. Günlük ses kotası
  10 istek: iki Short için yeter; gereksiz tekrar yapma.
- İÇİ NASIL? (Cem, 27 Kasım 2026): haftada bir, ayrı bir görevle anatomy-reveal Short'u üretilir (`anatomi/README.md`). Günlük görev bu Short'lara ve `anatomi/` klasörüne dokunmaz; 16:00 dilimi onlarındır.
- PARÇACIK EFEKTLERİ (Cem, 27 Kasım 2026): konfeti, kıvılcım, parıltı, toz ve duman efektleri `yumurta/README.md` 2. bölümdeki kurallarla kullanılır (videoda en fazla 2-3, anlamlı anlarda, art arda aynı efekt ana vurgu olmaz).
- WhisperX VE MÜZİK (Cem, 27 Kasım 2026): her videoda `yumurta/README.md` 3b (WhisperX kelime hizalama) ve 6. adım (Openverse'ten telifsiz CC0 müzik, librosa ile geçişler vuruşa) uygulanır. İkisi de GitHub Actions'ta çalışır; biri başarısız olursa video eski yöntemle (tahmini kelime saatleri / motorun kendi bestesi) yine üretilir ve raporda söylenir. Açıklamaya `Müzik: <baslik> (<sanatci>, CC0)` satırı eklenir.
- Kapanış: son satır "Bir sonraki videoda görüşmek üzere!" kuralı bu stilde kalkar; son satır tek cümlelik vuruştur
  (örnek: "Yani bazen en iyi düşünme yolu, düşünmeyi biraz bırakmak."). "Yarın" denmez.
- Dosya: bitmiş video `videos/<YYYY-MM-DD>-<slug>-dikey.mp4` olarak depoya konur (Buffer ve X görevi bu adı kullanır);
  Actions'taki `crf` 22 verilir ki dosya küçük kalsın (60 sn yaklaşık 15-25 MB).

## Kararlar (Cem)
- YATAY KOPYA YOK (Cem, 2026-11-19: "Shorts olarak attığın videoları yatay olarak atmana gerek yok bi daha").
  Günlük 1 dakikalık Türkçe videoların yatay sürümü YouTube'a ya da başka hiçbir yere YÜKLENMEZ, depoya da konmaz.
  Günlük görevde yatay video için `yt_upload.py` çalıştırılmaz; görev talimatında yatay yükleme adımı (ör. "6. YATAY VİDEO") varsa o adım atlanır.
  (Tek istisna dikey Short'tur: Buffer'ın günlük YouTube sınırı doluysa dikey video "Paylaşım" bölümündeki gibi doğrudan yüklenir.)
  Sebep: kanala günde 6-7 video gidince YouTube'un günlük yükleme sınırı doluyor ve Short'lar Buffer'da
  "The daily posting limit for this channel has been reached" hatasıyla düşüyor (2026-11-19 12:00 Short'u bu yüzden gitmedi).
  Bu kural bu dosyadaki ve görev talimatındaki yatay video maddelerinin hepsinden önce gelir.
  Uzun yatay videolar (Pzt-Per-Cmt 16:00, ayrı görev, `uzun/`) bu kuraldan etkilenmez; onlar yüklenmeye devam eder.
- GÜNDE 3 VİDEO (Cem, 2026-11-13). Günlük görev tek çalışmada üç video üretir: "Sırada" listesinin ilk üç konusu, listedeki sırayla.
  Birinci video 12:00'de, ikinci 15:00'te, üçüncü 19:00'da (Europe/Istanbul) üç platforma planlanır. Bu kural görev talimatındaki
  "bugünün videosu", "19:00" ve "aynı gün ikinci kez planlama" maddelerinin yerine geçer:
  - Önce Buffer'da bugünün gönderilerine bak. Bir saat dilimi (12:00, 15:00 ya da 19:00) üç kanalda da doluysa o dilime ekleme; yalnızca boş dilimleri doldur.
  - Planlanacak saate 30 dakikadan az kaldıysa ya da saat geçtiyse o video için şimdi + 30 dk kullan.
  - Akışın tamamı (senaryo, ses, hizalama, sahneler, kare kontrolü, build, push, Buffer) her video için baştan uygulanır. Bir videoyu bitirip planlamadan sonrakine başlama.
    `script.py` ve `render.py` depoda son üretilen videonun halini taşır; her video ayrı commit olur.
  - Bir video başarısız olursa diğerleri yine yayınlanır; hangisinin neden olmadığını Cem'e bildir. İş yarıda kalmasın.
  - Buffer ücretsiz planda en fazla 10 planlı gönderi tutar (3 video x 3 kanal = 9). Sınır hatası gelirse planlanamayan gönderiyi Cem'e bildir.
  - Rapor tek mesajdır: üç konu, üç YouTube başlığı, üç saat. Üç dikey video Cem'e gönderilir.
- Gemini ücretsiz kotada (Cem ücretli plana geçmek istemiyor): ses modeli günde 10 istek, `gemini-3-flash-preview` günde 20 istek.
  `sync.py` kota dolarsa (429) kendiliğinden `gemini-3.1-flash-lite` ile devam eder (günde 500); bir şey yapman gerekmez. Gereksiz `list`/`check` tekrarından kaçın.
  Ses kotası dolarsa o gün kalan videolar üretilemez; Cem'e bildir.
- Yayınlanan format dikey 1080x1920, 30 fps, 45-62 sn. `./build.sh <ad>` yatay `<ad>-yatay.mp4` da üretir;
  yatay dosya yalnızca "That's Why" İngilizce sürümünde depoya konur, Türkçe günlük videolarda depoya konmaz ve yüklenmez.
- Yatay düzen: dikey sahne çizimi solda (dikey koordinatlarda y 280-1260), sağda etiket + `TITLE` + büyük altyazı.
  Sahne çizimleri y 280-1260 dışına taşmamalı.
- Dil Türkçe. KONU DÜZENİ (Cem, 29 Kasım 2026; eski "yalnızca psikoloji ve gündelik bilim" kuralının yerine):
  - 12:00 Short'u: dünyadaki tuhaf yerler ve mühendislik (şehirler, yapılar, makineler, doğanın tuhaf işleri).
    Örnek: Venedik suyun üstünde nasıl duruyor?, Dubai çölün ortasında neden kum satın alıyor?
  - 19:00 Short'u: herkesin derdi; çok kişinin kendinde gördüğü beden ve yaşam soruları (kellik, beyaz saç, yemekten
    sonra uyku gibi). Tıbbi tavsiye ve teşhis yok, yalnızca "neden olur".
  - Konular karışık olur, tek tipe sıkışmaz; ölçüt çok kişinin merak etmesi ve kapağı görünce "bu ne şimdi?" demesi
    (Cem: "kellik gibi çoğu erkeğin dikkatini çekebilecek, başta görünce acaba burada ne anlatmak istemiş diyebileceğim").
    Yer konuları tarihe değebilir (Kapadokya yeraltı şehri gibi); asıl soru "nasıl/neden böyle" olmalı, tarih anlatısı değil.
    Siyaset, savaş, ölüm ve felaket anlatısı yok.
  Her video tek bir soru ve izleyene "demek o yüzden!" dedirtmeli.
- Görsel: krem zemin, el çizimi çizgi adam, mercan/turkuaz/sarı vurgu, büyük altyazı, üstte seri etiketi.
- Seri etiketi büyük (dikey 46 punto, yatay 40). Telefonda küçük kalmasın; küçültme.
- KAPAK: videonun ilk karesi kapaktır. İlk 0,45 sn (ses başlamadan) sahne 1'in en çarpıcı anı + dev kanca sorusu görünür
  (`COVER`, `COVER_AT`). Kanca kısa, merak uyandıran bir soru olmalı; görünce tıklatmalı.
- Dikeyde etiketin altında kanca sorusu (`HOOK`) video boyunca durur. YouTube Short kapağını kendi seçtiği kareden
  aldığı için her karede konu anlaşılmalı. Sahne çizimleri dikeyde y 315'in üstüne çıkmamalı (kanca satırıyla çakışır).
- İLK 2 SANİYE KANCASI (Cem, 2026-11-19; istisnasız her video: dikey, yatay, uzun video ve "That's Why" İngilizce sürümleri).
  İlk 2 saniye izleyiciyi ekrana kilitler. Logo, kanal adı, jenerik, selamlama ("Merhaba", "Bugün size ... anlatacağım"),
  boş, siyah ya da hareketsiz kareyle açılmaz.
  - 0:00 kapak karesi (`COVER`) doludur; ses en geç 0,5. saniyede başlar.
  - `script.py`'nin ilk satırı kanca cümlesidir: en fazla 8 kelime, 2. saniye dolmadan biter. Konunun en şaşırtıcı ya da
    izleyicinin kendini tanıdığı yanını cevabı vermeden ortaya koyar (beklenmedik iddia, "neden" sorusu, yarıda kesilen an).
    Cevap videonun ilerisinde gelir; kancanın verdiği söz mutlaka karşılanır. Yanıltıcı tıklama tuzağı ve uydurma bilgi yok.
  - İlk karede en fazla 5 kelimelik dev kanca yazısı ve sahne 1'in en çarpıcı anı; ilk 2 saniyede belirgin hareket
    (hızlı yakınlaşma, giriş animasyonu ya da ani kesme). Kanca yazısı altyazıyla üst üste binmez.
  - Bu kural bu dosyadaki ve `uzun/README.md`'deki diğer açılış kurallarından önce gelir; çelişirse buna uy.
- Ses: Gemini TTS, ses = Achird. Model: gemini-3.1-flash-tts-preview.
  gemini-3.8-flash-tts KULLANMA: stil talimatını da sesli okuyor.
- Cem'e yazılan her şey Türkçe, kısa, sade. Em dash yok.

## Dosyalar
- `script.py`: senaryo satırları (sahne no, altyazı metni, gerekirse TTS için ayrı yazım).
- `voice_google.py`: Gemini TTS. Tüm senaryoyu tek istekte okutur, `voice/raw_google.wav` yazar, satırlara böler.
- `sync.py`: parça dökümü (`list`), satır eşleme ve duraklama kısaltma (`build`), altyazı kontrolü (`check`). Kota dolarsa yedek modele geçer.
- `render.py`: çizim motoru + 6 sahne. `FMT=v` (dikey) veya `FMT=h` (yatay). Yeni videoda `scene1..6`, `HL`, `TITLE`, `HOOK`, `COVER`, `COVER_AT`,
  gerekirse `tag()` içindeki seri etiketi yeniden yazılır. Yardımcı fonksiyonlara dokunma.
- `build.sh`: iki formatı üretir, birleştirir, sesi ekler. Depo şişmesin diye kodlama `CRF=24`, `PRESET=medium` (render.py; gözle fark yok). Bir sahne render edilemezse durur, video üretmez.
- `yt_upload.py`: yatay videoyu YouTube'a normal video olarak yükler. Artık yalnızca uzun video görevi kullanır (bkz. Paylaşım). Yalnızca standart kütüphane kullanır.
- `feed.py`, `feed.xml`: eski Zapier/RSS denemesi. KULLANILMIYOR; `feed.py add` çalıştırma (aynı video iki kez yüklenmesin).
- `setup.sh`: bulut ortamı kurulumu (libEGL, Python paketleri, Poppins fontları). Tekrar çalıştırmak güvenli.

## Yeni video için akış
1. Konu seç (aşağıdaki havuz + log.json), en az iki güvenilir kaynaktan doğrula.
2. `script.py`: 14-16 satır, 110-120 kelime: kanca, "bunun adı var", deney/kanıt, neden olur, ipucu, kapanış.
   KAPANIŞ KURALI: "yarın" deme. Son satır "Bir sonraki videoda görüşmek üzere!"; sahne 6'daki büyük yazı "Bir sonraki videoda / görüşürüz!".
   - Rakamla yazılan yıl gibi ifadeler (ör. "1927'de") altyazıda kendi satırı olsun, TTS metni yazıyla ("Bin dokuz yüz yirmi yedide").
     Aksi halde altyazı sesin önüne geçer. Böyle bölünen satır sayıya dahil değil.
   - Yabancı adlar için TTS metnini okunuşla yaz (Zeigarnik -> Zaygarnik).
3. Kurulum (her yeni bulut oturumunda bir kez): `./setup.sh`. Betiğin yaptıkları:
   ```
   apt-get update && apt-get install -y libegl1                                  # skia libEGL.so.1 ister
   python3 -m pip install --break-system-packages skia-python soundfile numpy    # düz "pip" KULLANMA
   # Poppins-Regular/Medium/Bold.ttf -> /usr/share/fonts/truetype/google-fonts/
   ```
   - `pip` ile `python3` farklı Python sürümlerine bağlı olabilir. Paket hep `python3 -m pip` ile kurulur.
   - Poppins fontları bulut ortamında hazır gelmez. `https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;700`
     adresi tarayıcı olmayan istemciye (curl) ttf bağlantılarını verir; betik bunları indirir.
   Ses ve hizalama (ÖNEMLİ, her seferinde):
   ```
   python3 voice_google.py Achird gemini-3.1-flash-tts-preview    # hizalamasi guvenilir degil, sadece ham kayit icin
   python3 sync.py list                                           # parcalar + yazi dokumu
   python3 sync.py build "0-1,2-3,4,..."                          # her satira dusen parca araligi (satir sayisi kadar)
   ```
   `list` çıktısını senaryo ile karşılaştır: eksik ya da yanlış okunan cümle varsa sesi yeniden üret.
   `build` satır içi duraklamaları 0,22 sn'ye indirir; ham kayıt 65 sn üstü çıksa bile toplam 62 sn altına iner.
   Toplam süre 62 sn'yi geçerse senaryoyu kısalt ya da `GAP_AFTER` değerlerini azalt.
4. `render.py` sahnelerini yaz. Zamanları `L(i)` (satır başı/sonu) ve `cap_start(satır, 'kelime', varsayılan)` ile sese bağla.
   Her videoda `HOOK` (en fazla ~26 karakter soru), `COVER` (aynı sorunun 2-3 kısa satırı, büyük harf) ve
   `COVER_AT` (sahne 1'in kapakta görünecek anı, sn) değerlerini de yaz.
5. `python3 sync.py check`: her altyazı penceresinde duyulan söz, altyazıyla aynı olmalı. Altyazı sesten ÖNCE gelmemeli.
6. Kare kontrolü: `FMT=v python3 render.py still <klasör> 0 3 17 30 ...` ve `FMT=h` ile en az 6'şar kare; aç ve bak.
   `0` kapak karesidir: yazı taşmıyor mu, çizim çarpıcı mı, tek başına merak uyandırıyor mu?
   Türkçe günlük videolarda zorunlu format dikeydir (yatay yayınlanmıyor). İlk 2 saniye kontrolü: `0 0.5 1.0 1.9` karelerini ayrıca aç. İlk kare boşsa, kanca yazısı okunmuyorsa,
   ilk 2 saniyede hareket yoksa ya da kanca cümlesi 2 saniyeyi aşıyorsa (`voice/final.json` ilk satırın `end` değeri 2,0'dan büyükse) düzelt; düzelmiyorsa yayınlama, Cem'e bildir.
7. `./build.sh <YYYY-MM-DD>-<slug>`; süre, ses ve 3 kare son kontrol.
8. `voice/`, `scenes_*`, `silent_*`, `list_*`, kare klasörleri ve kökteki mp4'ler depoya eklenmez.

## Paylaşım
- Dikey video: Buffer (bahsish.co hesabı, yalnızca API anahtarıyla) üzerinden YouTube Short ("Demek O Yüzden"), TikTok, Instagram Reel. Günde üç video: 12:00, 15:00 ve 19:00.
- Yatay kopya: Türkçe günlük videoların yatay sürümü ARTIK YÜKLENMEZ (Kararlar: "YATAY KOPYA YOK", 2026-11-19).
- `yt_upload.py` kullanımı (yalnızca uzun video görevi için; günlük görev çalıştırmaz). Google projesi `dov-uploader` (Cem'in hesabı),
  uygulama "DOV Uploader", bağlı kanal "Demek O Yüzden". Buffer yatay videoyu YouTube'a kabul etmez ("Video must be vertical").
  ```
  YT_CLIENT_ID=... YT_CLIENT_SECRET=... YT_REFRESH_TOKEN=... python3 yt_upload.py videos/<ad>.mp4 \
      --title "<YouTube başlığı>" --desc "<açıklama>" --tags "demekoyuzden,<2-4 konu etiketi>" \
      --publish-at <YYYY-MM-DD>T<SS:DD>:00+03:00 --thumb <kapak karesi>
  ```
  - Üç değer görev talimatındaki `YT_CLIENT_ID:`, `YT_CLIENT_SECRET:`, `YT_REFRESH_TOKEN:` satırlarından okunur ve yalnızca komutta
    ortam değişkeni olarak kullanılır. Dosyaya, depoya (herkese açık), belleğe ya da mesaja YAZILMAZ.
  - Video önce gizli yüklenir, YouTube `--publish-at` saatinde kendisi yayına alır. Saat geçmişse `--publish-at` yerine `--privacy public` kullan.
  - Betik "thumb": "hata 403" dönerse kapak eklenmemiştir; video yine yüklenmiştir, rapora yaz.
  - Çıktı tek satır JSON: `id`, `url`, `privacy`, `publishAt`. Betik hata verirse bir kez daha dene; yine olmazsa Cem'e hata metnini bildir.
  - Ağ: `oauth2.googleapis.com` ve `www.googleapis.com` izinli siteler listesinde olmalı.
  - YouTube kanala 24 saatte yüklenebilecek video sayısını sınırlar; Short'lar da bu sınıra sayılır. Gereksiz yükleme yapma.
- BUFFER'IN YOUTUBE SINIRI GÜNDE 2 (29 Kasım 2026'da API'den okundu). Planlamadan önce bak:
  `{ dailyPostingLimits(input:{channelIds:["<youtube kanal>"], date:"<gün>T12:00:00+03:00"}) { isAtLimit limit scheduled sent } }`.
  O gün YouTube'da 2 gönderi (planlı + gönderilmiş) zaten varsa Short'u Buffer'dan YouTube'a verme; dikey videoyu yukarıdaki
  `yt_upload.py` komutuyla aynı saate `--publish-at` ile doğrudan YouTube'a yükle (dikey ve 60 sn altı olduğu için Short olur),
  sonra yapay zeka etiketini ekle. TikTok ve Instagram yine Buffer'dan gider. 30 Kasım 12:00 Venedik Short'u böyle yüklendi.
- Claude'a bağlı Buffer bağlayıcısı engrowapp hesabına aittir (Engrow, Pofu Kids); bu kanal için kullanılmaz.
- BUFFER VİDEOYU ARTIK BAĞLANTIYLA ALMIYOR (19 Aralık 2026): önce videoyu Buffer'a yükle, sonra varlık kimliğiyle planla (aşağıdaki "Buffer API" bölümündeki 0. adım).
- Kapak: Instagram ve TikTok gönderisinde video varlığına `metadata: { thumbnailOffset: 200 }` ver (ilk kare = kapak).
  YouTube Short kapağı Buffer/API ile seçilemez; YouTube kendi seçer, Cem isterse YouTube uygulamasından ilk kareyi seçer.

## Buffer API (doğrulandı: 2026-11-13)
Yalnızca API anahtarıyla; Claude'a bağlı Buffer bağlayıcısı (mcp araçları) bu kanal için KULLANILMAZ.
- İstek: `POST https://api.buffer.com`, başlıklar `Authorization: Bearer $BUFFER_API_KEY` ve `Content-Type: application/json`, gövde `{"query": "..."}` (GraphQL).
- Organizasyon: `{ account { organizations { id } } }`
- Kanallar: `{ channels(input:{organizationId:"<org>"}) { id name service isDisconnected } }`. `service` değeri `youtube`, `tiktok`, `instagram`.
  Kimlikleri her çalışmada buradan oku. Üçünden biri yoksa o kanalı atla ve Cem'e bildir. Başka kanala gönderi atma.
- Bugünün gönderileri (dolu saat dilimlerini görmek için):
  `{ posts(first:50, input:{organizationId:"<org>", filter:{dueAt:{start:"<gün>T00:00:00+03:00", end:"<gün>T23:59:59+03:00"}}}) { edges { node { id status dueAt channelService } } } }`
- 0. Video yükleme (19 Aralık 2026'da doğrulandı; uploads.buffer.com ortamda açık, anahtarda assets:write/read var):
  `curl -s -X POST https://uploads.buffer.com/uploads/url -H "Authorization: Bearer $BUFFER_API_KEY" -H "Content-Type: application/json" -H "Prefer: wait=55" -d '{"url":"<dikey videonun raw adresi>","metadata":{"name":"<dosya>.mp4","organizationId":"<org>"}}'`
  Yanıttaki `id` varlık kimliğidir (`status` "processing" ise `assets(input:{organizationId,ids})` ile "ready" olana kadar bekle). Aynı kimlik üç kanalda da kullanılır.
  Aşağıdaki şablonda `video:{ url:"..." }` YERİNE `video:{ id:"<varlık kimliği>" <VİDEO_META> }` yaz.
- Buffer'ın YouTube sınırı şu an GÜNDE 1 (19 Aralık 2026'da LimitReachedError ile görüldü).
- Planlama, her kanal için bir kez:
  ```
  mutation { createPost(input:{ text:"<açıklama>", channelId:"<kanal>", schedulingType: automatic, mode: customScheduled,
      dueAt:"<gün>T12:00:00+03:00", assets:[{ video:{ url:"<dikey videonun raw adresi>" <VİDEO_META> } }] <GÖNDERİ_META> }) {
    __typename ... on PostActionSuccess { post { id status dueAt channelService } } ... on MutationError { message } } }
  ```
  - YouTube: `<GÖNDERİ_META>` = `, metadata:{ youtube:{ title:"<başlık>", categoryId:"27", privacy: public, madeForKids: false } }`; `<VİDEO_META>` boş.
  - Instagram: `<GÖNDERİ_META>` = `, metadata:{ instagram:{ type: reel, shouldShareToFeed: true } }`; `<VİDEO_META>` = `, metadata:{ thumbnailOffset: 200 }`.
  - TikTok: `<GÖNDERİ_META>` boş; `<VİDEO_META>` = `, metadata:{ thumbnailOffset: 200 }`.
- Video adresi: `https://raw.githubusercontent.com/caltun90/demekoyuzden-social/main/videos/<dosya>`. Push'tan sonra 200 döndüğünü doğrula.
  Buffer adresi reddederse bir kez `https://cdn.jsdelivr.net/gh/caltun90/demekoyuzden-social@main/videos/<dosya>` ile dene.
- YouTube başlığı: en fazla 90 karakter, merak uyandıran soru.
- Açıklama: 2-3 cümlelik kanca + "Sen de yaşıyor musun? Yorumlara yaz." tarzı soru + en fazla 8 etiket (`#demekoyuzden` ve `#shorts` hep dahil).
- Doğrulama: planladıktan sonra `filter:{status:[scheduled]}` ile geri oku; üç kanal da doğru saatte `scheduled` olmalı.
- Beklenmedik bir alan hatası gelirse şema değişmiştir: `{ __type(name:"CreatePostInput") { inputFields { name } } }` ile bak,
  gerekirse https://developers.buffer.com/llms.txt içindeki örnekleri oku.

## İngilizce sürüm ("That's Why" kanalı)
Türkçe videoların işi bittikten sonra aynı çalışmada yapılır (Cem, 2026-11-17). Ayrıntı görev talimatındadır; özet:
- Anahtar: görev talimatındaki `BUFFER_EN_API_KEY` (thatswhyen hesabı). Satır boşsa bölüm atlanır. Bu anahtarla yalnızca üç kanal:
  YouTube "That's Why", X "ThatsWhyEN", TikTok "thatswhyen". Kimlikler her çalışmada API'den okunur. Türkçe anahtarla bu kanallara,
  bu anahtarla başka kanala gönderi atılmaz.
- Kayıt: `en-log.json`, her kayıt `{date, slug, kaynak_date, title_en, yt_post, x_post, tiktok_post}`.
- Sıra: önce bugünün Türkçe videoları, sonra en-log.json'da olmayan eski Shorts (log.json'da eskiden yeniye; `"tur": "uzun"` hariç). Günde en fazla 4 (Cem, 2026-11-19; görev talimatındaki "en fazla 5" yerine geçer).
- Kaynak: eski videonun `script.py` ve `render.py` dosyası git geçmişinden alınır
  (`git log --format=%H -- videos/<tarih>-<slug>-dikey.mp4`, sonra `git show <commit>:script.py`). Bugünün videoları için o videonun commit'i.
  - `gokyuzu-neden-mavi` videosunun kaynağı depoda yok (yalnızca mp4 yüklenmiş); İngilizcesi üretilemez, atlanır.
  - `zeigarnik-etkisi` ve `sahne-isigi-etkisi` eski motorla yazılmış: sahneler güncel `render.py` motoruna taşınır, `HOOK`/`COVER` eklenir,
    sahne 6 kapanış kalıbına uydurulur.
- Çeviri: doğal İngilizce, 45-62 sn. Ekrandaki bütün yazılar çevrilir (`TITLE`, `HOOK`, `COVER`, `HL`, sahne içi yazılar, `cap_start` kelimeleri,
  seri etiketi "PSYCHOLOGY IN 1 MINUTE" / "SCIENCE IN 1 MINUTE"). Kapanış "So that's why!" ve "See you in the next video!";
  sahne 6'daki büyük yazı "See you in the / next video!". Ekranda hiç Türkçe kalmamalı; kare kontrolünde buna bak.
- Ses: Achird, İngilizce stil talimatıyla (`voice_google.synth(..., style=...)`). Model önce `gemini-2.5-flash-preview-tts`;
  429 verirse `gemini-3.1-flash-tts-preview`; ikisi de doluysa kalan videolar ertesi güne kalır.
  `sync.py` dökümü Türkçe sorar; İngilizce ses için istemdeki "Turkce" kelimesi "Ingilizce" yapılarak çalıştırılır.
- Akışın 3-7. adımları aynen uygulanır. Üretim depo dışında ayrı bir çalışma klasöründe yapılır; kökteki `script.py` ve `render.py`
  son Türkçe videonun hali olarak kalır. Ad `<bugün>-<slug>-en`; dosyalar `videos/en/` altına (`-dikey.mp4`, `-yatay.mp4`).
- Planlama (yukarıdaki "Buffer API" şeması, `BUFFER_EN_API_KEY` ile): saat dilimleri 14:00, 17:00, 20:00 ve 23:00
  (Europe/Istanbul). Gece 02:00 dilimi YOK (Cem, 2026-11-19: günde 5 Short YouTube'un günlük yükleme sınırına takılıyordu;
  görev talimatındaki "ve ertesi gün 02:00" ve "günde en fazla 5" maddelerinin yerine geçer). Şimdiden en az 30 dk sonraki ilk boş dilimden sırayla doldur; bütün kanallarda dolu dilimi atla.
  Kanal başına en fazla 10 planlı gönderi; sınıra gelince dur.
  - YouTube Short: başlık İngilizce soru (en fazla 90 karakter), `categoryId:"27"`, `privacy: public`, `madeForKids: false`.
    Açıklama: 2-3 cümlelik kanca + "Does this happen to you too? Tell us in the comments." tarzı soru + en fazla 8 etiket (`#thatswhy`, `#shorts` dahil).
  - X (`service: twitter`): aynı dikey video, metadata yok. Metin: başlık, boş satır, kısa kanca, en fazla 3 etiket (`#thatswhy` dahil); 280 karakteri geçmez, bağlantı yok.
  - TikTok: videoya `metadata:{ thumbnailOffset: 200 }`; açıklama YouTube ile aynı ama `#shorts` olmadan.
  - Planladıktan sonra üç kanalda da `scheduled` olduğunu geri oku, sonra en-log.json'a yaz, commit ve push.
  - en-log.json'da `tiktok_post` alanı olmayan eski kayıtların videosu da boş bir dilime TikTok için planlanır (günlük 5 sınırına sayılmaz).
- Yatay İngilizce video şimdilik hiçbir yere yüklenmez; yalnızca depoda durur.
- Rapor: Türkçe raporun sonuna tek satır: kaç İngilizce video hangi saatlere planlandı, kaç eski video çevrilmeyi bekliyor.

## Konu havuzu
Yapıldı: Kapı eşiği etkisi (pilot, psikoloji); Zeigarnik etkisi (psikoloji); Gökyüzü neden mavi, gün batımı neden kırmızı? (bilim); Sahne ışığı etkisi (psikoloji); Esnemek neden bulaşıcı? (bilim); Dilimin ucunda hissi (psikoloji); Klavyede harfler neden alfabetik sırada değil? (tarih); Bir kelimeyi çok tekrarlayınca neden anlamsızlaşır? (psikoloji); Arabada telefona bakınca neden midemiz bulanır? (bilim); Söyleyeceğin şey araya başka konu girince neden aklından uçar? (psikoloji); Kan neden tutar? Kan görünce neden başımız döner? (bilim); Gözümüz neden dalar? (psikoloji); Meyveyi yıkayınca pestisit gider mi? (bilim, Cem istedi); Şarkı neden dile dolanır? (psikoloji); Kendimizi neden gıdıklayamayız? (bilim); Yeni öğrendiğin şeyi neden her yerde görmeye başlarsın? (psikoloji); Kendi sesimiz kayıtta neden yabancı gelir? (bilim); Burç yorumları neden hep tutar gibi gelir? Barnum etkisi (psikoloji); Bir canlı ölünce hücreleri de hemen ölür mü? Ksenobotlar ve antrobotlar (bilim, Cem istedi); Soğan doğrarken neden ağlarız? (bilim); Bulutlarda neden yüz görürüz? Pareidolia (psikoloji); Parmaklarımız suda neden buruşur? (bilim); Kendi yaptığımız şeyi neden daha çok severiz? IKEA etkisi (psikoloji); Uykuya dalarken neden düşer gibi sıçrarız? Hipnik sıçrama (bilim); Nane neden serinletir, acı biber neden yakar? (bilim); Dönüş yolu neden gidişten kısa gelir? Dönüş yolu etkisi (psikoloji); Hıçkırık neden tutar? (bilim); Kalabalıkta adını duyunca neden hemen dönersin? Kokteyl partisi etkisi (psikoloji); Soğuk içecek neden başımızı ağrıtır? Beyin donması (bilim); Aynı şarkıyı dinledikçe neden daha çok severiz? Salt maruz kalma etkisi (psikoloji); Güneşe çıkınca neden hapşırırız? Fotik hapşırma refleksi (bilim); Fiyatlar neden 9,99 ile biter? Sol basamak etkisi (psikoloji); Dirseğimizi çarpınca neden elektrik çarpmış gibi olur? Ulnar sinir (bilim); Listenin ortasını neden unuturuz? Seri konum etkisi (psikoloji); Karnımız neden guruldar? Borborigmi (bilim); Fotoğrafını çektiğimiz şeyi neden daha az hatırlarız? Fotoğraf çekme etkisi (psikoloji); Soğukta tüylerimiz neden diken diken olur? (bilim, yumurta stili); İlk duyduğumuz fiyat neden aklımıza takılır? Çapa etkisi (psikoloji, yumurta stili); Yağmurdan sonra toprak neden kokar? (bilim, yumurta stili); Beklerken zaman neden geçmek bilmez? (psikoloji, yumurta stili); Kendi evimizin kokusunu neden almayız? (bilim, yumurta stili); Bedava olunca ihtiyacımız olmayan şeyi neden alırız? Sıfır fiyat etkisi (psikoloji, yumurta stili); Uzun süre oturunca ayağımız neden uyuşur? (bilim, yumurta stili); Yasak olan şeyi neden daha çok isteriz? Tepkisellik (psikoloji, yumurta stili); Deniz kabuğunu kulağımıza tutunca neden deniz sesi duyarız? (bilim, yumurta stili); Yeni tanıştığımız kişinin adını neden hemen unuturuz? Fırıncı paradoksu (psikoloji, yumurta stili); Türkiye'de yapılan araba neden 'Avrupa malı' sayılmayabilir? (gündem, Cem istedi, yumurta stili); GTA 6 neden 60 değil de 30 kare? (gündem, Cem istedi, yumurta stili); Türkiye'de yapılan araba vergisiz giriyorsa neyi kaybediyor? Made in Europe'un etkileri (gündem, Cem istedi, yumurta stili); Ağlayınca burnumuz neden akar? (bilim, yumurta stili); Elimize aldığımız şeyi bırakmak neden zor gelir? Sahiplik etkisi (psikoloji, yumurta stili); Sabahları neden daha uzunuz? (beden, yumurta stili, yeni görünüm, 30 Kasım 19:00); Dubai çölün ortasında neden kum satın alıyor? (yer, yumurta stili, yeni görünüm, 1 Aralık 12:00); Yemekten sonra neden uykumuz gelir? (beden, yumurta stili, yeni görünüm, 1 Aralık 19:00); Kapadokya'da insanlar neden yerin altına şehir kurdu? (yer, yumurta stili, yeni görünüm, 2 Aralık 12:00); Saçlar neden beyazlar? (beden, yumurta stili, yeni görünüm, 2 Aralık 19:00); Amsterdam'da evler neden öne eğik? (yer, yumurta stili, yeni görünüm, 3 Aralık 12:00); Kellik neden tepeden ve alından başlar? (beden, yumurta stili, yeni görünüm, 3 Aralık 19:00); Burj Khalifa'nın tepesi neden boş? (yer, yumurta stili, yeni görünüm, 4 Aralık 12:00); Sivrisinekler neden hep aynı kişiyi ısırır? (beden, yumurta stili, yeni görünüm, 4 Aralık 19:00); Pisa Kulesi nasıl hâlâ ayakta? (yer, çizgi stili, 7 Aralık 12:00); Yüzük parmağını neden tek başına kaldıramazsın? (beden, çizgi stili, kalıp A, 7 Aralık 19:00); Asansörün halatı koparsa ne olur? (yer/mühendislik, çizgi stili, 8 Aralık 12:00); Gözün kapalıyken burnunu nasıl buluyorsun? (beden, çizgi stili, kalıp A, 8 Aralık 19:00); Tuvalet sifonu suyu nasıl tek seferde çeker? (mühendislik, çizgi stili, 9 Aralık 12:00); Bir renge bakıp beyaza bakınca neden ters rengi görürsün? Ardıl görüntü (algı, çizgi stili, kalıp A, 9 Aralık 19:00); Köprüler yazın neden uzar? Genleşme derzi (mühendislik, çizgi stili, 10 Aralık 12:00); Parmağını çıtlatınca çıkan ses ne? (beden, çizgi stili, kalıp A, devam kararı, 10 Aralık 19:00); Metro tünelini nasıl kazıyorlar? (mühendislik, çizgi stili, 11 Aralık 12:00); Uçakta kulağımız neden tıkanır? (beden, çizgi stili, kalıp A, 11 Aralık 19:00); Panama Kanalı'nda gemiler dağı nasıl aşıyor? (mühendislik, çizgi stili, 12 Aralık 12:00); Dönünce başımız neden döner? (beden, çizgi stili, kalıp A, 12 Aralık 19:00); Hollanda denizden alçakken neden su altında kalmıyor? (yer, çizgi stili, 13 Aralık 12:00); Dil rulo yapmak genetik mi? (beden, çizgi stili, kalıp A, 13 Aralık 19:00); Gökdelenin tepesinde neden dev bir top var? Ayarlı kütle sönümleyici (mühendislik, çizgi stili, 14 Aralık 12:00); Kulaklarını neden oynatamazsın? (beden, çizgi stili, kalıp A, 14 Aralık 19:00); Denizaltı nasıl batıp çıkar? (mühendislik, çizgi stili, 15 Aralık 12:00); Kaşıdıkça neden daha çok kaşınır? (beden, çizgi stili, kalıp A, 15 Aralık 19:00); Yürüyen merdivenin basamakları nereye gidiyor? (mühendislik, çizgi stili, kodla çizim, 16 Aralık 12:00); Bir noktaya uzun bakınca kenardaki şeyler neden kaybolur? Troxler etkisi (algı, çizgi stili, kalıp A, 16 Aralık 19:00); Marmaray denizin altına nasıl yapıldı? Batırma tüp tünel (mühendislik, çizgi stili, kodla çizim, 17 Aralık 12:00); Esnerken kulağının içinde neden gürültü olur? Tensör timpani (beden, çizgi stili, kalıp A, 17 Aralık 19:00); Trafik ışığı arabanın geldiğini nasıl anlıyor? İndüktif döngü (mühendislik, çizgi stili, kodla çizim, 18 Aralık 12:00); Gözünü ovunca gördüğün renkler neden? Fosfen (beden, çizgi stili, kalıp A, 18 Aralık 19:00); Baraj duvarı neden altta kalın, üstte ince? (mühendislik, çizgi stili, kodla çizim, 19 Aralık 12:00); Duşta şarkı söyleyince sesin neden daha güzel çıkar? (beden, çizgi stili, kalıp A, 19 Aralık 19:00); Buzdolabı içini nasıl soğutuyor? (mühendislik, çizgi stili, kodla çizim, 20 Aralık 12:00); Soğuk suya girince nefesin neden kesilir? Soğuk şok tepkisi (beden, çizgi stili, kalıp A, 20 Aralık 19:00); Kuru temizleme suyla yıkamıyorsa nasıl temizliyor? (mühendislik, çizgi stili, kodla çizim, 21 Aralık 12:00); Telefonun titrediğini neden titremediği hâlde hissedersin? Hayalet titreşim (beden, çizgi stili, kalıp A, 21 Aralık 19:00); Fermuar dişleri nasıl kilitleniyor? (mühendislik, çizgi stili, kodla çizim, 22 Aralık 12:00); Uzun süre ekrana bakınca gözün neden kurur? (beden, çizgi stili, kalıp A, kodla çizim, 22 Aralık 19:00); Kapı kilidi doğru anahtarı nasıl tanıyor? Pimli silindir (mühendislik, çizgi stili, kodla çizim, 23 Aralık 12:00); Aynada gözünün kaydığını neden göremezsin? Sakkadik maskeleme (beden, çizgi stili, kalıp A, kodla çizim, 23 Aralık 19:00); Mikrodalga fırın yemeği nasıl ısıtıyor? (mühendislik, çizgi stili, kodla çizim, 24 Aralık 12:00); Elinle 6 yazınca ayağın neden yön değiştirir? Yön ilkesi (beden, çizgi stili, kalıp A, kodla çizim, 24 Aralık 19:00); Yolcu uçakları neden 10 km yükseklikte uçar? (mühendislik, çizgi stili, kodla çizim, 25 Aralık 12:00); Gök gürültüsü neden şimşekten sonra gelir? (algı/doğa, çizgi stili, kalıp A, kodla çizim, 25 Aralık 19:00); Termos çayı nasıl saatlerce sıcak tutuyor? Vakum ve gümüş duvar (mühendislik, çizgi stili, kodla çizim, 26 Aralık 12:00); Burnunu tutunca yemeğin tadı neden kaybolur? Retronazal koku (beden, çizgi stili, kalıp A, 26 Aralık 19:00); Temassız kart pili olmadan nasıl ödeme yapıyor? İndüksiyon (mühendislik, çizgi stili, kodla çizim, 27 Aralık 12:00); Gözün kapalıyken tek ayak üstünde neden duramazsın? Üç haberci (beden, çizgi stili, kalıp A, kodla çizim, 27 Aralık 19:00); Tek yönlü aynanın arkasını neden göremezsin? Işık farkı (mühendislik, çizgi stili, kodla çizim, 28 Aralık 12:00); Okurken kafanın içinde neden bir ses duyarsın? İç ses (beden, çizgi stili, kalıp A, kodla çizim, 28 Aralık 19:00); LED ampul neden eski ampul kadar ısınmaz? Isı arkaya (mühendislik, çizgi stili, kodla çizim, 29 Aralık 12:00); Gözünü kırpınca dünya neden bir an kararmaz? Kırpış bastırması (göz ve görme, çizgi stili, kalıp A, kodla çizim, 29 Aralık 19:00); Gökdelen yumuşak toprakta neden batmaz? Kazık ve sürtünme (mühendislik, büyük yapı, çizgi stili, kodla çizim, 30 Aralık 12:00); Heyecanlanınca midende neden kelebekler uçuşur? Stres alarmı (beden, çizgi stili, kalıp A, kodla çizim, 30 Aralık 19:00); Stadyumun çatısı ortada direk yokken neden çökmez? Bisiklet tekerleği ilkesi (mühendislik, büyük yapı, çizgi stili, kodla çizim, 31 Aralık 12:00); Karanlık odaya girince gözün neden bir süre hiçbir şey görmez? Rodopsin (göz ve görme, çizgi stili, kalıp A, kodla çizim, 31 Aralık 19:00); Asma köprünün kalın halatı tek parça mı? 27.572 ince tel (mühendislik, büyük yapı, çizgi stili, kodla çizim, 1 Ocak 12:00); Başını okşarken karnını neden çeviremezsin? Beyin köprüsü (beden, çizgi stili, kalıp A, kodla çizim, 1 Ocak 19:00); Sisli havada uçak pisti nasıl buluyor? Aletli iniş sistemi (mühendislik, makine, çizgi stili, kodla çizim, 2 Ocak 12:00); Tebeşirin gıcırtısı neden tüylerini ürpertir? Kulak ve amigdala (beden ve duyular, çizgi stili, kalıp A, kodla çizim, 2 Ocak 19:00).
Planlandı (yeni görünümün ilk videosu, Claude 29 Kasım'da üretti): Venedik suyun üstünde nasıl duruyor? (yer, 30 Kasım 12:00). Yeniden üretme.
30 KASIM 2026 NOTU: o günün 12:00 dilimi DOLUDUR. Venedik TikTok ve Instagram'a Buffer'dan, YouTube'a (Buffer'ın günde 2 sınırı yüzünden)
yt_upload.py ile doğrudan 12:00'ye planlandı; Buffer'da YouTube 12:00 boş görünse de o dilime video ekleme. 30 Kasım'da yalnızca 19:00 Short'u üretilir.
7 ARALIK 2026 NOTU (Cem 6 Aralık'ta izleyip onayladı: "tamam olmuş"): 7 Aralık 12:00 Short'u HAZIR, yeniden üretme:
`videos/2026-12-07-pisa-dikey.mp4` (hikâye `yumurta/stories/2026-12-07-pisa/`, çizgi stili, 38 sn). Günlük görev bunu üç kanala 12:00'ye
planlar; YouTube başlığı "Pisa Kulesi nasıl hâlâ ayakta?", açıklama 2-3 cümlelik kanca + soru + "Müzik: Parallel Universe (Andrewkn, CC0)"
+ etiketler; log.json'a {date 2026-12-07, slug pisa, dilim 12:00, konu, baslik, kaynaklar (SCRIPT.md), sure_sn 38.7, iskelet v1, stil cizgi}
ekler ve Konu havuzunda Pisa'yı "Yapıldı"ya taşır. O gün yalnızca 19:00 için yeni video üretilir.
Sırada (Cem 29 Kasım 2026'da onayladı; 12:00 dilimine "Yerler" listesinden, 19:00 dilimine "Dertler" listesinden sıradaki konu):
Yerler ve mühendislik (12:00) (6 Aralık 2026: gündelik mühendislik öne alındı, VİRAL FORMAT ANALİZİ kalıp B):
1. Kule vinç gökdelenle birlikte kendini nasıl uzatır? (tırmanma kafesi, araya yeni kule parçası sokulur; şehirde görülen büyük makine, gökdelen topu merakının devamı: dev yapının dışarıdan görünmeyen düzeneği; açıklama gökdelen topu Short'una gönderme yapar; kaynakla doğrula)
2. Köprünün dev ayağı denizin dibine nasıl oturtuldu? (keson: dipsiz dev kutu batırılır, içi basınçlı havayla kuru tutulur; büyük yapı; kaynakla doğrula)
3. Dev yolcu gemisi çelikten yapıldığı hâlde neden batmaz? (kaldırma kuvveti, gövdenin yerinden ettiği su; makine; kaynakla doğrula)
4. Tünel iki uçtan kazılınca ortada nasıl tam buluşuyor? (ölçme ağı, lazer ve jiroskop yönlendirme; büyük yapı; Marmaray videosundan farklı açı; kaynakla doğrula)
Herkesin derdi (19:00) (6 Aralık 2026: izleyicinin videoyu izlerken deneyebileceği konular öne alındı, kalıp A):
1. Ayağın neden gıdıklanır da dirseğin gıdıklanmaz? (deney; deri sinir yoğunluğu; kaynakla doğrula. 21 Aralık'ta ertelendi: dirsek karşılaştırması iki güvenilir kaynakla doğrulanamadı, kaynaklar mekanizmanın belirsiz olduğunu söylüyor; yalnızca sağlam kaynak bulunursa yap)
2. Sabah kalkınca sesin neden daha kalın çıkar? (ses telleri gece şişer ve kurur; tavsiye yok; kaynakla doğrula. 25 Aralık'ta ertelendi: sabah sesinin daha kalın olduğu iki güvenilir kaynakla doğrulanamadı, çalışmalar çelişkili; yalnızca sağlam kaynak bulunursa yap)
3. Ellerini kenetleyince neden hep aynı başparmak üstte kalır? (deney; alışkanlık ve yan tercihi; kaynakla doğrula, kesin olmayan bulguyu kesin anlatma. 27 Aralık'ta ertelendi: kaynaklar nedenin belirsiz olduğunu söylüyor, tek gen değil, ikizlerde bile farklı olabiliyor; net bir cevap bulunursa yap)
4. Esnerken gözlerin neden yaşarır? (deney; yüz kaslarının gözyaşı bezine baskısı; kaynakla doğrula, kesin olmayanı kesin anlatma. 2 Ocak'ta ertelendi: iki güvenilir kaynak bulunamadı, açıklama yalnızca popüler sitelerde ve 'teorilerden biri' diye geçiyor; yalnızca sağlam kaynak bulunursa yap)
5. Kör noktanı nasıl bulursun? Her gözde hiç görmediğin bir delik var (deney: bir gözü kapat, kâğıttaki noktayı kaybet; göz ve görme: optik sinirin çıktığı yerde ışığa duyarlı hücre yok, beyin boşluğu doldurur; kaynakla doğrula, tavsiye yok)
6. Parmaklarını kulağına tıkayınca duyduğun uğultu ne? (deney; parmak kaslarının titreşimi ve tıkanan kulakta kendi seslerini daha çok duyma; kaynakla doğrula, kesin olmayanı kesin anlatma)
7. Parmak ucun neden sırtından kat kat hassas? (deney: iki kürdan testi, iki nokta ayrımı; dokunma almaçlarının yoğunluğu ve beyindeki büyük harita; kaynakla doğrula)
8. Elin üşümüşken ılık su neden yakar gibi gelir? (deney; sıcaklık almaçlarının farka tepki vermesi; kaynakla doğrula, tavsiye yok)
Eski listeden kalanlar (Serap, Hayalet titreşim, Kendi yazım hatamızı neden göremeyiz?,
Pahalı olan neden daha lezzetli gelir?) yalnızca 19:00 listesi biterse ve
"herkesin derdi" ölçütüne uyuyorsa kullanılır.
Liste hiç bitmesin: bir liste 2 konunun altına inince o türden en az 4 yeni konu ekle (Cem'in örnekleri: kellik gibi geniş kitleye dokunan
beden soruları; tuhaf şehirler, yapılar, makineler). Konu seçme ölçütü (Cem, 29 Kasım 2026; 13 Kasım ölçütünün yerine):
- Çok kişinin merak edeceği, kapağı görünce "bu ne şimdi?" dedirten bir soru. Başlık kısa bir "neden/nasıl" sorusu olsun.
- Cevabı tek cümleyle anlatılabilsin ve izleyene "demek o yüzden!" dedirtsin. Etki adları başlıkta değil, cevabın içinde geçsin.
- Görselleştirilebilsin: konuya özel bir dünya ve tercihen içini gösteren bir kesit sahnesi kurulabilsin.
- Sağlam kaynağı olsun (iki güvenilir kaynak); tartışmalı bulgu, tıbbi tavsiye, siyaset, savaş, ölüm ve felaket anlatısı ve "Yapıldı"
  listesindekilerin benzeri olmasın. Rakip kanalların konusunu birebir tekrarlama.
