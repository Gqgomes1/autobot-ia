#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gera imagens de post da marca «IA em Foco» (PNG 1080x1080 e 1200x630).

Exemplo:
  python3 gerar_post.py --titulo "Exemplo: 5 ferramentas de IA para poupar tempo" \
      --categoria "Ferramentas" --saida exemplos/post_exemplo_1

Cria <saida>_1080x1080.png e <saida>_1200x630.png (e, com --svg, os SVG correspondentes).
Dependências: cairosvg, uharfbuzz  (pip install cairosvg uharfbuzz)
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import marca  # noqa: E402
from marca import CORES, FONTE_TEXTO, FONTE_TITULO, largura, texto_path, logo_grupo, _fmt  # noqa: E402

SLOGAN = "Notícias e ferramentas de IA, sem ruído"
HANDLE = "@iaemfoco_pt"

# parâmetros por formato
FORMATOS = {
    "1080x1080": dict(W=1080, H=1080, m=84, logo_h=92, tam_max=100, tam_min=44, area_top=300,
                      area_bot=900, cat=26, rodape=26, entre=0.0),
    "1200x630": dict(W=1200, H=630, m=64, logo_h=72, tam_max=70, tam_min=30, area_top=176,
                     area_bot=505, cat=20, rodape=20, entre=0.0),
}
ENTRELINHA = 1.12


def _quebrar(palavras, tam, larg_max):
    """Quebra por programação dinâmica (minimiza linhas desiguais). Devolve lista de linhas."""
    # palavras demasiado longas são partidas por carateres
    ws = []
    for p in palavras:
        while largura(p, tam) > larg_max and len(p) > 1:
            k = len(p)
            while k > 1 and largura(p[:k] + "-", tam) > larg_max:
                k -= 1
            ws.append(p[:k] + "-")
            p = p[k:]
        ws.append(p)
    n = len(ws)
    esp = largura(" ", tam)
    larg = [largura(w, tam) for w in ws]
    INF = float("inf")
    custo = [INF] * (n + 1)
    prev = [0] * (n + 1)
    custo[0] = 0
    for j in range(1, n + 1):
        w = -esp
        for i in range(j, 0, -1):
            w += larg[i - 1] + esp
            if w > larg_max:
                break
            folga = (larg_max - w) / larg_max
            c = 0 if j == n else folga ** 2
            if custo[i - 1] + c < custo[j]:
                custo[j] = custo[i - 1] + c
                prev[j] = i - 1
    if custo[n] == INF:
        return [" ".join(ws)]
    linhas, j = [], n
    while j > 0:
        i = prev[j]
        linhas.append(" ".join(ws[i:j]))
        j = i
    return linhas[::-1]


def ajustar_titulo(titulo, larg_max, alt_max, tam_max, tam_min):
    """Reduz o tamanho até caber; no mínimo, trunca com reticências. Devolve (tam, linhas)."""
    palavras = titulo.split()
    tam = tam_max
    while tam >= tam_min:
        linhas = _quebrar(palavras, tam, larg_max)
        if len(linhas) * tam * ENTRELINHA <= alt_max:
            return tam, linhas
        tam -= 2
    tam = tam_min
    linhas = _quebrar(palavras, tam, larg_max)
    max_l = max(1, int(alt_max // (tam * ENTRELINHA)))
    linhas = linhas[:max_l]
    ultima = linhas[-1].rstrip(" ,.;:-")
    while largura(ultima + "…", tam) > larg_max and " " in ultima:
        ultima = ultima.rsplit(" ", 1)[0]
    linhas[-1] = ultima + "…"
    return tam, linhas


def decoracao(W, H):
    """Retícula discreta a sair pelo canto superior direito."""
    cx, cy = W * 0.88, H * 0.20
    r = min(W, H) * 0.55
    out = ""
    for k, op in ((1.0, 0.10), (0.68, 0.08), (0.36, 0.06)):
        out += '<circle cx="%s" cy="%s" r="%s" fill="none" stroke="%s" stroke-opacity="%s" stroke-width="%s"/>' % (
            _fmt(cx), _fmt(cy), _fmt(r * k), CORES["ciano"], op, _fmt(max(2, W / 540)))
    out += '<circle cx="%s" cy="%s" r="%s" fill="%s" fill-opacity="0.18"/>' % (_fmt(cx), _fmt(cy), _fmt(W / 150), CORES["ciano"])
    return out


def compor_svg(titulo, categoria, fmt):
    f = FORMATOS[fmt]
    W, H, m = f["W"], f["H"], f["m"]
    larg_max = W - 2 * m
    cat_h = (f["cat"] * 2.2) if categoria else 0
    tam, linhas = ajustar_titulo(titulo, larg_max, (f["area_bot"] - f["area_top"]) - cat_h,
                                 f["tam_max"], f["tam_min"])
    bloco = len(linhas) * tam * ENTRELINHA + cat_h
    y0 = f["area_top"] + ((f["area_bot"] - f["area_top"]) - bloco) / 2
    partes = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">' % (W, H, W, H),
              '<rect width="%d" height="%d" fill="%s"/>' % (W, H, CORES["noite"]),
              decoracao(W, H)]
    lg, _ = logo_grupo(m - f["logo_h"] * 0.082, m - f["logo_h"] * 0.082, f["logo_h"], True)
    partes.append(lg)
    y = y0
    if categoria:
        barra_w = f["cat"] * 1.6
        base = y + f["cat"] * 0.9
        partes.append('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s"/>' % (
            m, _fmt(base - f["cat"] * 0.36), _fmt(barra_w), _fmt(f["cat"] * 0.14), _fmt(f["cat"] * 0.07), CORES["ciano"]))
        p, _ = texto_path(categoria.upper(), m + barra_w + f["cat"] * 0.6, base, f["cat"], CORES["ciano"],
                          caminho=FONTE_TEXTO, peso=600, tracking=0.14)
        partes.append(p)
        y += cat_h
    for i, ln in enumerate(linhas):
        base = y + i * tam * ENTRELINHA + tam * 0.86
        p, _ = texto_path(ln, m - tam * 0.04, base, tam, CORES["nevoa"], peso=700, tracking=-0.012)
        partes.append(p)
    # rodapé
    yb = H - m + f["rodape"] * 0.35
    partes.append('<rect x="%d" y="%s" width="%d" height="%s" fill="%s" fill-opacity="0.18"/>' % (
        m, _fmt(yb - f["rodape"] * 1.9), larg_max, _fmt(max(1.5, W / 700)), CORES["nevoa"]))
    p, _ = texto_path(SLOGAN, m, yb, f["rodape"], CORES["apoio"], caminho=FONTE_TEXTO, peso=400)
    partes.append(p)
    p, _ = texto_path(HANDLE, W - m, yb, f["rodape"], CORES["ciano"], caminho=FONTE_TEXTO, peso=600, anchor="end")
    partes.append(p)
    partes.append("</svg>")
    return "".join(partes)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Gera imagens de post «IA em Foco» (1080x1080 e 1200x630).")
    ap.add_argument("--titulo", required=True, help="Título do post (quebra de linha e tamanho automáticos)")
    ap.add_argument("--categoria", default="", help="Etiqueta opcional, ex.: Ferramentas, Notícias")
    ap.add_argument("--saida", required=True, help="Prefixo dos ficheiros de saída (sem extensão)")
    ap.add_argument("--svg", action="store_true", help="Guardar também os SVG")
    a = ap.parse_args(argv)
    import cairosvg
    titulo = " ".join(a.titulo.split())
    if not titulo:
        ap.error("o título não pode estar vazio")
    pasta = os.path.dirname(os.path.abspath(a.saida))
    os.makedirs(pasta, exist_ok=True)
    for fmt in FORMATOS:
        svg = compor_svg(titulo, a.categoria.strip(), fmt)
        destino = "%s_%s.png" % (a.saida, fmt)
        cairosvg.svg2png(bytestring=svg.encode("utf-8"), write_to=destino)
        print(destino)
        if a.svg:
            with open("%s_%s.svg" % (a.saida, fmt), "w", encoding="utf-8") as fh:
                fh.write(svg)


if __name__ == "__main__":
    main()
