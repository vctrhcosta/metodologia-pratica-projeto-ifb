"""Cotas da Laje: fonte única das medidas, do peso e dos números das pranchas.

Versão em madeira e vidro (20/11/2026): sai o concreto do render e o latão do twist-lock. Base,
anel, corpo e tampo em freijó maciço; difusor de vidro canelado. Os módulos se encaixam por espiga
torneada e giram livres sobre o eixo, como na maquete 1:1.

As cotas partem do memorial (altura ~300 mm, base ~120 × 120 mm) e das proporções do render; são
proposta, a conferir pelo autor. Mudou uma cota aqui, o desenho e os números das pranchas mudam
juntos na próxima montagem.

Eixo y para cima a partir do tampo da mesa; x a partir do eixo da peça; tudo em mm.
"""

import math

# módulos, de baixo para cima
BASE = {"l": 120.0, "h": 80.0}                  # bloco quadrado
ANEL = {"d": 100.0, "h": 30.0}                  # cilindro torneado, recuado: a sombra entre base e corpo
CORPO = {"l": 130.0, "h": 50.0, "chanfro": 15.0}  # chanfro 15 × 15 numa só aresta de cima
VIDRO = {"d": 90.0, "e": 3.0, "h": 116.0}       # cúpula cilíndrica canelada, comercial
TAMPO = {"l": 140.0, "h": 40.0, "chanfro": 3.0}  # a laje

ESPIGA = {"d": 30.0, "h": 10.0, "folga": 0.5}   # embaixo de anel e corpo; o furo de cima leva a folga
CANAL = {"di": 83.0, "de": 91.0, "p": 8.0}      # canal anelar do vidro, no corpo e no tampo
FURO_CABO = 12.0                                # passante, no eixo
CANAL_CABO = 8.0                                # 8 × 8 sob a base, do eixo até a face de trás
SOQUETE = {"d": 25.0, "p": 20.0}                # rebaixo do soquete G9 no topo do corpo

# alturas acumuladas
Y_ANEL = BASE["h"]
Y_CORPO = Y_ANEL + ANEL["h"]
Y_VIDRO = Y_CORPO + CORPO["h"] - CANAL["p"]     # o vidro assenta no fundo do canal
Y_TAMPO = Y_VIDRO + VIDRO["h"] - CANAL["p"]
ALTURA = Y_TAMPO + TAMPO["h"]
VAO = Y_TAMPO - (Y_CORPO + CORPO["h"])           # vidro à vista, entre corpo e tampo

# densidades, g/cm³: freijó (Cordia goeldiana), densidade aparente a 15 % de umidade, IPT;
# vidro sodocálcico, o das cúpulas comerciais
DENS = {"freijo": 0.59, "vidro": 2.5}

EMBALAGEM_FOLGA = (10.0, 15.0)                  # berço de papelão: lados, topo e fundo
SOBRA_BRUTO = 5.0                                # por face, no bloco bruto antes de usinar


def cil(d, h):
    return math.pi * (d / 2) ** 2 * h


def volumes():
    """Volume líquido de cada peça, mm³, e a altura do centro de massa dela."""
    e, c, s = ESPIGA, CANAL, SOQUETE
    canal = cil(c["de"], c["p"]) - cil(c["di"], c["p"])
    furo_esp = cil(e["d"] + e["folga"], e["h"])
    base = (BASE["l"] ** 2 * BASE["h"] - furo_esp - cil(FURO_CABO, BASE["h"] - e["h"])
            - CANAL_CABO ** 2 * BASE["l"] / 2)
    anel = (cil(ANEL["d"], ANEL["h"]) + cil(e["d"], e["h"]) - furo_esp
            - cil(FURO_CABO, ANEL["h"]))
    corpo = (CORPO["l"] ** 2 * CORPO["h"] - CORPO["chanfro"] ** 2 / 2 * CORPO["l"]
             + cil(e["d"], e["h"]) - canal - cil(s["d"], s["p"])
             - cil(FURO_CABO, CORPO["h"] - s["p"] + e["h"]))
    tampo = TAMPO["l"] ** 2 * TAMPO["h"] - canal - 4 * TAMPO["chanfro"] ** 2 / 2 * TAMPO["l"]
    vidro = cil(VIDRO["d"], VIDRO["h"]) - cil(VIDRO["d"] - 2 * VIDRO["e"], VIDRO["h"])
    return {
        "base": (base, "freijo", BASE["h"] / 2),
        "anel": (anel, "freijo", Y_ANEL + ANEL["h"] / 2),
        "corpo": (corpo, "freijo", Y_CORPO + CORPO["h"] / 2),
        "vidro": (vidro, "vidro", Y_VIDRO + VIDRO["h"] / 2),
        "tampo": (tampo, "freijo", Y_TAMPO + TAMPO["h"] / 2),
    }


def massas():
    """Massa de cada peça, g."""
    return {k: v / 1000 * DENS[m] for k, (v, m, _) in volumes().items()}


def numeros():
    """Os `{{nome}}` do texto das pranchas. Número sem fonte aqui trava a montagem."""
    vols, ms = volumes(), massas()
    total = sum(ms.values())
    cg = sum(ms[k] * vols[k][2] for k in ms) / total
    tomba = math.degrees(math.atan((BASE["l"] / 2) / cg))
    f_lado, f_alt = EMBALAGEM_FOLGA
    cx = TAMPO["l"] + 2 * f_lado
    cz = ALTURA + 2 * f_alt
    s = 2 * SOBRA_BRUTO
    bruto = ((BASE["l"] + s) ** 2 * (BASE["h"] + s)
             + (ANEL["d"] + s) ** 2 * (ANEL["h"] + ESPIGA["h"] + s)
             + (CORPO["l"] + s) ** 2 * (CORPO["h"] + ESPIGA["h"] + s)
             + (TAMPO["l"] + s) ** 2 * (TAMPO["h"] + s))
    virg = lambda v, n=1: f"{v:.{n}f}".replace(".", ",")
    return {
        "altura": f"{ALTURA:.0f}",
        "lado": f"{TAMPO['l']:.0f}",
        "base_l": f"{BASE['l']:.0f}",
        "vao": f"{VAO:.0f}",
        "vidro_d": f"{VIDRO['d']:.0f}",
        "espiga_d": f"{ESPIGA['d']:.0f}",
        "canal_p": f"{CANAL['p']:.0f}",
        "furo_cabo": f"{FURO_CABO:.0f}",
        "peso": virg(total / 1000),
        "peso_madeira": virg(sum(v for k, v in ms.items() if k != "vidro") / 1000),
        "peso_vidro": f"{ms['vidro']:.0f}",
        "cg": f"{cg:.0f}",
        "tombamento": f"{tomba:.0f}",
        "caixa": f"{cx:.0f} × {cx:.0f} × {cz:.0f}",
        "caixa_l": virg(cx * cx * cz / 1e6),
        "madeira_dm3": virg(bruto / 1e6),
    }


if __name__ == "__main__":
    for k, (v, m, y) in volumes().items():
        print(f"  {k:<6} {v / 1000:8.1f} cm³  {m:<6}  {massas()[k]:7.0f} g   y_cg {y:5.1f}")
    for k, v in numeros().items():
        print(f"  {k:<14}{v}")
