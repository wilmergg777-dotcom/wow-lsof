"""Genera los iconos launcher de la APK KlikCuba (mipmap-*) en res/."""
from PIL import Image, ImageDraw, ImageFont
import os

BASE = "/home/z/my-project/scripts/apk-src/res"
SIZES = {"mipmap-mdpi": 48, "mipmap-hdpi": 72, "mipmap-xhdpi": 96, "mipmap-xxhdpi": 144, "mipmap-xxxhdpi": 192}
VIOLET = (91, 33, 182)     # violeta profundo de la marca
YELLOW = (250, 204, 21)    # amarillo KlikCuba
WHITE = (255, 255, 255)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def icon(size: int) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Círculo de fondo violeta
    d.ellipse([0, 0, size - 1, size - 1], fill=VIOLET)
    # Círculo interior amarillo (canasta)
    m = size * 0.18
    d.ellipse([m, m, size - m, size - m], fill=YELLOW)
    # Letra K blanca al centro
    f = ImageFont.truetype(FONT, int(size * 0.46))
    bbox = d.textbbox((0, 0), "K", font=f)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.text(((size - w) / 2 - bbox[0], (size - h) / 2 - bbox[1]), "K", font=f, fill=WHITE)
    return img

for folder, px in SIZES.items():
    path = os.path.join(BASE, folder)
    os.makedirs(path, exist_ok=True)
    icon(px).save(os.path.join(path, "ic_launcher.png"))
    print(folder, px, "ok")
