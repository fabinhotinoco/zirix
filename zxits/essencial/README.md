# ZXits Essencial

Edição do ZXits para quem roda ônibus fora do sistema urbano com obrigação de ITS:
fretamento contínuo e eventual, turismo, intermunicipal, interestadual, escolar e universitário.
O ZXbus segue só com os 4 consórcios da Rio Ônibus.

## Entregas (`entregas/`)

| Arquivo | Formato | Uso |
|---|---|---|
| ZXits_Essencial_Apresentacao.pdf | 16:9, 16 páginas | Email (anexo) |
| ZXits_Essencial_Apresentacao_Celular.pdf | 9:16, 16 páginas | WhatsApp (documento) |
| ZXits_Essencial_Apresentacao.pptx | 16:9, slides em imagem 4K | Apresentar |
| ZXits_Essencial_Video_Desktop_4K.mp4 | 3840x2160 | Email/Drive por link, telão, LinkedIn |
| ZXits_Essencial_Video_Celular_4K.mp4 | 2160x3840 | Stories, Reels, Status |
| ZXits_Essencial_Video_WhatsApp_1080p.mp4 | 1080x1920, < 16 MB | Envio direto no WhatsApp |
| ZXits_Essencial_Video_15s_Celular_4K.mp4 | 2160x3840, 15,4 s | Anúncios, Status, Reels |
| ZXits_Essencial_Video_15s_WhatsApp_1080p.mp4 | 1080x1920, 15,4 s | Status e envio no WhatsApp |
| ZXits_Essencial_Trilha_TechPulse.mp3 | 125 BPM, -14 LUFS | Trilha original |

## Antes de enviar a clientes

- O slide "Exigências legais" está marcado **Em implantação**: ANTT (monitoramento interestadual),
  órgão estadual (ex.: DETRO-RJ), jornada (Lei 13.103) e auditoria dependem de validação do desenvolvimento.
- O slide "Duas edições" promete troca de edição sem trocar de sistema: confirmar com o desenvolvimento.
- Telas: as mesmas telas reais do deck ZXits para operadoras.

## Fonte (`fonte/`)

Mesmo motor do ZXtrack (`render.mjs`, `musica.py`): `deck.html` é a fonte única de PDF, PPTX e vídeos.
Visual da família ZXits (vinho `#511210` e papel claro), vermelho Zirix `#D03530`, tipografia Jost
(alternativa livre da Futura PT oficial; licença OFL em `fonts/`). Logo animado a partir de
`marca/logos/zxits/ZXits_familia-branco.svg`, em camadas (`camadas_logo.py`).

```bash
cd zxits/essencial/fonte
node render.mjs previa h /tmp/previa
node render.mjs pdf h ../entregas/ZXits_Essencial_Apresentacao.pdf
node render.mjs pdf v ../entregas/ZXits_Essencial_Apresentacao_Celular.pdf
node render.mjs tempos /tmp/t.json h && python3 musica.py /tmp/t.json /tmp/t_raw.wav
ffmpeg -i /tmp/t_raw.wav -af loudnorm=I=-14:TP=-1.0:LRA=9 -ar 48000 /tmp/t.wav
node render.mjs video v 2 30 ../entregas/ZXits_Essencial_Video_Celular_4K.mp4 /tmp/t.wav
# 15 s: --corte 15 em tempos, trilha e vídeo (como no README principal)
```
