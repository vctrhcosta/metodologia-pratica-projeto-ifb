"""Desenho técnico da Laje em SVG, gerado das cotas de `cotas.py`.

No esquema da v5 da Vértebra:
  - `vistas.svg`: frontal, lateral esquerda e superior no 1º diedro, 1:2,5, com as cotas gerais
    (prancha 02);
  - `isometrica.svg`: perspectiva isométrica, em traço (prancha 02);
  - `corte.svg`: corte A-A pelo eixo, 1:2,5, com cotas e balões (prancha 03).

Os SVGs saem em mm de papel e imprimem na escala certa. Convenção do corte: madeira em hachura a
45°, alternada entre peças vizinhas; vidro cheio; peças compradas (soquete, lâmpada, cabo) em vista.

    python3 desenho.py
"""

import math
from pathlib import Path

import cotas as C

AQUI = Path(__file__).resolve().parent
BUILD = AQUI / "_build"

GROSSA, MEDIA, FINA = 0.35, 0.25, 0.13
TXT = 2.47         # 7 pt, o corpo das cotas da Vértebra
FONTE = "Inter, sans-serif"
ESCALA = 2.5       # vistas e corte

T, B, A, CO = C.TAMPO["l"] / 2, C.BASE["l"] / 2, C.ANEL["d"] / 2, C.CORPO["l"] / 2
VO = C.VIDRO["d"] / 2
Y1, Y2, Y3, YT, H = C.Y_ANEL, C.Y_CORPO, C.Y_CORPO + C.CORPO["h"], C.Y_TAMPO, C.ALTURA
CH, TC = C.CORPO["chanfro"], C.TAMPO["chanfro"]


def br(v):
    return f"{v:g}".replace(".", ",")


class Folha:
    """Um SVG em mm de papel. A geometria vem em mm do modelo e passa por (ox, oy, escala); a
    origem pode mudar entre um desenho e outro da mesma folha."""

    def __init__(self, w, h, escala):
        self.w, self.h, self.s = w, h, escala
        self.ox = self.oy = 0.0
        self.el = []

    def origem(self, ox, oy):
        self.ox, self.oy = ox, oy

    def P(self, x, y):
        return self.ox + x / self.s, self.oy - y / self.s

    def pts(self, pontos):
        return " ".join(f"{a:.3f},{b:.3f}" for a, b in (self.P(x, y) for x, y in pontos))

    def poli(self, pontos, hach=None, w=GROSSA, fill="none", fechado=True, dash=None, cor="#111"):
        tag = "polygon" if fechado else "polyline"
        f = f"url(#{hach})" if hach else fill
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.el.append(f'<{tag} points="{self.pts(pontos)}" fill="{f}" stroke="{cor}" '
                       f'stroke-width="{w}" stroke-linejoin="round"{d}/>')

    def papel(self, pontos, w=GROSSA, fill="#fff"):
        """Polígono já em mm de papel (a isométrica projeta por conta própria)."""
        p = " ".join(f"{a:.3f},{b:.3f}" for a, b in pontos)
        self.el.append(f'<polygon points="{p}" fill="{fill}" stroke="#111" stroke-width="{w}" '
                       f'stroke-linejoin="round"/>')

    def linha(self, a, b, w=FINA, dash=None, cor="#111"):
        self.poli([a, b], w=w, fechado=False, dash=dash, cor=cor)

    def texto(self, px, py, s, anc="middle", rot=0, tam=TXT):
        r = f' transform="rotate({rot} {px:.3f} {py:.3f})"' if rot else ""
        self.el.append(f'<text x="{px:.3f}" y="{py:.3f}" font-size="{tam}" font-family="{FONTE}" '
                       f'text-anchor="{anc}" fill="#111"{r}>{s}</text>')

    def seta(self, ponta, direcao):
        """Seta cheia em `ponta` (modelo), no sentido do vetor `direcao` (papel)."""
        px, py = self.P(*ponta)
        dx, dy = direcao
        n = math.hypot(dx, dy)
        dx, dy = dx / n, dy / n
        L, W = 1.6, 0.45
        a = (px - dx * L - dy * W, py - dy * L + dx * W)
        b = (px - dx * L + dy * W, py - dy * L - dx * W)
        self.el.append(f'<polygon points="{px:.3f},{py:.3f} {a[0]:.3f},{a[1]:.3f} '
                       f'{b[0]:.3f},{b[1]:.3f}" fill="#111"/>')

    def cota_v(self, x, y0, y1, ref_x, texto=None):
        """Cota vertical em x (modelo), de y0 a y1, com linhas de chamada desde ref_x."""
        sgn = 1 if x > ref_x else -1
        for y in (y0, y1):
            self.linha((ref_x + sgn * self.s, y), (x + sgn * 1.5 * self.s, y))
        self.linha((x, y0), (x, y1))
        self.seta((x, y0), (0, 1))
        self.seta((x, y1), (0, -1))
        px, py = self.P(x, (y0 + y1) / 2)
        self.texto(px - 1.2, py, texto or br(y1 - y0), rot=-90)

    def cota_h(self, y, x0, x1, ref_y, texto=None):
        """Cota horizontal em y (modelo), de x0 a x1, com linhas de chamada desde ref_y."""
        acima = y > ref_y
        for x in (x0, x1):
            self.linha((x, ref_y + (1 if acima else -1) * self.s),
                       (x, y + (1.5 if acima else -1.5) * self.s))
        self.linha((x0, y), (x1, y))
        self.seta((x0, y), (-1, 0))
        self.seta((x1, y), (1, 0))
        px, py = self.P((x0 + x1) / 2, y)
        self.texto(px, py - 1.0, texto or br(x1 - x0))

    def eixo(self, a, b):
        self.linha(a, b, dash="6 1 0.6 1")

    def balao(self, n, centro, alvo):
        cx, cy = self.P(*centro)
        ax, ay = self.P(*alvo)
        r = 2.4
        d = math.hypot(ax - cx, ay - cy)
        sx, sy = cx + (ax - cx) / d * r, cy + (ay - cy) / d * r
        self.el.append(f'<line x1="{sx:.3f}" y1="{sy:.3f}" x2="{ax:.3f}" y2="{ay:.3f}" '
                       f'stroke="#111" stroke-width="{FINA}"/>')
        self.el.append(f'<circle cx="{ax:.3f}" cy="{ay:.3f}" r="0.4" fill="#111"/>')
        self.el.append(f'<circle cx="{cx:.3f}" cy="{cy:.3f}" r="{r}" fill="#fff" stroke="#111" '
                       f'stroke-width="{FINA}"/>')
        self.texto(cx, cy + 0.85, f"{n:02d}", tam=2.3)

    def svg(self):
        defs = ""
        for nome, ang in (("h45", 45), ("h135", 135)):
            defs += (f'<pattern id="{nome}" patternUnits="userSpaceOnUse" width="1.2" height="1.2" '
                     f'patternTransform="rotate({ang})"><line x1="0" y1="0" x2="0" y2="1.2" '
                     f'stroke="#111" stroke-width="0.1"/></pattern>')
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}mm" height="{self.h}mm" '
                f'viewBox="0 0 {self.w} {self.h}"><defs>{defs}</defs>{"".join(self.el)}</svg>')


# ------------------------------------------------------------------------ vistas ortográficas

def caneluras(f, raio, z0, z1, n=28):
    """Caneluras do vidro em vista: linhas verticais espaçadas como num cilindro visto de lado."""
    for k in range(1, n):
        x = raio * math.cos(math.pi * k / n)
        f.linha((x, z0), (x, z1), w=0.08)


def elevacao(f, chanfro_a_direita):
    """Frontal ou lateral: a silhueta de cada módulo, de baixo para cima."""
    f.poli([(-B, 0), (B, 0), (B, Y1), (-B, Y1)])
    f.poli([(-A, Y1), (A, Y1), (A, Y2), (-A, Y2)])
    if chanfro_a_direita:
        f.poli([(-CO, Y2), (CO, Y2), (CO, Y3 - CH), (CO - CH, Y3), (-CO, Y3)])
    else:
        f.poli([(-CO, Y2), (CO, Y2), (CO, Y3), (-CO, Y3)])
    f.poli([(-VO, Y3), (VO, Y3), (VO, YT), (-VO, YT)], w=MEDIA)
    caneluras(f, VO, Y3, YT)
    f.poli([(-T, YT), (T, YT), (T, H - TC), (T - TC, H), (-T + TC, H), (-T, H - TC)])
    f.linha((-T + TC, H - TC), (T - TC, H - TC))   # aresta do chanfro do tampo


def vistas():
    """Frontal, lateral esquerda (à direita da frontal) e superior (abaixo da frontal), 1º diedro,
    1:2,5. Devolve o SVG e onde cabe a legenda (ao lado da superior, abaixo da lateral)."""
    s = ESCALA
    w, h = 149.0, 186.0
    f = Folha(w, h, s)
    xf = 16 + T / s                      # eixo da frontal, com espaço à esquerda para a cota
    yb = H / s + 1                       # base das elevações
    xl = xf + 2 * T / s + 16             # eixo da lateral
    f.origem(xf, yb)                     # frontal: o chanfro do corpo fica na aresta da direita
    elevacao(f, True)
    f.eixo((0, -6), (0, H + 6))
    f.cota_v(-T - 26, 0, H, ref_x=-T)
    f.origem(xl, yb)                     # lateral esquerda: o chanfro fica do lado de lá
    elevacao(f, False)
    f.eixo((0, -6), (0, H + 6))
    f.cota_h(-20, -T, T, ref_y=0)
    ys = yb + 8 + T / s                  # superior: o tampo cobre tudo
    f.origem(xf, ys)
    f.poli([(-T, -T), (T, -T), (T, T), (-T, T)])
    f.poli([(-T + TC, -T + TC), (T - TC, -T + TC), (T - TC, T - TC), (-T + TC, T - TC)], w=FINA)
    for sx in (-1, 1):
        for sy in (-1, 1):
            f.linha((sx * T, sy * T), (sx * (T - TC), sy * (T - TC)))
    f.eixo((-T - 6, 0), (T + 6, 0))
    f.eixo((0, -T - 6), (0, T + 6))
    return f.svg(), {"x": xl - T / s, "y": yb + 20 / s + 8}


# ------------------------------------------------------------------------ isométrica

C30, S30 = math.cos(math.radians(30)), 0.5
OLHO = (1.0, 1.0, 1.0)      # direção do observador: a projeção colapsa ao longo dela


def iso(p, s, ox, oy):
    x, y, z = p
    return ox + (x - y) * C30 / s, oy + ((x + y) * S30 - z) / s


def poliedro(f, faces, s, ox, oy):
    """Poliedro convexo: desenha só as faces voltadas para o observador."""
    todos = [p for fc in faces for p in fc]
    cx = [sum(p[k] for p in todos) / len(todos) for k in range(3)]
    for fc in faces:
        a, b, c = fc[0], fc[1], fc[2]
        u = [b[k] - a[k] for k in range(3)]
        v = [c[k] - a[k] for k in range(3)]
        nrm = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
        m = [sum(p[k] for p in fc) / len(fc) - cx[k] for k in range(3)]
        if sum(nrm[k] * m[k] for k in range(3)) < 0:
            nrm = [-q for q in nrm]
        if sum(nrm[k] * OLHO[k] for k in range(3)) > 1e-9:
            f.papel([iso(p, s, ox, oy) for p in fc])


def prisma(f, perfil, y0, y1, s, ox, oy):
    """Prisma convexo: `perfil` em (x, z), extrudado em y de y0 a y1."""
    v0 = [(x, y0, z) for x, z in perfil]
    v1 = [(x, y1, z) for x, z in perfil]
    faces = [v0, v1]
    for i in range(len(perfil)):
        j = (i + 1) % len(perfil)
        faces.append([v0[i], v0[j], v1[j], v1[i]])
    poliedro(f, faces, s, ox, oy)


def cilindro(f, r, z0, z1, s, ox, oy, n_can=0):
    """Cilindro vertical: lateral da frente e tampa de cima; caneluras como linhas na lateral."""
    def arco(z, t0, t1, n=48):
        return [iso((r * math.cos(t), r * math.sin(t), z), s, ox, oy)
                for t in (t0 + (t1 - t0) * k / n for k in range(n + 1))]
    t0, t1 = math.radians(-45), math.radians(135)      # metade da frente, entre as tangentes
    f.papel(arco(z0, t0, t1) + arco(z1, t0, t1)[::-1])
    for k in range(1, n_can):
        t = t0 + (t1 - t0) * k / n_can
        a = iso((r * math.cos(t), r * math.sin(t), z0), s, ox, oy)
        b = iso((r * math.cos(t), r * math.sin(t), z1), s, ox, oy)
        f.el.append(f'<line x1="{a[0]:.3f}" y1="{a[1]:.3f}" x2="{b[0]:.3f}" y2="{b[1]:.3f}" '
                    f'stroke="#111" stroke-width="0.08"/>')
    f.papel(arco(z1, 0, 2 * math.pi, 96))


def isometrica():
    """Perspectiva isométrica, em traço. Desenha de baixo para cima: cada módulo cobre o de baixo."""
    s = 3.0
    w = 4 * T * C30 / s + 2
    h = (H + 2 * T * S30 + 2 * B * S30) / s + 2
    f = Folha(round(w, 1), round(h, 1), s)
    ox, oy = w / 2, 1 + (H + 2 * T * S30) / s
    prisma(f, [(-B, 0), (B, 0), (B, Y1), (-B, Y1)], -B, B, s, ox, oy)
    cilindro(f, A, Y1, Y2, s, ox, oy)
    prisma(f, [(-CO, Y2), (CO, Y2), (CO, Y3 - CH), (CO - CH, Y3), (-CO, Y3)], -CO, CO, s, ox, oy)
    cilindro(f, VO, Y3, YT, s, ox, oy, n_can=22)
    b0 = [(-T, -T, YT), (T, -T, YT), (T, T, YT), (-T, T, YT)]
    b1 = [(x, y, H - TC) for x, y, _ in b0]
    tp = [(x - math.copysign(TC, x), y - math.copysign(TC, y), H) for x, y, _ in b0]
    faces = [b0, tp]
    for i in range(4):
        j = (i + 1) % 4
        faces.append([b0[i], b0[j], b1[j], b1[i]])
        faces.append([b1[i], b1[j], tp[j], tp[i]])
    poliedro(f, faces, s, ox, oy)
    return f.svg()


# ------------------------------------------------------------------------ corte A-A

def secao(f):
    """Peças cortadas pelo plano A-A, pelo eixo. O canal do cabo, sob a base, corre para trás,
    perpendicular ao corte, e não aparece nele."""
    r = C.FURO_CABO / 2
    e = C.ESPIGA
    re_, rf = e["d"] / 2, (e["d"] + e["folga"]) / 2
    ci, ce, cp = C.CANAL["di"] / 2, C.CANAL["de"] / 2, C.CANAL["p"]
    rs = C.SOQUETE["d"] / 2

    def espelho(pts):
        return [(-x, y) for x, y in pts]

    base = [(r, 0), (B, 0), (B, Y1), (rf, Y1), (rf, Y1 - e["h"]), (r, Y1 - e["h"])]
    f.poli(base, "h45")
    f.poli(espelho(base), "h45")
    anel = [(r, Y1 - e["h"]), (re_, Y1 - e["h"]), (re_, Y1), (A, Y1), (A, Y2), (rf, Y2),
            (rf, Y2 - e["h"]), (r, Y2 - e["h"])]
    f.poli(anel, "h135")
    f.poli(espelho(anel), "h135")
    comum = [(r, Y2 - e["h"]), (re_, Y2 - e["h"]), (re_, Y2), (CO, Y2)]
    topo = [(ce, Y3), (ce, Y3 - cp), (ci, Y3 - cp), (ci, Y3), (rs, Y3), (rs, Y3 - C.SOQUETE["p"]),
            (r, Y3 - C.SOQUETE["p"])]
    f.poli(comum + [(CO, Y3 - CH), (CO - CH, Y3)] + topo, "h45")
    f.poli(espelho(comum + [(CO, Y3)] + topo), "h45")
    vi = VO - C.VIDRO["e"]
    for sg in (1, -1):
        f.poli([(sg * vi, C.Y_VIDRO), (sg * VO, C.Y_VIDRO), (sg * VO, C.Y_VIDRO + C.VIDRO["h"]),
                (sg * vi, C.Y_VIDRO + C.VIDRO["h"])], fill="#111", w=FINA)
    f.poli([(-T, YT), (-ce, YT), (-ce, YT + cp), (-ci, YT + cp), (-ci, YT), (ci, YT),
            (ci, YT + cp), (ce, YT + cp), (ce, YT), (T, YT), (T, H - TC), (T - TC, H),
            (-T + TC, H), (-T, H - TC)], "h135")
    ys = Y3 - C.SOQUETE["p"] + 1
    f.poli([(-9, ys), (9, ys), (9, Y3 + 4), (-9, Y3 + 4)], w=FINA, fill="#fff")
    tl = Y3 + 4 + 42
    lamp = [(-7, Y3 + 4), (-7, tl - 7)] + [(7 * math.cos(math.pi - i * math.pi / 12),
                                            tl - 7 + 7 * math.sin(math.pi - i * math.pi / 12))
                                           for i in range(13)] + [(7, Y3 + 4)]
    f.poli(lamp, w=FINA, fill="#fff", fechado=False)
    f.poli([(0, ys), (0, 0)], w=0.6, fechado=False, cor="#555")


def corte():
    s = ESCALA
    f = Folha(112.0, 140.0, s)
    f.origem(54.0, 132.0)
    f.eixo((0, -8), (0, H + 8))
    secao(f)
    cadeia = [0, Y1, Y2, Y3, YT, H]
    for y0, y1 in zip(cadeia, cadeia[1:]):
        f.cota_v(T + 22, y0, y1, ref_x=CO if y0 >= Y2 else B)
    f.cota_v(-T - 36, 0, H, ref_x=-T)
    f.cota_h(-18, -B, B, ref_y=0)
    f.cota_h(H + 16, -T, T, ref_y=H)
    xb = -T - 18
    for n, yb, alvo in [(7, 12, (0, 12)), (1, 46, (-B + 10, 46)), (2, 95, (-A + 8, 95)),
                        (3, 132, (-CO + 10, 132)), (6, 186, (-6, 186)),
                        (4, 226, (-VO + 1.5, 226)), (5, 282, (-T + 12, 282))]:
        f.balao(n, (xb, yb), alvo)
    return f.svg()


def gravar():
    BUILD.mkdir(exist_ok=True)
    for velho in ("superior.svg", "detalhe.svg"):
        (BUILD / velho).unlink(missing_ok=True)
    svg, info = vistas()
    (BUILD / "vistas.svg").write_text(svg, encoding="utf-8")
    (BUILD / "isometrica.svg").write_text(isometrica(), encoding="utf-8")
    (BUILD / "corte.svg").write_text(corte(), encoding="utf-8")
    return info


if __name__ == "__main__":
    gravar()
    print("  _build/vistas.svg, _build/isometrica.svg, _build/corte.svg")
