# 3. katman: konuşan video modeli (isteğe bağlı, GPU ister)

Kodla hareket (2. katman) her videoda çalışır. Bazı kritik planlar (kanca, en komik replik) için karakterin
tüm yüzü ve gövdesi sesle oynasın istenirse açık kaynak ses güdümlü video modelleri kullanılır:

| Model | Ne yapar | Not |
|---|---|---|
| MeiGen-AI/MultiTalk | Tek görsel + birden fazla ses kanalından birkaç kişinin konuştuğu sahne; çizgi karakter destekler | Tek RTX 4090 ile 480p |
| MeiGen-AI/InfiniteTalk | Görsel + ses ile sınırsız uzunlukta konuşan video, Apache 2.0 | MultiTalk'tan daha kararlı gövde/el |
| LongCat-Video-Avatar 1.5 (aynı ekip, Mayıs 2026) | Whisper tabanlı daha iyi dudak senkronu | Yeni, denenmedi |

Akış (GPU'lu bilgisayarda ComfyUI ya da reponun kendi betiğiyle):
1. `python3 cizgi/motor.py <hikaye> --stills <planın ilk saniyesi> --scale 1` ile planın ilk karesini al
   (altyazısız almak için `cizgi.py` içinde o aralığı `altyazi_gizle`'ye ekle).
2. O planın ses aralığını kes: `ffmpeg -ss <t0> -to <t1> -i voice/voice.ogg plan.wav`.
3. InfiniteTalk image-to-video: kare + ses, 480p ya da 720p.
4. Çıkan klibi motorun videosunda o aralığa yerleştir (ffmpeg overlay/concat), altyazıyı motor yine basar.

Bulut oturumunda ve GitHub Actions'ta GPU yok; bu katman yalnızca Cem'in GPU'lu bilgisayarında ya da ücretli bir
bulut GPU servisinde çalışır. Karar Cem'de.
