# Temassız kart pili olmadan nasıl ödeme yapıyor? (27 Aralık 2026, 12:00, çizgi stili, kalıp B)

Tek soru: kartın içinde pil yokken çip nasıl çalışıyor? Ters köşe: kartın elektriğini, ödeme yaptığın okuyucu veriyor.

| İddia | Kaynak 1 | Kaynak 2 |
|---|---|---|
| Temassız kart pasif bir NFC/RFID etiketidir, pili yoktur; gücü okuyucunun alanından alır | NFC Forum: NFC Technology (pasif cihazlar, pilsiz çalışma) | Cambridge Üniversitesi Bilgisayar Laboratuvarı, Top Issues ders notu L3: RFID |
| Okuyucunun bobinindeki akım değişken bir manyetik alan oluşturur; bu alan kartın bobininde akım (indüksiyon) doğurur | MIT MAS.S60 Ders 5 (2022): RFID, endüktif bağlaşım | CMU 15-744 kablosuz ağlar L22: RFID (LF ve HF endüktif bağlaşım) |
| NFC 13,56 MHz frekansta çalışır | NFC Forum: NFC Technology | element14: Wireless Protocol Series, NFC |
| Kart cevabını yükünü açıp kapatarak (yük modülasyonu) aynı alan üzerinden geri yollar | KTH IS2500 RFID Systems ders notu (2022) | Virginia Tech MICS: RFID genel bakış (yük modülasyonu) |
| Alan uzaklıkla hızla zayıflar; okuma mesafesi birkaç santimdir | NFC Forum (tipik menzil birkaç cm) | Cambridge Üniversitesi ders notu L3: endüktif bağlaşımda güç uzaklıkla hızla düşer |

Not: Görseller kodla çizildi (cizgi.py); zemin kilit-zemin (kodla) ve firin-sokak (kadrodan). Marka, logo, kart numarası yok. Güvenlik açığı ve kart kopyalama anlatılmaz. Dinamo bir benzetmedir: dinamoda mıknatıs döner, kartta alanın kendisi değişir; ikisinde de değişen manyetik alan telde akım doğurur.
