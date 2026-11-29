"""Reels montajı: paket.json + ses.mp3 + gorseller/NN.png -> 1080x1920 MP4 ve kapak.

    python3 instagram/montaj.py instagram/videolar/01_buzlu-gol      # tek video
    python3 instagram/montaj.py --hepsi                               # 10 video

Klasörde ses.mp3 yoksa sessiz bir ÖNİZLEME çıkar (süre metinden tahmin edilir).
Bir görsel yoksa yerine renkli bir yer tutucu konur. Böylece eksikler tamamlanınca
aynı komut son videoyu üretir.

Zamanlama: ElevenLabs paragraflar arasında kısa bir sessizlik bırakır. Montaj sesteki
sessizlikleri bulur ve her cümlenin başladığı yeri bunlara oturtur; bulamazsa kelime
sayısına göre böler. Cümle içindeki kelimeler harf sayısına göre dağıtılır.
"""

import json
import math
import os
import re
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

KOK = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
SARI, BEYAZ, SIYAH, KIRMIZI = (255, 214, 10), (255, 255, 255), (0, 0, 0), (225, 29, 42)


def font(ad, boy, kalinlik=None):
    f = ImageFont.truetype(os.path.join(KOK, "fonts", ad), boy)
    if kalinlik:
        try:
            f.set_variation_by_axes([kalinlik])
        except Exception:
            pass
    return f


BASLIK = lambda b: font("Anton-Regular.ttf", b)
YAZI = lambda b: font("Montserrat.ttf", b, 800)


def etiketsiz(t):
    return re.sub(r"\s+", " ", re.sub(r"\[[a-z ]+\]", "", t)).strip()


# ---------------- ses ve zamanlama ----------------
def sure(yol):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", yol],
                         capture_output=True, text=True).stdout.strip()
    return float(out)


def sessizlikler(yol):
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", yol, "-af", "silencedetect=noise=-35dB:d=0.25", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    bas = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    son = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    # Yeni satır konuşmanın başladığı anda (sessizliğin sonunda) başlar.
    return [(b - 0.06, b - a) for a, b in zip(bas, son)]


def satir_zamanlari(satirlar, toplam, sess):
    """Her satır için (başlangıç, bitiş)."""
    agirlik = [len(etiketsiz(s["ses"]).split()) + 1.5 for s in satirlar]
    top = sum(agirlik)
    tahmin, t = [], 0.0
    for a in agirlik[:-1]:
        t += a / top * toplam
        tahmin.append(t)
    sinirlar = []
    kullanilan = set()
    for hedef in tahmin:
        aday = [(abs(orta - hedef), orta, i) for i, (orta, uz) in enumerate(sess)
                if i not in kullanilan and abs(orta - hedef) < toplam * 0.12 and (not sinirlar or orta > sinirlar[-1] + 0.6)]
        if aday:
            _, orta, i = min(aday)
            kullanilan.add(i)
            sinirlar.append(orta)
        else:
            sinirlar.append(max(hedef, (sinirlar[-1] + 0.6) if sinirlar else hedef))
    noktalar = [0.0] + sinirlar + [toplam]
    return list(zip(noktalar[:-1], noktalar[1:]))


def kelime_zamanlari(metin, bas, bit):
    kelimeler = metin.split()
    uz = [len(k) + 2 for k in kelimeler]
    top = sum(uz)
    pay = min(0.25, (bit - bas) * 0.08)  # satır sonundaki duraklama
    aralik = (bit - bas - pay)
    t, out = bas, []
    for k, u in zip(kelimeler, uz):
        d = u / top * aralik
        out.append((k, t, t + d))
        t += d
    return out


def hizala(klasor, satirlar, ses):
    """ElevenLabs forced alignment: kelime zamanları. hizalama.json'a saklanır.
    Anahtar ortamın ağ sırlarından gelir; yoksa None döner (sessizlik yöntemine düşülür)."""
    yol = os.path.join(klasor, "hizalama.json")
    if os.path.exists(yol) and os.path.getmtime(yol) >= os.path.getmtime(ses):
        return json.load(open(yol, encoding="utf-8"))
    metin = "\n".join(etiketsiz(s["ses"]) for s in satirlar)
    r = subprocess.run(["curl", "-sS", "-f", "-X", "POST", "https://api.elevenlabs.io/v1/forced-alignment",
                        "-H", "xi-api-key: proxy-injected", "-F", f"file=@{ses}", "--form-string", f"text={metin}"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print("  hizalama alınamadı, sessizliklere göre bölünecek:", r.stderr.strip()[:120])
        return None
    veri = json.loads(r.stdout)
    json.dump(veri, open(yol, "w", encoding="utf-8"), ensure_ascii=False)
    return veri


def hizadan_zamanlar(satirlar, hiza, toplam):
    """Her satır için (başlangıç, bitiş) ve okunan kelimelerin zamanları."""
    kelimeler = [w for w in hiza["words"] if w["text"].strip()]
    satir_kel, i = [], 0
    for s in satirlar:
        n = len(etiketsiz(s["ses"]).split())
        satir_kel.append(kelimeler[i:i + n])
        i += n
    zamanlar = []
    for k, kel in enumerate(satir_kel):
        bas = 0.0 if k == 0 else (satir_kel[k - 1][-1]["end"] + kel[0]["start"]) / 2 if kel and satir_kel[k - 1] else zamanlar[-1][1]
        zamanlar.append([bas, None])
    for k in range(len(zamanlar)):
        zamanlar[k][1] = zamanlar[k + 1][0] if k + 1 < len(zamanlar) else toplam
    return [tuple(z) for z in zamanlar], satir_kel


# ---------------- çizim yardımcıları ----------------
def konturlu(draw, xy, metin, f, dolgu, kontur, kalinlik, anchor="la"):
    draw.text(xy, metin, font=f, fill=dolgu, stroke_width=kalinlik, stroke_fill=kontur, anchor=anchor)


def sigdir(metin, fn, en, ilk, en_kucuk):
    b = ilk
    while b > en_kucuk:
        f = fn(b)
        if f.getlength(metin) <= en:
            return f
        b -= 4
    return fn(en_kucuk)


def satirlara_bol(metin, f, en):
    kel, satirlar, cur = metin.split(), [], ""
    for k in kel:
        aday = (cur + " " + k).strip()
        if f.getlength(aday) <= en or not cur:
            cur = aday
        else:
            satirlar.append(cur)
            cur = k
    if cur:
        satirlar.append(cur)
    return satirlar


def baslik_katmani(kapak):
    """Üstte duran başlık bloğu (RGBA)."""
    kat = Image.new("RGBA", (W, 640), (0, 0, 0, 0))
    d = ImageDraw.Draw(kat)
    y = 70
    ust = kapak["ust"].upper()
    f1 = sigdir(ust, BASLIK, W - 140, 104, 60)
    konturlu(d, (W // 2, y), ust, f1, BEYAZ, SIYAH, 9, "ma")
    y += f1.size + 26
    ana_satirlar = satirlara_bol(kapak["ana"].upper(), BASLIK(132), W - 120)
    for s in ana_satirlar[:3]:
        f2 = sigdir(s, BASLIK, W - 120, 132, 70)
        konturlu(d, (W // 2, y), s, f2, SARI, SIYAH, 10, "ma")
        y += f2.size + 18
    serit = kapak["serit"].upper()
    f3 = YAZI(40)
    tw = f3.getlength(serit)
    x0, y0 = (W - tw) / 2 - 34, y + 30
    d.rounded_rectangle([x0, y0, x0 + tw + 68, y0 + 74], radius=37, fill=KIRMIZI, outline=BEYAZ, width=4)
    d.text((W / 2, y0 + 37), serit, font=f3, fill=BEYAZ, anchor="mm")
    # alttan yumuşak gölge, başlık her görselde okunsun
    golge = Image.new("RGBA", (W, 640), (0, 0, 0, 0))
    gd = ImageDraw.Draw(golge)
    for i in range(640):
        gd.line([(0, i), (W, i)], fill=(0, 0, 0, int(120 * (1 - i / 640) ** 1.4)))
    return Image.alpha_composite(golge, kat)


def yer_tutucu(no, metin):
    renkler = [((24, 54, 96), (12, 20, 40)), ((70, 32, 90), (20, 10, 35)), ((15, 80, 70), (6, 25, 25)),
               ((110, 45, 20), (35, 15, 8)), ((40, 40, 40), (10, 10, 10))]
    a, b = renkler[no % len(renkler)]
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for yy in range(H):
        k = yy / H
        d.line([(0, yy), (W, yy)], fill=tuple(int(a[i] * (1 - k) + b[i] * k) for i in range(3)))
    f = YAZI(46)
    d.text((W / 2, H * 0.47), f"GÖRSEL {no:02d} EKSİK", font=YAZI(60), fill=(255, 255, 255), anchor="mm")
    satirlar = satirlara_bol(metin, f, W - 200)[:4]
    for i, s in enumerate(satirlar):
        d.text((W / 2, H * 0.53 + i * 58), s, font=f, fill=(200, 210, 230), anchor="mm")
    return img


UST_BOSLUK = 380  # başlığın altında kalması için görsel bu kadar aşağıdan başlar


def yerlesim(img):
    """Görseli başlığın altına yerleştirir: üstte görselin bulanık, koyulaştırılmış hali,
    görsel UST_BOSLUK kadar aşağıda, üst kenarı yumuşak geçişli. Hareket payı için %12 büyük."""
    GW, GH = int(W * 1.12), int(H * 1.12)
    ust = int(UST_BOSLUK * 1.12)
    on = img.resize((GW, int(img.height * GW / img.width)), Image.LANCZOS)
    arka = img.resize((GW, GH), Image.LANCZOS).filter(ImageFilter.GaussianBlur(40))
    arka = Image.eval(arka, lambda v: int(v * 0.55))
    maske = Image.new("L", on.size, 255)
    md = ImageDraw.Draw(maske)
    for yy in range(220):
        md.line([(0, yy), (on.width, yy)], fill=int(255 * yy / 220))
    arka.paste(on, (0, ust), maske)
    return arka


def arka_plan(klasor, no, metin):
    for uz in ("png", "jpg", "jpeg", "webp"):
        p = os.path.join(klasor, "gorseller", f"{no:02d}.{uz}")
        if os.path.exists(p):
            img = Image.open(p).convert("RGB")
            return yerlesim(img), True
    img = yer_tutucu(no, metin)
    return img.resize((int(W * 1.12), int(H * 1.12))), False


def ken_burns(img, ilerleme, yon):
    """Görselde yavaş yakınlaşma ve hafif kayma."""
    z = 1.0 + 0.10 * ilerleme if yon % 2 == 0 else 1.10 - 0.10 * ilerleme
    cw, ch = img.width / z / (img.width / W) * (img.width / W), None
    cw = W * (img.width / (W * 1.12)) / z * 1.0
    ch = cw * H / W
    dx = (img.width - cw) * (0.5 + (0.12 * (ilerleme - 0.5) if yon % 3 == 0 else -0.12 * (ilerleme - 0.5)))
    dy = (img.height - ch) * 0.5
    kutu = (dx, dy, dx + cw, dy + ch)
    return img.resize((W, H), Image.BILINEAR, box=kutu)


def vus_sesi(gecisler, toplam, yol, sr=44100):
    """Sahne geçişlerine kısa, yumuşak bir 'vuş' (filtrelenmiş gürültü süpürmesi)."""
    import numpy as np
    iz = np.zeros(int((toplam + 1) * sr), dtype=np.float32)
    rng = np.random.default_rng(7)
    n = int(0.45 * sr)
    zarf = np.sin(np.linspace(0, np.pi, n)) ** 2
    for t in gecisler:
        g = rng.standard_normal(n).astype(np.float32)
        # basit alçak geçiren: kayan ortalama, pencere giderek daralır (yükselen ton)
        cikti = np.empty(n, dtype=np.float32)
        acc = 0.0
        for k in range(n):
            a = 0.02 + 0.25 * k / n
            acc += a * (g[k] - acc)
            cikti[k] = acc
        bas = int(max(0, t - 0.25) * sr)
        parca = cikti * zarf * 0.35
        iz[bas:bas + n] += parca[: len(iz) - bas]
    iz = np.clip(iz, -1, 1)
    stereo = np.repeat((iz * 32767).astype(np.int16)[:, None], 2, axis=1)
    import wave
    with wave.open(yol, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(stereo.tobytes())


def vinyet():
    kat = Image.new("L", (W // 4, H // 4), 0)
    d = ImageDraw.Draw(kat)
    d.ellipse([-W // 8, -H // 10, W // 4 + W // 8, H // 4 + H // 10], fill=255)
    kat = kat.filter(ImageFilter.GaussianBlur(40)).resize((W, H))
    siyah = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    alfa = kat.point(lambda v: int((255 - v) * 0.45))
    siyah.putalpha(alfa)
    return siyah


def altyazi_karesi(kelimeler, simdi):
    """Konuşulan bölümü 2 satırlık parçalar halinde, söylenen kelime sarı."""
    f = YAZI(66)
    # parçalar: en fazla ~22 karakter x 2 satır
    parcalar, cur = [], []
    for k in kelimeler:
        deneme = " ".join(x[0] for x in cur + [k])
        if cur and (f.getlength(deneme) > (W - 160) * 1.7 or len(cur) >= 7):
            parcalar.append(cur)
            cur = [k]
        else:
            cur.append(k)
    if cur:
        parcalar.append(cur)
    aktif = None
    for p in parcalar:
        if p[0][1] <= simdi < p[-1][2] + 0.001:
            aktif = p
    if aktif is None:
        aktif = next((p for p in parcalar if p[0][1] > simdi), parcalar[-1])
    kat = Image.new("RGBA", (W, 420), (0, 0, 0, 0))
    d = ImageDraw.Draw(kat)
    satirlar, cur = [], []
    for k in aktif:
        deneme = " ".join(x[0] for x in cur + [k])
        if cur and f.getlength(deneme) > W - 160:
            satirlar.append(cur)
            cur = [k]
        else:
            cur.append(k)
    if cur:
        satirlar.append(cur)
    y = 210 - len(satirlar) * 44
    for s in satirlar:
        genis = f.getlength(" ".join(x[0] for x in s))
        x = (W - genis) / 2
        for kel, b, e in s:
            renk = SARI if b <= simdi < e else BEYAZ
            d.text((x, y), kel, font=f, fill=renk, stroke_width=8, stroke_fill=SIYAH)
            x += f.getlength(kel + " ")
        y += 88
    return kat


# ---------------- ana akış ----------------
def montaj(klasor, cikti_dizin):
    paket = json.load(open(os.path.join(klasor, "paket.json"), encoding="utf-8"))
    satirlar = paket["satirlar"]
    ses = os.path.join(klasor, "ses.mp3")
    onizleme = not os.path.exists(ses)
    okunan = None
    if onizleme:
        kel = sum(len(etiketsiz(s["ses"]).split()) for s in satirlar)
        toplam = kel / 2.5 + 0.4 * len(satirlar)
        zamanlar = satir_zamanlari(satirlar, toplam, [])
    else:
        toplam = sure(ses)
        hiza = hizala(klasor, satirlar, ses)
        okunan = None
        if hiza:
            zamanlar, okunan = hizadan_zamanlar(satirlar, hiza, toplam)
        else:
            zamanlar = satir_zamanlari(satirlar, toplam, sessizlikler(ses))
    toplam += 0.6  # son kare biraz kalsın

    baslik = baslik_katmani(paket["kapak"])
    sahneler, eksik = [], []
    for i, s in enumerate(satirlar):
        img, var = arka_plan(klasor, i + 1, s["ekran"])
        if not var:
            eksik.append(f"{i + 1:02d}")
        ekran_kel = s["ekran"].split()
        if not onizleme and okunan and len(okunan[i]) == len(ekran_kel):
            # Ekrandaki kelimeler okunanlarla birebir: her kelime tam okunduğu anda sararır.
            kel = [(e, o["start"], o["end"]) for e, o in zip(ekran_kel, okunan[i])]
        elif not onizleme and okunan and okunan[i]:
            kel = kelime_zamanlari(s["ekran"], okunan[i][0]["start"], okunan[i][-1]["end"] + 0.25)
        else:
            kel = kelime_zamanlari(s["ekran"], *zamanlar[i])
        sahneler.append((img, kel))

    os.makedirs(cikti_dizin, exist_ok=True)
    ad = f"{paket['no']}_{paket['slug']}" + ("_onizleme" if onizleme else "")
    hedef = os.path.join(cikti_dizin, ad + ".mp4")
    ses_girdi = ["-f", "lavfi", "-t", f"{toplam:.2f}", "-i", "anullsrc=r=44100:cl=stereo"] if onizleme else ["-i", ses]
    vus = os.path.join(cikti_dizin, ad + "_vus.wav")
    vus_sesi([a for a, b in zamanlar[1:]], toplam, vus)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", *ses_girdi, "-i", vus,
                           "-filter_complex", "[1:a]aformat=channel_layouts=stereo,apad[s];[s][2:a]amix=inputs=2:duration=first:normalize=0[a]",
                           "-map", "0:v", "-map", "[a]",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", hedef],
                          stdin=subprocess.PIPE)
    golge = vinyet()
    kare_sayisi = int(toplam * FPS)
    for n in range(kare_sayisi):
        t = n / FPS
        i = next((k for k, (a, b) in enumerate(zamanlar) if a <= t < b), len(zamanlar) - 1)
        a, b = zamanlar[i]
        ilerleme = min(1.0, max(0.0, (t - a) / max(0.1, b - a)))
        img, kel = sahneler[i]
        kare = ken_burns(img, ilerleme, i)
        vurus = max(0.0, 1 - (t - a) / 0.35) if i > 0 else 0.0
        if vurus > 0:
            z = 1 + 0.06 * vurus * vurus
            ox, oy = (W - W / z) / 2, (H - H / z) / 2
            kare = kare.resize((W, H), Image.BILINEAR, box=(ox, oy, W - ox, H - oy))
        kare = kare.convert("RGBA")
        kare.alpha_composite(golge)
        # sahne geçişinde kısa beyaz parlama yerine yumuşak geçiş: önceki sahneden 0.2 sn karışım
        if i > 0 and t - a < 0.2:
            onceki = ken_burns(sahneler[i - 1][0], 1.0, i - 1).convert("RGBA")
            kare = Image.blend(onceki, kare, (t - a) / 0.2)
        kare.alpha_composite(baslik, (0, 0))
        kare.alpha_composite(altyazi_karesi(kel, t), (0, int(H * 0.66)))
        ff.stdin.write(kare.convert("RGB").tobytes())
        if n == 0:
            kare.convert("RGB").save(os.path.join(cikti_dizin, ad + "_kapak.jpg"), quality=92)
    ff.stdin.close()
    ff.wait()
    os.remove(vus)
    return hedef, toplam, eksik, onizleme


def main():
    args = sys.argv[1:]
    cikti = os.path.join(KOK, "cikti")
    if args == ["--hepsi"]:
        klasorler = sorted(os.path.join(KOK, "videolar", d) for d in os.listdir(os.path.join(KOK, "videolar")))
    else:
        klasorler = args
    for k in klasorler:
        hedef, toplam, eksik, onizleme = montaj(k, cikti)
        durum = "ÖNİZLEME (ses.mp3 yok)" if onizleme else "SON VİDEO"
        print(f"{os.path.basename(hedef)}: {toplam:.1f} sn, {durum}" + (f", eksik görseller: {', '.join(eksik)}" if eksik else ""))


if __name__ == "__main__":
    main()
