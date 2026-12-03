# ZXtrack — mapa do produto (portal stg.zxtrack.zirix.com.br)

Levantado em 25/09/2026 no ambiente de homologação. Serve de base de conteúdo para as apresentações de ZXtrack, ZXmetric, ZXvideo e ZXclean. O ZXbus NÃO roda neste portal: é software separado, com motor próprio, que envia posição/status ao ZXtrack e usa o ZXtrack para comandos aos rastreadores. Números abaixo são do ambiente de teste, não do de produção — nunca usar em slide.

## Módulos e telas

| Módulo | Tela | Rota | O que mostra |
|---|---|---|---|
| Monitoramento | Última Posição | /monitoring/grid | Mapa + grade ao vivo. Chips de status: Total, Ligados, Desligados, Em viagem, Parado (ligado), Estacionado, Sem dado. Colunas: cliente, código, placa/chassi, ignição, velocidade, motorista, equipamento, status, evento em, servidor em, em viagem desde. Colunas configuráveis e fixáveis. |
| Monitoramento | Frota | /monitoring/fleet | Mesma grade sem o mapa, para operação em tela cheia. |
| Vídeo | Ao vivo | /video/live | Lista de veículos com câmera (Hikvision G40 Pro), status Online / Em repouso, consumo de dados, até 5 canais (CH1–CH5) por veículo, layout 1/4/9 janelas. |
| Vídeo | Playback | /video/playback | Gravações por veículo e período. |
| Vídeo | Painel de eventos | /video/events | Alarmes de câmera da semana: total, veículos com alarme, dias com alarme, tipos. Severidade Crítica/Alta/Média/Informativa. Tipos ADAS/DMS: LDW (saída de faixa esq/dir), FCW (colisão frontal), PCW (colisão com pedestre), veículo se aproximando, uso de celular, cinto de segurança, fadiga ao dirigir, direção distraída, fumando, frenagem brusca, câmera obstruída. Gráfico dia a dia com drill-down por veículo. |
| Cadastros | Contas, Carteiras, Clientes, Veículos, Equipamentos, Motoristas, Áreas, Usuários | /registry/* | Hierarquia Conta → Carteira → Cliente → Veículo. Escopo global por Carteira e Cliente no rodapé do menu. |
| Vínculos | Veículo · Equipamento; Identificadores de equipamento; Identificadores de motorista; Escalas de motorista; Motoristas autorizados; Pendências faciais | /links/* | Associação veículo ↔ rastreador, identificação de condutor (RFID / facial), escala e autorização de motorista. |
| Catálogo | Eventos; Faixas de condução; Marcas e Modelos de equipamento; Eventos/Faixas/Medidas/Capacidades por modelo | /catalog/* | Base multimarca: cada modelo de rastreador tem seu mapa de eventos, medidas CAN e capacidades. Faixas de condução (ZXmetric): Econômica, Extra-Econômica, Parado Produtivo, Motor Ocioso, Parado Acelerando, Giro Baixo, Vermelha, Inércia/Freio Motor, Movimento sem Tração, Falha de Leitura CAN etc., cada uma classificada Boa/Neutra/Ruim com cor e texto "como melhorar". |
| Telemetria | Issues de ingestão | /telemetry/ingestion-issues | Auditoria do dado que chega: severidade, origem (fabricante), identificador, motivo (driver_not_found, device_not_found, vehicle_link_not_found), ocorrências, última vez. |
| Telemetria | Sem transmissão | /telemetry/silent-devices | Equipamentos calados há X horas: "Nunca transmitiu" vs "Parou de transmitir", com trilha oficial. |
| Telemetria | GPS travado | /telemetry/frozen-fix-devices | Equipamentos com posição congelada. |

Transversal: busca global com "/" para comandos e navegação entre telas (⌘K); painel do assistente (IA) no canto inferior; abas múltiplas dentro do portal.

## Marcas de rastreador vistas no ambiente
Newtec (Virloc 6/8), Queclink (GV50 CG), JMAK (J-R12), Telemax, Hikvision (G40 Pro, câmeras).

## Argumentos de venda que o portal sustenta
1. Multimarca de verdade: o catálogo por modelo é o mecanismo, não uma promessa.
2. Qualidade de dado auditável: as três telas de Telemetria mostram ao cliente o equipamento que falhou antes de virar reclamação.
3. Vídeo com IA classificado por severidade, não só gravação.
4. Faixas de condução com orientação ao motorista ("como melhorar"), base para programa de condução econômica.
5. Escopo por Carteira/Cliente: um portal para gestora, consórcio e operador, cada um vendo o seu.

## Cuidado ao usar prints
Os prints de staging mostram placas e nomes de clientes reais (Maravilha, Rio Lagos, Faol, Alta Rede Fiber…). Antes de ir para slide: borrar coluna de cliente e placa, ou usar conta de demonstração.
