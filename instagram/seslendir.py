"""ElevenLabs ile seslendirme: videolar/NN/ses.mp3

    python3 instagram/seslendir.py 01 02 ...      (ses: SES_ID ortam değişkeni ya da varsayılan)

API anahtarı ortamın ağ sırlarında durur, koda yazılmaz.
"""
import json, os, sys, glob, urllib.request

KOK = os.path.dirname(os.path.abspath(__file__))
SES_ID = os.environ.get("SES_ID", "iP95p4xoKVk53GoZ742B")   # Chris (hazır ses); kendi klonunun ID'sini buraya ver
MODEL = os.environ.get("SES_MODEL", "eleven_v3")

def seslendir(no):
    klasor = glob.glob(os.path.join(KOK, "videolar", f"{no}_*"))[0]
    paket = json.load(open(os.path.join(klasor, "paket.json"), encoding="utf-8"))
    metin = "\n\n".join(s["ses"] for s in paket["satirlar"])
    govde = json.dumps({"text": metin, "model_id": MODEL, "language_code": "tr"}).encode()
    istek = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{SES_ID}?output_format=mp3_44100_128",
        data=govde, headers={"Content-Type": "application/json", "xi-api-key": "proxy-injected"})
    with urllib.request.urlopen(istek, timeout=300) as r:
        veri = r.read()
    open(os.path.join(klasor, "ses.mp3"), "wb").write(veri)
    return klasor, len(metin)

if __name__ == "__main__":
    for no in sys.argv[1:]:
        k, n = seslendir(no)
        print(f"{os.path.basename(k)}: {n} karakter -> ses.mp3")
