# Pranchas A3 — Luminária Laje

As três pranchas no esquema da **v5 da Vértebra**, a versão enviada ao Indumóveis
(`indumoveis-2027/pranchas/`, commit df7f1c5): mesmo grid, mesma composição, mesmo tamanho de texto,
sobre o modelo A3 do Indumóveis **sem as logos do concurso** (`_refs/prancha-a3-neutra.png`), para
outro salão.

- **P01 Conceitual:** coluna de texto de cada lado, imagem no centro.
- **P02 Técnica:** vistas frontal, lateral e superior no 1º diedro (1:2,5) com cotas gerais,
  isométrica, coluna de texto e indicadores.
- **P03 Complementar:** imagem em uso, apagada e detalhe, corte A-A (1:2,5) com a lista das peças.

```bash
python3 build_pranchas.py     # prancha-0N.html + laje-pranchas.pdf (Chrome headless)
```

- **Texto:** `pranchas-texto.md`, uma seção `###` por bloco. Edita-se lá, não no HTML.
- **Números:** os `{{nome}}` do texto saem de `cotas.py` (medidas, peso por volume × densidade,
  centro de massa, embalagem). Número sem fonte trava a montagem.
- **Desenho:** `desenho.py` gera das mesmas cotas as vistas e o corte (1:2,5) e a isométrica, em
  SVG na escala de impressão.
- **Portão:** todo bloco de texto tem de caber na caixa dele, medido no Chrome; se transborda, o
  PDF não é escrito.

## Estado em 20/11/2026

Versão **só madeira e vidro**: base, anel, corpo e tampo em freijó; difusor de vidro canelado. Saem o
concreto dos renders e o twist-lock de latão. No lugar do twist-lock, os módulos se encaixam por
espiga torneada e giram livres sobre o eixo, como na maquete 1:1. O vidro fica preso pelo peso do
tampo, que sai para a troca da lâmpada (LED G9, no lugar do LED integrado do memorial).

Pendências:

- **Cotas propostas, a conferir.** Saíram do memorial (~300 mm, base ~120 mm) e das proporções do
  render. Mudou em `cotas.py`, mudam o desenho e os números.
- **Renders provisórios.** `render1` (P01), `render3b` e `render4` (P03) ainda mostram concreto; a
  montagem avisa. Trocar em `IMAGENS`, no `build_pranchas.py`, quando houver render em madeira. O
  macro da junção (`render6a`, P03) já vale.
- **Ø90 do vidro** tem de bater com uma cúpula canelada comercial; achada a peça, ajustar `VIDRO`.
- Carimbo: autoria de Victor Costa e Anna Ji; categoria e modalidade iguais às da Vértebra.
