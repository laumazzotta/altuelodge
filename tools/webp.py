"""Genera una copia .webp (más liviana, misma calidad visual) de cada foto
.jpg/.jpeg de img/ e img/thumbs/. Los JPG originales se conservan como respaldo.

Uso (desde la carpeta del sitio):  python3 tools/webp.py
Solo convierte las fotos nuevas o modificadas desde la última vez.
"""
import os
import sys
from PIL import Image, ImageOps

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FOLDERS = ["img", os.path.join("img", "thumbs")]
QUALITY = 85  # visualmente igual al JPG original

total_before = total_after = 0
for folder in FOLDERS:
    path = os.path.join(ROOT, folder)
    for name in sorted(os.listdir(path)):
        base, ext = os.path.splitext(name)
        if ext.lower() not in (".jpg", ".jpeg"):
            continue
        src = os.path.join(path, name)
        dst = os.path.join(path, base + ".webp")
        if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(src):
            continue
        try:
            im = Image.open(src)
        except Exception:
            print(f"(se saltea {folder}/{name}: no se puede leer)")
            continue
        with im:
            icc = im.info.get("icc_profile")
            im = ImageOps.exif_transpose(im).convert("RGB")
            im.save(dst, "WEBP", quality=QUALITY, method=6, icc_profile=icc)
        before, after = os.path.getsize(src), os.path.getsize(dst)
        total_before += before
        total_after += after
        print(f"{folder}/{name}: {before // 1024} KB -> {after // 1024} KB")

if total_before:
    print(f"\nTotal: {total_before / 1e6:.1f} MB -> {total_after / 1e6:.1f} MB")
else:
    print("No hay fotos nuevas para convertir.")
sys.exit(0)
