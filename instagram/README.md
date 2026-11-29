# Instagram Reels: 10 hazır video

Ebru Soydan'ın (@ebruanlatiyor) en çok izlenen iki türünde, ama onun hiç işlemediği konularda 10 video:

- **"…olursa ne yapmalısın?"**: hayatta kalma. Onun en çok izlenenleri bu türde (çölde klima 5,6 M, gaz pedalı 5,3 M).
- **"…neden böyle?"**: merak ve bilim (onun Tayland 555'i 1,7 M).

| # | Video | Kapak | Süre |
|---|---|---|---|
| 01 | Buzlu göle düşersen | BUZ KIRILDI! / İLK DAKİKA ÇIRPINMA | ~38 sn |
| 02 | Araban suya düşerse | ARABAN SUYA DÜŞTÜ! / KAPIYI DEĞİL CAMI AÇ | ~36 sn |
| 03 | Yangında kapı | DUMAN KOKUSU! / KAPIYI HEMEN AÇMA | ~32 sn |
| 04 | İzdiham | KALABALIK SIKIŞTI! / KOLLARINI BÖYLE TUT | ~34 sn |
| 05 | Ayıyla karşılaşırsan | AYI KARŞINDA! / SAKIN KOŞMA! | ~38 sn |
| 06 | Uçakta oksijen maskesi | MASKELER DÜŞTÜ! / NEDEN ÖNCE KENDİNE? | ~38 sn |
| 07 | Arı sürüsü | ARI SÜRÜSÜ! / SAKIN SUYA ATLAMA | ~34 sn |
| 08 | Uçak tuvaletindeki kül tablası | SİGARA YASAK AMA... / TUVALETTE NEDEN KÜL TABLASI VAR? | ~42 sn |
| 09 | Japon makinistler | NEDEN BOŞLUĞU / PARMAKLA GÖSTERİP BAĞIRIYOR? | ~35 sn |
| 10 | Yağmur kokusu | YAĞMUR KOKUSU / ASLINDA BİR BAKTERİ! | ~35 sn |

Her bilginin kaynağı kendi `URETIM.md` dosyasının sonunda.

## Bir videoyu bitirmek (3 adım)

Her video klasörü: `videolar/NN_konu/`. İçindeki **`URETIM.md`** her şeyi sırayla verir.

1. **Ses (ElevenLabs, kendi sesin):** `URETIM.md`'deki metni Eleven v3 modeline yapıştır.
   Köşeli parantezli etiketler (`[nervous]`, `[whispers]` …) okunmaz, sadece tonu ayarlar.
   Paragraflar arasındaki boş satırları silme: montaj aracı cümleleri bu kısa duraklamalardan buluyor.
   Tek MP3 olarak indir, adını `ses.mp3` yap, video klasörüne koy.
2. **Görseller:** `URETIM.md`'deki 8 komutla 9:16 görsel üret (ChatGPT, Gemini, Higgsfield, Midjourney…),
   `gorseller/01.png … 08.png` olarak kaydet. Komutlardaki karakter tarifi hep aynı, böylece her videoda
   aynı karakter görünür: kanalının yüzü olur. Görsellerin üst kısmı başlığa boş bırakılıyor.
3. **Montaj:**
   ```bash
   python3 instagram/montaj.py instagram/videolar/01_buzlu-gol
   ```
   Çıktı: `cikti/01_buzlu-gol.mp4` ve `cikti/01_buzlu-gol_kapak.jpg`. Açıklama ve hashtagler `URETIM.md`'de.

**Sesi ElevenLabs'ten otomatik üretmek:** `python3 instagram/seslendir.py 01 02 …` her videonun `ses.mp3`'ünü üretir.
Varsayılan ses ElevenLabs'in hazır sesi Chris; kendi ses klonun olunca `SES_ID=<klon ID'n> python3 instagram/seslendir.py 01` ile
senin sesinle üretir. API anahtarı bu ortamın ağ sırlarında durur, koda yazılmaz.

**Altyazı zamanlaması:** ses varsa montaj ElevenLabs'in hizalama servisinden her kelimenin okunduğu anı alır
(`hizalama.json`, kota harcamaz). Altyazıdaki kelime tam okunduğu anda sararır, sahne tam cümle başında değişir.
Kendi kaydettiğin bir seste de çalışır. Hizalama alınamazsa sesteki duraklamalara göre böler.

`ses.mp3` yokken aynı komut sessiz bir **önizleme** üretir; görsel eksikse yerine renkli yer tutucu koyar.
`python3 instagram/montaj.py --hepsi` 10 videonun hepsini yapar.

Gerekenler: Python 3, `pip install pillow numpy`, `ffmpeg`. Yazı tipleri (Anton, Montserrat, OFL lisanslı) `fonts/` içinde.

## Montajın yaptıkları

- 1080×1920, 30 fps, H.264 + AAC; Instagram'a doğrudan yüklenir.
- Üstte baştan sona duran başlık (beyaz üst satır, sarı ana başlık, kırmızı şerit), Ebru'nun videolarındaki gibi.
- Altta kelime kelime renklenen altyazı: söylenen kelime sarı.
- Her cümlede o cümlenin görseli, yavaş yakınlaşma ve kayma; sahneler arası yumuşak geçiş.
- Cümle başları sesteki duraklamalardan otomatik bulunur (ElevenLabs paragraf aralarında kısa sessizlik bırakır).
  Sessizlik bulamazsa kelime sayısına göre böler.

## Yeni video eklemek

Bütün içerik `icerik.py` içinde. Yeni bir video sözlüğü ekleyip `python3 instagram/icerik.py` çalıştır;
klasörü, `paket.json`'u ve `URETIM.md`'yi üretir.
