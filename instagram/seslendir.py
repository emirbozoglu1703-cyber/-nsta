"""Seslendirme: videolar/NN_konu/ses.mp3

    python3 instagram/seslendir.py 01 02 ...                  # ElevenLabs (kota varsa)
    SES_MOTOR=piper python3 instagram/seslendir.py 01 02 ...  # ücretsiz, çevrimdışı Piper (geçici ses)
    SES_ID=<kendi klon ID'n> python3 instagram/seslendir.py 01

Kendi sesini kaydettiysen bu adımı atla: kaydını ses.mp3 adıyla video klasörüne koy, montaj kelimeleri ona göre hizalar.
ElevenLabs anahtarı ortamın ağ sırlarında durur, koda yazılmaz.
Piper sesleri instagram/piper/ içinde (git'e girmez; README'de indirme komutu var).
"""
import glob
import json
import os
import subprocess
import sys
import urllib.request

KOK = os.path.dirname(os.path.abspath(__file__))
MOTOR = os.environ.get("SES_MOTOR", "elevenlabs")
SES_ID = os.environ.get("SES_ID", "iP95p4xoKVk53GoZ742B")
MODEL = os.environ.get("SES_MODEL", "eleven_multilingual_v2")
PIPER = os.environ.get("PIPER_SES", os.path.join(KOK, "piper", "tr_TR-fahrettin-medium.onnx"))


def elevenlabs(metin, hedef):
    govde = json.dumps({"text": metin, "model_id": MODEL, "language_code": "tr",
                        "voice_settings": {"stability": 0.4, "similarity_boost": 0.8, "style": 0.35}}).encode()
    istek = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{SES_ID}?output_format=mp3_44100_128",
        data=govde, headers={"Content-Type": "application/json", "xi-api-key": "proxy-injected"})
    with urllib.request.urlopen(istek, timeout=300) as r:
        open(hedef, "wb").write(r.read())


def piper(metin, hedef):
    wav = hedef[:-4] + ".wav"
    subprocess.run([sys.executable, "-m", "piper", "-m", PIPER, "--length-scale", "0.86",
                    "--sentence-silence", "0.25", "-f", wav], input=metin.encode(), check=True, capture_output=True)
    # biraz daha dolgun ve yüksek: hafif bas, sıkıştırma, normalleştirme
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-af",
                    "bass=g=3,acompressor=threshold=-18dB:ratio=3,loudnorm=I=-15:TP=-1.5,aresample=44100",
                    "-b:a", "192k", hedef], check=True)
    os.remove(wav)


def seslendir(no):
    klasor = glob.glob(os.path.join(KOK, "videolar", f"{no}_*"))[0]
    paket = json.load(open(os.path.join(klasor, "paket.json"), encoding="utf-8"))
    metin = "\n".join(s["ses"] for s in paket["satirlar"])
    hedef = os.path.join(klasor, "ses.mp3")
    (piper if MOTOR == "piper" else elevenlabs)(metin, hedef)
    for eski in ("hizalama.json",):
        p = os.path.join(klasor, eski)
        if os.path.exists(p):
            os.remove(p)
    return klasor, len(metin)


if __name__ == "__main__":
    for no in sys.argv[1:]:
        k, n = seslendir(no)
        print(f"{os.path.basename(k)}: {n} karakter -> ses.mp3 ({MOTOR})", flush=True)
