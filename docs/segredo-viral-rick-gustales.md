# O que explica a viralização: @ricksclips3000 (35 Shorts) e @gustales3200 (9 Shorts)

Análise de 18/12/2026. Os 44 Shorts mais recentes foram vistos pelo Gemini (imagem + áudio, ficha JSON por vídeo). As views, datas, likes e durações vêm do vidIQ.
Dados e scripts: `referencias/analise-rick-gustales-2026-12-18/` (`dados.csv`, `fichas_gemini.json`, `lista_canal.py`, `analisar_gemini.py`).

## Limites (ler antes de usar)
- n pequeno (35 + 9) e só correlação. Nada aqui prova causa.
- Fichas do Gemini são estimativas. 41 de 44 saíram de modelos "lite" (cota grátis de 20 pedidos/dia/modelo): bons para padrão, ruins para número exato.
  O Gemini erra o título e mistura idiomas na transcrição (as falas originais são em inglês, dubladas).
- Retenção real de canal de terceiros não existe. O que falta ao motor é contexto, não prova.

## O que NÃO explica o desempenho (empate entre os mais e os menos vistos)
| Característica | Mais vistos | Menos vistos |
|---|---|---|
| Cortes por 10 s (mediana, Rick) | 4,0 | 4,5 |
| Palavras por segundo (Rick) | 3,3 | 3,4 |
| Duração real | sem correlação (Spearman views × duração = 0,07) | |
| Idade do vídeo | sem correlação (0,07) | |
| Gancho "cena em ação" | 7 de 11 | 6 de 12 |
| Setas na tela | 10 de 18 | 12 de 26 |
| Número/placa/contagem na tela | 8 de 18 | 11 de 26 |
| Fecho em corte seco, sem CTA | quase todos | maioria |

Todos fazem o mesmo trabalho de produção: voz masculina rápida, legenda branca grossa com contorno preto centralizada, cortes de 2–3 s, câmera em zoom/travelling, SFX de impacto, música cômica ou de mistério que muda na virada, fim no impacto. **O motor já cobre isso** (V4/V5). É o piso para competir, não o segredo.

## O que separa os vídeos: a premissa e o título (o "pacote")
- **Gus Tales:** mesma produção em todos os vídeos e views de 7,5 mil a 9,8 milhões entre 3 e 17/12. O que muda é a ideia.
- **Rick's Clips:** os 5 uploads mais recentes (17/11 a 07/12) têm mediana de 1,3 mi; os 10 anteriores, 11,7 mi. A produção não mudou. Idade não explica (todos têm 11 dias ou mais). Não copiar os temas dessas 5 últimas semanas; copiar os de outubro e início de novembro.

**Títulos/premissas campeões (mais de 10 mi):** paradoxo com substantivo concreto e cotidiano ou um lugar com regra estranha.
"Por que ferrovias perfeitas não funcionam" (34,7 mi) · "O Jarro Antigo que Alertou um Império" (36,5 mi) · "O trabalho que ninguém quer no Japão" (19,6 mi) · "A janela que burla a lei de jogos de azar do Japão" (16,9 mi) · "Por que os marinheiros levavam óleo para tempestades" (18 mi) · "Por que os caixas ganham tanto na loteria" (13,9 mi) · Gus: "Why the Mayor Hated This Road" (9,8 mi) e "The Samurai Who Can Cut Everything" (6,7 mi).

**Perdedores com a mesma produção:** (a) "Como X realmente funciona" / "A ciência por trás de X": "How Painkillers Actually Work" (347 mil), "The Science Behind Slot Machines" (178 mil); (b) abstrato/distópico sem imagem concreta: "Every Memory Has a Price" (661 mil); (c) "Ele + verbo no passado + objeto banal", sem paradoxo nem promessa: "He Guarded a Field Nobody Wanted" (7,5 mil), "He Sold Ice on the Hottest Island on Earth" (10 mil), "His Only Job Was to Flush the Toilet" (18 mil).

## O que foi aplicado no projeto
1. `docs/padrao-obrigatorio-videos.md`: nova seção "Calibração V6" com o teste de premissa/título (abaixo).
2. `motor/overlays.py`: novo overlay `seta` (entra com pop, avança e recua sobre o alvo, rótulo opcional) e receita de número em destaque (`contador` com `de` = `para`). Não diferenciam os vídeos; entram porque o motor não tinha seta e 10 de 18 dos mais vistos usam.
3. `motor/lint_projeto.py`: avisos de gancho (menos de 3 planos nos 3 primeiros segundos; 1º plano maior que 1,5 s).
4. `docs/motor-16x9-e-serie.md`: documenta `seta`.

## Lacunas reconhecidas (não implementadas)
- **Física/ragdoll 3D:** os vídeos de maior pico do Rick têm bonecos 3D com física (o Gemini descreve "ragdoll", cel-shading, estética de jogo sandbox). O motor é 2D por código sobre fundos 3D pré-renderizados; não há simulação de física. Seria um motor novo (Blender com física rígida). Decisão do usuário.
- **Corte seco:** o Gemini cita corte seco predominante em 18 de 18 dos mais vistos. O padrão V4 (medido quadro a quadro em 5 vídeos de referência) diz 0 a 2 cortes secos por vídeo. As duas medidas não batem. Sem baixar os vídeos não dá para decidir. Teste proposto: 2 vídeos com `"corte_seco": true` nos planos de ação (já existe no motor) e comparar a retenção.
