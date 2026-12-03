# Vídeo diário 03/12/2026 – "O príncipe que afogou o próprio país" (Modelo Virada V4)

Cerco de Leiden (1574): o príncipe manda arrebentar os diques e alagar o campo; a água sobe pouco e a frota de barcos de
fundo chato encalha por semanas; uma tempestade empurra o mar pelos diques quebrados e a frota volta a navegar; numa noite um
pedaço da muralha de Leiden desaba e os espanhóis, achando que era mais um dique estourando, fogem da água.

- Motor V4 do `main`. `"v4": true`, arco dia → entardecer → interior → noite → entardecer → interior → dia → entardecer → tempestade → interior → dia → noite.
- Fundos 3D: `taverna_cozinha` (frente/esquerda/direita), `palacio` (frente/direita/esquerda), `rua_epoca` (noite), `navio` (frente; tempestade com relâmpagos via `para_raios.placa_raio`).
- Cenários 2D novos (`extras.py`, também em `motor/biblioteca_2d/leiden.py`): `dique` (rachadura, jorro, campo alagando), `campo`
  (lago/lama com frota de barcos de fundo chato navegando ou encalhada, forte espanhol, cidade no horizonte), `forte`, `muralha`
  (muralha que desaba + acampamento), `diagrama` (pergaminho FUNDO CHATO / ATOLADO). Usa funções da coleção `para_raios`.
- 41 planos (média 1,56 s), 63,9 s, -14,9 LUFS, 0 silêncios, 0 congelamentos. Auditoria V4: 100 em todos os tópicos.
- Voz: ElevenLabs Matheus (eleven_v4), 1 take de 64,3 s, 16 pausas apertadas → 63,9 s, 197 palavras.

Render (na pasta, com `voz.mp3`): `python3 ../../motor/rodada.py pre && python3 ../../motor/rodada.py render`
