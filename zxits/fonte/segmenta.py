"""Divide cada página do deck ZXits (PNG 2160x3840) em faixas de conteúdo.

As faixas viram camadas animadas no vídeo (entram em sequência). Uma faixa é
um trecho contínuo de linhas que não são só cor de fundo; faixas separadas por
menos de GAP px são unidas, e o rodapé (abaixo de RODAPE) fica fixo.

Uso: python3 -I segmenta.py <pasta_png> <pasta_saida>
Gera <saida>/pNN_fundo.jpg, <saida>/pNN_bK.jpg, paginas.json e paginas.js.
"""
import json, sys, pathlib
import numpy as np
from PIL import Image

GAP = 56          # px: vão mínimo entre faixas
PAD = 10          # px de folga em cada faixa
RODAPE = 3560     # px: daí para baixo é rodapé, fica parado
MAX_FAIXAS = 6
TOL = 30

def faixas(img: np.ndarray, bg: np.ndarray):
    dif = np.abs(img[:RODAPE].astype(np.int16) - bg).sum(axis=2)
    cheia = (dif > TOL).sum(axis=1) > 3
    runs, y = [], 0
    while y < RODAPE:
        if cheia[y]:
            y0 = y
            while y < RODAPE and cheia[y]: y += 1
            runs.append([y0, y])
        y += 1
    if not runs: return []
    out = [runs[0]]
    for a, b in runs[1:]:
        if a - out[-1][1] < GAP: out[-1][1] = b
        else: out.append([a, b])
    out = [r for r in out if r[1] - r[0] > 12]
    while len(out) > MAX_FAIXAS:                 # une o menor vão
        k = min(range(len(out) - 1), key=lambda i: out[i + 1][0] - out[i][1])
        out[k][1] = out[k + 1][1]; del out[k + 1]
    return [[max(0, a - PAD), min(RODAPE, b + PAD)] for a, b in out]

def main(src, dst):
    src, dst = pathlib.Path(src), pathlib.Path(dst); dst.mkdir(parents=True, exist_ok=True)
    paginas = []
    for i, f in enumerate(sorted(src.glob('p-*.png')), 1):
        im = np.asarray(Image.open(f).convert('RGB'))
        bg = np.median(im[200:3500, 8:40].reshape(-1, 3), axis=0).astype(np.int16)
        # capa e páginas com fundo decorado: animam a página inteira
        decorada = i == 1 or (np.abs(im[:RODAPE, :40].astype(np.int16) - bg).sum(axis=2) > TOL).mean() > 0.02
        fs = [] if decorada else faixas(im, bg)
        fundo = im.copy()
        for a, b in fs: fundo[a:b] = bg.astype(np.uint8)
        nome = f'p{i:02d}'
        Image.fromarray(fundo).save(dst / f'{nome}_fundo.jpg', quality=92)
        camadas = []
        for k, (a, b) in enumerate(fs):
            Image.fromarray(im[a:b]).save(dst / f'{nome}_b{k}.jpg', quality=92)
            camadas.append({'arq': f'{nome}_b{k}.jpg', 'y': int(a), 'h': int(b - a)})
        paginas.append({'fundo': f'{nome}_fundo.jpg', 'bg': '#%02x%02x%02x' % tuple(bg), 'decorada': bool(decorada), 'camadas': camadas})
        print(nome, 'decorada' if decorada else [(c['y'], c['h']) for c in camadas])
    json.dump(paginas, open(dst / 'paginas.json', 'w'), indent=1)
    # o vídeo abre por file://, onde fetch de JSON é bloqueado: vai também como script
    (dst / 'paginas.js').write_text('window.PAGINAS = ' + json.dumps(paginas) + ';\n')

if __name__ == '__main__':
    main(*sys.argv[1:3])
