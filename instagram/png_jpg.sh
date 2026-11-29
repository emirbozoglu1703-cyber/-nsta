#!/bin/sh
# Üreticinin bıraktığı PNG'leri JPEG'e çevirir (repo boyutu için).
cd "$(dirname "$0")" && python3 -c "
import glob,os
from PIL import Image
for p in glob.glob('videolar/*/gorseller/*.png'):
    Image.open(p).convert('RGB').save(p[:-4]+'.jpg', quality=90); os.remove(p)"
