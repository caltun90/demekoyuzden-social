# Çizgi stili (Cem, 4 Aralık 2026)

Viral çizgi sayfalarındaki gibi 2B, kalın konturlu, düz renkli karakterler ve resimli mekânlar. Karakterleri ve
arka planları **ChatGPT (gpt-image)** çizer; ağız, göz kırpma, nefes, kahkaha, yürüme/uçma, kamera, efekt ve altyazıyı
bu motor kodla canlandırır. Ses, kelime saatleri ve müzik yumurta akışındakiyle aynıdır (`yumurta/tools/ses.py`,
`hizala.yml`, `muzik.yml`). Şu an DENEME aşamasında: Cem onay verene kadar günlük görev yumurta stiliyle devam eder.

Örnek: `cizgi/ornek/2026-12-04-sivrisinek/cizgi.py` (yumurta/stories/2026-12-04-sivrisinek sesiyle, 36 sn).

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
OpenAI anahtarı Supabase'te (`sirket-ceo`, project_id `eqqtmcmrapbgiscxncht`) durur, depoya ve oturuma gelmez.
1. İşi Supabase MCP `execute_sql` ile ekle ve başlat:
   ```sql
   with ins as (insert into public.gorsel_isler (prompt, refs, params) values
     ('<STİL + konu promptu>', array['<referans görselin herkese açık adresi>'],
      '{"size":"1024x1536","quality":"high","background":"transparent","output_format":"png"}'::jsonb) returning id)
   select id, net.http_post(url := 'https://eqqtmcmrapbgiscxncht.supabase.co/functions/v1/gorsel-uret',
     body := jsonb_build_object('id', id), headers := '{"Content-Type":"application/json"}'::jsonb) from ins;
   ```
   Arka plan için `"size":"1536x1024"` (yatay, kamera gezdirmek için) ya da `"1024x1536"`, `"background":"opaque"`.
   Referans (refs) olarak kadrodaki bir görselin `https://raw.githubusercontent.com/caltun90/demekoyuzden-social/<dal>/karakter/...`
   adresini ya da daha önceki bir işin `url` alanını ver: stil ve karakter tutarlılığını bu sağlar.
2. 40-60 sn sonra `select id, durum, hata from public.gorsel_isler where id = '...'`.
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
- gpt-image şeffaf arka planda karakterin çevresine görünmeyen koyu bir hale bırakır (alfa 0); sorun değil.
- Gözlüklü karakterde göz kırpma dolgusu gözün beyazından biraz büyük olmalı (motor yarıçapı 1,06 x 1,22 alır).
