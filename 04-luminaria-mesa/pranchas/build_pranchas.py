#!/usr/bin/env python3
"""Monta as três pranchas A3 da Laje no esquema da v5 da Vértebra, a versão enviada ao Indumóveis.

Mesma composição da v5 (`indumoveis-2027/pranchas/build_pranchas.py`, commit df7f1c5):
  - P01: uma coluna de texto de cada lado e a imagem no centro;
  - P02: vistas no 1º diedro com cotas gerais, isométrica, coluna de texto e indicadores;
  - P03: imagem em uso, apagada e detalhe, e o corte A-A com a lista das peças.

Fontes, nenhuma digitada aqui:
  - texto: `pranchas-texto.md`, uma seção `###` por bloco sob `## Prancha NN`;
  - números `{{nome}}` no texto: `cotas.py` (medidas, volume × densidade, embalagem);
  - desenho: `desenho.py` (vistas e corte em 1:2,5, isométrica), gerado das mesmas cotas;
  - zonas: `layout.py`, o grid de 12 × 6 da v5;
  - imagens: renders de `../imagens/render/` (ver IMAGENS);
  - fundo: `_refs/prancha-a3-neutra.png`, o modelo A3 do Indumóveis sem as logos do concurso.

Escreve `prancha-01.html` a `prancha-03.html`, `laje-pranchas.pdf` (Chrome headless) e prévias PNG
em `_build/` (ignorado pelo git). Portão: cada bloco de texto tem de caber na caixa dele; o que
transborda é listado e o PDF não é escrito.

    python3 build_pranchas.py

No Windows: CHROME aponta para o Chrome ou o Edge; PYTHONUTF8=1; poppler no PATH.
"""

import html
import json
import os
import re
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

import cotas      # noqa: E402
import desenho    # noqa: E402
import layout     # noqa: E402

BUILD = AQUI / "_build"
PERFIL = [f"--user-data-dir={BUILD / 'perfil-headless'}"]
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
FUNDO = "_refs/prancha-a3-neutra.png"

# Os renders de 2026-1 mostram base e corpo de concreto e o twist-lock de latão; a versão atual é
# só madeira e vidro. Até haver renders novos, os marcados como provisórios seguem aqui e a
# montagem avisa. O macro da junção (madeira e vidro) já vale.
RENDER = "../imagens/render/"
IMAGENS = {
    "perspectiva": (RENDER + "render1-hero-apagada.jpeg", "55% 50%", True),
    "uso":         (RENDER + "render3b-ambiente-noturna-criado-mudo-v2.jpeg", "54% 50%", True),
    "apagada":     (RENDER + "render4-ambiente-diurna-aparador.jpeg", "47% 50%", True),
    "detalhe":     (RENDER + "render6a-macro-juncao-madeira-vidro.jpeg", "50% 50%", False),
}

CARIMBO = {
    "aluno": "Victor Costa e Anna Ji",
    "orientador": "Fernanda Torres",
    "instituicao": "Instituto Federal de Brasília",
    "projeto": "Luminária Laje",
    "categoria": "Estudante",
    "modalidade": "Objetos Decorativos",
    "unidade": "mm",
    "data": "11/2026",
}
# posição do valor de cada campo do carimbo, em mm (os mesmos da Vértebra): fim do rótulo no
# modelo (pdftotext -bbox, pt × 420/1190,25) + 1,5 mm; y é a linha de base do rótulo
PT = 420 / 1190.25
CAMPOS = {
    "projeto": (637.36, 762.63), "categoria": (842.43, 762.63), "unidade": (956.11, 762.63),
    "escala": (993.16, 762.63), "data": (1045.12, 762.63), "aluno": (84.14, 790.70),
    "orientador": (382.42, 790.70), "instituicao": (670.03, 790.70),
    "modalidade": (848.99, 790.70), "prancha": (1053.61, 790.70),
}
# fios acima da primeira linha do carimbo, como na v5 da Vértebra
FIOS_RODAPE = [(218.2, 356.8), (364.4, 405.5)]
Y_FIO_RODAPE = 762.63 * 420 / 1190.25 - 4.2
RESPIRO = 4.0   # recuo do texto do lado da imagem ou da coluna vizinha: medianiz de 8 mm


def url(caminho):
    return Path(caminho).resolve().as_uri()


def secoes(caminho, nums):
    """`{prancha: {titulo: markdown}}` das seções `###` sob cada `## Prancha NN`, com os números."""
    texto = caminho.read_text(encoding="utf-8").split("\n---\n", 1)[1]

    def troca(m):
        if m.group(1) not in nums:
            raise SystemExit(f"{caminho.name}: número sem fonte: {{{{{m.group(1)}}}}}")
        return nums[m.group(1)]
    out = {}
    for bloco_ in re.split(r"^## Prancha (\d+)\s*$", texto, flags=re.M)[1:]:
        if bloco_.strip().isdigit():
            atual = out.setdefault(int(bloco_), {})
            continue
        partes = re.split(r"^### (.+)$", bloco_.split("\n---\n")[0], flags=re.M)
        for titulo, corpo in zip(partes[1::2], partes[2::2]):
            atual[titulo.strip()] = re.sub(r"\{\{(\w+)\}\}", troca, corpo.strip())
    return out


def itens_dados(texto_md):
    """Linhas `- valor | rótulo` de uma seção de dados."""
    return [tuple(x.strip() for x in l[2:].split("|", 1)) for l in texto_md.splitlines()
            if l.startswith("- ")]


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"(?<!\w)_(.+?)_(?!\w)", r"<em>\1</em>", s)
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)


def md(texto):
    """Markdown mínimo: parágrafos, listas, listas numeradas, negrito, itálico."""
    out = []
    for b in re.split(r"\n\s*\n", texto.strip()):
        linhas = [l.strip() for l in b.split("\n")]
        if linhas[0].startswith("- ") or re.match(r"^\d+\. ", linhas[0]):
            tag = "ul" if linhas[0].startswith("- ") else "ol"
            itens, atual = [], ""
            for l in linhas:
                if l.startswith("- ") or re.match(r"^\d+\. ", l):
                    if atual:
                        itens.append(atual)
                    atual = re.sub(r"^(- |\d+\. )", "", l)
                else:
                    atual += " " + l
            itens.append(atual)
            out.append(f"<{tag}>" + "".join(f"<li>{inline(i)}</li>" for i in itens) + f"</{tag}>")
        else:
            out.append(f"<p>{inline(' '.join(linhas))}</p>")
    return "\n".join(out)


def so_texto(texto_md):
    return md(texto_md)[3:-4]


CSS = """
@font-face { font-family: Inter; font-weight: 100 900;
             src: url("../../../../../roster/identidade/comunicacao-interna/fontes/Inter-Variable.ttf"),
                  local("Inter Variable"), local("Inter") }
@page { size: 420mm 297mm; margin: 0 }
* { box-sizing: border-box; margin: 0; padding: 0 }
html, body { width: 420mm; height: 297mm; background: #fff }
body { position: relative; font-family: Inter, sans-serif; color: #111;
       font-size: 10pt; line-height: 1.35 }
.fundo { position: absolute; left: 0; top: 0; width: 420mm; height: 297mm }
.caixa { position: absolute; overflow: hidden }
/* título alinhado à direita da área útil (x = 396), como na v5 */
.titulo { position: absolute; right: 24mm; top: 26mm; font-size: 72pt; font-weight: 300;
          letter-spacing: -0.03em; line-height: 1; text-align: right }
.secao { position: absolute; right: 24mm; top: 15.5mm; font-size: 8pt; font-weight: 500;
         letter-spacing: 0.04em; text-align: right }
img.foto { position: absolute; object-fit: cover }
img.desenho { position: absolute; display: block }
.leg { position: absolute; font-size: 8pt; line-height: 1.3; color: #444 }
.campo { position: absolute; font-size: 7.5pt; white-space: nowrap }
.fio-rodape { position: absolute; height: 0; border-top: 0.2mm solid #797b7b }
/* v4/v5 da Vértebra: sem cards. Quatro níveis: título, intertítulo com fio, corpo, legenda */
.col { font-size: 9.5pt; line-height: 1.42 }
.col b { font-weight: 600 }
.bl + .bl { margin-top: 9mm }
.bl h3 { font-size: 7pt; font-weight: 600; letter-spacing: 0.09em; text-transform: uppercase;
         border-top: 0.25mm solid #111; padding-top: 1.5mm; margin-bottom: 2.4mm }
.bl p + p, .bl p + ul, .bl ul + p, .bl ol + p { margin-top: 2mm }
.bl ul, .bl ol { padding-left: 4.2mm } .bl li + li { margin-top: 1.2mm }
.bl ul.pecas { list-style: none; padding-left: 0 } .bl ul.pecas li + li { margin-top: 0.6mm }
.bl ul.pecas.duas { columns: 2; column-gap: 6mm } .bl ul.pecas.duas li { break-inside: avoid }
.indicadores { position: absolute; display: flex; flex-direction: column; gap: 4.5mm }
.dado b { display: block; font-size: 15pt; font-weight: 300; letter-spacing: -0.02em;
          line-height: 1; color: #855233 }
.dado span { display: block; font-size: 8pt; color: #444; margin-top: 1.2mm }
"""


def Z(n, nome):
    (c0, c1), (l0, l1), _, _ = layout.PRANCHAS[n]["zonas"][nome]
    return layout.zona(c0, c1, l0, l1)


def carimbo(prancha, escala):
    vals = dict(CARIMBO, prancha=f"{prancha:02d}/03", escala=escala)
    out = [f'<div class="fio-rodape" style="left:{a}mm;top:{Y_FIO_RODAPE:.2f}mm;width:{b - a:.1f}mm"></div>'
           for a, b in FIOS_RODAPE]
    out += [f'<div class="campo" style="left:{x * PT + 1.5:.2f}mm;top:{y * PT - 3.1:.2f}mm">'
            f'{html.escape(vals[k])}</div>' for k, (x, y) in CAMPOS.items()]
    return "\n".join(out)


def caixa(x, y, w, h, corpo, cls="", ident=""):
    return (f'<div class="caixa {cls}" data-caixa="{ident}" style="left:{x:.2f}mm;top:{y:.2f}mm;'
            f'width:{w:.2f}mm;height:{h:.2f}mm">{corpo}</div>')


def foto(chave, x, y, w, h):
    src, pos, _ = IMAGENS[chave]
    return (f'<img class="foto" src="{src}" style="left:{x:.2f}mm;top:{y:.2f}mm;width:{w:.2f}mm;'
            f'height:{h:.2f}mm;object-position:{pos}">')


def svg(nome, x, y):
    """SVG de `_build/` no tamanho próprio dele, em mm: é isso que mantém a escala do desenho."""
    m = re.search(r'width="([\d.]+)mm" height="([\d.]+)mm"', (BUILD / nome).read_text(encoding="utf-8"))
    w, h = float(m.group(1)), float(m.group(2))
    return (f'<img class="desenho" src="_build/{nome}" style="left:{x:.2f}mm;top:{y:.2f}mm;'
            f'width:{w}mm;height:{h}mm">'), w, h


def leg(texto, x, y, w):
    return f'<div class="leg" style="left:{x:.2f}mm;top:{y:.2f}mm;width:{w:.2f}mm">{texto}</div>'


def bloco(titulo, corpo_html):
    """Intertítulo com fio e o corpo logo abaixo: a unidade de texto das três pranchas."""
    return f'<section class="bl"><h3>{html.escape(titulo)}</h3>{corpo_html}</section>'


def indicadores(itens, x, y, w):
    """Dimensões, peso e materiais como indicadores: valor e rótulo, sem caixa, presos à base."""
    corpo = "".join(f'<div class="dado"><b>{html.escape(v)}</b><span>{html.escape(r)}</span></div>'
                    for v, r in itens)
    return (f'<div class="indicadores" style="left:{x:.2f}mm;bottom:{297 - y:.2f}mm;width:{w:.2f}mm">'
            f'{corpo}</div>')


def pagina(n, nome, escala, corpo):
    return (f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">'
            f'<title>Laje — Prancha {n:02d}</title><style>{CSS}</style></head><body>'
            f'<img class="fundo" src="{FUNDO}">'
            f'<div class="secao">{n:02d} {nome}</div><div class="titulo">Luminária Laje</div>'
            f'{corpo}{carimbo(n, escala)}</body></html>')


def prancha_01(s):
    """Imagem no centro; uma coluna de texto de cada lado."""
    x, y, w, h = Z(1, "texto-a")
    corpo = caixa(x, y, w - RESPIRO, h, "".join(bloco(k, md(s[k])) for k in
                  ("Conceito", "Problemática e estratégia", "Função e público-alvo")),
                  cls="col", ident="coluna A")
    x, y, w, h = Z(1, "imagem")
    x, w = x + RESPIRO, w - 2 * RESPIRO
    corpo += foto("perspectiva", x, y, w, h - 7)
    corpo += leg(so_texto(s["Legenda da imagem"]), x, y + h - 4.5, w)
    x, y, w, h = Z(1, "texto-b")
    corpo += caixa(x + RESPIRO, y, w - RESPIRO, h, "".join(bloco(k, md(s[k])) for k in
                   ("Diferenciais", "Memorial descritivo", "Sustentabilidade")),
                   cls="col", ident="coluna B")
    return corpo


def prancha_02(s, leg_vistas):
    """Vistas (1º diedro, 1:2,5) | isométrica | texto e indicadores."""
    x, y, w, h = Z(2, "vistas")
    img, _, _ = svg("vistas.svg", x, y)
    corpo = img + leg(so_texto(s["Legenda das vistas"]), x + leg_vistas["x"], y + leg_vistas["y"],
                      w - leg_vistas["x"])
    x, y, w, h = Z(2, "iso")
    _, iw, ih = svg("isometrica.svg", 0, 0)
    ix = x + (w - iw) / 2
    img, _, _ = svg("isometrica.svg", ix, y)
    corpo += img + leg(so_texto(s["Legenda da isométrica"]), ix, y + ih + 4, iw)
    x, y, w, h = Z(2, "direita")
    corpo += caixa(x + RESPIRO, y, w - RESPIRO, h, "".join(bloco(k, md(s[k])) for k in
                   ("Pontos relevantes", "Viabilidade econômica", "Tecnologias de fabricação",
                    "Viabilidade logística")), cls="col", ident="coluna da direita")
    x, y, w, h = Z(2, "dados")
    corpo += indicadores(itens_dados(s["Dados"]), x + RESPIRO, y + h, w - RESPIRO)
    return corpo


def prancha_03(s):
    """Em uso, acesa (a imagem grande) | apagada e detalhe | corte A-A em 1:2,5 e peças."""
    x, y, w, h = Z(3, "uso")
    corpo = foto("uso", x, y, w, h - 7)
    corpo += leg(so_texto(s["Legenda em uso"]), x, y + h - 4.5, w)

    x, y, w, h = Z(3, "imagens")
    x, w = x + RESPIRO, w - RESPIRO
    ah = 96
    corpo += foto("apagada", x, y, w, ah)
    corpo += leg(so_texto(s["Legenda apagada"]), x, y + ah + 2.5, w)
    by = y + ah + 10
    bh = y + h - 7 - by
    corpo += foto("detalhe", x, by, w, bh)
    corpo += leg(so_texto(s["Legenda do detalhe"]), x, by + bh + 2.5, w)

    x, y, w, h = Z(3, "corte")
    x, w = x + RESPIRO, w - RESPIRO
    img, _, ch = svg("corte.svg", x, y)
    corpo += img + leg(so_texto(s["Legenda do corte"]), x, y + ch + 2.5, w)
    py = y + ch + 12
    pecas = "".join(f"<li>{inline(p.strip())}</li>" for p in so_texto(s["Legenda das peças"]).split("·"))
    corpo += caixa(x, py, w, y + h - py, bloco("Peças", f'<ul class="pecas duas">{pecas}</ul>'),
                   cls="col", ident="peças")
    return corpo


def chrome(*args, **kw):
    return subprocess.run([CHROME, "--headless=new", *PERFIL, "--disable-gpu", *args], **kw)


def main():
    BUILD.mkdir(exist_ok=True)
    nums = cotas.numeros()
    leg_vistas = desenho.gravar()
    t = secoes(AQUI / "pranchas-texto.md", nums)
    paginas = [pagina(1, "CONCEITUAL", "N/A", prancha_01(t[1])),
               pagina(2, "TÉCNICA", "1:2,5", prancha_02(t[2], leg_vistas)),
               pagina(3, "COMPLEMENTAR", "1:2,5", prancha_03(t[3]))]
    arquivos = []
    for i, p in enumerate(paginas, 1):
        f = AQUI / f"prancha-{i:02d}.html"
        f.write_text(p, encoding="utf-8")
        arquivos.append(f)

    # portão: transbordo de caixa, medido no Chrome. Sonda que não responde também é falha: sem
    # isso, um Chrome que não abre deixaria passar tudo
    falhas = []
    js = ("[...document.querySelectorAll('.caixa')].filter(e=>e.scrollHeight>e.clientHeight+1"
          "||e.scrollWidth>e.clientWidth+1).map(e=>e.dataset.caixa)")
    for f in arquivos:
        sonda = f.with_suffix(".sonda.html")
        sonda.write_text(f.read_text(encoding="utf-8").replace(
            "</body>", f"<script>document.title=JSON.stringify({js})</script></body>"), encoding="utf-8")
        dom = chrome("--virtual-time-budget=4000", "--dump-dom", url(sonda),
                     capture_output=True, text=True, encoding="utf-8").stdout or ""
        sonda.unlink()
        m = re.search(r"<title>(\[.*?\])</title>", dom)
        if not m:
            falhas.append(f"{f.name}: a sonda não respondeu")
            continue
        falhas += [f"{f.name}: texto transborda a caixa — {c}" for c in json.loads(html.unescape(m.group(1)))]
    if falhas:
        for x in falhas:
            print(f"  FALHA  {x}")
        sys.exit(1)

    pdfs = []
    for f in arquivos:
        pdf = BUILD / f.with_suffix(".pdf").name
        chrome("--no-pdf-header-footer", "--virtual-time-budget=6000", f"--print-to-pdf={pdf}", url(f),
               check=True, capture_output=True)
        pdfs.append(str(pdf))
        subprocess.run(["pdftoppm", "-r", "80", "-png", "-singlefile", str(pdf), str(BUILD / f.stem)],
                       check=True, capture_output=True)
    saida = AQUI / "laje-pranchas.pdf"
    subprocess.run(["pdfunite", *pdfs, str(saida)], check=True)
    print(f"  {saida.name}  ({len(pdfs)} pranchas)")
    for k, v in nums.items():
        print(f"  {k:<14}{v}")
    prov = [Path(src).name for src, _, p in IMAGENS.values() if p]
    if prov:
        print("  AVISO  imagens provisórias (render com concreto e latão): " + ", ".join(prov))


if __name__ == "__main__":
    main()
