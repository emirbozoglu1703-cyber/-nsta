"""10 Reels videosunun tek kaynağı. Her satır bir seslendirme cümlesi ve bir sahnedir.

    python3 instagram/icerik.py     -> instagram/videolar/NN_slug/paket.json + URETIM.md

Her videoda:
  kapak      : ekranın üstünde baştan sona duran başlık (Ebru'nun videolarındaki gibi)
  satirlar   : [ekran altyazısı, ElevenLabs metni (v3 duygu etiketli), sahne görsel komutu]
  instagram  : açıklama, hashtagler, sabit yorum
  kaynaklar  : videodaki bilgilerin dayanağı
"""

import json
import os
import re

KOK = os.path.dirname(os.path.abspath(__file__))

# Bütün görsellerde aynı tarz ve aynı ana karakter: kanalın kimliği.
TARZ = (
    "3D animated cartoon still, stylized simple rounded shapes, soft clay-like materials, "
    "soft global illumination, vivid saturated colors, clean background, cinematic depth of field, "
    "vertical 9:16 composition, main action in the lower two thirds, calm empty area at the top for a title, "
    "no text, no letters, no logos, no watermark"
)
KARAKTER = "a friendly young adult with short dark curly hair, mustard-yellow hoodie and navy jeans"


def S(ekran, ses, gorsel):
    return {"ekran": ekran, "ses": ses, "gorsel": gorsel}


VIDEOLAR = [
    {
        "no": "01", "slug": "buzlu-gol",
        "kapak": {"ust": "BUZ KIRILDI!", "ana": "İLK DAKİKA ÇIRPINMA", "serit": "1-10-1 KURALI"},
        "satirlar": [
            S("Buz kırıldı ve kendini buz gibi suyun içinde buldun. İlk dakika seni öldüren soğuk değil, panik!",
              "[nervous] Buz kırıldı ve kendini buz gibi suyun içinde buldun. [shouting] İlk dakika seni öldüren soğuk değil, panik!",
              f"{KARAKTER} breaking through thin ice on a frozen lake, splash of icy water, shocked face, winter forest"),
            S("Bunun için tek bir kuralı aklına yaz: 1-10-1.",
              "Bunun için tek bir kuralı aklına yaz: bir, on, bir.",
              "a giant glowing stopwatch made of clear ice floating above a frozen lake at dusk, frost particles, dramatic light"),
            S("1 dakika: soğuk su şokuyla nefesin kesilir. Çırpınma, sadece nefesini kontrol et.",
              "[whispers] Bir dakika... soğuk su şokuyla nefesin kesilir. [calm] Çırpınma, sadece nefesini kontrol et.",
              f"{KARAKTER} in icy water up to the chest, eyes closed, slowly breathing, visible breath vapor, calm focus"),
            S("10 dakika: kasların hâlâ çalışıyor. Düştüğün yöne dön, çünkü oradaki buz seni taşımıştı.",
              "On dakika: kasların hâlâ çalışıyor. Düştüğün yöne dön, çünkü oradaki buz seni taşımıştı.",
              f"top-down view of a hole in lake ice, {KARAKTER} turning in the water toward the side they came from, a glowing arrow-shaped light on the ice"),
            S("Kollarını buzun üstüne yay, bacaklarınla tekmele ve karnının üstünde kayarak çık.",
              "Kollarını buzun üstüne yay, bacaklarınla tekmele ve karnının üstünde kayarak çık.",
              f"{KARAKTER} with forearms flat on the ice edge, kicking legs like swimming, sliding out of the hole on the belly"),
            S("Çıkınca ayağa kalkma! Ağırlığını yaymak için yuvarlanarak kıyıya uzaklaş.",
              "[urgent] Çıkınca ayağa kalkma! Ağırlığını yaymak için yuvarlanarak kıyıya uzaklaş.",
              f"{KARAKTER} rolling sideways across the frozen lake away from the broken hole, cracks behind, shore with pine trees ahead"),
            S("1 saat: çıkamazsan kollarını buza yasla, kıpırdama. Islak kolların buza yapışıp seni tutabilir.",
              "Bir saat: çıkamazsan kollarını buza yasla, kıpırdama. Islak kolların buza yapışıp seni tutabilir.",
              f"{KARAKTER} resting forearms on the ice edge, staying still, frost forming on sleeves, rescuers with a rope arriving in the distance"),
            S("Sence en zoru hangisi: ilk dakikada sakin kalmak mı, buzdan çıkmak mı?",
              "[curious] Sence en zoru hangisi: ilk dakikada sakin kalmak mı, buzdan çıkmak mı?",
              f"{KARAKTER} wrapped in a warm blanket by a campfire on the snowy shore, holding a hot drink, relieved smile"),
        ],
        "instagram": {
            "aciklama": "Buz kırıldı, su buz gibi… İlk dakikada seni öldüren soğuk değil, panik! 🥶\n\n"
                        "1-10-1 kuralı: 1 dakika nefesini kontrol et, 10 dakikada düştüğün yöne dön ve karnının üstünde kayarak çık, "
                        "çıkınca ayağa kalkma, yuvarlan. Çıkamazsan kollarını buza yasla: yaklaşık 1 saat bilincin yerinde kalabilir 🧊\n\n"
                        "Sence en zoru hangisi: sakin kalmak mı, buzdan çıkmak mı? Yorumlara yaz! 👇\n"
                        "Kışın gölde kaymayı seven o arkadaşına gönder. 🔁",
            "hashtagler": ["hayattakalma", "buz", "kış", "ilginçbilgiler", "neyapmalısın"],
            "yorum": "Sen olsan ilk ne yapardın: bağırmak mı, çıkmaya çalışmak mı?",
        },
        "kaynaklar": ["Prof. Gordon Giesbrecht, Manitoba Üniversitesi: 1-10-1 soğuk su kuralı",
                      "ABD Ulusal Hava Servisi (NWS) Soğuk Su Güvenliği sayfası"],
    },
    {
        "no": "02", "slug": "suya-dusen-araba",
        "kapak": {"ust": "ARABAN SUYA DÜŞTÜ!", "ana": "KAPIYI DEĞİL CAMI AÇ", "serit": "İLK 1 DAKİKA"},
        "satirlar": [
            S("Araban köprüden suya düştü. Çoğu insan ilk iş kapıyı açmaya çalışır. Bu bir hata!",
              "[nervous] Araban köprüden suya düştü. Çoğu insan ilk iş kapıyı açmaya çalışır. [shouting] Bu bir hata!",
              f"a small car falling from a bridge into a river, big splash, {KARAKTER} visible inside through the window, dramatic angle"),
            S("Dışarıdaki su kapıyı bastırır. Araba battıkça kapıyı açmak neredeyse imkânsız olur.",
              "Dışarıdaki su kapıyı bastırır. Araba battıkça kapıyı açmak neredeyse imkânsız olur.",
              f"cutaway view of a car door underwater with huge blue arrows of water pressure pushing on it, {KARAKTER} pushing the door in vain"),
            S("Araba ilk bir dakika kadar suyun üstünde kalır. Kurtuluş şansın tam bu süre.",
              "Araba ilk bir dakika kadar suyun üstünde kalır. [serious] Kurtuluş şansın tam bu süre.",
              "a car floating on a river surface, nose tilting down, a large glowing stopwatch hologram above it"),
            S("Sırayla dört adım: Kemer, Cam, Çocuk, Çık.",
              "Sırayla dört adım: Kemer... Cam... Çocuk... Çık.",
              "four simple glowing 3D icons in a row: a seatbelt buckle, a car window, a small child, an exit arrow, dark blue water background"),
            S("Kemerini çöz. Camı hemen aç; elektrik kesilmeden cam iner.",
              "Kemerini çöz. Camı hemen aç; elektrik kesilmeden cam iner.",
              f"close-up inside the car, {KARAKTER} unbuckling the seatbelt with one hand and pressing the window button, water at the door line"),
            S("İnmiyorsa cam kırıcıyla yan camın köşesine vur. Ön cam kırılmaz, yan camı seç.",
              "İnmiyorsa cam kırıcıyla yan camın köşesine vur. Ön cam kırılmaz, yan camı seç.",
              f"{KARAKTER} striking the corner of a side car window with a small red emergency window breaker tool, glass cracking"),
            S("Önce çocuklar camdan çıkar, sonra sen. Arabanın tavanına değil, kıyıya yüz.",
              "Önce çocuklar camdan çıkar, sonra sen. Arabanın tavanına değil, kıyıya yüz.",
              f"{KARAKTER} helping a child climb out through the open side window of a floating car, then swimming toward a grassy riverbank"),
            S("Arabanda cam kırıcı var mı? Bu videoyu kaydet, araba kullanan birine gönder.",
              "[warmly] Arabanda cam kırıcı var mı? Bu videoyu kaydet, araba kullanan birine gönder.",
              f"{KARAKTER} safe on the riverbank wrapped in a towel, holding a small red window breaker tool up to the camera"),
        ],
        "instagram": {
            "aciklama": "Araban suya düştü… Kapıyı açmaya çalışma! Su kapıyı bastırır, açılmaz 🚗🌊\n\n"
                        "Araba ilk 1 dakika kadar yüzer. Sırayla: Kemer, Cam, Çocuk, Çık. Cam inmezse cam kırıcıyla yan camın köşesine vur; "
                        "ön cam kırılmaz 🔨\n\n"
                        "Arabanda cam kırıcı var mı? Yorumlara yaz! 👇\n"
                        "Araba kullanan herkese gönder. 🔁",
            "hashtagler": ["hayattakalma", "araba", "trafik", "ilginçbilgiler", "neyapmalısın"],
            "yorum": "Kemer, Cam, Çocuk, Çık. Bu sırayı kaç kişi biliyordu?",
        },
        "kaynaklar": ["Prof. Gordon Giesbrecht: batan araçtan kurtulma (Kemer-Cam-Çocuk-Çık / Seatbelts, Windows, Children, Out)",
                      "Minnesota Üniversitesi ve Manitoba Üniversitesi suya batan araç deneyleri"],
    },
    {
        "no": "03", "slug": "yangin-kapisi",
        "kapak": {"ust": "DUMAN KOKUSU!", "ana": "KAPIYI HEMEN AÇMA", "serit": "ÖNCE ELİNİN TERSİYLE DOKUN"},
        "satirlar": [
            S("Gece duman kokusuyla uyandın. Kapıyı açmak üzeresin... Dur!",
              "[whispers] Gece duman kokusuyla uyandın. Kapıyı açmak üzeresin... [shouting] Dur!",
              f"dark bedroom at night, thin smoke under the bedroom door, {KARAKTER} in pajamas reaching for the door handle, orange glow at the door gap"),
            S("Kapının arkasında yangın olabilir. Kapıyı açınca içeri giren hava ateşi büyütür.",
              "Kapının arkasında yangın olabilir. Kapıyı açınca içeri giren hava ateşi büyütür.",
              "cutaway view of a house hallway with fire behind a closed bedroom door, glowing air flow arrows showing oxygen feeding the flames"),
            S("Önce elinin tersiyle kapıya, sonra kapı koluna dokun. Avucun sağlam kalsın.",
              "Önce elinin tersiyle kapıya, sonra kapı koluna dokun. Avucun sağlam kalsın.",
              f"close-up of {KARAKTER} touching a wooden door carefully with the back of the hand, then the metal handle, tense expression"),
            S("Kapı sıcaksa açma. Kapının altını ıslak havluyla kapat, pencereden yardım iste.",
              "[serious] Kapı sıcaksa açma. Kapının altını ıslak havluyla kapat, pencereden yardım iste.",
              f"{KARAKTER} pushing a wet towel into the gap under a door, then waving a light-colored cloth from an open window at night"),
            S("Kapı soğuksa yavaşça arala, omzunla arkasından tut.",
              "Kapı soğuksa yavaşça arala, omzunla arkasından tut.",
              f"{KARAKTER} bracing a door with the shoulder and opening it just a crack, peeking carefully into a dim hallway"),
            S("Duman varsa eğil, gerekirse emekle. Sıcak duman tavana çıkar, temiz hava yere yakındır.",
              "Duman varsa eğil, gerekirse emekle. Sıcak duman tavana çıkar, temiz hava yere yakındır.",
              f"{KARAKTER} crawling low on the floor of a hallway under a thick layer of gray smoke near the ceiling, exit sign glowing ahead"),
            S("Yangında hayatını kaybedenlerin çoğu alevden değil, dumandan etkilenir.",
              "[sad] Yangında hayatını kaybedenlerin çoğu alevden değil, dumandan etkilenir.",
              "a smoke detector on a ceiling with a red light blinking, gray smoke drifting toward it, dramatic close-up"),
            S("Evinde duman dedektörü var mı? Yorumlara yaz, olmayan arkadaşını etiketle.",
              "[warmly] Evinde duman dedektörü var mı? Yorumlara yaz, olmayan arkadaşını etiketle.",
              f"{KARAKTER} standing on a small ladder installing a white smoke detector on the ceiling of a cozy living room, thumbs up"),
        ],
        "instagram": {
            "aciklama": "Gece duman kokusuyla uyandın… Kapıyı hemen açma! 🔥🚪\n\n"
                        "Önce elinin tersiyle kapıya ve kapı koluna dokun. Sıcaksa açma: kapının altını ıslak havluyla kapat, pencereden yardım iste. "
                        "Soğuksa yavaşça arala. Duman varsa eğil, emekle: temiz hava yere yakındır 💨\n\n"
                        "Evinde duman dedektörü var mı? Yorumlara yaz! 👇\n"
                        "Ailene ve ev arkadaşına gönder. 🔁",
            "hashtagler": ["yangın", "hayattakalma", "güvenlik", "ilginçbilgiler", "neyapmalısın"],
            "yorum": "Kapıya elinin tersiyle dokunmayı daha önce duymuş muydun?",
        },
        "kaynaklar": ["İtfaiye ve AFAD yangın güvenliği önerileri (kapıyı yoklama, alçakta kalma, kapı altını kapatma)",
                      "ABD Ulusal Yangından Korunma Derneği (NFPA): yangın ölümlerinin çoğu dumandan"],
    },
    {
        "no": "04", "slug": "izdiham",
        "kapak": {"ust": "KALABALIK SIKIŞTI!", "ana": "KOLLARINI BÖYLE TUT", "serit": "İZDİHAMDA HAYATTA KAL"},
        "satirlar": [
            S("Konser çıkışı, kalabalık birden sıkıştı. İzdihamda insanlar çoğu zaman nefes alamadığı için ölür.",
              "[nervous] Konser çıkışı, kalabalık birden sıkıştı. İzdihamda insanlar çoğu zaman nefes alamadığı için ölür.",
              f"dense crowd of simple stylized people squeezed in a narrow street after a concert, {KARAKTER} in the middle looking worried, evening lights"),
            S("Göğsün sıkışınca ciğerlerin şişemez. O yüzden ilk iş göğsünü korumak.",
              "Göğsün sıkışınca ciğerlerin şişemez. [serious] O yüzden ilk iş göğsünü korumak.",
              "x-ray style 3D illustration of a person's chest squeezed between two bodies, lungs glowing blue and unable to expand"),
            S("Kollarını boksör gibi göğsünün önünde kilitle. Önünde nefes alacak bir boşluk kalır.",
              "Kollarını boksör gibi göğsünün önünde kilitle. Önünde nefes alacak bir boşluk kalır.",
              "close-up of a cartoon character's two forearms crossed tightly in front of his chest, mustard-yellow hoodie sleeves, clenched fists under the chin, a dense crowd blurred behind"),
            S("Kalabalığa karşı durmaya çalışma. Akışla birlikte, çapraz şekilde kenara doğru ilerle.",
              "Kalabalığa karşı durmaya çalışma. Akışla birlikte, çapraz şekilde kenara doğru ilerle.",
              f"top-down view of a crowd flowing like a river, a glowing diagonal path showing {KARAKTER} moving with the flow toward the edge"),
            S("Kalabalık dalga gibi itecek. Dalga gelince direnme, geçince bir iki adım yana kay.",
              "Kalabalık dalga gibi itecek. Dalga gelince direnme, geçince bir iki adım yana kay.",
              f"side view of a crowd surging like a wave, {KARAKTER} swaying with the wave, then stepping sideways"),
            S("Düşersen hemen yan yat, cenin gibi kıvrıl, başını kollarınla koru.",
              "[urgent] Düşersen hemen yan yat, cenin gibi kıvrıl, başını kollarınla koru.",
              "top-down view of a cartoon young man in a mustard-yellow hoodie lying on his side on cobblestones in fetal position, knees bent up to his chest, both hands covering the back of his head, shoes of a crowd around him"),
            S("Ve bağırarak enerjini harcama. Nefesini sakla, sakin kal.",
              "Ve bağırarak enerjini harcama. [calm] Nefesini sakla, sakin kal.",
              f"{KARAKTER} with eyes closed breathing calmly inside a crowd, a soft glowing aura of calm around them"),
            S("Hiç bir kalabalıkta sıkıştın mı? Yorumlara yaz.",
              "[curious] Hiç bir kalabalıkta sıkıştın mı? Yorumlara yaz.",
              f"{KARAKTER} standing safely at the edge of a crowd near a wide open plaza, relieved, night city lights"),
        ],
        "instagram": {
            "aciklama": "Kalabalık birden sıkıştı… İzdihamda tehlike çoğu zaman ezilmek değil, nefes alamamak 😮‍💨\n\n"
                        "Kollarını boksör gibi göğsünün önünde kilitle, kalabalığa karşı durma: akışla birlikte çapraz şekilde kenara ilerle. "
                        "Düşersen yan yat, cenin gibi kıvrıl, başını koru 🛡️\n\n"
                        "Hiç bir kalabalıkta sıkıştın mı? Yorumlara yaz! 👇\n"
                        "Konsere, maça giden arkadaşına gönder. 🔁",
            "hashtagler": ["hayattakalma", "konser", "kalabalık", "ilginçbilgiler", "neyapmalısın"],
            "yorum": "Konserlerde, maçlarda en sıkışık anı nerede yaşadın?",
        },
        "kaynaklar": ["Prof. G. Keith Still, kalabalık güvenliği uzmanı: göğüs koruma, çapraz ilerleme, düşünce yan yatma",
                      "İzdiham ölümlerinde başlıca neden: sıkışmaya bağlı boğulma (kompresif asfiksi)"],
    },
    {
        "no": "05", "slug": "ayi",
        "kapak": {"ust": "AYI KARŞINDA!", "ana": "SAKIN KOŞMA!", "serit": "ORMANDA HAYATTA KAL"},
        "satirlar": [
            S("Yürüyüştesin ve yirmi metre ilerde bir boz ayı belirdi. İçgüdün kaç diyor. Sakın!",
              "[whispers] Yürüyüştesin ve yirmi metre ilerde bir boz ayı belirdi. İçgüdün kaç diyor. [shouting] Sakın!",
              "a large brown bear standing on a forest path in the middle distance, a startled cartoon young man in a mustard-yellow hoodie with a backpack frozen in the foreground facing the bear, misty pine forest"),
            S("Boz ayı saatte elli kilometreye yakın hızla koşabilir. Kaçarsan seni av sanabilir.",
              "Boz ayı saatte elli kilometreye yakın hızla koşabilir. Kaçarsan seni av sanabilir.",
              "a brown bear running fast through a forest with motion blur, a glowing speedometer showing about 50 km/h"),
            S("Ağaca tırmanmak da kurtarmaz; ayılar iyi tırmanır.",
              "Ağaca tırmanmak da kurtarmaz; ayılar iyi tırmanır.",
              f"{KARAKTER} clinging halfway up a pine tree, a brown bear standing on its hind legs at the trunk looking up, comic tension"),
            S("Dur, sakin ve kalın bir sesle konuş. Ayıya insan olduğunu belli et.",
              "[calm] Dur, sakin ve kalın bir sesle konuş. Ayıya insan olduğunu belli et.",
              f"{KARAKTER} standing still with open hands, speaking calmly toward a curious brown bear at a distance, soft forest light"),
            S("Yüzün ayıya dönük, yavaşça yana doğru geri çekil. Ona sırtını dönme.",
              "Yüzün ayıya dönük, yavaşça yana doğru geri çekil. Ona sırtını dönme.",
              "a brown bear on a forest trail seen from behind in the foreground, facing a cartoon young man in a mustard-yellow hoodie who looks at the bear with open palms and slowly steps backward, pine forest"),
            S("Ayı yaklaşırsa kollarını aç, kendini büyük göster. Yanında ayı spreyi varsa tam zamanı.",
              "Ayı yaklaşırsa kollarını aç, kendini büyük göster. Yanında ayı spreyi varsa tam zamanı.",
              f"{KARAKTER} raising arms wide holding the backpack overhead to look bigger, a can of bear spray on the belt"),
            S("Boz ayı saldırırsa yüz üstü yat, ellerini enseye kenetle, çantan sırtını korusun.",
              "[urgent] Boz ayı saldırırsa yüz üstü yat, ellerini enseye kenetle, çantan sırtını korusun.",
              f"{KARAKTER} lying face down on the forest floor with hands locked behind the neck, backpack covering the back, bear sniffing nearby"),
            S("Türkiye'de boz ayılar özellikle Karadeniz ve Doğu Anadolu ormanlarında yaşar. Sen olsan ne yapardın?",
              "Türkiye'de boz ayılar özellikle Karadeniz ve Doğu Anadolu ormanlarında yaşar. [curious] Sen olsan ne yapardın?",
              "aerial view of lush green Black Sea mountain forests with mist, a brown bear walking peacefully on a ridge at sunrise"),
        ],
        "instagram": {
            "aciklama": "Ormanda karşına bir boz ayı çıktı… Sakın koşma! 🐻\n\n"
                        "Boz ayı saatte 50 km'ye yakın koşabilir, ağaca da tırmanır. Dur, sakin konuş, yüzün ona dönük yavaşça geri çekil, "
                        "yaklaşırsa kendini büyük göster. Saldırırsa yüz üstü yat, ellerini enseye kenetle 🎒\n\n"
                        "Sen olsan ne yapardın? Yorumlara yaz! 👇\n"
                        "Kampa, yaylaya giden arkadaşına gönder. 🔁",
            "hashtagler": ["hayattakalma", "doğa", "karadeniz", "ilginçbilgiler", "neyapmalısın"],
            "yorum": "Yaylada ayı gören var mı? Hikâyeni yaz 👇",
        },
        "kaynaklar": ["ABD Ulusal Park Servisi (NPS) ayı güvenliği rehberi: koşma, sakin konuş, boz ayı saldırısında yüz üstü yat",
                      "Türkiye boz ayı yayılışı: Karadeniz ve Doğu Anadolu ormanları (Doğa Koruma ve Milli Parklar)"],
    },
    {
        "no": "06", "slug": "oksijen-maskesi",
        "kapak": {"ust": "MASKELER DÜŞTÜ!", "ana": "NEDEN ÖNCE KENDİNE?", "serit": "30 SANİYEN OLABİLİR"},
        "satirlar": [
            S("Uçakta basınç düştü, maskeler önüne düştü. Yanında çocuğun var. Önce kime takarsın?",
              "[nervous] Uçakta basınç düştü, maskeler önüne düştü. Yanında çocuğun var. [curious] Önce kime takarsın?",
              f"airplane cabin with yellow oxygen masks dropped from the ceiling, {KARAKTER} sitting next to a small child, alarmed faces"),
            S("Anons hep aynı: önce kendinize. Bu bencillik değil, matematik.",
              "Anons hep aynı: önce kendinize. [serious] Bu bencillik değil, matematik.",
              "a flight attendant in a simple uniform demonstrating putting an oxygen mask on herself, soft cabin lighting"),
            S("On bir kilometre yükseklikte bilincin otuz saniye ile bir dakika arasında bulanabilir.",
              "On bir kilometre yükseklikte bilincin otuz saniye ile bir dakika arasında bulanabilir.",
              "airplane flying high above clouds with a glowing altitude marker of 11 km and a large stopwatch counting 30 to 60 seconds"),
            S("En tehlikelisi şu: bunu fark etmezsin. Kendini iyi hissedersin ama parmakların maskeyi takamaz.",
              "[whispers] En tehlikelisi şu: bunu fark etmezsin. Kendini iyi hissedersin ama parmakların maskeyi takamaz.",
              f"{KARAKTER} smiling dizzily with blurred vision effect, fingers fumbling with the yellow oxygen mask strap"),
            S("Önce çocuğa uğraşırsan ikiniz de bayılabilirsiniz. Önce sen takarsan, sonra ona rahatça yardım edersin.",
              "Önce çocuğa uğraşırsan ikiniz de bayılabilirsiniz. Önce sen takarsan, sonra ona rahatça yardım edersin.",
              f"{KARAKTER} wearing an oxygen mask, calmly placing a mask on a small child's face, both looking safe"),
            S("Torba şişmeyebilir; oksijen yine de gelir. Maskeyi çek, ağzını ve burnunu kapat, normal nefes al.",
              "Torba şişmeyebilir; oksijen yine de gelir. Maskeyi çek, ağzını ve burnunu kapat, normal nefes al.",
              "close-up of a yellow airplane oxygen mask with a flat uninflated bag, gentle glowing particles showing oxygen flowing"),
            S("Bu sırada pilotlar uçağı nefes alınabilecek bir yüksekliğe indirir.",
              "Bu sırada pilotlar uçağı nefes alınabilecek bir yüksekliğe indirir.",
              "airplane descending steeply but controlled through clouds toward a lower altitude, pilots in the cockpit wearing masks"),
            S("Bunu bilmeyen biri var mı? Uçağa binecek o arkadaşına gönder.",
              "[warmly] Bunu bilmeyen biri var mı? Uçağa binecek o arkadaşına gönder.",
              f"{KARAKTER} and the child relaxed in the cabin after landing, giving a thumbs up, window showing a sunny runway"),
        ],
        "instagram": {
            "aciklama": "Maskeler düştü, yanında çocuğun var… Önce kime takarsın? ✈️\n\n"
                        "Yaklaşık 11 km yükseklikte bilincin 30 saniye ile 1 dakika arasında bulanabilir, üstelik fark etmezsin bile. "
                        "Önce kendine takarsan çocuğuna rahatça yardım edersin. Torba şişmese de oksijen gelir 😮‍💨\n\n"
                        "Bunu biliyor muydun? Yorumlara yaz! 👇\n"
                        "Uçağa binecek arkadaşına gönder. 🔁",
            "hashtagler": ["uçak", "havacılık", "hayattakalma", "ilginçbilgiler", "neyapmalısın"],
            "yorum": "Uçakta anonsu hiç dikkatle dinliyor musun?",
        },
        "kaynaklar": ["FAA: Yararlı bilinç süresi (Time of Useful Consciousness), 35.000 ft için yaklaşık 30-60 saniye",
                      "Havayolu kabin güvenlik anonsları: önce kendi maskenizi takın; torba şişmeyebilir"],
    },
    {
        "no": "07", "slug": "ari-surusu",
        "kapak": {"ust": "ARI SÜRÜSÜ!", "ana": "SAKIN SUYA ATLAMA", "serit": "DÜZ KOŞ, YÜZÜNÜ KORU"},
        "satirlar": [
            S("Piknikteyken bir arı sürüsü üstüne geldi. Göl hemen yanında... Atlama!",
              "[nervous] Piknikteyken bir arı sürüsü üstüne geldi. Göl hemen yanında... [shouting] Atlama!",
              f"sunny picnic by a lake, a dark cloud-like swarm of cartoon bees flying toward {KARAKTER} who is about to jump into the water"),
            S("Arılar suyun üstünde bekler. Nefes almak için çıktığın an yine sokarlar.",
              "Arılar suyun üstünde bekler. Nefes almak için çıktığın an yine sokarlar.",
              "half underwater split view: a person's head underwater holding breath, a swarm of bees hovering just above the water surface"),
            S("Kollarını sallayıp arılarla savaşma. Bu onları daha da kızdırır.",
              "Kollarını sallayıp arılarla savaşma. Bu onları daha da kızdırır.",
              f"{KARAKTER} flailing arms wildly at a swarm of bees, the bees getting angrier with red glow, comic style"),
            S("Yapman gereken tek şey koşmak. Düz bir çizgide, olabildiğince hızlı.",
              "[urgent] Yapman gereken tek şey koşmak. Düz bir çizgide, olabildiğince hızlı.",
              f"{KARAKTER} sprinting in a straight line across a green meadow away from a swarm of bees, motion blur"),
            S("Koşarken tişörtünü başına çek. Arılar en çok yüze ve başa saldırır.",
              "Koşarken tişörtünü başına çek. Arılar en çok yüze ve başa saldırır.",
              f"{KARAKTER} running while pulling the hoodie up over the face and nose, bees bouncing off the fabric"),
            S("Bir arabaya ya da binaya girebilirsen girip kapıyı kapat.",
              "Bir arabaya ya da binaya girebilirsen girip kapıyı kapat.",
              f"{KARAKTER} jumping into a car and slamming the door, a few bees outside the closed window"),
            S("İğneleri tırnağınla ya da bir kartla kazıyarak çıkar. Nefes darlığı ya da yüzde şişlik olursa hemen 112'yi ara.",
              "İğneleri tırnağınla ya da bir kartla kazıyarak çıkar. [serious] Nefes darlığı ya da yüzde şişlik olursa hemen yüz on ikiyi ara.",
              f"close-up of {KARAKTER} scraping a bee stinger off the arm with a plastic card, a phone showing an emergency call screen nearby"),
            S("Arıdan korkar mısın? Yorumlara yaz.",
              "[curious] Arıdan korkar mısın? Yorumlara yaz.",
              f"{KARAKTER} safe inside the car laughing with relief, a single bee calmly visiting a flower outside the window"),
        ],
        "instagram": {
            "aciklama": "Bir arı sürüsü üstüne geliyor, göl hemen yanında… Sakın suya atlama! 🐝\n\n"
                        "Arılar suyun üstünde bekler. Kollarını sallama, düz bir çizgide koş, yüzünü ve başını koru, "
                        "bir arabaya ya da binaya gir. Nefes darlığı ya da yüzde şişlik olursa hemen 112 🚑\n\n"
                        "Arıdan korkar mısın? Yorumlara yaz! 👇\n"
                        "Pikniğe giden arkadaşına gönder. 🔁",
            "hashtagler": ["arı", "doğa", "hayattakalma", "ilginçbilgiler", "neyapmalısın"],
            "yorum": "Hiç arı sokması yaşadın mı? Nerede?",
        },
        "kaynaklar": ["Mayo Clinic ve ABD ulusal sağlık kaynakları: arı saldırısında koş, yüzünü koru, suya atlama, kapalı alana gir",
                      "İğneyi hızla çıkarmak önemlidir; alerjik belirtilerde acil yardım"],
    },
    {
        "no": "08", "slug": "ucak-kul-tablasi",
        "kapak": {"ust": "SİGARA YASAK AMA...", "ana": "TUVALETTE NEDEN KÜL TABLASI VAR?", "serit": "UÇAK SIRRI"},
        "satirlar": [
            S("Uçakta sigara on yıllardır yasak. Ama tuvalet kapısına bak: orada hâlâ bir kül tablası var. Neden?",
              "Uçakta sigara on yıllardır yasak. Ama tuvalet kapısına bak: orada hâlâ bir kül tablası var. [curious] Neden?",
              f"{KARAKTER} in a narrow airplane lavatory doorway, pointing with surprise at a small metal ashtray built into the door, a no-smoking sign nearby"),
            S("Çünkü kurallar, birinin yasağı çiğneyeceğini hesaba katar.",
              "[serious] Çünkü kurallar, birinin yasağı çiğneyeceğini hesaba katar.",
              "a stylized rulebook with a glowing airplane icon on the cover, floating in a dim aircraft cabin"),
            S("1973'te Paris'e inmek üzere olan bir yolcu uçağının tuvaletinde yangın çıktı.",
              "Bin dokuz yüz yetmiş üçte Paris'e inmek üzere olan bir yolcu uçağının tuvaletinde yangın çıktı.",
              "a 1970s style passenger jet approaching an airport near Paris at dusk, faint smoke coming from the rear of the cabin, respectful tone"),
            S("Soruşturmaya göre en olası sebep, çöp kutusuna atılmış yanan bir sigaraydı.",
              "Soruşturmaya göre en olası sebep, çöp kutusuna atılmış yanan bir sigaraydı.",
              "close-up of a small airplane lavatory trash bin with a glowing cigarette butt and wisps of smoke, dramatic shadows"),
            S("Kabin dumanla doldu ve 123 kişi hayatını kaybetti.",
              "[sad] Kabin dumanla doldu ve yüz yirmi üç kişi hayatını kaybetti.",
              "an empty airplane cabin filled with soft gray haze, a single beam of light, memorial mood, no people"),
            S("O günden sonra kural şu: tuvalette sigara yasak ama söndürecek güvenli bir yer yine de olacak.",
              "O günden sonra kural şu: tuvalette sigara yasak ama söndürecek güvenli bir yer yine de olacak.",
              "a modern airplane lavatory with a glowing no-smoking sign and a small metal ashtray on the door, clean bright light"),
            S("Yani o kül tablası bir izin değil, yangına karşı bir sigorta. Uçakta sigara içmek ise ağır cezası olan bir suç.",
              "Yani o kül tablası bir izin değil, yangına karşı bir sigorta. Uçakta sigara içmek ise ağır cezası olan bir suç.",
              f"{KARAKTER} nodding with understanding next to the lavatory door, a smoke detector on the ceiling with a small light"),
            S("Bunu biliyor muydun? Yorumlara yaz, uçak meraklısı arkadaşına gönder.",
              "[warmly] Bunu biliyor muydun? Yorumlara yaz, uçak meraklısı arkadaşına gönder.",
              f"{KARAKTER} looking out of an airplane window at a sunset above the clouds, peaceful smile"),
        ],
        "instagram": {
            "aciklama": "Uçakta sigara on yıllardır yasak… Peki tuvalet kapısında neden hâlâ kül tablası var? ✈️🚭\n\n"
                        "1973'te Paris'e inmek üzere olan bir uçağın tuvaletinde yangın çıktı; soruşturmaya göre en olası sebep çöp kutusuna atılan "
                        "bir sigaraydı. Kural o günden beri yasağı çiğneyen biri olursa diye söndürecek güvenli bir yer ister. "
                        "Yani kül tablası izin değil, sigorta 🧯\n\n"
                        "Bunu biliyor muydun? Yorumlara yaz! 👇\n"
                        "Uçak meraklısı arkadaşına gönder. 🔁",
            "hashtagler": ["uçak", "havacılık", "ilginçbilgiler", "bunubiliyormuydun", "merak"],
            "yorum": "Uçakta en çok merak ettiğin şey ne? Bir sonraki videoyu o yapalım.",
        },
        "kaynaklar": ["ABD havacılık yönetmeliği 14 CFR 25.853: lavabo kapısında kül tablası zorunluluğu",
                      "Varig 820 kazası, 11 Temmuz 1973, Paris yakınları: tuvalette çıkan yangın, 123 kişi hayatını kaybetti"],
    },
    {
        "no": "09", "slug": "japon-makinist",
        "kapak": {"ust": "NEDEN BOŞLUĞU", "ana": "PARMAKLA GÖSTERİP BAĞIRIYOR?", "serit": "JAPON TREN SIRRI"},
        "satirlar": [
            S("Japonya'da bir tren makinisti sinyali parmağıyla gösterip yüksek sesle bağırıyor. Delirmedi.",
              "Japonya'da bir tren makinisti sinyali parmağıyla gösterip yüksek sesle bağırıyor. [laughs] Delirmedi.",
              "a Japanese train driver in a neat uniform and white gloves pointing firmly at a green signal light from the cab, speaking out loud"),
            S("Bunun adı şisa kanko: göster ve söyle.",
              "Bunun adı şisa kanko: göster ve söyle.",
              "a Tokyo train platform at dusk with a modern commuter train, a station worker pointing along the platform edge, soft neon lights"),
            S("Beyin tekrar eden işlerde otomatik pilota geçer. Bakarsın ama görmezsin.",
              "Beyin tekrar eden işlerde otomatik pilota geçer. [whispers] Bakarsın ama görmezsin.",
              "stylized glowing brain with a small autopilot switch turned on, floating in front of a blurry train track"),
            S("Parmakla göstermek gözü, yüksek sesle söylemek ağzı ve kulağı işe katar. Dikkat uyanık kalır.",
              "Parmakla göstermek gözü, yüksek sesle söylemek ağzı ve kulağı işe katar. Dikkat uyanık kalır.",
              "a glowing brain with three bright paths lighting up from the eye, the mouth and the ear, connected to a pointing hand"),
            S("Japon demiryolu araştırmasında bu yöntemle hataların yaklaşık yüzde 85 azaldığı ölçüldü.",
              "Japon demiryolu araştırmasında bu yöntemle hataların yaklaşık yüzde seksen beş azaldığı ölçüldü.",
              "a simple glowing bar chart in front of a bullet train, one tall red bar shrinking to a small green bar, clean infographic style without text"),
            S("Tokyo'da peron görevlileri her kalkıştan önce kapıları ve boşluğu böyle kontrol eder.",
              "Tokyo'da peron görevlileri her kalkıştan önce kapıları ve boşluğu böyle kontrol eder.",
              "a station attendant on a Tokyo platform pointing down the length of a train with closed doors, other passengers waiting calmly"),
            S("Sen de evden çıkarken dene: ocağı göster, 'Kapalı!' de. Bir daha 'kapattım mı?' diye dönmezsin.",
              "Sen de evden çıkarken dene: ocağı göster, kapalı de. [laughs] Bir daha kapattım mı diye dönmezsin.",
              f"{KARAKTER} in a cozy kitchen pointing firmly at a turned-off stove knob while saying something out loud, keys in the other hand"),
            S("Bir hafta dene ve yorumlara yaz.",
              "[warmly] Bir hafta dene ve yorumlara yaz.",
              f"{KARAKTER} walking out of the apartment door with a confident smile, pointing back at the locked door"),
        ],
        "instagram": {
            "aciklama": "Japon makinistler neden boşluğu parmakla gösterip bağırıyor? 🇯🇵🚄\n\n"
                        "Adı şisa kanko: göster ve söyle. Beyin tekrar eden işlerde otomatik pilota geçer; parmakla göstermek ve sesli söylemek "
                        "dikkati uyandırır. Japon demiryolu araştırmasında hataların yaklaşık yüzde 85 azaldığı ölçüldü 👉\n\n"
                        "Evden çıkarken ocağı gösterip \"Kapalı!\" de. Bir hafta dene, yorumlara yaz! 👇\n"
                        "\"Kapattım mı?\" diye hep geri dönen arkadaşına gönder. 🔁",
            "hashtagler": ["japonya", "ilginçbilgiler", "bunubiliyormuydun", "psikoloji", "merak"],
            "yorum": "Sen de evden çıkınca \"ocağı kapattım mı?\" diye geri dönenlerden misin?",
        },
        "kaynaklar": ["Shisa kanko (göster ve söyle), Japon demiryolları güvenlik yöntemi",
                      "Japonya Demiryolu Teknik Araştırma Enstitüsü (RTRI), 1994: hatalarda yaklaşık %85 azalma"],
    },
    {
        "no": "10", "slug": "yagmur-kokusu",
        "kapak": {"ust": "YAĞMUR KOKUSU", "ana": "ASLINDA BİR BAKTERİ!", "serit": "BURNUN BİR HARİKA"},
        "satirlar": [
            S("Yağmurdan sonra toprağın o güzel kokusu... Aslında suyun kokusu değil.",
              "[warmly] Yağmurdan sonra toprağın o güzel kokusu... [curious] Aslında suyun kokusu değil.",
              f"{KARAKTER} standing in a garden after rain, eyes closed, breathing in deeply, wet soil and green plants, warm light"),
            S("Bu kokunun adı petrikor. Adını 1964'te iki Avustralyalı bilim insanı koydu.",
              "Bu kokunun adı petrikor. Adını bin dokuz yüz altmış dörtte iki Avustralyalı bilim insanı koydu.",
              "two scientists in a 1960s laboratory examining a jar of dry soil, warm retro lighting, Australian landscape through the window"),
            S("Kokunun asıl kaynağı, toprakta yaşayan bakterilerin ürettiği jeosmin adlı bir madde.",
              "Kokunun asıl kaynağı, toprakta yaşayan bakterilerin ürettiği jeosmin adlı bir madde.",
              "macro view inside soil with cute glowing rod-shaped bacteria releasing tiny sparkling molecules, earthy colors"),
            S("Yağmur damlası kuru toprağa çarpınca küçük kabarcıklar oluşur. Kabarcıklar patlayıp kokuyu havaya fırlatır.",
              "Yağmur damlası kuru toprağa çarpınca küçük kabarcıklar oluşur. Kabarcıklar patlayıp kokuyu havaya fırlatır.",
              "extreme slow-motion macro of a raindrop hitting dry soil, tiny bubbles rising and bursting, sparkling aerosol particles flying up"),
            S("İnsan burnu jeosmine inanılmaz hassas: havada trilyonda birkaç parçacık olsa bile fark eder.",
              "İnsan burnu jeosmine inanılmaz hassas: havada trilyonda birkaç parçacık olsa bile fark eder.",
              f"close-up of {KARAKTER}'s nose with glowing scent particles flowing in, a few sparkles among millions of air molecules"),
            S("Bazı bilim insanlarına göre atalarımız bu kokuyla suyu bulmuş olabilir.",
              "Bazı bilim insanlarına göre atalarımız bu kokuyla suyu bulmuş olabilir.",
              "early humans walking across a dry savanna toward distant rain clouds, golden hour, hopeful mood"),
            S("Pancarın toprak gibi kokmasının sebebi de aynı madde: jeosmin.",
              "[laughs] Pancarın toprak gibi kokmasının sebebi de aynı madde: jeosmin.",
              f"{KARAKTER} in a kitchen sniffing a fresh red beet with a surprised funny face, beets on a wooden board"),
            S("Sen bu kokuyu sever misin? Yorumlara yaz.",
              "[curious] Sen bu kokuyu sever misin? Yorumlara yaz.",
              f"{KARAKTER} sitting by an open window watching gentle rain fall on a garden, cup of tea, cozy mood"),
        ],
        "instagram": {
            "aciklama": "Yağmurdan sonra toprağın o güzel kokusu… Aslında suyun değil, bakterilerin kokusu! 🌧️🌱\n\n"
                        "Adı petrikor. Asıl kaynağı topraktaki bakterilerin ürettiği jeosmin. Damla toprağa çarpınca kabarcıklar patlar, "
                        "koku havaya karışır. Burnumuz jeosmini trilyonda birkaç parçacıkta bile fark eder 👃 Pancarın toprak kokusu da aynı maddeden!\n\n"
                        "Sen bu kokuyu sever misin? Yorumlara yaz! 👇\n"
                        "Yağmur kokusuna bayılan o arkadaşına gönder. 🔁",
            "hashtagler": ["yağmur", "bilim", "ilginçbilgiler", "bunubiliyormuydun", "doğa"],
            "yorum": "Yağmur kokusunu en çok nerede sevdin: köyde mi, şehirde mi?",
        },
        "kaynaklar": ["Bear ve Thomas, Nature, 1964: 'petrichor' adı",
                      "MIT (Joung ve Buie), Nature Communications, 2015: yağmur damlasının topraktan aerosol fırlatması",
                      "Jeosmin: Streptomyces bakterileri; insan burnu trilyonda birkaç kısım düzeyinde algılar"],
    },
]


def hashtag_satiri(h):
    # Kendi hesap adını etiket olarak başa eklemek istersen buraya yaz (Ebru #ebruanlatiyor kullanıyor).
    return " ".join("#" + x for x in h)


def yaz():
    out = os.path.join(KOK, "videolar")
    os.makedirs(out, exist_ok=True)
    for v in VIDEOLAR:
        klasor = os.path.join(out, f"{v['no']}_{v['slug']}")
        os.makedirs(os.path.join(klasor, "gorseller"), exist_ok=True)
        paket = dict(v)
        paket["tarz"] = TARZ
        paket["sahneler"] = [
            {"no": i + 1, "dosya": f"gorseller/{i + 1:02d}.png", "komut": f"{s['gorsel']}. {TARZ}"}
            for i, s in enumerate(v["satirlar"])
        ]
        with open(os.path.join(klasor, "paket.json"), "w", encoding="utf-8") as f:
            json.dump(paket, f, ensure_ascii=False, indent=2)

        ses_metni = "\n\n".join(s["ses"] for s in v["satirlar"])
        duz_metin = "\n".join(re.sub(r"\[[a-z ]+\]\s*", "", s["ses"]) for s in v["satirlar"])
        kelime = len(duz_metin.split())
        ig = v["instagram"]
        md = [
            f"# {v['no']} · {v['kapak']['ust']} {v['kapak']['ana']}",
            "",
            f"Kapak: **{v['kapak']['ust']}** / **{v['kapak']['ana']}** / şerit: {v['kapak']['serit']}",
            f"Tahmini süre: {kelime} kelime, yaklaşık {round(kelime / 2.5)} saniye",
            "",
            "## 1. ElevenLabs'e yapıştır (Eleven v3, kendi sesin)",
            "Köşeli parantezli duygu etiketleri okunmaz, sadece tonu ayarlar. Eleven v3 dışındaki bir model kullanıyorsan "
            "aşağıdaki etiketsiz metni yapıştır. Sesi tek bir MP3 olarak indir: `ses.mp3` adıyla bu klasöre koy.",
            "",
            "```text",
            ses_metni,
            "```",
            "",
            "Etiketsiz metin:",
            "",
            "```text",
            duz_metin,
            "```",
            "",
            "## 2. Sahne görselleri (9:16)",
            "Her komutla bir görsel üret ve `gorseller/` klasörüne numarasıyla kaydet (01.png, 02.png …). "
            "Komutlar İngilizce, çünkü görsel üreticiler İngilizce komutla daha iyi sonuç veriyor.",
            "",
        ]
        for i, s in enumerate(v["satirlar"]):
            md += [f"**{i + 1:02d}.png**: _{s['ekran']}_", "", "```text", f"{s['gorsel']}. {TARZ}", "```", ""]
        md += [
            "## 3. Instagram",
            "",
            "Açıklama:",
            "",
            "```text",
            ig["aciklama"] + "\n\n" + hashtag_satiri(ig["hashtagler"]),
            "```",
            "",
            f"Sabitlenecek ilk yorum: {ig['yorum']}",
            "",
            "## Kaynaklar",
            "",
        ] + [f"- {k}" for k in v["kaynaklar"]] + [""]
        with open(os.path.join(klasor, "URETIM.md"), "w", encoding="utf-8") as f:
            f.write("\n".join(md))
    print(f"{len(VIDEOLAR)} paket yazıldı: {out}")


if __name__ == "__main__":
    yaz()
