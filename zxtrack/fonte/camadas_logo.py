"""Separa um logo ZX (ondas + "ZX" + barra + sufixo) em camadas para animar.

Entrada: PNG com fundo transparente no padrão dos logos ZX: três ondas à
esquerda, as letras ZX, uma barra vertical e o sufixo (track, its...).
Saída: um PNG por camada, todos do tamanho do original (é só empilhar),
mais <prefixo>.json com a caixa de cada camada em fração da imagem.

Uso: python3 -I camadas_logo.py <logo.png> <pasta_saida> <prefixo> [cor1,cor2,cor3]

Com as cores (hex, da onda interna para a externa), as ondas são recoloridas em
tons sólidos e sai também <prefixo>_completo.png, o logo inteiro já recolorido.
"""
import json, sys, pathlib
from collections import deque
import numpy as np
from PIL import Image


def componentes(mask: np.ndarray):
    """Rotula componentes conexos (4-vizinhança) numa máscara reduzida."""
    h, w = mask.shape
    lab = np.zeros((h, w), np.int32)
    n = 0
    for y0, x0 in zip(*np.nonzero(mask)):
        if lab[y0, x0]:
            continue
        n += 1
        lab[y0, x0] = n
        q = deque([(y0, x0)])
        while q:
            y, x = q.popleft()
            for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= yy < h and 0 <= xx < w and mask[yy, xx] and not lab[yy, xx]:
                    lab[yy, xx] = n
                    q.append((yy, xx))
    return lab, n


def hex_rgb(h):
    h = h.lstrip('#')
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def main(src, dst, prefixo, cores=None):
    im = Image.open(src).convert('RGBA')
    a = np.asarray(im)
    H, W = a.shape[:2]
    f = 4                                            # rotula em 1/4 para ser rápido
    small = np.asarray(im.resize((W // f, H // f), Image.BILINEAR))[:, :, 3] > 40
    lab, n = componentes(small)
    comps = []
    for i in range(1, n + 1):
        ys, xs = np.nonzero(lab == i)
        if len(ys) < 30:
            continue
        cor = a[ys * f, xs * f, :3].mean(0)
        comps.append(dict(id=i, x0=xs.min(), x1=xs.max(), y0=ys.min(), y1=ys.max(),
                          larg=xs.max() - xs.min(), alt=ys.max() - ys.min()))
    barra = max((c for c in comps if c['alt'] > 6 * max(1, c['larg'])), key=lambda c: c['alt'])
    # as três ondas são os componentes mais à esquerda; ordem: interna -> externa
    ondas = sorted(sorted(comps, key=lambda c: c['x0'])[:3], key=lambda c: -c['x1'])
    ondas_ids = {c['id'] for c in ondas}
    grupos = {'onda1': [ondas[0]], 'onda2': [ondas[1]], 'onda3': [ondas[2]],
              'zx': [c for c in comps if c['id'] not in ondas_ids and c['x1'] < barra['x0']],
              'barra': [barra],
              'sufixo': [c for c in comps if c['x0'] > barra['x1']]}
    dst = pathlib.Path(dst); dst.mkdir(parents=True, exist_ok=True)
    # cada pixel vai para a camada do componente mais próximo (bordas suaves inteiras)
    grande = np.kron(lab, np.ones((f, f), np.int32))
    grande = np.pad(grande, ((0, H - grande.shape[0]), (0, W - grande.shape[1])), mode='edge')
    meta = {}
    cores = [hex_rgb(c) for c in cores.split(',')] if cores else None
    completo = np.zeros_like(a)
    for nome, cs in grupos.items():
        ids = [c['id'] for c in cs]
        x0 = min(c['x0'] for c in cs) * f - 2 * f; x1 = (max(c['x1'] for c in cs) + 3) * f
        y0 = min(c['y0'] for c in cs) * f - 2 * f; y1 = (max(c['y1'] for c in cs) + 3) * f
        sel = np.zeros((H, W), bool); sel[max(0, y0):y1, max(0, x0):x1] = True
        outros = np.isin(grande, [c['id'] for c in comps if c['id'] not in ids])
        camada = a.copy(); camada[:, :, 3] = np.where(sel & ~outros, a[:, :, 3], 0)
        if cores and nome.startswith('onda'):
            # tom sólido: a borda suave fica, a transparência da onda original sai
            al = camada[:, :, 3].astype(float)
            camada[:, :, :3] = cores[int(nome[-1]) - 1]
            camada[:, :, 3] = np.clip(al / max(1, al.max()) * 255, 0, 255).astype(np.uint8)
        # empilha a camada no logo completo (alfa "over")
        ca = camada[:, :, 3:4] / 255.0; ba = completo[:, :, 3:4] / 255.0
        oa = ca + ba * (1 - ca)
        rgb = (camada[:, :, :3] * ca + completo[:, :, :3] * ba * (1 - ca)) / np.maximum(oa, 1e-6)
        completo = np.dstack([rgb, oa * 255]).clip(0, 255).astype(np.uint8)
        Image.fromarray(camada).save(dst / f'{prefixo}_{nome}.png', optimize=True)
        meta[nome] = [round(max(0, x0) / W, 4), round(max(0, y0) / H, 4), round(min(W, x1) / W, 4), round(min(H, y1) / H, 4)]
    meta['aspecto'] = round(W / H, 5)
    if cores:
        Image.fromarray(completo).save(dst / f'{prefixo}_completo.png', optimize=True)
    json.dump(meta, open(dst / f'{prefixo}.json', 'w'), indent=1)
    print(prefixo, {k: v for k, v in meta.items()})


if __name__ == '__main__':
    main(*sys.argv[1:5])
