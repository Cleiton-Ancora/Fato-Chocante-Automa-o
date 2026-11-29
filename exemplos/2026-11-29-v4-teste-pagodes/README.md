# Vídeo-teste do motor V4 – "Por que os pagodes do Japão não caem" (NÃO publicado)

Mesmo roteiro e mesma voz do vídeo de 30/11 (`exemplos/2026-11-29-pagodes`, V3.1, já agendado e intocado), refeito com o
motor V4 para medir a 2ª calibração contra os 5 vídeos do canal (seção 11 de `docs/padrao-obrigatorio-videos.md`).
**Use este exemplo como base do próximo vídeo diário.**

O que mudou em relação ao exemplo V3.1:
- Gancho: `[S01] O carpinteiro [S01B] ergueu uma torre [S01C] de cinco andares` → 4 planos em 2,4 s; S01 com `pose: martela`,
  `entrada: snap`, linhas + SFX de impacto em 0 s, expressão mudando no meio do plano.
- `"v4": true` + `"arco"`: entardecer (passado) → dia (Tóquio moderna) → tempestade de poeira (terremoto ao meio-dia) →
  interior (explicação) → entardecer → fogo (incêndio de Kanto no clímax).
- Sem corte seco: transições `viagem`/`deslize` automáticas; câmera viva; atuação e integração automáticas.
- Lugar mais usado caiu de 35% para 29% do tempo; eventos visuais em toda janela de 8 s.
- Voz com pausas apertadas (`motor/apertar_pausas.py`, 13 pausas, 67,1 → 66,5 s).

Render (na pasta deste exemplo, com `voz.mp3`):
```
cp ../../motor/extras_placas_3d.py .
python3 ../../motor/apertar_pausas.py voz.mp3 voz_palavras.json      # 1 vez, guarda *_original
FUNDOS_DIR=../../fundos python3 build.py
FUNDOS_DIR=../../fundos python3 ../../motor/auditoria_v4.py projeto.json
FUNDOS_DIR=../../fundos python3 ../../motor/folha_planos.py projeto.json folha.jpg
FUNDOS_DIR=../../fundos python3 ../../motor/motor_cinematico.py projeto.json saida.mp4
```
Auditoria do projeto: gancho 100, câmera 100, cor e luz 100, atuação 100, desenvolvimento 100, visual 90, retenção 85.
