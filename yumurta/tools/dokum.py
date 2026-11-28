"""Uzun TTS kayıtlarını (take) gerçek konuşma tanımayla kelime kelime yazıya döker: WhisperX (faster-whisper + wav2vec2).
Bulut oturumu HuggingFace'e ulaşamadığı için GitHub Actions'ta (`.github/workflows/dokum.yml`) çalışır.

Neden: ses.py tts uzun videoda senaryoyu 14-28 satırlık bloklar hâlinde okutur ve her bloğu sessizliklerden satırlara
böler. Gemini TTS bazen blok sonuna kendi cümlelerini ekler (doğaçlama) ya da virgülde uzun durur; sessizlik ve harf
oranına göre bölme o zaman satırları kaydırır ve altyazı sesin önüne geçer. Bu betik her take'te söylenen kelimeleri
ve saatlerini verir; `ses.py kes` bunlarla satırları kesin yerinden keser, doğaçlamayı atar.

  python3 tools/dokum.py <story_dir>        girdi: voice/takes/take*.ogg   çıktı: voice/takes/take*.json
"""
import sys, os, glob, json

def main():
    D = sys.argv[1].rstrip('/'); T = os.path.join(D, 'voice', 'takes')
    files = sorted(glob.glob(os.path.join(T, 'take*.ogg')))
    if not files: raise SystemExit('voice/takes/take*.ogg yok')
    import whisperx, torch
    torch.set_num_threads(max(1, os.cpu_count() or 1))
    model = None
    for name in ('large-v3-turbo', 'medium'):
        try:
            model = whisperx.load_model(name, 'cpu', compute_type='int8', language='tr'); print('model', name, flush=True); break
        except Exception as e: print('model yüklenemedi', name, str(e)[:120], flush=True)
    if model is None: raise SystemExit('whisper modeli yüklenemedi')
    am, meta = whisperx.load_align_model(language_code='tr', device='cpu')
    for f in files:
        audio = whisperx.load_audio(f)
        r = model.transcribe(audio, batch_size=8, language='tr')
        a = whisperx.align(r['segments'], am, meta, audio, 'cpu', return_char_alignments=False)
        words = [{'word': w.get('word', ''), 'start': w.get('start'), 'end': w.get('end'), 'score': w.get('score')} for w in a.get('word_segments', [])]
        out = os.path.splitext(f)[0] + '.json'
        json.dump({'text': ' '.join(s.get('text', '').strip() for s in r['segments']), 'words': words, 'duration': len(audio) / 16000},
                  open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        print(os.path.basename(f), len(words), 'kelime |', ' '.join(s.get('text', '').strip() for s in r['segments'])[:160], flush=True)

if __name__ == '__main__':
    main()
