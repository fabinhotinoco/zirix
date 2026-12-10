# Apresentações ZX

Material comercial dos produtos ZX (ZXtrack, ZXbus, ZXflow, ZXits).

```
zxtrack/
  base/
    deck-atual/        deck atual (PPTX/PDF) e mapa do produto: referência de visual e conteúdo
  fonte/               código que gera todas as entregas (deck.html, render.mjs, musica.py)
  entregas/            versões finais para enviar
zxits/
  essencial/           ZXits Essencial (fretamento, intermunicipal, rodoviário): deck, vídeos e fonte
  base/
    deck-atual/        deck comercial ZXits para operadoras (PDF WhatsApp 9:16 e email 16:9)
    identidade/        logos e identidade (subir aqui SVG/PNG oficiais)
  fonte/               vídeo animado a partir do PDF (segmenta.py, video.html, paginas/, assets/)
  entregas/            vídeos finais
```

## Padrão de todas as peças

- Todo vídeo e toda apresentação terminam com o logo do sistema. Nos vídeos o logo é
  animado: o "ZX" aparece, as três ondas saem como sinal e seguem pulsando no tempo da
  música, a barra sobe e o sufixo se revela; depois o lema e "uma solução Zirix".
- Cada produto tem a versão completa e uma versão de ~15 s (capa, 3 telas, CTA e logo)
  para anúncios, Status e Reels, que retém mais.
- Trilha: Tech Pulse (original, 125 BPM), gerada para cada roteiro, com os cortes no tempo.

## Vídeos para celular (4K, 9:16)

| Produto | Arquivo | Duração |
|---|---|---|
| ZXtrack | zxtrack/entregas/ZXtrack_Video_Celular_4K.mp4 | 49,4 s |
| ZXtrack | zxtrack/entregas/ZXtrack_Video_15s_Celular_4K.mp4 | 15,4 s |
| ZXits | zxits/entregas/ZXits_Video_Celular_4K.mp4 | 61,4 s |
| ZXits | zxits/entregas/ZXits_Video_15s_Celular_4K.mp4 | 15,4 s |
| ZXits Essencial | zxits/essencial/entregas/ZXits_Essencial_Video_Celular_4K.mp4 | ver README da pasta |
| ZXits Essencial | zxits/essencial/entregas/ZXits_Essencial_Video_15s_Celular_4K.mp4 | 15,4 s |

Cada um tem a versão 1080p para enviar direto no WhatsApp (`*_WhatsApp_1080p.mp4`, < 16 MB).

## Entregas do ZXtrack

| Arquivo | Formato | Uso |
|---|---|---|
| ZXtrack_Apresentacao.pdf | 16:9, 15 páginas, ~4 MB | Email (anexo) |
| ZXtrack_Apresentacao_Celular.pdf | 9:16, 15 páginas, ~4 MB | WhatsApp (documento), leitura no celular |
| ZXtrack_Apresentacao.pptx | 16:9, slides em imagem 4K | Apresentar no PowerPoint/Keynote/Google Slides |
| ZXtrack_Video_Desktop_4K.mp4 | 3840x2160, 49,4 s | Email/Drive por link, telão, LinkedIn |
| ZXtrack_Video_Celular_4K.mp4 | 2160x3840, 49,4 s | Stories, Reels, Status |
| ZXtrack_Video_WhatsApp_1080p.mp4 | 1080x1920, < 16 MB | Envio direto no WhatsApp |
| ZXtrack_Video_15s_Celular_4K.mp4 | 2160x3840, 15,4 s | Anúncios, Status, Reels |
| ZXtrack_Video_15s_WhatsApp_1080p.mp4 | 1080x1920, 15,4 s | Status e envio no WhatsApp |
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
node render.mjs tempos tempos.json h              # linha do tempo dos slides
python3 musica.py tempos.json /tmp/trilha_raw.wav # trilha sincronizada com os cortes
ffmpeg -i /tmp/trilha_raw.wav -af loudnorm=I=-14:TP=-1.0:LRA=9 -ar 48000 /tmp/trilha.wav
node render.mjs video h 2 30 ../entregas/ZXtrack_Video_Desktop_4K.mp4 /tmp/trilha.wav
node render.mjs video v 2 30 ../entregas/ZXtrack_Video_Celular_4K.mp4 /tmp/trilha.wav
node render.mjs video v 1 30 ../entregas/ZXtrack_Video_WhatsApp_1080p.mp4 /tmp/trilha.wav --max-mb 15
# versão de 15 s: mesma sequência com --corte 15 (tempos, trilha e vídeos)
node render.mjs tempos /tmp/t15.json v --corte 15
python3 musica.py /tmp/t15.json /tmp/t15_raw.wav   # + loudnorm como acima
node render.mjs video v 2 30 ../entregas/ZXtrack_Video_15s_Celular_4K.mp4 /tmp/t15.wav --corte 15
```

O logo (capa e fecho animado) vem do SVG oficial `marca/logos/zxtrack/zxtrack.svg`, renderizado
em branco sólido a 3112×1024 (`assets/zxtrack_logo_oficial.png`) e separado em camadas em
`fonte/assets/logo/`. As ondas usam a paleta aprovada (vermelho oficial Zirix em tons sólidos para fundo escuro):
interna `#ec4a42`, meio `#d03530`, externa `#a32823`.

```bash
python3 -I camadas_logo.py assets/zxtrack_logo_oficial.png assets/logo zxtrack "#ec4a42,#d03530,#a32823"
```

O texto e a duração de cada slide estão na lista `SLIDES` em `deck.html`. As durações são múltiplos
da batida (125 BPM), então os cortes caem no tempo da música; se mudar durações, rode `tempos` e a
trilha de novo. O vídeo é desenhado quadro a quadro (`window.render(t)`), então o resultado é
idêntico em qualquer máquina.

## ZXits: como gerar de novo

O vídeo do ZXits anima as 13 páginas do deck de WhatsApp (`zxits/base/`), sem redesenhar:
`segmenta.py` corta cada página em faixas de conteúdo (título, tela, texto, cartões) e
`video.html` faz as faixas entrarem em sequência, no tempo da música. Usa o mesmo
`render.mjs` e o mesmo `musica.py` do ZXtrack.

```bash
cd zxits/fonte
pdftoppm -r 192 -png ../base/deck-atual/ZXits_Comercial_Operadores_2026-11_WhatsApp.pdf /tmp/zxits/p   # 2160x3840
python3 segmenta.py /tmp/zxits paginas
python3 troca_logo.py paginas ../../marca/logos/zxits   # logo antigo → padrão da família ZX
node ../../zxtrack/fonte/render.mjs tempos tempos.json v --deck video.html
python3 ../../zxtrack/fonte/musica.py tempos.json /tmp/zxits_raw.wav
ffmpeg -i /tmp/zxits_raw.wav -af loudnorm=I=-14:TP=-1.0:LRA=9 -ar 48000 /tmp/zxits.wav
node ../../zxtrack/fonte/render.mjs video v 2 30 ../entregas/ZXits_Video_Celular_4K.mp4 /tmp/zxits.wav --crf 19.5 --deck video.html
node ../../zxtrack/fonte/render.mjs video v 1 30 ../entregas/ZXits_Video_WhatsApp_1080p.mp4 /tmp/zxits.wav --max-mb 15 --deck video.html
```

Versão de 15 s: os mesmos comandos com `--corte 15`. O ZXits usa o logo no padrão
da família ZX (`marca/logos/zxits/ZXits_familia-*`, com ondas em 100 / 66 / 33 %). O deck em PDF
ainda traz o logo antigo: `troca_logo.py` o substitui na capa e no cartão de contato. O fecho
animado usa o vetor `assets/zxits_logo.svg`, embutido em `video.html`.

Decks comerciais do ZXits com o logo da família em `zxits/entregas/decks/`
(PDFs WhatsApp, e-mail, e-mail leve, Treinamento e o PPTX com vídeo). Nos PDFs a troca é
vetorial (`troca_logo_pdf.py`: substitui só o bloco do logo, o resto da página fica intacto):

```bash
cd zxits/fonte
python3 -I troca_logo_pdf.py ../../marca/logos/zxits/ZXits_familia-branco.svg ../entregas/decks <pdfs...>
```

No PPTX (slides em imagem), os slides 1 e 22 recebem a área do logo renderizada do PDF de
e-mail já corrigido; o vídeo embutido e os demais slides não mudam.

Se o deck mudar, gere o PDF de novo com as mesmas 13 páginas (ou ajuste `ROTEIRO` em
`video.html`, que define a duração de cada página em batidas).
