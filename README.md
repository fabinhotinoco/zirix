# Apresentações ZX

Material comercial dos produtos ZX (ZXtrack, ZXbus, ZXflow, ZXits).

```
zxtrack/
  base/
    deck-atual/        deck atual (PPTX/PDF) e mapa do produto: referência de visual e conteúdo
  fonte/               código que gera todas as entregas (deck.html, render.mjs, musica.py)
  entregas/            versões finais para enviar
```

## Entregas do ZXtrack

| Arquivo | Formato | Uso |
|---|---|---|
| ZXtrack_Apresentacao.pdf | 16:9, 14 páginas, ~4 MB | Email (anexo) |
| ZXtrack_Apresentacao_Celular.pdf | 9:16, 14 páginas, ~4 MB | WhatsApp (documento), leitura no celular |
| ZXtrack_Apresentacao.pptx | 16:9, slides em imagem 4K | Apresentar no PowerPoint/Keynote/Google Slides |
| ZXtrack_Video_Desktop_4K.mp4 | 3840x2160, 45,6 s | Email/Drive por link, telão, LinkedIn |
| ZXtrack_Video_Celular_4K.mp4 | 2160x3840, 45,6 s | Stories, Reels, Status |
| ZXtrack_Video_WhatsApp_1080p.mp4 | 1080x1920, < 16 MB | Envio direto no WhatsApp |
| ZXtrack_Trilha_TechPulse.mp3 | 125 BPM, -14 LUFS | Trilha original (sem direitos de terceiros) |

- Arquivos acima de 25 MB não cabem como anexo no Gmail: envie o link do Drive/GitHub.
- No WhatsApp, use o vídeo 1080p: o app recomprime vídeos grandes e o 4K chega pior.
- O PPTX tem cada slide como imagem (não editável). Para editar texto, altere `fonte/deck.html` e gere de novo; o deck editável antigo segue em `base/deck-atual/`.
- Telas usadas: apenas as já desfocadas (dados de clientes ocultos). O slide do app está marcado "Em validação".

## Como gerar de novo

Requisitos: Node 18+ com Playwright (Chromium), ffmpeg, Python 3 com numpy.

```bash
cd zxtrack/fonte
node render.mjs previa h /tmp/previa              # PNG de cada slide para revisão
node render.mjs pdf h ../entregas/ZXtrack_Apresentacao.pdf
node render.mjs pdf v ../entregas/ZXtrack_Apresentacao_Celular.pdf
node render.mjs tempos tempos.json                # linha do tempo dos slides
python3 musica.py tempos.json /tmp/trilha_raw.wav # trilha sincronizada com os cortes
ffmpeg -i /tmp/trilha_raw.wav -af loudnorm=I=-14:TP=-1.0:LRA=9 -ar 48000 /tmp/trilha.wav
node render.mjs video h 2 30 ../entregas/ZXtrack_Video_Desktop_4K.mp4 /tmp/trilha.wav
node render.mjs video v 2 30 ../entregas/ZXtrack_Video_Celular_4K.mp4 /tmp/trilha.wav
node render.mjs video v 1 30 ../entregas/ZXtrack_Video_WhatsApp_1080p.mp4 /tmp/trilha.wav --max-mb 15
```

O texto e a duração de cada slide estão na lista `SLIDES` em `deck.html`. As durações são múltiplos
da batida (125 BPM), então os cortes caem no tempo da música; se mudar durações, rode `tempos` e a
trilha de novo. O vídeo é desenhado quadro a quadro (`window.render(t)`), então o resultado é
idêntico em qualquer máquina.
