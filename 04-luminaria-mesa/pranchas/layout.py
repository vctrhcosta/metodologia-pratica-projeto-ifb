"""Mapa das três pranchas: grid, zonas e o que o edital pede em cada uma.

Fonte única do layout. `build_pranchas.py --wireframe` desenha só este mapa (caixas cinza com o
nome da zona, o item do edital e o orçamento de palavras); a montagem final compõe o conteúdo nas
mesmas zonas.

Grid: modular, à maneira de Müller-Brockmann (Grid Systems in Graphic Design, 1981), sobre a área
útil do modelo A3 (x 32–396, y 64–250, entre o título e o rodapé). 12 colunas de 26,67 mm
com medianiz de 4 mm; 6 linhas de 27,7 mm com entrelinha de 4 mm. Leitura em Z, igual nas três pranchas:
título no topo, imagem ou desenho dominante à esquerda, texto à direita, dados na última linha.
"""

# v5 (29/10/2026): sem o subtítulo da prancha 01, a área útil começa 13 mm abaixo do título (que
# termina em y ≈ 51), o mesmo vão de antes; as três pranchas usam o mesmo grid
# margem lateral de 10 mm dentro da moldura do modelo: a área útil vai de x = 32 a x = 396
X0, Y0 = 32.0, 64.0
X1 = 396.0
COL_G = 4.0
COL_W = (X1 - X0 - 11 * COL_G) / 12
ROW_G = 4.0
Y1 = 250.0     # fim da área útil: 12 mm de folga até o rodapé do modelo
ROW_H = (Y1 - Y0 - 5 * ROW_G) / 6


def zona(c0, c1, l0, l1):
    """(x, y, w, h) em mm das colunas c0..c1 e linhas l0..l1, numeradas a partir de 1."""
    x = X0 + (c0 - 1) * (COL_W + COL_G)
    y = Y0 + (l0 - 1) * (ROW_H + ROW_G)
    w = (c1 - c0 + 1) * COL_W + (c1 - c0) * COL_G
    h = (l1 - l0 + 1) * ROW_H + (l1 - l0) * ROW_G
    return x, y, w, h


# nome da zona: (colunas, linhas, item do edital ou critério, orçamento de palavras)
# v4 (28/10/2026): sem cards; texto corrido em colunas com intertítulo e fio; imagens em áreas
# reservadas até os renders ficarem prontos
PRANCHAS = {
    1: {
        "nome": "CONCEITUAL",
        "zonas": {
            "texto-a": ((1, 3), (1, 6), "apresentação · conceito com o tema · problemática e "
                        "estratégia · função e público-alvo", 160),
            "imagem":  ((4, 9), (1, 6), "perspectiva do produto (item 9)", 0),
            "texto-b": ((10, 12), (1, 6), "diferenciais · memorial descritivo com materiais e "
                        "acabamentos · sustentabilidade", 140),
        },
    },
    2: {
        "nome": "TÉCNICA",
        "zonas": {
            "vistas":  ((1, 5), (1, 6), "desenho técnico: vistas frontal, lateral e superior em 1:2,5, "
                        "1º diedro, cotas gerais", 15),
            "iso":     ((6, 8), (1, 6), "desenho técnico: perspectiva isométrica", 3),
            "direita": ((9, 12), (1, 5), "pontos relevantes · viabilidade econômica · tecnologias de "
                        "fabricação · viabilidade logística", 80),
            "dados":   ((9, 12), (6, 6), "indicadores: dimensões · peso estimado · materiais", 15),
        },
    },
    3: {
        "nome": "COMPLEMENTAR",
        "zonas": {
            "uso":     ((1, 5), (1, 6), "imagem 3D: acesa, no criado-mudo, na escala de uso", 10),
            "imagens": ((6, 8), (1, 6), "imagens 3D: apagada e o tampo sobre o vidro", 10),
            "corte":   ((9, 12), (1, 6), "desenho construtivo: corte A-A em 1:2,5, cotas e "
                        "balões · legenda das peças", 35),
        },
    },
}
