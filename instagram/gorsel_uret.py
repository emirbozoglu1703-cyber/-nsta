"""Sahne görsellerini AI Horde ile üretir (ücretsiz, gönüllü GPU'lar; anahtar gerekmez).

    python3 instagram/gorsel_uret.py                 # bütün videoların eksik görselleri
    python3 instagram/gorsel_uret.py 01 05           # sadece bu videolar
    HORDE_PARALEL=3 python3 instagram/gorsel_uret.py # aynı anda kaç istek

Var olan görsele dokunmaz; beğenmediğin görseli silip tekrar çalıştırırsan sadece onu yeniden üretir.
Görseller 512x896 üretilir, 1080x1920'ye büyütülüp hafif keskinleştirilir.
Kendi Horde anahtarın varsa HORDE_ANAHTAR ile ver (daha hızlı sıra).
"""

import glob
import io
import json
import os
import sys
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from PIL import Image, ImageFilter

KOK = os.path.dirname(os.path.abspath(__file__))
API = "https://aihorde.net/api/v2"
ANAHTAR = os.environ.get("HORDE_ANAHTAR", "0000000000")
MODEL = os.environ.get("HORDE_MODEL", "AlbedoBase XL (SDXL)")
PARALEL = int(os.environ.get("HORDE_PARALEL", "3"))
BASLIK = {"Content-Type": "application/json", "apikey": ANAHTAR,
          "Client-Agent": "reels-maker:1.0:anon", "User-Agent": "Mozilla/5.0 reels-maker"}

TARZ = ("3D animated cartoon movie still, pixar style, stylized rounded shapes, soft clay materials, "
        "soft global illumination, vivid saturated colors, cinematic lighting, depth of field, high quality, detailed")
NEGATIF = ("text, letters, words, watermark, logo, signature, realistic photo, photograph, deformed, ugly, "
           "extra limbs, extra fingers, bad anatomy, blurry, lowres, nsfw")
kilit = threading.Lock()


def istek(yol, govde=None):
    r = urllib.request.Request(API + yol, data=json.dumps(govde).encode() if govde else None, headers=BASLIK)
    return json.load(urllib.request.urlopen(r, timeout=90))


KARAKTER = "a friendly young adult with short dark curly hair, mustard-yellow hoodie and navy jeans"


def sd_komutu(gorsel):
    """SDXL komutun başındakine ağırlık verir: önce aksiyon, karakterin kıyafeti sonda."""
    if KARAKTER in gorsel:
        gorsel = gorsel.replace(KARAKTER + "'s", "a cartoon young man's").replace(KARAKTER, "a cartoon young man")
        gorsel += ", the young man has short dark curly hair and wears a mustard-yellow hoodie and navy jeans"
    return gorsel


def uret(komut, tohum):
    govde = {"prompt": f"{komut}, {TARZ} ### {NEGATIF}",
             "params": {"width": 512, "height": 896, "steps": 28, "cfg_scale": 6.5,
                        "sampler_name": "k_euler_a", "n": 1, "seed": str(tohum)},
             "models": [MODEL], "nsfw": False, "censor_nsfw": True, "r2": True}
    j = istek("/generate/async", govde)
    t0 = time.time()
    while True:
        time.sleep(10)
        s = istek(f"/generate/check/{j['id']}")
        if s.get("done"):
            break
        if s.get("faulted") or time.time() - t0 > 1500:
            raise RuntimeError("zaman aşımı ya da hata")
    g = istek(f"/generate/status/{j['id']}")["generations"][0]
    if g.get("censored"):
        raise RuntimeError("görsel filtreye takıldı")
    veri = urllib.request.urlopen(urllib.request.Request(g["img"], headers={"User-Agent": "Mozilla/5.0"}), timeout=90).read()
    return Image.open(io.BytesIO(veri)).convert("RGB")


def buyut(img):
    img = img.resize((1080, int(1080 * img.height / img.width)), Image.LANCZOS)
    if img.height < 1920:
        img = img.resize((int(img.width * 1920 / img.height), 1920), Image.LANCZOS)
    x = (img.width - 1080) // 2
    img = img.crop((x, 0, x + 1080, 1920))
    return img.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))


def is_yap(hedef, komut, tohum):
    for deneme in range(3):
        try:
            img = buyut(uret(komut, tohum + deneme))
            img.save(hedef, quality=90)
            with kilit:
                print(f"  ✓ {os.path.relpath(hedef, KOK)}", flush=True)
            return True
        except Exception as e:
            with kilit:
                print(f"  ! {os.path.relpath(hedef, KOK)} deneme {deneme + 1}: {e}", flush=True)
            time.sleep(20 * (deneme + 1))
    return False


def main():
    secili = sys.argv[1:]
    isler = []
    for klasor in sorted(glob.glob(os.path.join(KOK, "videolar", "*"))):
        paket = json.load(open(os.path.join(klasor, "paket.json"), encoding="utf-8"))
        if secili and paket["no"] not in secili:
            continue
        os.makedirs(os.path.join(klasor, "gorseller"), exist_ok=True)
        for i, s in enumerate(paket["satirlar"]):
            hedef = os.path.join(klasor, "gorseller", f"{i + 1:02d}.jpg")
            if not glob.glob(os.path.join(klasor, "gorseller", f"{i + 1:02d}.*")):
                isler.append((hedef, sd_komutu(s["gorsel"]), int(paket["no"]) * 100 + i))
    print(f"{len(isler)} görsel üretilecek ({PARALEL} paralel, model {MODEL})", flush=True)
    with ThreadPoolExecutor(PARALEL) as ex:
        sonuc = list(ex.map(lambda a: is_yap(*a), isler))
    print(f"bitti: {sum(sonuc)}/{len(isler)} başarılı", flush=True)


if __name__ == "__main__":
    main()
