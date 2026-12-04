#!/usr/bin/env python3
"""
Troca o logo ZXits antigo (ondas sólidas) pelo logo no padrão da família ZX
nas páginas rasterizadas do deck (saída de segmenta.py).

Rodar sempre depois de segmenta.py:
    python3 -I troca_logo.py paginas ../../marca/logos/zxits

Páginas afetadas (imagens 4K, 2160 px de largura):
  - p01_fundo.jpg: capa, logo branco sobre o vermelho com grade.
    A área do logo antigo é refeita com um trecho limpo do próprio fundo,
    deslocado em 3 períodos da grade (360 px), para a grade continuar alinhada.
  - p13_b5.jpg: cartão branco de contato, logo vermelho. Área coberta de branco.

O logo novo é encaixado na mesma caixa do antigo: mesma altura, alinhado
à esquerda e centrado na vertical.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

PERIODO_GRADE = 360   # px entre as linhas da grade da capa (4K)
MARGEM = 14           # px além da caixa do logo antigo, para levar a borda suavizada

# página: (arquivo, região de busca, critério do logo antigo, versão nova, preenchimento)
ALVOS = {
    'capa': ('p01_fundo.jpg', (0, 0, 1300, 760), 'fundo', 'branco', 'grade'),
    'cta': ('p13_b5.jpg', (200, 0, 2000, 500), 'vermelho', 'vermelho', 'branco'),
}


def caixa_logo(img, regiao, criterio):
    """Caixa (x0, y0, x1, y1) do logo antigo dentro da região."""
    x0, y0, x1, y1 = regiao
    r = img[y0:y1, x0:x1].astype(int)
    if criterio == 'fundo':        # tudo que foge da cor de fundo
        fundo = np.median(r.reshape(-1, 3), axis=0)
        m = np.abs(r - fundo).sum(2) > 120
    else:                          # pixels vermelhos sobre branco
        m = (r[..., 0] > 150) & (r[..., 0] - r[..., 1] > 80)
    ys, xs = np.nonzero(m)
    if not len(xs):
        raise SystemExit(f'logo antigo não encontrado em {regiao}')
    return x0 + xs.min(), y0 + ys.min(), x0 + xs.max() + 1, y0 + ys.max() + 1


def logo_novo(pasta, versao, altura):
    """PNG da família recortado ao conteúdo e redimensionado para a altura pedida."""
    lg = Image.open(Path(pasta) / f'ZXits_familia-{versao}.png').convert('RGBA')
    lg = lg.crop(lg.getchannel('A').getbbox())
    return lg.resize((round(lg.width * altura / lg.height), altura), Image.LANCZOS)


def troca(paginas, logos, nome):
    arq, regiao, criterio, versao, preenche = ALVOS[nome]
    caminho = Path(paginas) / arq
    img = np.asarray(Image.open(caminho).convert('RGB')).copy()
    x0, y0, x1, y1 = caixa_logo(img, regiao, criterio)
    a, b = max(x0 - MARGEM, 0), max(y0 - MARGEM, 0)
    c, d = x1 + MARGEM, y1 + MARGEM
    if preenche == 'grade':
        dx = 3 * PERIODO_GRADE
        if c + dx > img.shape[1]:
            raise SystemExit('sem área limpa à direita para refazer a grade')
        img[b:d, a:c] = img[b:d, a + dx:c + dx]
    else:
        img[b:d, a:c] = 255
    base = Image.fromarray(img)
    lg = logo_novo(logos, versao, y1 - y0)
    base.paste(lg, (x0, y0), lg)
    base.save(caminho, quality=95)
    print(f'{arq}: logo antigo {x1 - x0}x{y1 - y0} em ({x0},{y0}) → família {lg.width}x{lg.height}')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    for nome in ALVOS:
        troca(sys.argv[1], sys.argv[2], nome)
