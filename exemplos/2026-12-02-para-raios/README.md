# Vídeo diário 02/12/2026 – "O inventor que chamou o raio pro telhado" (Modelo Virada V4)

Para-raios: o inventor prega uma vara de ferro no telhado; o clero chama de "vara herética" e manda tocar o sino na
tempestade (mais de 100 sineiros mortos em 33 anos); a catedral de Siena aceita a vara e o raio desce pelo fio sem
estragar nada; clímax: raio no depósito de pólvora de Veneza em Brescia (1769), um sexto da cidade vai pelos ares.

- Motor: branch `motor-v4` (PR #10). `"v4": true`, arco dia → entardecer → tempestade → entardecer → tempestade → interior → noite → fogo.
- Fundos 3D: `taverna_cozinha`, `rua_epoca` (também com relâmpagos por cima: cenário `placa_raio`), `laboratorio` (close_mesa no diagrama).
- Cenários 2D novos (`extras.py`, reaproveitáveis): `telhado` (vara + fio, corrente correndo), `torre` (torre de igreja com sino
  balançando, listrada p/ Siena, vara, `multi` com 3 torres, brilho no chão), `sino` (sala do sino com corda e choque),
  `diagrama` (quadro-negro de giz: caminho/ponta/fio/sino), `paiol` (barris de pólvora), `brescia` (cidade + bastião que explode),
  `placa_raio` (fundo 3D + relâmpagos). Relâmpago vetorial por quadro: `"raios": [[t, x0, y0, x1, y1, seed, dur]]`.
- Auditoria V4: gancho 100, câmera 100, cor e luz 100, atuação 100, desenvolvimento 100, visual 96, retenção 100.
- Voz: ElevenLabs Matheus (eleven_v4), 1 take de 62,4 s, 14 pausas apertadas → 62,1 s, 199 palavras.

Render (na pasta, com `voz.mp3`): `cp ../../motor/extras_placas_3d.py . && FUNDOS_DIR=../../fundos python3 build.py && FUNDOS_DIR=../../fundos python3 ../../motor/motor_cinematico.py projeto.json saida.mp4`
