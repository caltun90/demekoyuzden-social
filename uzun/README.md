# Uzun video kiti (Demek O Yüzden, 7-10 dk yatay)

**ÇİZGİ STİLİ (Cem, 7 Aralık 2026; aşağıdaki YUMURTA STİLİ'nin görsel, sahne ve render adımlarının yerine geçer).**
Cem son iki Short'u (Pisa, yüzük parmağı) izleyip uzun yatay videoların da aynı kalitede olmasını istedi. Uzun videolar
artık `cizgi/motor.py` ile, story dosyası `cizgi.py` ve `'aspect': '16:9'` ile, 1920x1080 üretilir. Akış baştan sona
`cizgi/README.md` "Uzun yatay video akışı" bölümündedir. Yumurta 3B sahneleri (story.js, render.mjs, yumurta-render.yml)
uzun video için ARTIK KULLANILMAZ. Bu dosyada GEÇERLİ kalanlar: ses akışı (aşağıdaki 2-6. adımlar: script/say/ara, ses.py tts
blokları, dokum.yml + `ses.py kes`, `ses.py build`, hizala.yml), müzik, yayın takvimi, konu seçimi, içerik formatı, kanca,
paketleme, kaynak kuralları, YouTube yükleme ve TTS kotası (ses aracı `yumurta/tools/ses.py`). Eski çizgi adam motoru (uzun/uzun.py, uzun/ses.py, realign.py, render.py)
zaten yasak.

**YUMURTA STİLİ (Cem, 24 Kasım 2026; bu dosyadaki çizim, ses ve render adımlarının yerine geçer).** Uzun videolar da artık
`yumurta/` motoruyla, 3B dünyada komik yumurta kafalı karakterlerle üretilir (Cem: "bundan sonraki tüm çöp adam
animasyonlarını bu şekilde yap"). `uzun.py`, `ses.py` (uzun/), `realign.py`, `render.py` ARTIK KULLANILMAZ; eski motora
düşmek YASAK (28 Kasım 2026: görev push edemediği için eski motora düştü, altyazı sesin önüne geçti).
Push ya da GitHub Actions olmuyorsa video üretilmez, Cem'e bildirilir.
Örnek: `yumurta/stories/2026-11-28-uzun-market-tuzaklari/` (7:50, 4 set, 140 satır; set, kamera planı, düşünce balonu,
kaynak/grafik/"BU NEDEN ÖNEMLİ?" katmanı hazır; yeni videoda kopyalayıp konuya göre yeniden kur).

Akış (yumurta/README.md ile birlikte oku):
1. Klasör `yumurta/stories/<YYYY-MM-DD>-uzun-<slug>/`, story.js başında `export const ASPECT = '16:9';`.
2. `voice/script.txt` 1000-1300 kelime, her satır TEK cümle; `voice/say.txt` aynı satırlar, yıllar ve yabancı adlar okunuşuyla.
   `voice/ara.json`: bölüm sonlarına ek sessizlik (ör. {"10": 2.0, "33": 2.0}; değer bitmiş videodaki saniye).
3. Ses (blok blok, satır satır üretme: kota): `python3 tools/ses.py tts <klasör> Achird --grup 28` (5-6 istek).
   `gemini-3.1-flash-tts-preview` bazen SAFETY verip boş döner; o blok için `--model gemini-3.8-flash-tts --stil ""`.
   3.8 modeli blok sonuna KENDİ cümlelerini ekleyebilir (28 Kasım'da 18 cümle ekledi): bu yüzden 4. adım şart.
4. Satır kesimi (WhisperX, Cem 28 Kasım 2026, her uzun videoda): `voice/take*.wav` dosyalarını
   `ffmpeg -i takeNNN.wav -ac 1 -ar 16000 -c:a libopus -b:a 48k voice/takes/takeNNN.ogg` ile çevir, ogg'ları commit edip push et,
   `gh api -X POST repos/<owner>/<repo>/actions/workflows/dokum.yml/dispatches -f ref=main -f 'inputs[klasor]=yumurta/stories/<ad>'`
   (8-12 dk), bitince `git fetch -q --depth 1 origin dokum/<ad>` ve take*.json'ları voice/takes/ altına al, sonra
   `python3 tools/ses.py kes <klasör>`: her satırı gerçek kelime saatlerinden keser, doğaçlamayı atar, `voice/kes.txt` raporu.
   ZAYIF satır yabancı ad ya da rakam yüzünden olabilir; süresi makulse sorun değil. Sessizliğe ve harf oranına göre bölme
   (ses.py tts'in kendi bölmesi) ve Gemini ile parça dökümü GÜVENİLMEZ: model metni parçalara kaydırarak dağıtıyor.
5. `python3 tools/ses.py build <klasör> --tempo 1.0 --kanca 1.12` (3.8 modeli zaten hızlı; hız 2,2-2,6 kelime/sn, süre 7-10 dk).
6. `hizala.yml` (yumurta/README.md 3b) ZORUNLU: 140/140 satır ölçülmeli. Ölçülen words.json commit edilir.
7. Sahneler: satır ve kelimeye bağlı (`LS(i)`, `LE(i)`, `WI(i, k)` örnekteki gibi, script.txt'ten satır başı kelime sayısı).
   Kaynak kartı, isim kartı, grafik ve "BU NEDEN ÖNEMLİ?" `overlay()` içinde; altyazı yüzde 86'da, kartlar yüzde 73'ün üstünde.
   Gerçek araştırmacı çizilmez; deneylerde yalnızca katılımcılar.
8. Kare kontrolü `node render.mjs <ad> --stills=... --scale=0.5` (her bölümden 4-6 kare), sonra `--cues`, `muzik.yml`, `mix.py`.
9. Render: `yumurta-render.yml` `inputs[parts]=20`, `inputs[crf]=22`, `inputs[dal]=render/uzun`; 100 MB üstü video parça parça
   gelir (yumurta/README.md 7). Süre ~60-90 dk.
- Render: Actions `parts=20`, `crf=22`. Kapak: bitmiş videonun en komik karesinden ffmpeg ile 1280x720 kare + `kapak.py` yazıları.
- Takvim, konu seçimi, içerik formatı, kanca, kaynak ve yükleme kuralları aşağıda olduğu gibi geçerli.

Depoda `uzun/` klasöründe durur. İlk video: "Beyninin Sana Oynadığı 6 Oyun" (7:11, Kasım 2026).

## Yayın takvimi
- Pazartesi, Perşembe, Cumartesi 16:00 (Europe/Istanbul), YouTube'a yatay normal video.
- Yükleme deponun kökündeki `yt_upload.py` ile YouTube Data API üzerinden yapılır (KIT.md "Paylaşım"). Buffer uzun video yüklemez, bu işte Buffer kullanılmaz.
- Metinde "haftaya", "her hafta", "yarın" geçmez. Kapanış hep "Bir sonraki videoda görüşmek üzere!".
- Mini test / soru bölümü YOK (Cem: gereksiz).
- İLK 2 SANİYE KANCASI (Cem, 2026-11-19): KIT.md "Kararlar"daki kural uzun video için de geçerli. `senaryo.py`'nin ilk satırı en fazla 8 kelimelik kanca, 2. saniye dolmadan biter; kanal tanıtımı, `p_clock` açılışı ve bölüm başlıkları 2. saniyeden sonra gelir. İlk 30 saniyede videonun neyi açıklayacağı vaat edilir. Kare kontrolünde `still chk 0 0.5 1.0 1.9` ayrıca açılır.

- PAKETLEME VE TUTMA (Cem, 2 Aralık 2026; İLK 2 SANİYE kuralıyla birlikte geçerli):
  - Senaryodan ÖNCE YouTube başlığını (en fazla 90 karakter; merak boşluğu açar, cevabı vermez, yanıltıcı değildir) ve kapağı (tek odak noktası, en fazla 5 kelime, telefonda okunur) belirle ve SCRIPT.md'nin en üstüne yaz. Konu iyi bir başlık ve kapakla paketlenemiyorsa konuyu değiştir.
  - İlk 30 saniyede başlığın ve kapağın vaadi gösterilir (tıklama doğrulanır).
  - Her 60-90 saniyede bir yeniden kanca: yeni bir soru, sürpriz ya da açık döngü (ör. bir bölümün sonunda sıradakinin en tuhaf bulgusunu cevabını vermeden söyle). Aynı geçiş kalıbı bir videoda iki kez kullanılmaz.
  - Hikâyeyi ilerletmeyen cümle kesilir; tempo prodüksiyon kalitesinden önemlidir.
  - Kare kontrolünde kapak ve ilk kare yüzde 25'e küçültülüp Read ile açılır; yazı okunmuyorsa düzeltilir.

## Konu seçimi (Cem, 14 Kasım 2026)
Uzun videolar sırayla iki türden olur (log.json'daki son "tur": "uzun" kaydının "kaynak_tur" alanına bak, öbürünü seç):
- "derinlik": Son uzun videodan bu yana yayınlanmış Shorts konularından (log.json, bugünden önceki tarihler; bugünün 19:00 Short'unu verme) ortak bir temaya oturan 5-6 tanesi. Short'un metni ya da görüntüsü kullanılmaz: her konu yeni örnek, yeni deney, yeni "neden" ile daha derin anlatılır. Açıklamada "Kısa hallerini Shorts'ta izleyebilirsin" denir.
- "yeni": Psikoloji ya da günlük bilim üzerine, log.json'da hiç geçmeyen bir tema ve 5-6 alt konu.
Kayda "kaynak_tur": "derinlik" ya da "yeni" yazılır. İlk video ("6 oyun", 14 Kasım) "derinlik" sayılır.

## İçerik formatı
- 7-10 dk. Bir tema altında 5-6 kısa bölüm (ör. "bir günde beynin oynadığı 6 oyun", "mutfaktaki 5 bilim sırrı", "dilimizdeki 6 kelimenin hikâyesi").
- Format dönüşümlü olsun: "bir günün hikâyesi", "efsane mi gerçek mi", "karşılaştırma", "tarihte tek bir gün", "sayılarla".
- Her bölümde: kısa sahne/hikâye, adı (isim kartı), deney/kanıt ve kaynak ekranda (yazar, yıl, kurum), neden olur, "BU NEDEN ÖNEMLİ?" kartı.
- Bilgiler en az iki güvenilir kaynaktan doğrulanır. Tıbbi tavsiye yok. Gerçek kişi ve telifli karakter çizilmez.
- Günlük Shorts konularını kelimesi kelimesine tekrar etme; uzun video daha derin ve yeni bilgiler içersin.

## Dosyalar
- `senaryo.py`: TITLE, SEQ (('scene', n), ('line', id, metin, vurgu), ('beat', ad, sn)), PRON (yabancı isimlerin TTS yazımı), GROUPS (TTS istekleri, grup başına ~15-22 satır), mix_plan (efekt/fon), FIX (TTS'siz ses düzeltmeleri). Örnek olarak ilk videonunki duruyor; yeni videoda baştan yazılır.
- `ses.py`: `tts g1 g2 ...` ham ses, `build` -> voice/voice.wav, mix.wav, final.json.
- `realign.py`: ham sesi sessizliklerde keser, parçaları yazıya döker, satırlara eşler -> voice/cuts.json. Deponun kökündeki `sync.py`yi kullanır.
- `uzun.py`: 1920x1080 çizim. Hazır paneller: `p_clock` (saat/bölüm açılışı), `p_name` (isim kartı), `p_study` (kaynak kartı + sağda çizim), `p_matter` (BU NEDEN ÖNEMLİ?), `p_card` (büyük başlık), `bars` (oran çubukları), `stamp`, `icon_row`. Yeni videoda CH, NAMED, ICON/icon(), sahne çizim fonksiyonları ve PLAN yeniden yazılır.
- `kapak.py`: 1280x720 kapak.
- `fix.py`: sesli harf uzatma (TD-PSOLA). Okunuş hatasında önce PRON ile yeniden seslendirmeyi dene.
- `render.py`: çizim yardımcıları (deponun kökündekinin kopyası, voice/final.json'u kendi klasöründen okur).

## Akış (her uzun video)
1. log.json'da bugünün tarihli `"tur": "uzun"` kaydı varsa dur (aynı gün ikinci uzun video yok).
2. Tema ve 5-6 alt konu seç, kaynakları doğrula, `senaryo.py` yaz (1050-1350 kelime, 7-10 dk).
3. `GEMINI_API_KEY=... python3 ses.py tts g1 g2 g3 g4` (model: gemini-3.1-flash-tts-preview; kota bitti ise `TTS_MODEL=gemini-3.8-flash-tts`, bu model stil talimatını okuduğu için ses.py ona sadece düz metin gönderir).
4. `GEMINI_API_KEY=... python3 realign.py`, sonra `python3 ses.py build`. final.json satırlarına 'i' ve 'scene' ekle, `cp voice/voice.wav voice/final.wav`.
5. Kesim kontrolü: hiçbir satırın başında önceki satırın son hecesi kalmasın (gerekirse cuts.json'da sınırı sessizliğe kaydır).
6. `uzun.py` sahnelerini yaz. `python3 uzun.py still chk <sn> ...` ile her bölümden en kalabalık kareleri aç ve bak: taşma, üst üste binme, altyazı.
7. `python3 uzun.py part 0 <orta> p1 & python3 uzun.py part <orta> 9999 p2`, sonra `python3 uzun.py join cikti.mp4 p1 p2`.
8. `python3 kapak.py` (başlık ve simgeleri konuya göre değiştir).
9. Video ve kapağı depoya koy: `videos/<tarih>-uzun-<slug>.mp4`, `-kapak.jpg`. log.json'a {date, slug, tur: "uzun", baslik, kaynaklar} ekle.
10. Deponun kökünden yükle (başlık en fazla 90 karakter, açıklamada bölüm dakikaları ve kaynaklar, `#shorts` YOK):
    `YT_CLIENT_ID=... YT_CLIENT_SECRET=... YT_REFRESH_TOKEN=... python3 yt_upload.py videos/<ad>.mp4 --title "..." --desc "..." --tags "demekoyuzden,..." --publish-at <bugün>T16:00:00+03:00 --thumb videos/<ad>-kapak.jpg`
    Saat 15:50'yi geçtiyse `--publish-at` yerine `--privacy public`. Çıktıdaki `id`yi log.json kaydına `yatay_youtube` olarak yaz.
    Özel kapak 403 verirse kanal henüz telefonla doğrulanmamıştır; video yine yüklenmiştir.

## TTS kotası
gemini-3.1-flash-tts-preview günde 10 istek, ~11:00 İstanbul'da sıfırlanır. Günlük Short + uzun video aynı gün aynı kotayı kullanır; uzun video için gruplar 4-5 isteği geçmesin.

## Öğrenilenler
- 3 Aralık 2026: YT_REFRESH_TOKEN yalnızca yükleme kapsamında; videos.update (yapay zeka etiketi) 403 insufficientPermissions veriyor. İlk 403'te dur, kalan videoları deneme; etiket Studio'dan elle konur ya da anahtar "youtube" kapsamıyla yenilenir.
- 7 Aralık 2026: dokum/hizalama/muzik dallarını `git ls-tree` + `git show` ile alırken komutu deponun KÖKÜNDEN çalıştır; alt klasörde ls-tree boş döner ve dosya inmiyor gibi görünür. 3.1 TTS iki blokta boş döndü (KeyError 'content'), o bloklar 3.8 ile üretilip `ses.py kes` ile sorunsuz kesildi.
