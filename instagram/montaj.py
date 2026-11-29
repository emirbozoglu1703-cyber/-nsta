"""Reels montajı: paket.json + ses.mp3 + gorseller/NN.jpg -> 1080x1920 MP4 ve kapak.

    python3 instagram/montaj.py instagram/videolar/01_tren-geliyor
    python3 instagram/montaj.py --hepsi

Stil (@ebruanlatiyor tarzı): görsel tam ekran; üstte gölgeli büyük başlık (beyaz üst satır, sarı ana satırlar);
ortada 2-3 kelimelik kalın altyazı, okunan kelime sarı; sahne başında büyük ✓ / ✗ / ! işareti;
kesmelerde parlama ve vuş sesi, arkada hafif gerilim müziği, altta ilerleme çubuğu.

Kelime zamanları ElevenLabs hizalama servisinden gelir (kota harcamaz); alınamazsa sesteki duraklamalardan bölünür.
ses.mp3 yoksa sessiz ÖNİZLEME çıkar.
"""

import json
import math
import os
import re
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

KOK = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
SARI, BEYAZ, SIYAH, KIRMIZI, YESIL = (255, 212, 0), (255, 255, 255), (0, 0, 0), (230, 30, 45), (40, 200, 90)


def font(ad, boy, stil=None):
    f = ImageFont.truetype(os.path.join(KOK, "fonts", ad), boy)
    if stil:
        f.set_variation_by_name(stil)
    return f


BASLIK = lambda b: font("Oswald.ttf", b, "Bold")
ALTYAZI = lambda b: font("Poppins-Black.ttf", b)
SERIT = lambda b: font("Poppins-ExtraBold.ttf", b)


def buyuk(t):
    return t.replace("i", "İ").replace("ı", "I").upper()


# ---------------- ses ve zamanlama ----------------
def sure(yol):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", yol],
                                capture_output=True, text=True).stdout.strip())


def hizala(klasor, satirlar, ses):
    yol = os.path.join(klasor, "hizalama.json")
    if os.path.exists(yol) and os.path.getmtime(yol) >= os.path.getmtime(ses):
        return json.load(open(yol, encoding="utf-8"))
    metin = "\n".join(s["ses"] for s in satirlar)
    r = subprocess.run(["curl", "-sS", "-f", "-X", "POST", "https://api.elevenlabs.io/v1/forced-alignment",
                        "-H", "xi-api-key: proxy-injected", "-F", f"file=@{ses}", "--form-string", f"text={metin}"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print("  hizalama alınamadı, duraklamalara göre bölünecek:", r.stderr.strip()[:120])
        return None
    veri = json.loads(r.stdout)
    json.dump(veri, open(yol, "w", encoding="utf-8"), ensure_ascii=False)
    return veri


def tahmini_kelimeler(satirlar, toplam):
    """Hizalama yoksa: kelimeleri harf sayısına göre, cümle aralarına kısa boşluk bırakarak dağıt."""
    agir = [[len(k) + 2 for k in s["ses"].split()] for s in satirlar]
    bosluk = 0.35
    birim = (toplam - bosluk * len(satirlar)) / sum(sum(a) for a in agir)
    t, out = 0.0, []
    for s, a in zip(satirlar, agir):
        kel = []
        for k, u in zip(s["ses"].split(), a):
            kel.append({"text": k, "start": t, "end": t + u * birim})
            t += u * birim
        out.append(kel)
        t += bosluk
    return out


def satir_kelimeleri(satirlar, hiza):
    kelimeler = [w for w in hiza["words"] if w["text"].strip()]
    out, i = [], 0
    for s in satirlar:
        n = len(s["ses"].split())
        out.append(kelimeler[i:i + n])
        i += n
    return out


# ---------------- çizim ----------------
def golgeli_yazi(kat, xy, metin, f, renk, kontur=8, golge=10, anchor="ma"):
    """Kalın siyah kontur + yumuşak düşen gölge."""
    g = Image.new("RGBA", kat.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).text((xy[0] + golge * 0.4, xy[1] + golge), metin, font=f, fill=(0, 0, 0, 200),
                           stroke_width=kontur + 4, stroke_fill=(0, 0, 0, 200), anchor=anchor)
    kat.alpha_composite(g.filter(ImageFilter.GaussianBlur(golge * 0.8)))
    ImageDraw.Draw(kat).text(xy, metin, font=f, fill=renk, stroke_width=kontur, stroke_fill=SIYAH, anchor=anchor)


def sigdir(metin, yap, en, ilk, alt):
    b = ilk
    while b > alt and yap(b).getlength(metin) > en:
        b -= 4
    return yap(b)


def ust_karartma():
    kat = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    a = np.zeros((H, 1), dtype=np.float32)
    a[:700, 0] = np.linspace(0.78, 0, 700) ** 1.3
    a[H - 520:, 0] = np.linspace(0, 0.55, 520) ** 1.5
    alfa = Image.fromarray((np.repeat(a, W, axis=1) * 255).astype(np.uint8))
    kat.putalpha(alfa)
    return kat


def baslik_katmani(kapak, serit=True):
    kat = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    y = 92
    f = sigdir(kapak["ust"], BASLIK, W - 140, 76, 44)
    golgeli_yazi(kat, (W // 2, y), kapak["ust"], f, BEYAZ, kontur=6, golge=8)
    y += int(f.size * 1.32)
    for satir in kapak["ana"]:
        f = sigdir(satir, BASLIK, W - 100, 156, 80)
        golgeli_yazi(kat, (W // 2, y), satir, f, SARI, kontur=9, golge=12)
        y += int(f.size * 1.16)
    if serit:
        f = sigdir(kapak["serit"], SERIT, W - 220, 52, 34)
        en = f.getlength(kapak["serit"]) + 80
        x0, y0 = (W - en) / 2, y + 26
        d = ImageDraw.Draw(kat)
        d.rounded_rectangle([x0, y0, x0 + en, y0 + 92], radius=46, fill=KIRMIZI, outline=BEYAZ, width=5)
        d.text((W / 2, y0 + 47), kapak["serit"], font=f, fill=BEYAZ, anchor="mm")
    return kat


def isaret_katmani(tur, olcek):
    """Büyük yuvarlak ✓ (yeşil), ✗ (kırmızı) ya da ! (sarı üçgen); olcek 0..1.2 açılış animasyonu için."""
    r = int(150 * olcek)
    if r <= 4:
        return None
    s = r * 2 + 40
    kat = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(kat)
    c = s / 2
    golge = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(golge).ellipse([c - r, c - r + 10, c + r, c + r + 10], fill=(0, 0, 0, 150))
    kat.alpha_composite(golge.filter(ImageFilter.GaussianBlur(10)))
    lw = max(6, int(r * 0.2))
    if tur == "!":
        uc = [(c, c - r), (c + r * 1.05, c + r * 0.85), (c - r * 1.05, c + r * 0.85)]
        d.polygon(uc, fill=SARI, outline=SIYAH, width=max(4, lw // 2))
        d.line([(c, c - r * 0.45), (c, c + r * 0.3)], fill=SIYAH, width=lw)
        d.ellipse([c - lw * 0.6, c + r * 0.48, c + lw * 0.6, c + r * 0.48 + lw * 1.2], fill=SIYAH)
        return kat
    d.ellipse([c - r, c - r, c + r, c + r], fill=YESIL if tur == "ok" else KIRMIZI, outline=BEYAZ, width=max(5, lw // 2))
    if tur == "ok":
        d.line([(c - r * 0.48, c + r * 0.02), (c - r * 0.12, c + r * 0.38), (c + r * 0.52, c - r * 0.36)],
               fill=BEYAZ, width=lw, joint="curve")
    else:
        k = r * 0.42
        d.line([(c - k, c - k), (c + k, c + k)], fill=BEYAZ, width=lw)
        d.line([(c - k, c + k), (c + k, c - k)], fill=BEYAZ, width=lw)
    return kat


def altyazi_parcalari(kelimeler, f):
    """Okunan kelimeleri 1-3 kelimelik, ekrana tek satırda sığan parçalara böl."""
    parcalar, cur = [], []
    for k in kelimeler:
        deneme = " ".join(buyuk(x["text"]) for x in cur + [k])
        if cur and (len(cur) >= 3 or f.getlength(deneme) > W - 140 or cur[-1]["text"][-1] in ".,!?:;"):
            parcalar.append(cur)
            cur = [k]
        else:
            cur.append(k)
    if cur:
        parcalar.append(cur)
    return parcalar


def altyazi_karesi(parcalar, simdi, f):
    aktif = None
    for i, p in enumerate(parcalar):
        son = parcalar[i + 1][0]["start"] if i + 1 < len(parcalar) else p[-1]["end"] + 0.4
        if p[0]["start"] - 0.05 <= simdi < min(son, p[-1]["end"] + 0.6):
            aktif = p
    if not aktif:
        return None
    kat = Image.new("RGBA", (W, 260), (0, 0, 0, 0))
    metin = [buyuk(x["text"]) for x in aktif]
    bosluk = f.getlength(" ")
    genis = sum(f.getlength(m) for m in metin) + bosluk * (len(metin) - 1)
    x = (W - genis) / 2
    gol = Image.new("RGBA", kat.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(gol)
    xx = x
    for m in metin:
        gd.text((xx + 4, 138), m, font=f, fill=(0, 0, 0, 210), stroke_width=14, stroke_fill=(0, 0, 0, 210), anchor="ls")
        xx += f.getlength(m) + bosluk
    kat.alpha_composite(gol.filter(ImageFilter.GaussianBlur(7)))
    d = ImageDraw.Draw(kat)
    for k, m in zip(aktif, metin):
        okunuyor = k["start"] - 0.03 <= simdi
        renk = SARI if okunuyor and simdi < k["end"] + 0.08 else BEYAZ
        d.text((x, 130), m, font=f, fill=renk, stroke_width=10, stroke_fill=SIYAH, anchor="ls")
        x += f.getlength(m) + bosluk
    # parça ilk geldiğinde küçük bir zıplama
    yas = simdi - aktif[0]["start"]
    if 0 <= yas < 0.12:
        z = 0.86 + 0.14 * yas / 0.12
        kat = kat.resize((int(W * z), int(260 * z)), Image.BILINEAR)
    return kat


# ---------------- görüntü hareketi ----------------
def gorsel(klasor, no):
    for uz in ("jpg", "png"):
        p = os.path.join(klasor, "gorseller", f"{no:02d}.{uz}")
        if os.path.exists(p):
            img = Image.open(p).convert("RGB")
            img = img.resize((int(W * 1.18), int(W * 1.18 * img.height / img.width)), Image.LANCZOS)
            if img.height < H * 1.18:
                img = img.resize((int(img.width * H * 1.18 / img.height), int(H * 1.18)), Image.LANCZOS)
            return img, True
    img = Image.new("RGB", (int(W * 1.18), int(H * 1.18)), (40, 46, 70))
    ImageDraw.Draw(img).text((img.width / 2, img.height / 2), f"GÖRSEL {no:02d}", font=BASLIK(90), fill=(120, 130, 160), anchor="mm")
    return img, False


def kamera(img, p, i, sarsinti=0.0, t=0.0):
    """Her sahnede farklı hareket: yakınlaş, uzaklaş, sağa/sola kay. p: 0..1"""
    e = p * p * (3 - 2 * p)
    hareket = i % 4
    z = {0: 1.0 + 0.14 * e, 1: 1.14 - 0.12 * e, 2: 1.08, 3: 1.06 + 0.06 * e}[hareket]
    cw, ch = img.width / 1.18 / z * (W / W), img.height / 1.18 / z
    cw = W * img.width / (W * 1.18) / z
    ch = cw * H / W
    bosx, bosy = img.width - cw, img.height - ch
    fx = {0: 0.5, 1: 0.5, 2: 0.15 + 0.7 * e, 3: 0.8 - 0.6 * e}[hareket]
    fy = 0.42
    dx, dy = bosx * fx, bosy * fy
    if sarsinti > 0:
        dx += math.sin(t * 71) * 14 * sarsinti
        dy += math.cos(t * 53) * 12 * sarsinti
    return img.resize((W, H), Image.BILINEAR, box=(dx, dy, dx + cw, dy + ch))


# ---------------- ses efektleri ----------------
def efekt_izi(kesmeler, isaretler, toplam, yol, sr=44100):
    n_top = int((toplam + 1) * sr)
    iz = np.zeros(n_top, dtype=np.float32)
    rng = np.random.default_rng(3)
    # vuş: yükselen filtreli gürültü
    n = int(0.42 * sr)
    zarf = np.sin(np.linspace(0, np.pi, n)) ** 2
    for t in kesmeler:
        g = rng.standard_normal(n).astype(np.float32)
        out = np.empty(n, dtype=np.float32)
        acc = 0.0
        for k in range(n):
            acc += (0.02 + 0.3 * k / n) * (g[k] - acc)
            out[k] = acc
        b = int(max(0, t - 0.28) * sr)
        iz[b:b + n] += (out * zarf * 0.5)[: n_top - b]
    # işaret: kısa "pop" (inen frekanslı sinüs) + "ding" ya da "buzz"
    for t, tur in isaretler:
        m = int(0.32 * sr)
        tt = np.arange(m) / sr
        if tur == "x":
            ton = np.sign(np.sin(2 * np.pi * 140 * tt)) * 0.18 * np.exp(-tt * 9)
        else:
            ton = (np.sin(2 * np.pi * 880 * tt) + 0.5 * np.sin(2 * np.pi * 1320 * tt)) * 0.2 * np.exp(-tt * 10)
        pop = np.sin(2 * np.pi * (300 - 600 * tt) * tt) * 0.3 * np.exp(-tt * 35)
        b = int(t * sr)
        iz[b:b + m] += (ton + pop).astype(np.float32)[: n_top - b]
    # arka plan: yavaş nabızlı, alçak gerilim tonu
    tt = np.arange(n_top) / sr
    nabiz = 0.55 + 0.45 * np.sin(2 * np.pi * 1.0 * tt) ** 8
    pad = (np.sin(2 * np.pi * 55 * tt) * 0.5 + np.sin(2 * np.pi * 82.4 * tt) * 0.3 + np.sin(2 * np.pi * 110 * tt) * 0.2)
    giris = np.clip(tt / 1.5, 0, 1) * np.clip((toplam + 0.5 - tt) / 1.5, 0, 1)
    iz += (pad * nabiz * giris * 0.075).astype(np.float32)
    iz = np.clip(iz, -1, 1)
    st = np.repeat((iz * 32767).astype(np.int16)[:, None], 2, axis=1)
    with wave.open(yol, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(st.tobytes())


# ---------------- ana akış ----------------
def montaj(klasor, cikti_dizin):
    paket = json.load(open(os.path.join(klasor, "paket.json"), encoding="utf-8"))
    satirlar = paket["satirlar"]
    ses = os.path.join(klasor, "ses.mp3")
    onizleme = not os.path.exists(ses)
    if onizleme:
        toplam = sum(len(s["ses"].split()) for s in satirlar) / 2.6 + 0.35 * len(satirlar)
        okunan = tahmini_kelimeler(satirlar, toplam)
    else:
        toplam = sure(ses)
        hiza = hizala(klasor, satirlar, ses)
        okunan = satir_kelimeleri(satirlar, hiza) if hiza else tahmini_kelimeler(satirlar, toplam)
    # sahne sınırları: cümlenin ilk kelimesinden biraz önce
    baslar = [0.0] + [max(0.0, kel[0]["start"] - 0.08) for kel in okunan[1:]]
    toplam += 0.7
    zamanlar = list(zip(baslar, baslar[1:] + [toplam]))

    f_alt = ALTYAZI(92)
    tum_kel = [k for kel in okunan for k in kel]
    parcalar = altyazi_parcalari(tum_kel, f_alt)
    baslik = baslik_katmani(paket["kapak"])
    baslik_seritsiz = baslik_katmani(paket["kapak"], serit=False)
    karartma = ust_karartma()
    sahneler, eksik = [], []
    for i in range(len(satirlar)):
        img, var = gorsel(klasor, i + 1)
        if not var:
            eksik.append(f"{i + 1:02d}")
        sahneler.append(img)

    os.makedirs(cikti_dizin, exist_ok=True)
    ad = f"{paket['no']}_{paket['slug']}" + ("_onizleme" if onizleme else "")
    hedef = os.path.join(cikti_dizin, ad + ".mp4")
    efekt = os.path.join(cikti_dizin, ad + "_efekt.wav")
    isaretler = [(zamanlar[i][0] + 0.25, s["isaret"]) for i, s in enumerate(satirlar) if s.get("isaret")]
    efekt_izi([a for a, _ in zamanlar[1:]], isaretler, toplam, efekt)
    ses_girdi = ["-f", "lavfi", "-t", f"{toplam:.2f}", "-i", "anullsrc=r=44100:cl=stereo"] if onizleme else ["-i", ses]
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", *ses_girdi, "-i", efekt,
                           "-filter_complex", "[1:a]aformat=channel_layouts=stereo,volume=1.6,apad[s];[s][2:a]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",
                           "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", hedef],
                          stdin=subprocess.PIPE)
    kare_sayisi = int(toplam * FPS)
    for n in range(kare_sayisi):
        t = n / FPS
        i = next((k for k, (a, b) in enumerate(zamanlar) if a <= t < b), len(zamanlar) - 1)
        a, b = zamanlar[i]
        p = min(1.0, (t - a) / max(0.1, b - a))
        tur = satirlar[i].get("isaret")
        sars = max(0.0, 1 - (t - a - 0.25) / 0.4) if tur in ("x", "!") and t - a >= 0.25 else 0.0
        kare = kamera(sahneler[i], p, i, sars, t)
        if i > 0 and t - a < 0.12:  # kesmede içeri itme
            z = 1 + 0.08 * (1 - (t - a) / 0.12)
            ox, oy = (W - W / z) / 2, (H - H / z) / 2
            kare = kare.resize((W, H), Image.BILINEAR, box=(ox, oy, W - ox, H - oy))
        kare = kare.convert("RGBA")
        kare.alpha_composite(karartma)
        if i > 0 and t - a < 0.1:  # beyaz parlama
            kare = Image.blend(kare, Image.new("RGBA", (W, H), (255, 255, 255, 255)), 0.55 * (1 - (t - a) / 0.1))
        kare.alpha_composite(baslik if t < 3.2 else baslik_seritsiz)
        if tur and t - a >= 0.25:
            yas = t - a - 0.25
            olcek = 1.15 * min(1, yas / 0.12) if yas < 0.12 else 1.15 - 0.15 * min(1, (yas - 0.12) / 0.1)
            isr = isaret_katmani(tur, olcek)
            if isr:
                kare.alpha_composite(isr, (int(W * 0.72 - isr.width / 2), int(H * 0.47 - isr.height / 2)))
        alt = altyazi_karesi(parcalar, t, f_alt)
        if alt:
            kare.alpha_composite(alt, ((W - alt.width) // 2, int(H * 0.64) + (260 - alt.height) // 2))
        ImageDraw.Draw(kare).rectangle([0, H - 12, int(W * t / toplam), H], fill=SARI)
        ff.stdin.write(kare.convert("RGB").tobytes())
    ff.stdin.close()
    ff.wait()
    os.remove(efekt)
    # kapak: ilk sahne + başlık + şerit, altyazısız
    kp = kamera(sahneler[0], 0.3, 0).convert("RGBA")
    kp.alpha_composite(karartma)
    kp.alpha_composite(baslik)
    kp.convert("RGB").save(os.path.join(cikti_dizin, ad + "_kapak.jpg"), quality=92)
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
        durum = "ÖNİZLEME (ses yok)" if onizleme else "SON VİDEO"
        print(f"{os.path.basename(hedef)}: {toplam:.1f} sn, {durum}" + (f", eksik görseller: {', '.join(eksik)}" if eksik else ""), flush=True)


if __name__ == "__main__":
    main()
