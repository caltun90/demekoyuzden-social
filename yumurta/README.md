# Yumurta stili video kiti

3B bir dünyada 2B yumurta kafalı, komik karakterlerle dikey Short ya da yatay uzun video. Motor
[kodlaciz/yumurta-stili](https://github.com/kodlaciz/yumurta-stili) (MIT, `LICENSE`); bulutta çalışan ses aracı,
16:9 desteği ve GitHub Actions'ta paralel render bize ait. Kanala özel kurallar (konu, kanca, kaynak, paylaşım) kanalın
kendi `KIT.md` dosyasındadır; bu dosya yalnızca nasıl ÜRETİLECEĞİNİ anlatır. Cem'e yazılan her şey Türkçe, kısa ve
sade; uzun tire (em dash) asla kullanılmaz.

Örnek hikâyeler (her biri çalışan, kontrol edilmiş bir `story.js`; yeni hikâyede set ve karakter kodunu buradan kopyala):

| Klasör | Ne | Setler (kopyalanabilir `build...` fonksiyonları) |
|---|---|---|
| `stories/dus-fikri` | Demek O Yüzden, 27 sn | gece ofisi (masa, lamba, duvar saati, kapıda patron, yan masa), duş/banyo (çini, perde, su, buhar, fikir ampulü) |
| `stories/dilsizler` | Lala Anlatıyor, 29 sn | saray taht odası (çini, kafesli pencereden güneş, kandiller), mutfak + yer sofrası |
| `stories/ayna` | dizivanastudio, 36 sn | apartman lobisi (asansör, kat göstergesi, ayna), gün batımı sokağı (evler, ağaçlar, lambalar) |
| `stories/2026-11-30-venedik` | Demek O Yüzden, 36 sn, YENİ GÖRÜNÜM (Cem, 29 Kasım 2026) | gün ışığında kanal (iki yanda kemer pencereli binalar, Venedik bacaları, çizgili bağlama direkleri, taş köprü, uzakta kubbeli kilise, gondol), z = 0 düzleminde KESİT (yarı saydam su, çamur, kil, ağaç kazıklar ve ahşap platform), su kapısı iskelesi; kapak yazısı aşağıda, kanca altyazısı üstünde |

Motorun orijinal örneği ve ayrıntılı stil kuralları: `SKILL_KAYNAK.md` (İngilizce, tamamını oku) ve `STIL_KITABI.md`.

## 1. Akış (bir video)

1. **Konu ve bilgi:** kanalın `KIT.md` kurallarına göre. Bilgiler iki kaynakla doğrulanır; `stories/<ad>/SCRIPT.md` dosyasına iddia/kaynak tablosu yazılır.
2. **Senaryo:** `stories/<ad>/voice/script.txt`, her satır tek cümle. Yapı: paradoks kanca (en fazla 8 kelime, 2 sn dolmadan biter) → kurulum (kalıp dönüş sözü YOK, aşağıdaki kural) → gülen ya da itiraz eden biri (tırnak içinde tek replik) → 2-3 adımda tırmanma → gündelik benzetmeyle mekanizma ("Tıpkı ...") → tek satırlık son vuruş. Türkçe hız hedefi 2,4-2,9 kelime/sn. "Bakın" KURALI (Cem, 29 Kasım 2026: "bakın kelimesini çok söylüyorsun ve her videoda aynı yerde, hep aynı yerde söyleme"): "Bakın" bir videoda en fazla BİR kez geçer, ikinci satırın başına konmaz ve çoğu videoda hiç geçmez. Kurulum doğrudan sahneyle başlar ("Venedik'te bir gondoldasın...", "Koltukta film izliyorsun..."). Bir dönüş sözü gerekiyorsa her videoda farklı ve cümleye yerinde gelen bir söz seçilir ("Asıl mesele şu:", "Peki neden?", "İşin sırrı...", "Ama dur,") ya da hiç kullanılmaz; aynı söz art arda iki videoda ve aynı satır numarasında kullanılmaz. Senaryoyu yazınca son 5 hikâyenin `voice/script.txt` dosyasının ilk 3 satırına bak; açılış kalıbı tekrar ediyorsa değiştir. Rakamları okunuşuyla `voice/say.txt` dosyasına yaz (aynı satır sayısı) ya da metinde yazıyla yaz.
3. **Ses** (`GEMINI_API_KEY` ortam değişkeni):
   ```bash
   python3 tools/ses.py tts   stories/<ad> <ses_adı>          # satırları üretir; 429 dakika sınırında kendisi bekler
   python3 tools/ses.py check stories/<ad>                    # her satırı yazıya döker; SORUNLU satırın wav'ını sil, tts'i tekrarla
   python3 tools/ses.py build stories/<ad> --tempo 1.25 --kanca 1.1   # voice.wav, words.json, env.json
   ```
   `build` çıktısında hız 2,4-2,9 ve "kanca biter" 2,0 sn'nin altında olmalı; değilse `--tempo` ve `--kanca` ile ayarla.
   Model: `gemini-3.1-flash-tts-preview` (varsayılan, stil talimatını okumaz). `gemini-3.8-flash-tts` stil talimatını SESLİ okur; onunla `--stil ""` ver.
   TTS bazen kelime tekrar eder ya da ekler: `check` bunun için var, atlamadan çalıştır.
3b. **Kelime hizalama (WhisperX, Cem 27 Kasım 2026, her videoda):** `build` kelime saatlerini hecelerden TAHMİN eder; WhisperX her kelimenin sesteki gerçek yerini ölçer, böylece `W('kelime')` olayları ve altyazı tam o kelimeye oturur. Bulut oturumu HuggingFace'e ulaşamadığı için GitHub Actions'ta çalışır. `build` artık `voice/voice.ogg` ve `words.json` içine satır aralıklarını da yazar; ikisini commit edip main'e push et, sonra:
   ```bash
   gh api -X POST repos/<owner>/<repo>/actions/workflows/hizala.yml/dispatches -f ref=main -f 'inputs[klasor]=yumurta/stories/<ad>'   # İngilizce seste: -f 'inputs[dil]=en'
   # 2-3 dakika sürer (run listesinde "hizala yumurta/stories/<ad>"); bitince:
   git fetch -q --depth 1 origin hizalama/<ad> && git show FETCH_HEAD:words.json > stories/<ad>/voice/words.json && git show FETCH_HEAD:hizalama.txt | head -3
   ```
   `hizalama.txt` ilk satırı kaç satırın ölçüldüğünü yazar; "TAHMİN KALDI" diyen satırlar eski tahmini korur. İş başarısız olursa ya da 8 dakikada bitmezse tahmini `words.json` ile devam et (video yine çıkar, raporda yaz). Hizalama sahnelerden ÖNCE yapılır; ölçülen `words.json` commit edilir.
4. **Sahneler:** `stories/<ad>/story.js`. Bir örnek hikâyeyi kopyalayıp sahneleri bu hikâyeye göre yeniden kur. Her görsel olay bir kelimeye bağlıdır (`W('kelime', n)`), saniye elle yazılmaz. Aynı kelime birden çok geçiyorsa `n` ver (`W('padişah', 2)`); `W()` noktalama ve büyük harfi yok sayar.
   - Yatay uzun video: `export const ASPECT = '16:9';` (1920x1080). Dikey varsayılan.
5. **Kare kontrolü** (yarım çözünürlük, hızlı):
   ```bash
   cd engine && npm ci --ignore-scripts && node render.mjs <ad> --stills=0,0.5,1,1.9,<her plandan bir saniye> --scale=0.5
   ```
   `stories/<ad>/out/stills.jpg` dosyasını Read ile aç ve 2. bölümdeki listeyle kontrol et. Düzelt, tekrar bak.
6. **Müzik ve ses miksi (Openverse + librosa, Cem 27 Kasım 2026, her videoda):** motorun kendi bestesi her videoda aynı ezgiyi çalıyor; kanal güvenliği için her videoda farklı, telifsiz (CC0) gerçek bir parça kullanılır ve sahne geçişleri vuruşa oturtulur. Bulut oturumu Openverse'e ulaşamadığı için GitHub Actions'ta çalışır:
   ```bash
   cd engine && node render.mjs <ad> --cues && cd ..          # audio/cues.json (geçiş saatleri)
   # cues.json'u commit edip main'e push et, sonra konunun duygusuna uyan 1-3 İngilizce kelimeyle ara
   # (playful, curious, calm, mysterious, upbeat, lofi, cinematic, dreamy, funny...; aynı sorguyu art arda kullanma):
   gh api -X POST repos/<owner>/<repo>/actions/workflows/muzik.yml/dispatches -f ref=main -f 'inputs[klasor]=yumurta/stories/<ad>' -f 'inputs[sorgu]=curious playful'
   # yaklaşık 1 dakika; bitince:
   git fetch -q --depth 1 origin muzik/<ad> && for f in muzik.ogg muzik.json; do git show FETCH_HEAD:$f > stories/<ad>/audio/$f; done && git show FETCH_HEAD:muzik-kullanilan.json > muzik-kullanilan.json
   python3 engine/audio/mix.py stories/<ad>                     # muzik.ogg varsa onu çalar, yoksa kendi bestesini → audio/mix.wav
   ```
   İş "uygun müzik bulunamadı" derse `muzik/<ad>` dalı yazılmaz: başka bir sorguyla bir kez daha dene, yine olmazsa mix.py kendi bestesiyle devam eder. Varsayılan lisans CC0 (atıf gerekmez); yine de açıklamaya `Müzik: <baslik> (<sanatci>, CC0)` satırını ekle. `lisans=cc0,by` ile CC BY parça gelirse `muzik.json`'daki `atif` satırı açıklamaya MUTLAKA yazılır. NC ve ND lisanslar hiç alınmaz. `audio/muzik.ogg`, `audio/muzik.json` ve `muzik-kullanilan.json` commit edilir (aynı parça iki kez kullanılmaz).
7. **Render (GitHub Actions, paralel):** hikâye klasörünü commit edip main'e push et (`out/` ve `voice/lines/` git'e girmez), sonra:
   ```bash
   gh api -X POST repos/<owner>/<repo>/actions/workflows/yumurta-render.yml/dispatches -f ref=main -f 'inputs[story]=<ad>' -f 'inputs[parts]=<N>'
   gh api "repos/<owner>/<repo>/actions/runs?per_page=5" --jq '.workflow_runs[] | [.id,.status,.conclusion,.display_title] | @tsv'
   # bittiğinde video "dal" girdisindeki dalda durur (varsayılan render/short; uzun video için -f 'inputs[dal]=render/uzun').
   # Artifact indirme bulut oturumunda engelli, videoyu git ile al:
   git fetch -q --depth 1 origin render/short && git show FETCH_HEAD:<ad>.mp4 > /tmp/<ad>.mp4
   # 100 MB üstü video parça parça gelir: git ls-tree --name-only FETCH_HEAD ; her <ad>.mp4.partNN dosyasını sırayla git show ile al, cat ile birleştir.
   # Dal her render'da üzerine yazılır: aynı dalı kullanan iki render'ı aynı anda başlatma; aldığın dosyanın adının hikâyenin adı olduğunu kontrol et.
   ```
   (`gh workflow run` çalışmaz, GraphQL kapalı; yukarıdaki REST çağrılarını kullan.) Parça sayısı: Short 8, 3-5 dk video 16, 7-10 dk video 20. Parçalar render maliyetine göre eşit bölünür; ölçülen süre: 27-36 sn'lik Short 6-8 dakikada biter. 1-2 dakikada bir durumu kontrol et. Bir parça başarısız olursa (çoğunlukla Chrome geç açılır) önce yalnızca başarısızları yeniden çalıştır: `gh api -X POST repos/<owner>/<repo>/actions/runs/<run_id>/rerun-failed-jobs`. Yine olmazsa `gh api repos/<owner>/<repo>/actions/jobs/<job_id>/logs` ile hatayı oku, düzelt, yeniden tetikle.
8. **Son kontrol:** bitmiş dosyadan 0,0 / 0,5 / 1,0 / 1,9 sn ve her plandan bir kare (ffmpeg ile) çıkar, Read ile aç; süre ve ses (`ebur128`, yaklaşık -14 LUFS) kontrol et. Sonra kanalın `KIT.md` paylaşım adımları.

## 2. Görünüm kuralları (kontrol listesi)

- **Parçacık efektleri (three.quarks, Cem 27 Kasım 2026):** `engine/src/parcacik.js` hazır efektler verir: `konfeti` (başarı, kazanma, doğru cevap, sürpriz sevinç), `kivilcim` (fikir, "aha" anı, keşif; ampul ve düşünce balonuyla iyi gider), `parilti` (değerli ya da sihirli bir şey, temizlik, ödül; `sure` saniye boyunca), `toz` (düşme, sert iniş, koşup durma, kapı çarpması; ayak hizasında `y: 0`), `duman` (yanan yemek, buhar, sinirden kafadan duman; `sure` saniye). Kullanım:
  ```js
  import { Parcaciklar } from '/engine/src/parcacik.js';
  let PF;                                   // setup içinde, setler kurulduktan sonra:
  PF = new Parcaciklar(scene);
  PF.ekle('kivilcim', { t: W('fikir') + .05, pos: [x, 2.1, z] });
  PF.ekle('konfeti', { t: W('kazandın') + .1, pos: [x, 1.0, z], olcek: .9 });
  // frame(t) içinde, kamera uygulandıktan hemen sonra:  PF.guncelle(t);
  ```
  Kurallar: efekt bir kelimeye bağlanır (`W()`), saniye elle yazılmaz. Videoda en fazla 2-3 efekt; anlamı olmayan yere koyma (her videoda zorunlu değil). Aynı efekti art arda iki videonun ana vurgusu yapma (log.json'a bak). Konfetiyi kameradan en az 1,5 m uzakta patlat, yoksa parçalar ekranı kaplar. Efekt yüzü, kanca yazısını ve altyazıyı (yüksekliğin %70'i) kapatmasın; kare kontrolünde efektin başladıktan 0,2 ve 0,8 sn sonraki karelerini ayrıca aç. Ses de eşlik etsin: konfeti ve parıltıda `shimmer`, tozda `boom` ya da `whoosh` cue'su. Efektler kare kare kesindir (paralel render'da aynı kare çıkar), ek kurulum gerekmez.
- **Hareket zamanlaması (Cem, 27 Kasım 2026):** kamera itmesi, kart girişi, kanca yazısı gibi bir hareketin süresini ve yumuşatmasını seçerken `docs/motion-design/SKILL.md` (LottieFiles motion-design, MIT: Disney'in 12 animasyon prensibi, süre/easing tabloları, koreografi) bölümüne bak; örneğin giriş 200-500 ms ease-out, çıkış girişten kısa, birden çok öğe 40-80 ms arayla. Dosyadaki "Creator MCP" önerileri bizim için geçersiz.

- **Karakterler komik ve abartılı** (Cem'in beğendiği örnek: `dus-fikri` içindeki patron). Büyük kafa (`headW` 260-280), bıyık/sakal, düğmeli ceket, sarık/külah/şapka gibi ayırt edici bir şey. Şapkalar: `sarik`, `kulah`, `cook`, `hasir` (gondolcu hasır şapkası, `hatColor`, `ribbon`); desen: `stripes` (dikey), `hstripes` (yatay, `stripe` rengi). İfadeler sözle birlikte değişir: kahkaha (`laugh` + `laughMarks` + `bob`), sinsi yarı kapalı göz (`smug` + `lid`), ter damlası (`sweat`), şaşkın (`surprised`), kızgın kaş (`angry`, `brow: -.5`). Bir sahne boyunca tek ifadede kalma. Hareket etmeyen karakter kıpırdamaz ama göz kırpar (`blinkAt`), konuşan karakterin ağzı `flap(env, t)` ile oynar.
- **Kapak yazısı (Demek O Yüzden, 29 Kasım 2026'dan beri):** `lib/kapak.js`: üç katlı başlık, anahtar kelime dev, hepsi küçük harf, Poppins (`lib/fonts`, OFL). `import { kapakFontlari, kapakYazisi } from '/lib/kapak.js';` setup içinde `await kapakFontlari();`, `export function overlay(g, t, ctx) { kapakYazisi(g, t, ctx.W, ctx.H, { dev: 'venedik', alt: 'suyun üstünde nasıl duruyor?' }); }`. Kartlarda da aynı yazı ailesi kullanılabilir (`800 ...px Kapak`). Eski `lib/kanca.js` başka kanallar için durur.
- **Kapak güvenli alanı (dikey):** profil ızgarası kapağın ortadaki 3:4 bölümünü gösterir. İlk karede yazı, yüz ve ana nesne yüksekliğin yüzde 15-85 aralığında. Kapak yazısı üstteyse (`y: .17`) kafa ve kartlar yazının altında başlar; ana görüntü üstteyse yazıyı `y: .55` ile aşağı al ve kanca altyazısını `overlay` içinde `drawCaption(g, groups, t, W, H, { y: .465 })` ile çiz, motorun altyazısını kanca boyunca kapat (`captions: t > hookEnd`). İlk kareyi 3:4'e kırpıp kontrol et (`crop=iw:iw*4/3`).
- **Kanca:** 0:00'daki ilk kare dolu, karakter hikâyenin ana nesnesiyle bir şey yapıyor; ilk 2 sn'de belirgin hareket (hızlı geçiş ya da itme); ilk cümle 2-3 farklı görüntüye bölünür.
- **Kadraj:** yüzler ekran yüksekliğinin %35-60'ında, altyazı %70'te (yatayda %86); altyazı yüzün üstüne binmez. Karakter ve şapka kadraj kenarında kesilmez. Kart önce ölçülür: kafanın üstündeki ampul, düşünce balonu gibi kartlar kafa MERKEZİNE göre yerleştirilir (kafa üstü yaklaşık boy - 0,45 m), kamera yönüne göre sağ/sol (bkz. `dus-fikri` içindeki `at2`).
- **Işık:** her sette görünen bir ışık kaynağı (lamba, pencere, güneş); sıcak anahtar ışık + soğuk dolgu; gölgeler mavimsi/mor, kahverengi değil. Duvarlar soğuk renk (açık mavi-gri taş), sıcak ışık havuz yapar; her şey sarı-turuncu olursa duvar rengini soğut ve lamba gücünü düşür.
- **Büyük duvarda desen:** çini kuşak, boyalı bant, ahşap lambri; duvarın 5 cm önünde, aynı düzlemde değil (titreme yapar).
- **Kamera hiç durmaz:** her plan yavaş iter (`creep`) ve yana kayar (`drift`); setler arası `whip`; en fazla 1-2 sert kesme (`cut`). Bulanıklık: `look.blur = cp.moving > .15 ? 12 : 0` (bir yürüme/takip planında kapat).
- **Hikâyeye hizmet etmeyen yazı yok;** ekranda yazı gerekiyorsa (kaynak, sayı) kısa ve okunaklı.
- Telifli karakter, gerçek kişi karikatürü, marka logosu yok. Şiddet, kan yok.

## 3. Bilinen tuzaklar

- `POS` tablosunda olmayan bir karakter adıyla `place()` çağrısı sahneyi çökertir ("undefined is not iterable").
- `kandil()` ve sahne ışıkları çok güçlü olursa her şey sarıya boğulur; tavan düz açık renkse lamba tavanda parlak leke yapar.
- `drawCaption` Segoe/Arial Black ister, yoksa sistemin kalın yazısına düşer; sorun değil.
- Lokal render arka planda bırakılırsa oturum biterken kesilebilir; tam render her zaman Actions'ta yapılır, lokalde yalnızca `--stills`.
- Kokoro (İngilizce) ile: `voice/EN` adında boş bir dosya koy (hece sayımı İngilizceye göre yapılır).
- Kamera `creep` ile yavaşça yakınlaştığı için kameraya bağlı kartlar planın sonunda büyür ve kadrajdan taşar. Kart boyunu ve yerini `fit(cam, refFov) = tan(cam.fov/2) / tan(refFov/2)` ile çarp (örnek `stories/2026-11-30-venedik`).
- Kesit sahnesi: kesit düzlemi z = 0; çamur ve su kutularının ön yüzü tam bu düzlemde, kazık gibi içteki nesnelerin merkezi düzlemin üstünde (yarısı dışarıda görünür), binaların ön yüzü 3 cm geride (titreme olmasın). Yarı saydam su yüzü `depthWrite: false`.
