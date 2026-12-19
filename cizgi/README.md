# Çizgi stili (Cem, 4 Aralık 2026)

Viral çizgi sayfalarındaki gibi 2B, kalın konturlu, düz renkli karakterler ve resimli mekânlar. Karakterleri ve
arka planları **ChatGPT (gpt-image)** çizer; ağız, göz kırpma, nefes, kahkaha, yürüme/uçma, kamera, efekt ve altyazıyı
bu motor kodla canlandırır. Ses, kelime saatleri ve müzik yumurta akışındakiyle aynıdır (`yumurta/tools/ses.py`,
`hizala.yml`, `muzik.yml`). Cem 6 Aralık 2026'da onayladı: günlük Short'lar bu stilde üretilir (KIT.md "ÇİZGİ STİLİ").

Örnek: `cizgi/ornek/2026-12-04-sivrisinek/cizgi.py` (yumurta/stories/2026-12-04-sivrisinek sesiyle, 36 sn).

## Günlük Short akışı (sırayla, hiçbirini atlama)
Örnek: `yumurta/stories/2026-12-07-pisa/` (ilk yayınlanan çizgi Short'u). Hikâye klasörü `yumurta/stories/<YYYY-MM-DD>-<slug>/`.
1. Konu, kaynaklar (`SCRIPT.md` iddia/kaynak tablosu), senaryo `voice/script.txt`: KIT.md ve görev talimatındaki iskelet.
2. Ses: `cd yumurta && python3 tools/ses.py tts stories/<ad> Achird`, `ses.py check`, `ses.py build --tempo 1.1-1.25 --kanca 1.1-1.5`
   (kanca 2,0 sn'nin altında bitmeli; süre ANALIZ.md'deki aralıkta). `pip install --break-system-packages soundfile librosa`.
3. `voice/voice.ogg`, `voice/words.json`, `voice/env.json`, `voice/script.txt` dosyalarını `git add -f` ile ekle, push et;
   `hizala.yml` (yumurta/README.md 3b) ile WhisperX hizalaması, sonra ölçülen `words.json`'u geri al.
4. Kadro ve mekân: gerekenleri belirle (bütçe: en fazla 8 yeni görsel). Yeni görselleri "Görsel üretimi" bölümündeki gibi
   iste; hepsini tek SQL'de başlat, 1 dakika sonra durumlarına bak, tek `gorsel/istek/<tarih>-<slug>.json` ile indir.
   Yeni konuşan pozların noktalarını `isaretle.py` ile işaretle, `karakter.json`'a yaz ve ağız/göz varyantlarını kontrol et.
5. `cizgi.py` yaz (örnekleri kopyala): plan sınırları satır başlarında, olaylar `W('kelime')`'ye bağlı, kapak, sarsıntı, kart,
   `cues` (her plan başında whoosh; çarpma/deprem/ısırık anında boom). `bash cizgi/kur.sh`.
6. Kare kontrolü: `python3 cizgi/motor.py yumurta/stories/<ad> --stills 0,0.5,1.0,1.9,<her plandan bir kare> --scale 0.35`,
   kareleri tek kontakt sayfasında Read ile aç (taşma, yazı-yüz çakışması, yanlış poz, kesik karakter, boş kare). Düzelt, tekrar bak.
   İlk kareyi 3:4'e kırpıp ayrıca aç (KIT.md kapak güvenli alanı).
7. `python3 cizgi/motor.py yumurta/stories/<ad> --cues`, `audio/cues.json`'u commit edip push et, `muzik.yml` ile CC0 müzik
   (yumurta/README.md 6. adım), sonra `cd yumurta && python3 engine/audio/mix.py stories/<ad>` (`audio/mix.wav`).
8. Render: `python3 cizgi/motor.py yumurta/stories/<ad> --out videos/<YYYY-MM-DD>-<slug>-dikey.mp4` (30 sn yaklaşık 1,5-2 dk).
   Son kontrol: süre, ses, konuşan karakterin ağzı replikte oynuyor mu (replik ortasından 2 kare), 0,0/0,5/1,0/1,9 sn kareleri.
9. Commit: hikâye klasörü (cizgi.py, SCRIPT.md, voice/ metin-json-ogg, audio/cues.json, audio/muzik.*), yeni `karakter/` ve
   `arkaplan/` dosyaları, `gorsel/istek/` dosyası, video, log.json, `yumurta/muzik-kullanilan.json`. wav ve `out/` girmez.

## Uzun yatay video akışı (Cem, 7 Aralık 2026)
Cem Pisa ve yüzük parmağı Short'larının görüntüsünü çok beğendi ("izleyesi geliyor insanın") ve aynı kalitenin Demek O Yüzden'in
yatay uzun videolarına taşınmasını istedi. Uzun videolar (7-10 dk, Pzt/Per/Cmt) bu motorun 16:9 kipiyle üretilir. Takvim, konu türü
(derinlik/yeni), içerik formatı, paketleme, kanca, kaynak ve yükleme kuralları `uzun/README.md`'de; görsel dil ve anlatım bu dosyada
ve KIT.md "ÇİZGİ STİLİ"/"ANLATIM" maddelerinde. Klasör `yumurta/stories/<YYYY-MM-DD>-uzun-<slug>/`, sahne dosyası `cizgi.py`.
1. Paket ve senaryo: `uzun/README.md` (başlık + kapak önce, SCRIPT.md iddia/kaynak tablosu, `voice/script.txt` 1000-1300 kelime,
   her satır tek cümle, `say.txt`, `ara.json`). Anlatım Short'lardaki gibi: adım adım, görsel kanıtla, her satır bir öncekinin
   sorusunu açar/cevaplar; 1-2 kısa komik an bölüm başına, ama bilgi taşıyan anlar; kahkaha/gülme satırı yok.
2. Ses: `uzun/README.md` 3-6 (ses.py tts blokları, dokum.yml + `ses.py kes`, `ses.py build --tempo 1.0 --kanca 1.12`,
   hizala.yml ile bütün satırlar ölçülür). `voice/voice.ogg`, `words.json`, `env.json` hikâye klasöründe olmalı.
3. Görseller: önce `arkaplan/` ve `karakter/` içindekileri yeniden kullan. Video başına en fazla 24 yeni ChatGPT görseli
   (bölüm başına 3-4: bir mekân, bir kesit/iç görünüm, gerekirse bir poz). Arka planlar MUTLAKA yatay `"size":"1536x1024"`
   (dikey 1024x1536 bir arka plan 16:9 karede yüzde 50 kırpılır; Short'ların dikey mekânlarını uzun videoda kullanma, aynı
   yerin yatay sürümünü çizdir). Stil promptu, referans görsel, "NO people", "mouth CLOSED" kuralları aynen geçerli.
   İşleri 6'şarlı gruplar halinde başlat; indirme yine `gorsel/istek/<tarih>-uzun-<slug>.json` + gorsel.yml.
4. `cizgi.py`: `kur(s)` sözlüğüne `'aspect': '16:9'` ekle (ya da dosyanın başına `ASPECT = '16:9'`). Dünya ölçüsü Short'larla
   aynıdır (arka plan yüksekliği 1920); 1536x1024 arka plan dünyada 2880x1920'dir ve zoom 1'de tam genişlikte, dikeyde
   1620 dünya pikseli görünür (üstten/alttan yaklaşık 150'şer kırpılır; ayak hizası `y` 1750'yi geçmesin). Geniş plan zoom 1-1,1,
   yarım boy 1,6-2, yüz 2,5-3. Karakter boyu geniş planda 750-950. Motor kareyi her zaman arka planla doldurur.
   - Plan uzunluğu 3-8 sn; aynı kadrajda 8 sn'den uzun kalma (kamera hareketi ya da kesme). Her bölüm kendi mekânında açılır.
   - Bölüm başı: büyük başlık kartı (`kartlar`, y 0,40) ve whoosh. Her bölümde kaynak kartı (yazar, yıl, kurum) ve
     "BU NEDEN ÖNEMLİ?" kartı; kartlar y 0,08-0,60 arası, altyazı varsayılan y 0,86 (boyut 74). Rakam ekranda kartla görünür.
   - Kanca: ilk 2 sn videonun en çarpıcı sahnesinden (kesit ya da en tuhaf an); `kapak` = kanca yazısı (küçük harf, dev kelime).
   - Efektler Short'lardakiyle aynı (`ef_ok`, `ef_aci`, `ef_vurgu`, `ef_dalga`, `yardimci.py`). Örnek kalite: `yumurta/stories/2026-12-07-pisa/`.
5. Kare kontrolü: `python3 cizgi/motor.py <klasör> --stills 0,0.5,1.0,1.5,1.9,<her bölümden 4-6 kare> --scale 0.4`;
   kontakt sayfası halinde Read ile aç (taşma, yazı-yüz çakışması, kesik karakter, boş/tekrar eden kadraj). Düzelt, tekrar bak.
6. `--cues`, muzik.yml (CC0), `mix.py` (Short akışı 7. adım).
7. Render bulutta yerelde, paralel: `python3 cizgi/motor.py <klasör> --parcalar 4 --out /home/claude/<YYYY-MM-DD>-uzun-<slug>.mp4`
   (sahne eşit parçalara bölünür, her parça ayrı süreçte render edilir, ses tek seferde eklenir; 8 dk yaklaşık 15-25 dk).
   Bitmiş mp4 main'e girmez (100 MB sınırı); yerel dosyadan doğrudan `yt_upload.py` ile yüklenir.
8. Kapak (1280x720): videonun karesinden DEĞİL. Kapak için ayrı çizilen tek odaklı görselden `cizgi/kapak_uzun.py` ile
   (uzun/README.md "POPÜLERLİK MANTIĞI" 4). Telefon testi: `-telefon.jpg` çıktısını Read ile aç.
9. Son kontrol (`uzun/README.md` ile aynı): süre 7-10 dk, ses, 0,0/0,5/1,0/1,5/1,9 sn kareleri, rastgele 6 satırın ortasında
   altyazıdaki kelime o an söylenen kelime mi (words.json), konuşan karakterin ağzı oynuyor mu.
10. Commit: hikâye klasörü (cizgi.py, SCRIPT.md, voice/ metin-json-ogg, audio/cues.json, audio/muzik.*), yeni `karakter/` ve
   `arkaplan/` dosyaları, `gorsel/istek/` dosyası, log.json. wav, `out/` ve mp4 girmez.

## Başka kanalda kullanım (dizivanastudio, 7 Aralık 2026)
Motor tek dosyadır ve kanaldan bağımsızdır; başka bir depoya `cizgi/` klasörü olarak kopyalanabilir. Ses dosyası sırasıyla
`audio/mix.wav`, `audio/mix.m4a`, `voice/voice.ogg` aranır. `env.json` konuşmacı başına sözlükse (`{"*": [...], "A": [...]}`,
dizivanastudio `kopru.py`) `*` kullanılır. Diyalogda her karakterin ağzı `konus=s.konus('A')` ile yalnızca kendi replik
aralıklarında oynar (words.json'daki `spk` alanından). Dikey ve yatay iki ayrı render: `cizgi.py` içinde
`'aspect': os.environ.get('CIZGI_ASPECT', '9:16')` ve kamerayı `aspect`'e göre kur.

## Katmanlar
1. **Kadro (bir kez):** `karakter/<ad>/<poz>.png` (şeffaf arka plan, tam boy) ve `karakter/<ad>/karakter.json`
   (gozler, agiz, ten, burun gibi noktalar). Mevcut kadro: `emre` ("sen" karakteri; dur, kasin, saskin, battaniye),
   `teyze` (dur = konuşan poz, kahkaha, ciddi), `sivrisinek` (ucus). Yeni yan karakter gerektiğinde aynı stil promptuyla
   ve kadrodan bir referans görselle üretilir.
2. **Kodla hareket (her video):** Rhubarb Lip Sync (`-r phonetic`, Türkçe için dil bağımsız) seslendirmeden ağız
   şekillerini çıkarır; motor 9 ağız şeklini karakterin kendi stilinde çizer ve konuşma aralığında (`konus=[(t0, t1)]`)
   orijinal ağzın yerine koyar. Göz kırpma otomatik. GPU gerekmez, 36 sn'lik video bulutta yaklaşık 1,5 dakikada çıkar.
3. **Konuşan video modeli (isteğe bağlı):** `KONUSAN.md`. GPU ister; Cem'in bilgisayarına göre karar verilecek.

## Görsel üretimi (ChatGPT)
OpenAI anahtarı Supabase'te durur, depoya ve oturuma gelmez. 12 Aralık 2026'dan beri hat `barn-to-billions` projesinde
(project_id `gmbdjjssnlvkifvqoswn`), ayrı `video` şemasında: tablo `video.gorsel_isler`, fonksiyon `gorsel-uret`, kova
`video-gorseller`, anahtar `OPENAI_API_KEY` secret'ı (eski `sirket-ceo` ücretsiz plan sınırı yüzünden kapatıldı). O projenin
`public` tablolarına dokunma. Projede pg_net yok: işi yalnızca INSERT ile ekle, başlatmayı gorsel.yml yapar.
1. İşi Supabase MCP `execute_sql` ile ekle ve başlat:
   ```sql
   insert into video.gorsel_isler (prompt, refs, params) values
     ('<STİL + konu promptu>', array['<referans görselin herkese açık adresi>'],
      '{"size":"1024x1536","quality":"high","background":"transparent","output_format":"png"}'::jsonb) returning id;
   ```
   Arka plan için `"size":"1536x1024"` (yatay, kamera gezdirmek için) ya da `"1024x1536"`, `"background":"opaque"`.
   Referans (refs) olarak kadrodaki bir görselin `https://raw.githubusercontent.com/caltun90/demekoyuzden-social/<dal>/karakter/...`
   adresini ya da daha önceki bir işin `url` alanını ver: stil ve karakter tutarlılığını bu sağlar.
2. İş gorsel.yml push edilince başlar; durum: `select id, durum, hata from video.gorsel_isler where id = '...'`.
3. Bulut oturumu Supabase depolamasına ulaşamaz; indirmeyi GitHub Actions yapar: `gorsel/istek/<ad>.json` dosyasına
   `[{"id": "<uuid>", "out": "arkaplan/<ad>.png"}]` yaz ve push et. `gorsel.yml` görselleri indirip aynı dala commit
   eder (rapor `gorsel/son-rapor.txt`). Sonra `git pull`.
- STİL promptu (her istekte aynen başa koy): "Art style: exactly the same as the reference image (flat 2D cartoon for a
  Turkish social-media comic animation channel; clean bold dark-brown outlines with uniform thick line weight, flat cel
  colors with a single soft shadow tone, subtle paper grain, large round white eyes with small black pupils and heavy
  upper eyelids, rosy blush ovals, warm slightly desaturated palette). No text, no letters, no logo, no watermark."
- Arka planlarda "NO people, NO animals" ve tabelalar için "blank signs, no letters" yaz. Konuşacak pozlarda
  "mouth CLOSED, lips together, no teeth" iste (motor ağzı kendisi çizer).
- Gerçek kişi, marka, logo, telifli karakter çizdirme. Başka kanalın karakterini kopyalama.

## Noktaları işaretleme
`python3 cizgi/isaretle.py karakter/<ad>/<poz>.png x0 y0 x1 y1` yüzün ızgaralı büyütmesini çıkarır; Read ile aç,
`karakter.json`'a yaz: `gozler` [x, y, yarıçap_x, yarıçap_y] (gözün beyazı), `agiz` [x, y, genişlik, açı],
`ten` (ten rengi örnek noktası, yanakta, allığın ve çizgilerin dışında), `burun`, `hortum` gibi serbest noktalar
(`motor.nokta()` ile dünyadaki yeri bulunur). Kontrol: bir pozun ağız ve göz varyantlarını yan yana kaydedip bak
(`Kadro().get(ad, poz).variant('D', False)`).

## Sahne dosyası (`cizgi.py`)
`kur(ses)` bir sözlük döndürür: `planlar` (Plan listesi), `sure`, `kapak` (dev/alt/until/y; yumurta/lib/kapak.js ile aynı
kurallar, hepsi küçük harf), `sarsinti` [(t, güç)], `kartlar` [(t0, t1, başlık, alt, y)], `altyazi_y`.
- Zaman her zaman kelimeye bağlıdır: `ses.W('kelime', n)`, bitiş için `end=True`. Planlar satır başlarında
  (whoosh sesleri) kesilir.
- Dünya koordinatı: arka planın yüksekliği 1920 kabul edilir (1536x1024 yatay görsel 2880x1920 dünya olur).
  Kamera `[(t, cx, cy, zoom)]`; zoom en az 1 (motor kamerayı arka planın içinde tutar). Geniş plan ~1,05-1,15, yarım
  boy 1,5-1,8, yüz 2-2,5.
- `Karakter(ad, poz, x, y, h, ...)`: y ayak hizası, h boy. `poz`, `hareket` (nefes, kahkaha, titre, uc) ve `flip`
  sabit ya da `[(t, değer)]` listesi olabilir. `yol=[(t, x, y)]` ile yürür/uçar (`hop` ile zıplar), `konus=[(t0, t1)]`
  ağız oynatır, `giris=('sol', t)` ile kayarak girer, uçan karakterde `ucus=True`.
- Efektler (`efektler=[lambda o, t, cam: ...]`): `ef_patlama` (ısırık/çarpma), `ef_koku` (A'dan B'ye dalgalı iz),
  `ef_yukselen` (gözenekten yükselen duman), `ef_hiz_cizgileri`.
- Kanalın bütün kuralları (ilk 2 saniye kancası, kapak güvenli alanı, kaynak kartı yüzde 45-65, altyazı yüzde 70, konuya
  özel dünya, kesit sahnesi) `KIT.md`'den aynen geçerlidir.

## Render
```bash
bash cizgi/kur.sh
python3 cizgi/motor.py <hikaye> --stills 0,0.5,1.0,1.5,1.9,... --scale 0.4   # kare kontrolü (out/kare/)
python3 cizgi/motor.py <hikaye> --out videos/<YYYY-MM-DD>-<slug>-dikey.mp4    # tam video, 1080x1920 30 fps
```
Hikâye klasöründe `voice/words.json`, `voice/env.json`, `voice/voice.ogg` ve `audio/mix.wav` (müzik + efekt karışımı)
olmalı. Ağız zamanlaması ilk çalışmada `voice/agiz.json` olarak kaydedilir.

## Öğrenilenler
- gpt-image-2 şeffaf arka plan kabul etmez; karakter pozları gpt-image-2.6-sunburst ile üretilir (gorsel-uret bunu kendisi seçer).
- gpt-image şeffaf arka planda karakterin çevresine görünmeyen koyu bir hale bırakır (alfa 0); sorun değil.
- Gözlüklü karakterde göz kırpma dolgusu gözün beyazından biraz büyük olmalı (motor yarıçapı 1,06 x 1,22 alır).
- Dikey (1024x1536) arka planlarda dünya 1280x1920 olur (yükseklik hep 1920): kamera ve etiketlerde x merkezi 640, yatay görsellerdeki gibi 1440 değil.
