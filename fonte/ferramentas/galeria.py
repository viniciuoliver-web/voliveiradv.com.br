"""Trata o render de galeria.c e grava docs/assets/img/galeria.webp (fundo da abertura).
gcc -O3 -march=native -ffast-math -fopenmp fonte/ferramentas/galeria.c -o /tmp/galeria -lm
/tmp/galeria 1800 980 260 /tmp/g.raw && python3 fonte/ferramentas/galeria.py /tmp/g.raw 1800 980"""
import sys
from pathlib import Path
import cv2
import numpy as np

w, h = int(sys.argv[2]), int(sys.argv[3])
a = np.fromfile(sys.argv[1], np.float32).reshape(h, w, 3)
for d, c, e in ((7, .16, 3), (15, .075, 7), (25, .035, 12)):       # tira o ruído sem perder as quinas
    a = cv2.bilateralFilter(a, d, c, e)
ceu = np.clip((a[..., 2:3] - a[..., 0:1] - .055) / .05, 0, 1)     # céu: único lugar bem mais azul que vermelho
l = a.mean(2, keepdims=True) * (1 - .30 * ceu)
x = np.linspace(0, 1, w, dtype=np.float32)[None, :, None]
l = l * (1 + .42 * np.clip(1 - x / .62, 0, 1))                    # parede clareia para o lado do texto
t = np.clip((l - .40) / (1.24 - .40), 0, 1) ** .80
pts = [0, .18, .42, .72, 1]
rgb = np.array([[0x3b, 0x4c, 0x63], [0x7f, 0x8d, 0x9f], [0xc3, 0xcb, 0xd4], [0xec, 0xee, 0xf0], [0xff, 0xfe, 0xfc]], np.float32)
o = np.concatenate([np.interp(t, pts, rgb[:, k]) for k in (2, 1, 0)], 2)
o = np.clip(o + np.random.default_rng(1).normal(0, 1.2, (h, w, 1)), 0, 255).astype(np.uint8)
D = Path(__file__).resolve().parents[2] / "docs/assets/img"
cv2.imwrite(str(D / "galeria.webp"), o, [cv2.IMWRITE_WEBP_QUALITY, 82])
cv2.imwrite("/tmp/galeria.jpg", o, [cv2.IMWRITE_JPEG_QUALITY, 90])
