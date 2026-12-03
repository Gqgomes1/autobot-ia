# -*- coding: utf-8 -*-
"""Biblioteca partilhada da marca «IA em Foco»: cores, texto→caminhos SVG, símbolo e logótipo."""
import os
import uharfbuzz as hb
from uharfbuzz import DrawFuncs

AQUI = os.path.dirname(os.path.abspath(__file__))
FONTE_TITULO = os.path.join(AQUI, "fontes", "SpaceGrotesk-VariableFont_wght.ttf")
FONTE_TEXTO = os.path.join(AQUI, "fontes", "Inter-VariableFont.ttf")

CORES = {
    "noite": "#0A1226",     # fundo principal
    "ciano": "#22D3EE",     # acento (fundos escuros)
    "nevoa": "#F3F6FB",     # texto claro / fundos claros
    "ciano_fundo_claro": "#0E7490",  # acento para fundos claros (contraste >= 5:1)
    "apoio": "#9FB3CC",     # texto secundário em fundo escuro
}

_cache = {}


def _fonte(caminho, variacoes):
    chave = (caminho, tuple(sorted(variacoes.items())))
    if chave not in _cache:
        blob = hb.Blob.from_file_path(caminho)
        face = hb.Face(blob)
        font = hb.Font(face)
        font.set_variations(variacoes)
        _cache[chave] = (font, face.upem)
    return _cache[chave]


def _fmt(v):
    return ("%.2f" % v).rstrip("0").rstrip(".")


class _Pen:
    def __init__(self, sx, sy, dx, dy):
        self.p, self.sx, self.sy, self.dx, self.dy = [], sx, sy, dx, dy

    def _pt(self, x, y):
        return "%s %s" % (_fmt(self.dx + x * self.sx), _fmt(self.dy - y * self.sy))

    def moveTo(self, p): self.p.append("M" + self._pt(*p))
    def lineTo(self, p): self.p.append("L" + self._pt(*p))
    def curveTo(self, a, b, c): self.p.append("C" + self._pt(*a) + " " + self._pt(*b) + " " + self._pt(*c))
    def qCurveTo(self, a, b): self.p.append("Q" + self._pt(*a) + " " + self._pt(*b))
    def closePath(self): self.p.append("Z")


def _shape(texto, font):
    buf = hb.Buffer()
    buf.add_str(texto)
    buf.guess_segment_properties()
    hb.shape(font, buf, {"kern": True, "liga": True})
    return buf.glyph_infos, buf.glyph_positions


def largura(texto, tamanho, caminho=None, peso=700, opsz=None, tracking=0.0):
    caminho = caminho or FONTE_TITULO
    var = {"wght": peso}
    if caminho == FONTE_TEXTO:
        var["opsz"] = opsz or min(32, max(14, tamanho))
    font, upem = _fonte(caminho, var)
    infos, pos = _shape(texto, font)
    s = tamanho / upem
    return sum(p.x_advance for p in pos) * s + tracking * tamanho * len(infos)


def texto_path(texto, x, y, tamanho, cor, caminho=None, peso=700, anchor="start",
               opsz=None, tracking=0.0, extra=""):
    """Devolve (<path .../>, largura). y = linha de base. Texto convertido em curvas."""
    caminho = caminho or FONTE_TITULO
    var = {"wght": peso}
    if caminho == FONTE_TEXTO:
        var["opsz"] = opsz or min(32, max(14, tamanho))
    font, upem = _fonte(caminho, var)
    infos, pos = _shape(texto, font)
    s = tamanho / upem
    w = sum(p.x_advance for p in pos) * s + tracking * tamanho * len(infos)
    if anchor == "middle":
        x -= w / 2
    elif anchor == "end":
        x -= w
    cx = x
    partes = []
    for info, p in zip(infos, pos):
        pen = _Pen(s, s, cx + p.x_offset * s, y - p.y_offset * s)
        font.draw_glyph_with_pen(info.codepoint, pen)
        partes.append("".join(pen.p))
        cx += p.x_advance * s + tracking * tamanho
    return '<path d="%s" fill="%s" %s/>' % ("".join(partes), cor, extra), w


# ---------------------------------------------------------------- símbolo
def simbolo_corpo(escuro=True):
    """Símbolo no sistema de coordenadas 1024x1024 (sem <svg>)."""
    acento = CORES["ciano"] if escuro else CORES["ciano_fundo_claro"]
    letras = CORES["nevoa"] if escuro else CORES["noite"]
    cantos = ""
    for rot in (0, 90, 180, 270):
        cantos += ('<path d="M112 322 V152 a40 40 0 0 1 40 -40 H322" transform="rotate(%d 512 512)" '
                   'fill="none" stroke="%s" stroke-width="58" stroke-linecap="round" stroke-linejoin="round"/>' % (rot, acento))
    return (
        cantos +
        '<g transform="translate(-14 0)">'
        '<rect x="268" y="284" width="82" height="470" rx="41" fill="%s"/>'
        '<path d="M444 754 L592 316 L740 754" fill="none" stroke="%s" stroke-width="82" '
        'stroke-linecap="round" stroke-linejoin="round"/>'
        '<circle cx="592" cy="652" r="38" fill="%s"/>'
        '</g>' % (letras, letras, acento))


def simbolo_svg(escuro=True, fundo=None):
    bg = '<rect width="1024" height="1024" fill="%s"/>' % fundo if fundo else ""
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="1024" height="1024">'
            '<title>IA em Foco — símbolo</title>%s%s</svg>' % (bg, simbolo_corpo(escuro)))


def simbolo_em(x, y, tamanho, escuro=True):
    """Símbolo colocado em (x,y) com lado `tamanho` (o enquadramento 1024 inclui margem de ~8%)."""
    s = tamanho / 1024.0
    return '<g transform="translate(%s %s) scale(%s)">%s</g>' % (_fmt(x), _fmt(y), s, simbolo_corpo(escuro))


# ---------------------------------------------------------------- logótipo
def logo_grupo(x, y, altura, escuro=True):
    """Logótipo horizontal; (x,y) = canto superior esquerdo; devolve (svg, largura_total)."""
    acento = CORES["ciano"] if escuro else CORES["ciano_fundo_claro"]
    texto = CORES["nevoa"] if escuro else CORES["noite"]
    apoio = CORES["apoio"] if escuro else "#4A5B75"
    # o símbolo tem ~84/1024 de margem; compensa para alinhar visualmente
    lado = altura * 1.0
    sym = simbolo_em(x, y, lado, escuro)
    margem = lado * 84 / 1024
    tam = altura * 0.50
    base = y + altura / 2 + tam * 0.35
    cx = x + lado - margem + altura * 0.10
    p1, w1 = texto_path("IA", cx, base, tam, acento, peso=700)
    esp = tam * 0.28
    p2, w2 = texto_path("em", cx + w1 + esp, base, tam, apoio, peso=400)
    p3, w3 = texto_path("Foco", cx + w1 + esp + w2 + esp, base, tam, texto, peso=700)
    total = cx + w1 + esp + w2 + esp + w3 - x
    return sym + p1 + p2 + p3, total


def logo_svg(escuro=True, altura=300, pad=0):
    corpo, w = logo_grupo(pad, pad, altura, escuro)
    W, H = w + 2 * pad, altura + 2 * pad
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %s %s" width="%s" height="%s">'
            '<title>IA em Foco</title>%s</svg>' % (_fmt(W), _fmt(H), _fmt(W), _fmt(H), corpo)), W, H
