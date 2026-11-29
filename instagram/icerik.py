"""10 Reels'in bütün içeriği. Çalıştırınca videolar/NN_konu/ klasörlerini, paket.json ve URETIM.md'yi yazar.

    python3 instagram/icerik.py

Tür: @ebruanlatiyor'un en çok izlenen iki kalıbı (5 M+): "…olursa ne yapmalısın?" (ters köşe bir hayat taktiği)
ve "…olsa ne olur?" (fizik merakı). Konular onun hiç işlemediği konular.

Her satır: S(ses, sahne, isaret=None)
  ses    : okunacak cümle (altyazı da bu)
  sahne  : görsel komutu (İngilizce, görsel modeli için). Karakter = KARAKTER
  isaret : "x" (yanlış), "ok" (doğru), "!" (dikkat) -> ekranda büyük işaret çıkar
"""

import json
import os

KOK = os.path.dirname(os.path.abspath(__file__))

# Her videoda aynı yüzsüz 3B karakter: kanalın maskotu.
KARAKTER = "a fully clothed cartoon man with a smooth faceless round white head, wearing an orange hoodie, dark blue jeans and sneakers"


def S(ses, sahne, isaret=None):
    return {"ses": ses, "sahne": sahne, "isaret": isaret}


K = KARAKTER
VIDEOLAR = [
    dict(no="01", slug="tren-geliyor",
         kapak=dict(ust="ARABAN RAYDA KALDI!", ana=["TRENE DOĞRU", "KOŞ!"], serit="SADECE BİRKAÇ SANİYEN VAR"),
         satirlar=[
             S("Araban hemzemin geçitte stop etti. Ve tren geliyor!",
               "a small red car stalled on a railroad level crossing at dusk, bright headlight of a big train approaching on the rails, tense wide angle"),
             S("İlk iş: motoru zorlamayı bırak ve hemen arabadan in.",
               f"{K} jumping out of the open door of a small red car standing on railroad tracks, urgent action pose"),
             S("Ama sakın trenin gittiği yöne koşma!",
               f"{K} running along the railroad tracks directly in front of a huge approaching train, low angle", "x"),
             S("Tren arabaya çarpınca, araba ve parçalar trenin gittiği yöne savrulur.",
               "a big train smashing into a small red car on a railroad crossing, car parts and debris flying forward, dramatic action"),
             S("Sen trenin geldiği yöne doğru, raylardan çapraz uzaklaş.",
               f"{K} running diagonally away from the railroad tracks across grass, a train in the background, dynamic action pose, side view", "ok"),
             S("Güvendeysen 112'yi ara ve geçidin yerini söyle.",
               f"{K} standing safely far from railroad tracks talking on a smartphone, calm, evening light"),
             S("Bunu bilmeyen bir arkadaşına gönder. Bir gün hayatını kurtarabilir.",
               "a red and white railroad crossing barrier lowered at sunset, a train passing in the background, warm light"),
         ],
         aciklama="Araban rayda stop etti ve tren geliyor 🚆 İçgüdün ileri kaç diyor ama tam tersi! "
                  "Çarpmada araba ve parçalar trenin gittiği yöne savrulur. Trenin geldiği yöne doğru, raylardan çapraz uzaklaş ✅",
         etiketler=["tren", "hemzeminGeçit", "hayattaKalma", "bilgi"],
         kaynak=["Operation Lifesaver (ABD demiryolu güvenliği): 'Get out, get away… run toward the train at a 45-degree angle'"]),

    dict(no="02", slug="geri-akinti",
         kapak=dict(ust="AKINTI SENİ ÇEKİYOR!", ana=["SAKIN KIYIYA", "YÜZME!"], serit="ÇOĞU KİŞİ TAM TERSİNİ YAPIYOR"),
         satirlar=[
             S("Denizdesin ve bir anda kıyıdan uzaklaştığını fark ettin. Bu bir geri akıntı.",
               f"{K} swimming in turquoise sea being pulled away from a sandy beach, strong water current lines, worried"),
             S("Geri akıntı saniyede iki metreyi aşabilir. Olimpik bir yüzücüden bile hızlı.",
               "aerial top view of a sandy beach with a dark narrow rip current channel cutting through the white waves"),
             S("Kıyıya doğru yüzersen akıntıyla savaşırsın ve dakikalar içinde yorulursun.",
               f"{K} exhausted swimming hard toward the beach but not moving, splashing water", "x"),
             S("Akıntılar genelde dardır. Kıyıya paralel, yana doğru yüz.",
               f"aerial top view of {K} swimming parallel to the beach out of a dark rip current channel", "ok"),
             S("Akıntıdan çıkınca çapraz şekilde kıyıya dön.",
               f"{K} swimming diagonally toward a sunny beach, calm water"),
             S("Yoruldun mu? Sırtüstü yat, suyun üstünde kal ve el sallayıp yardım iste.",
               f"{K} floating on the back in the sea waving one arm for help, lifeguard tower in the distance"),
             S("Yaz gelmeden bunu denize giden arkadaşına gönder.",
               f"{K} standing on a sunny beach giving a thumbs up"),
         ],
         aciklama="Denizde birden kıyıdan uzaklaşıyorsan bu bir geri akıntı 🌊 Kıyıya doğru yüzme, yorulursun! "
                  "Kıyıya paralel yüz, akıntıdan çıkınca çapraz dön. Yorulursan sırtüstü yat ve el salla ✋",
         etiketler=["deniz", "akıntı", "hayattaKalma", "yaz"],
         kaynak=["NOAA, National Weather Service: Rip Current Safety (hız 8 ft/s'ye kadar, kıyıya paralel yüz)"]),

    dict(no="03", slug="bataklik-kumu",
         kapak=dict(ust="BATAKLIK KUMUNA BATTIN!", ana=["SAKIN", "ÇIRPINMA!"], serit="BİLİM AÇIKLIYOR"),
         satirlar=[
             S("Yürürken bir anda ayakların kuma gömülmeye başladı. Bu bataklık kumu!",
               f"{K} sinking knee-deep into wet quicksand near a river, surprised pose"),
             S("İyi haber: filmlerdeki gibi tamamen yutulmazsın. Vücudun kumdan hafif, en fazla beline kadar batarsın.",
               f"{K} stuck waist-deep in a pool of quicksand, calm, swamp background"),
             S("Kötü haber: ayağını hızla çekmeye çalışırsan, kum seni bir arabayı kaldıracak kadar güçlü tutar.",
               f"{K} pulling one leg very hard out of quicksand, straining, dramatic angle", "x"),
             S("Çırpınmak kumun suyunu dışarı iter ve seni daha da sıkıştırır.",
               "wet sand and mud splashing up from a quicksand pool in a swamp, chaotic motion, dramatic light", "x"),
             S("Yapman gereken: bacaklarını yavaşça oynat ki aralara su girsin.",
               "close-up of legs in dark blue jeans slowly wiggling inside wet quicksand, water seeping around them", "ok"),
             S("Sonra sırtüstü yaslan, ağırlığını yay ve yavaşça sağlam zemine doğru kay.",
               f"{K} lying back on the surface of quicksand reaching for a tree root on solid ground", "ok"),
             S("Bunu biliyor muydun? Yorumlara yaz.",
               f"{K} sitting on solid ground next to a quicksand pool, relieved"),
         ],
         aciklama="Bataklık kumu seni filmlerdeki gibi yutamaz: vücudun kumdan hafif, en fazla beline kadar batarsın 🏜️ "
                  "Ama ayağını zorla çekmek bir araba kaldırmak kadar güç ister! Yavaşça bacaklarını oynat, sırtüstü yaslan, kay ✅",
         etiketler=["bilim", "bataklıkKumu", "hayattaKalma", "ilginçBilgiler"],
         kaynak=["Khaldoun, Kessler ve ark., 'Liquefaction of quicksand under stress', Nature 437 (2005): insan tamamen batmaz, "
                 "ayağı 1 cm/sn çekmek ~10⁶ N (orta boy bir arabayı kaldırmak kadar) kuvvet ister"]),

    dict(no="04", slug="pilot-bayildi",
         kapak=dict(ust="PİLOT BAYILDI!", ana=["UÇAĞI SEN", "İNDİREBİLİR MİSİN?"], serit="GERÇEKTEN OLDU"),
         satirlar=[
             S("Küçük bir uçaktasın ve pilot bir anda bayıldı. Uçağı kullanabilecek tek kişi sensin.",
               f"{K} sitting in the cockpit of a small propeller airplane, shocked, the pilot slumped unconscious in the next seat"),
             S("Önce panik yapma. Uçak bir süre kendi kendine düz uçabilir.",
               "a small white propeller airplane flying straight above fluffy clouds, golden sunlight"),
             S("Kumandadaki konuşma düğmesine bas ve üç kez Mayday de.",
               "close-up of a gloved hand pressing the push-to-talk button on an airplane control yoke, aviation headset"),
             S("Kanalı değiştirmeyi biliyorsan acil durum frekansı yüz yirmi bir virgül beş.",
               "close-up of a glowing aircraft radio panel with green digital display, cockpit at dusk"),
             S("Bir hava trafik kontrolörü seni adım adım yönlendirir.",
               "air traffic control tower at an airport at sunset, radar screens glowing inside"),
             S("2022'de Florida'da hiç uçuş bilmeyen bir yolcu, kontrolörün sesiyle uçağı piste indirdi.",
               "a small white propeller airplane landing safely on an airport runway, wheels touching down, sunset", "ok"),
             S("Sence sen indirebilir miydin? Yorumlara yaz.",
               f"{K} wearing an aviation headset in a cockpit giving a thumbs up"),
         ],
         aciklama="Pilot bayılırsa ✈️ Konuşma düğmesine bas, Mayday de. Kanal bilmiyorsan acil frekans 121.5! "
                  "2022'de Florida'da uçuş bilmeyen bir yolcu, kontrolörün yönlendirmesiyle uçağı indirdi 🛬",
         etiketler=["uçak", "pilot", "havacılık", "gerçekOlay"],
         kaynak=["121.5 MHz: uluslararası havacılık acil durum frekansı (ICAO)",
                 "10 Mayıs 2022, Cessna 208, Palm Beach Uluslararası Havalimanı: yolcu Darren Harrison, kontrolör Robert Morgan'ın yönlendirmesiyle indi (CNN, NBC)"]),

    dict(no="05", slug="cig",
         kapak=dict(ust="ÇIĞ GELİYOR!", ana=["YÜZER GİBİ", "ÇIRPIN!"], serit="İLK 15 DAKİKA HAYATİ"),
         satirlar=[
             S("Kayak yaparken arkandan bir gürültü geldi. Çığ!",
               f"{K} skiing on a snowy mountain slope, a huge white avalanche cloud rushing down behind"),
             S("Önce kaçmayı dene: aşağı değil, çığın kenarına doğru, yana kay.",
               f"{K} skiing sideways across the slope away from the avalanche path, dynamic", "ok"),
             S("Çığ seni yakaladıysa yüzer gibi kollarını çırp, yüzeyde kalmaya çalış.",
               f"{K} tumbling inside rushing snow making swimming motions with the arms"),
             S("Kar durmak üzereyken bir elini yüzünün önüne koy. Nefes alacağın bir boşluk açarsın.",
               "close-up of a faceless cartoon head in a ski helmet under snow with one hand cupped in front of the face, small air pocket, blue light", "ok"),
             S("Diğer kolunu yukarı doğru it. Kurtarıcılar seni görebilir.",
               "a single gloved arm sticking straight up out of fresh snow on a mountain slope"),
             S("Gömülenler ilk on beş dakikada bulunursa çoğu kurtulur. Bu yüzden kayağa asla yalnız gitme.",
               "rescuers with long probes searching an avalanche field, mountains, sunny"),
             S("Kayak sezonu geliyor; bunu gidecek arkadaşına gönder.",
               f"{K} riding a ski lift over snowy mountains, waving"),
         ],
         aciklama="Çığ geliyorsa aşağı değil yana kaç ❄️ Yakalandıysan yüzer gibi çırpın, kar dururken elini yüzünün önüne koy, "
                  "diğer kolunu yukarı it. İlk 15 dakika hayati!",
         etiketler=["kayak", "çığ", "kış", "hayattaKalma"],
         kaynak=["Brugger ve ark., 'Field data on avalanche victims' (Resuscitation 2001): ilk 15 dakikada çıkarılanların ~%90'ı hayatta",
                 "Avalanche Canada / Colorado Avalanche Information Center: hava cebi, kol yukarı, yüzme hareketi"]),

    dict(no="06", slug="karda-mahsur",
         kapak=dict(ust="KARDA MAHSUR KALDIN!", ana=["EGZOZU", "KONTROL ET!"], serit="SESSİZ TEHLİKE"),
         satirlar=[
             S("Kar fırtınasında yolda mahsur kaldın. Araban gömülüyor, dışarısı eksi on beş.",
               "a car buried in deep snow on a mountain road at night during a blizzard, headlights glowing"),
             S("Isınmak için motoru çalıştırdın. Ama arkada çok tehlikeli bir şey var.",
               "rear view of a car with its exhaust pipe completely buried in snow, night blizzard, ominous"),
             S("Egzoz karla tıkanırsa karbonmonoksit arabanın içine dolar. Kokusu yok, rengi yok.",
               f"inside a snowy car, {K} sleepy in the driver seat, faint grey haze filling the car", "!"),
             S("İlk iş: dışarı çık ve egzozun etrafındaki karı temizle.",
               f"{K} kneeling behind a car in a blizzard clearing snow away from the exhaust pipe with hands", "ok"),
             S("Motoru saatte sadece on dakika çalıştır ve camı birazcık arala.",
               "car window opened a small crack with snowflakes drifting in, cozy dim interior light"),
             S("Arabadan uzaklaşma. Fırtınada seni bulmalarını araba kolaylaştırır.",
               "a yellow snowplow truck with bright headlights driving along a snowy mountain road, snowflakes falling, dusk"),
             S("Kışın yola çıkan birine bunu mutlaka gönder.",
               f"{K} standing next to a snowy car giving a thumbs up"),
         ],
         aciklama="Karda mahsur kaldıysan motoru çalıştırmadan önce egzozu kontrol et 🚗❄️ Tıkalı egzoz, kokusuz karbonmonoksiti içeri doldurur. "
                  "Saatte 10 dakika çalıştır, camı arala, arabadan ayrılma.",
         etiketler=["kış", "kar", "karbonmonoksit", "araba"],
         kaynak=["CDC, 'Winter Weather: Stay Safe in Your Car' ve NWS kış güvenliği: egzozu temizle, motoru saatte ~10 dk çalıştır, camı arala, araçta kal"]),

    dict(no="07", slug="dunya-dursa",
         kapak=dict(ust="DÜNYA BİR SANİYELİĞİNE", ana=["DÖNMEYİ", "BIRAKSA?"], serit="HERKES UÇARDI"),
         satirlar=[
             S("Dünya kendi etrafında dönüyor ve biz bunu hiç hissetmiyoruz.",
               "planet earth glowing in space spinning, sun rim light, stars, epic"),
             S("Ama ekvatorda saatte bin altı yüz kilometreden hızlı gidiyoruz. Bir yolcu uçağından hızlı.",
               f"{K} standing on top of a giant globe at the equator, motion speed lines, a jet airliner flying behind"),
             S("Dünya bir anda dursaydı, biz durmazdık.",
               f"{K} flying off the ground sideways through the air, motion blur, city street", "!"),
             S("Ekvatordaki her şey; insanlar, arabalar, binalar doğuya doğru fırlardı.",
               "a city where cars, trees and houses are flying sideways through the air, chaos, dramatic"),
             S("Hava da durmazdı. Ses hızından hızlı rüzgârlar her şeyi süpürürdü.",
               "gigantic storm wind sweeping across the ocean, huge waves, dark clouds, extreme"),
             S("İyi haber: Dünya'nın bir anda durması fiziksel olarak mümkün değil.",
               "planet earth calm and peaceful in space, blue and green, soft light", "ok"),
             S("Sence bu hızı neden hissetmiyoruz? Yorumlara yaz.",
               f"{K} lying on grass at night looking up at the stars"),
         ],
         aciklama="Dünya bir anda dursa ne olur? 🌍 Ekvatorda saatte ~1.670 km hızla gidiyoruz, bir yolcu uçağından hızlı! "
                  "Dünya dursa biz durmazdık 😳 Neden bu hızı hissetmiyoruz? Yorumlara yaz 👇",
         etiketler=["bilim", "uzay", "dünya", "neOlurdu"],
         kaynak=["NASA: Dünya ekvatorda ~1.670 km/sa döner; ses hızı deniz seviyesinde ~1.235 km/sa",
                 "NASA Ask an Astrophysicist: 'What would happen if the Earth stopped spinning?'"]),

    dict(no="08", slug="herkes-ziplasa",
         kapak=dict(ust="8 MİLYAR İNSAN", ana=["AYNI ANDA", "ZIPLASA?"], serit="SONUÇ ŞAŞIRTIYOR"),
         satirlar=[
             S("Dünyadaki herkes aynı yere toplanıp aynı anda zıplasa ne olur?",
               "a gigantic crowd of thousands of fully clothed cartoon people in colorful hoodies jumping at the same time on a wide plain, aerial view"),
             S("Sekiz milyar insan yaklaşık beş yüz milyon ton eder.",
               "a giant balance scale with a huge pile of tiny fully clothed cartoon people on one side"),
             S("Çok gibi geliyor ama Dünya bundan on trilyon kat daha ağır.",
               "planet earth enormous in space next to a tiny speck of people, scale comparison"),
             S("Hep birlikte zıplasak Dünya bir atomun genişliği kadar bile kıpırdamazdı.",
               "planet earth in space completely still, tiny glowing atom icon beside it", "!"),
             S("Asıl sorun zıplamak değil, sonrası: sekiz milyar kişi aynı anda evine dönmeye çalışırdı.",
               "a gigantic traffic jam of cars and buses on highways stretching to the horizon, chaos"),
             S("Yollar, yiyecek, su... Zıplamak zararsızdı ama dönüş tam bir felaket olurdu.",
               "empty supermarket shelves and crowded streets, chaotic city, dramatic light", "x"),
             S("Sen bu zıplamaya katılır mıydın? Yorumlara yaz.",
               f"{K} jumping happily in the air, bright blue sky"),
         ],
         aciklama="8 milyar insan aynı anda zıplasa? 🌍 Dünya bizden 10 trilyon kattan ağır, bir atom kadar bile kıpırdamaz. "
                  "Asıl felaket sonrası: herkes aynı anda eve dönmeye çalışır 😅",
         etiketler=["bilim", "neOlurdu", "dünya", "ilginçBilgiler"],
         kaynak=["Randall Munroe, 'What If?' — Everybody Jump (xkcd)",
                 "Dünya'nın kütlesi ~5,97×10²⁴ kg (NASA); 8 milyar × ~62 kg ≈ 5×10¹¹ kg"]),

    dict(no="09", slug="kopekbaligi",
         kapak=dict(ust="KÖPEKBALIĞI SALDIRDI!", ana=["BURNUNA DEĞİL", "GÖZÜNE VUR!"], serit="UZMANLAR ANLATIYOR"),
         satirlar=[
             S("Denizde bir köpekbalığı sana doğru geliyor.",
               f"underwater view of a big shark swimming toward {K} snorkeling, blue ocean, tense"),
             S("Ona dön ve sakın sırtını dönme. Köpekbalıkları genelde arkadan ya da alttan yaklaşır.",
               f"underwater, {K} facing a shark calmly, keeping eye contact"),
             S("Çılgınca çırpınma; bu seni yaralı bir av gibi gösterir.",
               f"{K} splashing wildly at the sea surface, water spray everywhere", "x"),
             S("Saldırırsa elindeki her şeyle karşılık ver.",
               f"underwater, {K} pushing a shark away with a snorkel and swim fin, action"),
             S("Burun yerine gözlere ve solungaçlara vur. En hassas yerleri buralar.",
               "close-up of a shark's eye and gill slits underwater, dramatic lighting", "ok"),
             S("Köpekbalıkları çoğu zaman insanı başka bir av sanır ve direnç görünce vazgeçer.",
               "a shark swimming away into the deep blue ocean, sun rays from above"),
             S("Denizde en çok neden korkarsın? Yorumlara yaz.",
               f"{K} sitting on a sunny beach looking at the sea"),
         ],
         aciklama="Köpekbalığı saldırırsa 🦈 Sırtını dönme, çılgınca çırpınma. Karşılık ver: burun yerine göz ve solungaçlara! "
                  "Çoğu zaman direnç görünce vazgeçer.",
         etiketler=["köpekbalığı", "deniz", "hayattaKalma", "okyanus"],
         kaynak=["Florida Museum of Natural History, International Shark Attack File: 'hit the eyes and gills, the most sensitive areas'"]),

    dict(no="10", slug="can-yelegi",
         kapak=dict(ust="UÇAK SUYA İNİYOR!", ana=["CAN YELEĞİNİ", "İÇERİDE ŞİŞİRME!"], serit="HAYAT KURTARAN KURAL"),
         satirlar=[
             S("Uçak denize iniş yapacak. Herkes can yeleğini giydi.",
               "airplane cabin full of fully clothed cartoon passengers wearing yellow life vests, tense, warning lights"),
             S("Ve birçok kişi yeleği hemen şişiriyor. Bu ölümcül bir hata olabilir.",
               f"{K} pulling the red inflation tab of a yellow life vest inside an airplane cabin", "x"),
             S("Kabine su dolarsa şişmiş yelek seni tavana doğru iter. Kapıya dalıp yüzemezsin.",
               "flooded airplane cabin interior half under water, yellow life vest floating against the ceiling, dramatic"),
             S("1996'da denize inen bir uçakta, yeleğini içeride şişiren yolcular bu yüzden dışarı çıkamadı.",
               "a passenger jet broken in shallow turquoise sea water near a beach, aftermath, somber"),
             S("Kural basit: yeleği giy, ama ancak uçaktan çıkınca şişir.",
               f"{K} standing at an open airplane emergency exit door above water pulling the red tab of a yellow life vest", "ok"),
             S("Uçuş görevlileri bunu her uçuşta bu yüzden tekrar ediyor.",
               "a flight attendant in uniform demonstrating a yellow life vest in an airplane aisle"),
             S("Uçağa binecek o arkadaşına gönder.",
               "a passenger jet taking off into a sunset sky"),
         ],
         aciklama="Uçak suya inecekse can yeleğini giy ama içeride şişirme! ✈️🌊 Kabine su dolarsa şişmiş yelek seni tavana iter, "
                  "kapıya yüzemezsin. Ancak uçaktan çıkınca şişir ✅",
         etiketler=["uçak", "canYeleği", "uçuşGüvenliği", "bilgi"],
         kaynak=["Ethiopian Airlines 961, 23 Kasım 1996, Komorlar: yeleğini kabinde şişiren yolcular su dolunca sıkıştı (Aviation Safety Network)",
                 "Uçak emniyet kartları: 'Inflate only after leaving the aircraft'"]),
]

GENEL_ETIKET = ["ilginçbilgiler", "bunubiliyormuydun", "hayattakalma", "keşfet", "reels"]


def hashtag_satiri(v):
    return " ".join("#" + e.lower().replace(" ", "") for e in v["etiketler"] + GENEL_ETIKET)


def yaz():
    for v in VIDEOLAR:
        klasor = os.path.join(KOK, "videolar", f"{v['no']}_{v['slug']}")
        os.makedirs(os.path.join(klasor, "gorseller"), exist_ok=True)
        json.dump(v, open(os.path.join(klasor, "paket.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        k = v["kapak"]
        metin = "\n\n".join(s["ses"] for s in v["satirlar"])
        md = [f"# {v['no']} · {k['ust']} {' '.join(k['ana'])}", "",
              "## 1. Ses metni (ElevenLabs'e ya da kendi kaydına)", "", "```", metin, "```", "",
              "Paragraflar arasındaki boş satırları silme. Tek MP3: `ses.mp3`.", "",
              "## 2. Sahne görselleri (9:16)", ""]
        for i, s in enumerate(v["satirlar"], 1):
            md.append(f"{i:02d}. {s['sahne'].replace('{K}', KARAKTER)}")
        md += ["", "## 3. Instagram açıklaması", "", v["aciklama"], "",
               "Sen olsan ne yapardın? Yorumlara yaz 👇", "", hashtag_satiri(v), "",
               "## Kaynaklar", ""] + [f"- {x}" for x in v["kaynak"]]
        open(os.path.join(klasor, "URETIM.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print(f"{len(VIDEOLAR)} video yazıldı.")


if __name__ == "__main__":
    yaz()
