#!/usr/bin/env python3
"""
Troca, dentro de PDFs do ZXits, o logo antigo (ondas sólidas) pelo logo no
padrão da família ZX (ondas em 100 / 66 / 33 %). A troca é vetorial: o PDF
continua nítido em qualquer zoom e o resto da página não é tocado.

Uso:
    python3 -I troca_logo_pdf.py <logo_familia.svg> <saida_dir> <pdf> [<pdf> ...]

Como funciona
  Os decks foram gerados pelo Chrome a partir de HTML. Cada logo é um bloco
  "q <clip> q <escala> cm <cor> ... Q Q" cujo primeiro caminho é o da onda
  externa do SVG oficial do ZXits (922x384). O conteúdo desse bloco é
  substituído pelos caminhos do SVG da família (305,4x128, logo escala 3 para
  ocupar o mesmo espaço), mantendo posição, escala e recorte originais.

  Variantes, detectadas pela cor da onda no logo antigo:
    - ondas salmão (#ff7c70) sobre fundo escuro → ondas brancas 100/66/33 %,
      letras brancas (= ZXits_familia-branco);
    - tudo vermelho (#d03530) sobre fundo claro → ondas #D03530 / #E37573 66 % /
      #ED9B9A 33 %, letras #D03530 (= ZXits_familia-vermelho).
"""
import re
import sys
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from pypdf.generic import (DecodedStreamObject, DictionaryObject, FloatObject,
                           NameObject)

ASSINATURA = '90.750999 3.7696199 m'          # 1º ponto da onda externa no SVG antigo
ESCALA = 3                                     # 128 → 384 (altura do SVG antigo)

VARIANTES = {
    # cor da onda antiga: (cores das ondas interna→externa, opacidades, cor das letras)
    '1 .4863 .4392': (['1 1 1'] * 3, [1, .66, .33], '1 1 1'),
    '.8157 .2078 .1882': (['.8157 .2078 .1882', '.8902 .4588 .451', '.9294 .6078 .6039'],
                          [1, .66, .33], '.8157 .2078 .1882'),
}
ESTADOS = {1: '/ZXa100', .66: '/ZXa66', .33: '/ZXa33'}

NUM = r'-?\d*\.?\d+(?:e-?\d+)?'


def caminho_pdf(d, dx=0.0):
    """Converte um 'd' de SVG (comandos absolutos M L H V C Z) em operadores PDF."""
    tok = re.findall(r'[MLHVCZ]|' + NUM, d)
    ops, i, cmd, x, y = [], 0, None, 0.0, 0.0
    f = lambda v: f'{v:.4f}'.rstrip('0').rstrip('.')
    while i < len(tok):
        if tok[i] in 'MLHVCZ':
            cmd = tok[i]; i += 1
            if cmd == 'Z':
                ops.append('h'); continue
        n = lambda k: float(tok[i + k])
        if cmd in 'ML':
            x, y = n(0), n(1); i += 2
            ops.append(f'{f(x + dx)} {f(y)} {"m" if cmd == "M" else "l"}')
            if cmd == 'M':
                cmd = 'L'                       # coordenadas seguintes viram lineto
        elif cmd == 'H':
            x = n(0); i += 1; ops.append(f'{f(x + dx)} {f(y)} l')
        elif cmd == 'V':
            y = n(0); i += 1; ops.append(f'{f(x + dx)} {f(y)} l')
        elif cmd == 'C':
            p = [n(k) for k in range(6)]; i += 6; x, y = p[4], p[5]
            ops.append(' '.join(f(v + (dx if k % 2 == 0 else 0)) for k, v in enumerate(p)) + ' c')
        else:
            raise ValueError(f'comando SVG não suportado: {cmd}')
    return '\n'.join(ops)


def le_svg(svg):
    """Lista de caminhos (d, deslocamento x) na ordem do arquivo: 3 ondas, X, barra, Z, sufixo."""
    out = []
    for tag in re.findall(r'<path[^>]*>', Path(svg).read_text()):
        d = re.search(r'\bd="([^"]+)"', tag).group(1)
        t = re.search(r'translate\(([-\d.]+)', tag)
        out.append((d, float(t.group(1)) if t else 0.0))
    if len(out) != 9:
        raise SystemExit(f'esperava 9 caminhos no SVG da família, achei {len(out)}')
    return out


def logo_novo(caminhos, variante):
    ondas_cor, ondas_op, letra = VARIANTES[variante]
    linhas = [f'{ESCALA} 0 0 {ESCALA} 0 0 cm']
    for k, (d, dx) in enumerate(caminhos):
        cor, op = (ondas_cor[k], ondas_op[k]) if k < 3 else (letra, 1)
        linhas += [f'{cor} rg', f'{ESTADOS[op]} gs', caminho_pdf(d, dx), 'f']
    return '\n'.join(linhas) + '\n'


def troca_conteudo(c, caminhos):
    """Substitui todos os blocos de logo antigo do conteúdo. Devolve (conteúdo, n)."""
    n, pos = 0, 0
    while (i := c.find(ASSINATURA, pos)) >= 0:
        cm = c.rfind(' cm\n', 0, i)                         # escala/posição do logo antigo
        ini = cm + len(' cm\n')
        cor = re.match(r'(\S+ \S+ \S+) RG', c[ini:]).group(1)
        fim = c.find('\nQ\nQ', i)
        if cor not in VARIANTES or fim < 0:
            raise SystemExit(f'bloco de logo inesperado (cor {cor})')
        novo = logo_novo(caminhos, cor)
        c = c[:ini] + novo + c[fim + 1:]
        pos = ini + len(novo); n += 1
    return c, n


def garante_estados(writer, pagina):
    """Registra no recurso da página os estados gráficos de opacidade usados."""
    res = pagina['/Resources']
    gs = res.get('/ExtGState')
    gs = gs.get_object() if gs is not None else DictionaryObject()
    for op, nome in ESTADOS.items():
        gs[NameObject(nome)] = DictionaryObject({
            NameObject('/Type'): NameObject('/ExtGState'),
            NameObject('/ca'): FloatObject(op), NameObject('/CA'): FloatObject(op)})
    res[NameObject('/ExtGState')] = gs


def processa(svg, saida, pdf):
    caminhos = le_svg(svg)
    w = PdfWriter(clone_from=PdfReader(pdf))
    total = []
    for k, pg in enumerate(w.pages, 1):
        c = pg.get_contents().get_data().decode('latin1')
        if ASSINATURA not in c:
            continue
        c, n = troca_conteudo(c, caminhos)
        garante_estados(w, pg)
        s = DecodedStreamObject(); s.set_data(c.encode('latin1'))
        pg[NameObject('/Contents')] = w._add_object(s)
        pg.compress_content_streams()
        total.append(f'p{k}×{n}')
    dst = Path(saida) / Path(pdf).name
    with open(dst, 'wb') as fh:
        w.write(fh)
    print(f'{dst.name}: {", ".join(total) or "nenhum logo encontrado"}')


if __name__ == '__main__':
    if len(sys.argv) < 4:
        raise SystemExit(__doc__)
    Path(sys.argv[2]).mkdir(parents=True, exist_ok=True)
    for pdf in sys.argv[3:]:
        processa(sys.argv[1], sys.argv[2], pdf)
