# Motores fc-v4-16x9 e serie-sobrevivencia (04/12/2026)

Os dois rodam **por fora** do `motor/motor_cinematico.py` (importam o motor como módulo). O motor dos Shorts não foi
alterado: o teste de regressão por hash (`motor/teste_regressao.py`, projeto do Incêndio de Londres, 1.972 quadros)
deu os mesmos quadros antes e depois.

## fc-v4-16x9 (vídeos longos, 1920×1080)

```
python3 motor/motor_16x9.py projeto.json saida.mp4 [--partes 4]
python3 motor/motor_16x9.py projeto.json folha.jpg --folha        # folha de contato (1 quadro final por plano)
```

- Mesmo `projeto.json` do fc-v4, com coordenadas em **1920×1080**. Bonecos, VFX, SFX, looks V4, âncoras: iguais.
- Fundos: `fundos/<nome>/<nome>_<angulo>_<hora>_16x9.jpg` + `calibracao_16x9.json`, renderizados das **mesmas cenas
  3D** por `blender/rodar_16x9.sh <pasta_temp> [cenarios]` (`PLACA_FORMATO=16x9` no `biblioteca_3d.py`; mesma câmera,
  quadro horizontal, mesma escala de pixel). Cenário 3D novo: rodar o lote normal (9:16) **e** o `rodar_16x9.sh`.
- **Fundos 16:9 existentes são só de teste do motor** (hospital, tribunal, laboratorio, cenas dos Shorts). Os cenários do
  vídeo longo saem do DNA do molde longo (`estudio-canais/canais/fato-chocante-longo.yaml`, modelo próprio, nada herdado
  dos Shorts): gerar com `rodar_16x9.sh` só depois da dissecação das referências.
- Legenda `"legenda": "frase"` (padrão): até 6 palavras, palavra falada em amarelo, embaixo; foge do rosto para o topo.
  `"palavra"` = estilo Shorts; `"nenhuma"`.
- Capítulos: `"capitulos": [{"t": 0, "titulo": "..."}]` → cartela "CAPÍTULO N" e `saida.mp4.capitulos.txt` (00:00 Título).
- Desempenho: `--partes N` renderiza N faixas de quadros em paralelo (padrão: nº de núcleos, máx. 4), junta sem
  recodificar e mixa o áudio uma vez; fundos carregados só para os planos da faixa (cache de 6). `"fps": 24` corta ~20%.

## serie-sobrevivencia

```
python3 motor/serie.py episodio.json saida.mp4 [--partes N]   # 9:16 (fc-v4) ou "formato": "16:9" (fc-v4-16x9)
python3 motor/serie.py episodio.json x --so-validar           # só confere elenco/evolução
```

- `serie.elenco`: aparência travada (chapéu, cores, detalhe, seed). No plano, o ator diz só `"personagem": "<nome>"`;
  se tentar mudar um campo da aparência, o episódio é **recusado**.
- `serie.evolucao`: faixas de dias com o cenário/look padrão; plano com `"cenario": {"do_dia": true}` herda.
  `serie.props_do_dia`: objetos que ficam a partir de um dia (abrigo, barril, cerca...).
- Camada do episódio (ffmpeg, 1 recodificação): abertura "DIA N" + título, selo "DIA N/TOTAL" com barra de progresso,
  cartela final com o gancho (`serie.gancho`).
- Número do episódio: `molde.serie.proximo_episodio` no estudio-canais; ao aprovar, `python producao/serie.py aprovar <canal>`.

## Teste sem gastar ElevenLabs

`python3 motor/voz_sintetica.py roteiro.txt <pasta>` (espeak-ng: `apt-get install -y espeak-ng`) gera `voz.wav` +
`palavras.json`. Exemplos: `exemplos/2026-12-04-teste-16x9/` e `exemplos/2026-12-04-teste-serie/` (rodar `build.py`).
