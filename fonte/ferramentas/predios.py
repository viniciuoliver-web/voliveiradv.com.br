"""Desenha docs/assets/img/predios.svg: prédios brancos translúcidos, vistos de baixo, para o fundo da abertura."""
from pathlib import Path
H = 800
# (x esquerda, x aresta, x direita, topo esquerda, topo aresta, topo direita, andares, colunas esq., colunas dir., opacidade)
T = [
    (470, 590, 668, 505, 452, 490, 11, 5, 3, .50),
    (640, 800, 905, 318, 226, 292, 17, 6, 4, .66),
    (1010, 1150, 1290, 120, 40, 112, 24, 6, 5, .60),
    (1215, 1420, 1640, 215, 70, 200, 22, 8, 7, .85),
    (850, 1040, 1165, 560, 498, 548, 9, 8, 5, .80),
]
o = []


def face(xa, xb, ta, tb, n, c, claro, op):
    ba, bb = H + 40, H + 40
    y = lambda x, k: (ta + (ba - ta) * k) + ((tb + (bb - tb) * k) - (ta + (ba - ta) * k)) * ((x - xa) / (xb - xa))
    o.append(f'<path d="M{xa} {ta}L{xb} {tb}V{bb}H{xa}Z" fill="#fff" fill-opacity="{op * (1 if claro else .52):.2f}"/>')
    d = "".join(f"M{xa} {y(xa, k / n):.1f}L{xb} {y(xb, k / n):.1f}" for k in range(1, n))
    d += "".join(f"M{xa + (xb - xa) * j / c:.1f} {y(xa + (xb - xa) * j / c, 0):.1f}V{H}" for j in range(1, c))
    o.append(f'<path d="{d}" fill="none" stroke="#3f6696" stroke-opacity="{.20 if claro else .26}" stroke-width="1"/>')
    # alguns vidros refletindo o céu
    for k in range(1, n - 1):
        for j in range(c):
            if (k * 7 + j * 5 + int(xa)) % 13 < 2:
                x1, x2 = xa + (xb - xa) * j / c, xa + (xb - xa) * (j + 1) / c
                p = [(x1, y(x1, k / n)), (x2, y(x2, k / n)), (x2, y(x2, (k + 1) / n)), (x1, y(x1, (k + 1) / n))]
                o.append('<path d="M' + "L".join(f"{a:.1f} {b:.1f}" for a, b in p) + f'Z" fill="#7ea3cf" fill-opacity="{.10 if claro else .17}"/>')


for x0, x1, x2, t0, t1, t2, n, c1, c2, op in T:
    face(x0, x1, t0, t1, n, c1, True, op)
    face(x1, x2, t1, t2, n, c2, False, op)
    o.append(f'<path d="M{x1} {t1}V{H}" stroke="#fff" stroke-width="2" stroke-opacity=".95"/><path d="M{x0} {t0}L{x1} {t1}L{x2} {t2}" fill="none" stroke="#fff" stroke-width="2.5"/>')
Path(__file__).resolve().parents[2].joinpath("docs/assets/img/predios.svg").write_text(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 {H}" preserveAspectRatio="xMaxYMax slice">' + "".join(o) + "</svg>")
