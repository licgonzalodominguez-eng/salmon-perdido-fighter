"""Prepara las poses de acción (generadas con IA) para el juego.

Entrada:  assets/source/poses/<id>_<pose>.png   (fondo transparente)
Salida:   assets/sprites/poses/<id>_<pose>.png  (misma escala y orientación que el sprite base)

pose = punch | kick | hurt | cast
Cada pose se recorta, se espeja si mira al revés que el sprite base, se escala a la altura
del personaje y se rellena a los costados para que su centro de masa caiga en el mismo lugar
que el del sprite base: así el juego puede cambiar de imagen sin que el personaje "salte".
Uso:  python assets/_poses.py
"""
import os, glob
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "source", "poses")
BASE = os.path.join(HERE, "sprites")
OUT = os.path.join(HERE, "sprites", "poses")
os.makedirs(OUT, exist_ok=True)

# sprites base que miran a la IZQUIERDA (en el juego llevan art.flip: true)
BASE_FACES_LEFT = {"lupita", "nocturna"}
# poses generadas que miran a la IZQUIERDA (revisado a ojo; el resto mira a la derecha)
POSE_FACES_LEFT = set()
# alto de la pose relativo al alto del personaje en el sprite base
HEIGHT = {"punch": 0.98, "kick": 0.98, "hurt": 0.94, "cast": 0.98}


def bbox_crop(im):
    a = np.array(im)[:, :, 3]
    ys, xs = np.where(a > 24)
    return im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))


def centroid_x(im):
    a = np.array(im)[:, :, 3].astype(float)
    return (a.sum(0) * np.arange(a.shape[1])).sum() / a.sum()


for path in sorted(glob.glob(os.path.join(SRC, "*_*.png"))):
    name = os.path.splitext(os.path.basename(path))[0]
    if name.startswith("_"):
        continue
    cid, pose = name.rsplit("_", 1)
    base = Image.open(os.path.join(BASE, cid + ".png")).convert("RGBA")
    bb = bbox_crop(base)
    body_h = bb.height                              # alto real del personaje en el sprite base
    pad_bottom = base.height - (np.where(np.array(base)[:, :, 3] > 24)[0].max() + 1)

    im = bbox_crop(Image.open(path).convert("RGBA"))
    if (name in POSE_FACES_LEFT) != (cid in BASE_FACES_LEFT):
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    th = round(body_h * HEIGHT.get(pose, 1.0))
    im = im.resize((max(1, round(im.width * th / im.height)), th), Image.LANCZOS)

    # centro de masa del sprite base, medido desde el centro de su lienzo
    off = centroid_x(base) - base.width / 2
    cx = centroid_x(im)
    # lienzo del mismo alto que el base, ancho justo para que lienzo_centro + off == centro de masa
    canvas_w = int(round(2 * max(cx - off, im.width - (cx - off)))) + 4
    x = int(round(canvas_w / 2 + off - cx))
    canvas = Image.new("RGBA", (canvas_w, base.height), (0, 0, 0, 0))
    canvas.alpha_composite(im, (x, base.height - pad_bottom - im.height))
    canvas.save(os.path.join(OUT, name + ".png"), optimize=True)
    print(f"{name:20s} {canvas.size}  (alto cuerpo {th}px)")
