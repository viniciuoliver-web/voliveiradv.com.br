"""Renderiza docs/assets/img/fachada.webp: lajes curvas de uma fachada branca, com luz rasante (fundo da abertura)."""
from pathlib import Path
import numpy as np
from PIL import Image

W, H, S = 2200, 1200, 2
y, x = np.mgrid[0:H * S, 0:W * S].astype(np.float32) / S
# lajes concêntricas vistas de baixo; o centro fica fora do quadro
dx, dy = (x - 2750) / 1.55, (y + 620)
r = np.sqrt(dx * dx + dy * dy)
f = np.log(r / 520) * 5.1 + .35
t = f - np.floor(f)
ang = np.arctan2(dy, -dx)
sm = lambda a, b, v: np.clip((v - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((v - a) / (b - a), 0, 1))
# luz que percorre a curva
luz = .5 + .5 * np.cos((ang - 1.02) * 2.3)
laje = 1 - sm(.440, .449, t)                       # frente da laje, clara
borda = np.exp(-((t - .008) / .010) ** 2)          # filete de luz na quina
sombra = np.exp(-(t - .444).clip(0) * 5.2)         # vão sob a laje: escuro que se abre
c = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)
claro, frio, fundo, meio = c("fdfcfa"), c("dfe3e7"), c("1a2a40"), c("d3d9df")
a = laje[..., None]
frente = claro * luz[..., None] + frio * (1 - luz[..., None])
frente = frente * (1 - .07 * sm(0, .44, t)[..., None])
vao = fundo * sombra[..., None] + (meio * (.90 + .10 * luz[..., None])) * (1 - sombra[..., None])
img = frente * a + vao * (1 - a)
img = img + borda[..., None] * 26 * luz[..., None]
img = np.clip(img, 0, 255).astype(np.uint8)
im = Image.fromarray(img).resize((W, H), Image.LANCZOS)
g = np.random.default_rng(3).normal(0, 1.5, (H, W, 1)).astype(np.float32)
im = Image.fromarray(np.clip(np.asarray(im, np.float32) + g, 0, 255).astype(np.uint8))
D = Path(__file__).resolve().parents[2] / "docs/assets/img"
im.save(D / "fachada.webp", quality=80, method=6)
im.save(D / "fachada.jpg", quality=82, progressive=True)
