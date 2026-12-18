# Motores fc-v4-16x9 e serie-sobrevivencia (04/12/2026)

Os dois rodam **por fora** do `motor/motor_cinematico.py` (importam o motor como módulo). O motor dos Shorts não foi
alterado (06/12: ganhou só o gancho opcional `"overlays"`, ver abaixo): o teste de regressão por hash (`motor/teste_regressao.py`, projeto do Incêndio de Londres, 1.972 quadros)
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

## Celular/app animado e contador grande (06/12/2026)

Módulo `motor/overlays.py`, usado pelos **dois** motores. Liga só no plano que tem `"overlays": [...]`; plano sem a chave
sai idêntico (regressão por hash nos Shorts). Tudo desenhado por código, sem imagem de terceiros nem IA.

```json
"overlays": [
  {"tipo": "celular", "tela": "saldo", "pos": "mao", "de": 0, "para": 3, "passo": 1, "nome": "Olá, Gui",
   "extrato": [{"texto": "Pix recebido", "valor": "+R$ 1,00", "em": 1.4}]},
  {"tipo": "celular", "tela": "notificacao", "pos": "centro",
   "notificacoes": [{"app": "Meu Banco", "titulo": "Pix recebido", "texto": "Você recebeu R$ 1,00", "em": .4}]},
  {"tipo": "celular", "tela": "chat", "pos": "canto", "contato": "Bené",
   "mensagens": [{"de": "outro", "texto": "De onde saiu esse dinheiro??", "em": .5}, {"de": "eu", "texto": "Só cai.", "em": 1.6}]},
  {"tipo": "contador", "de": 0, "para": 86400, "prefixo": "R$ ", "rotulo": "em 1 dia", "fundo": true, "y": 300}
]
```

- Tempos (`em`, `conta_em`, `em` de cada notificação/mensagem/linha) contam do início do plano; `dur` faz sair em fade.
- `pos`: `centro`, `canto`, `mao` (mão estilizada segurando, balança leve), `close` (tela ocupa o quadro); `x`, `y`,
  `altura`, `inclina` ajustam. `cor` muda a cor do app/papel de parede; `hora` o relógio.
- Valores em formato brasileiro (R$ 31.536.000); saldo que cai para baixo do inicial termina em vermelho; o contador
  termina em amarelo com um "pulo". `passo` conta em degraus.
- SFX automáticos: whoosh na entrada do celular, "ding" em cada notificação/mensagem/linha, pop quando a conta termina
  (`"som": false` desliga).
- Exemplo: `exemplos/2026-12-06-teste-celular-contador/` ("E se caísse R$ 1 por segundo", 23 s, voz sintética).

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

## Áudio, vida e checagem: iguais nos dois formatos
`motor_16x9.py` reutiliza `M.mixar` e `M.montar_quadro`, então `mix_relativo`, `trilha`, `antecipa_reacao_quadros`, `vida`, `enfase` e `dof` funcionam em **16:9 sem nenhum código extra**. `motor/lint_projeto.py` e a folha de contato também. Detalhes e regras: `docs/padrao-obrigatorio-videos.md`, seção "Padrão de áudio e vida".

### Overlay `seta` (18/12/2026)
`{"tipo": "seta", "x": 540, "y": 900, "angulo": 135, "rotulo": "82 BURACOS", "em": 0.2, "dur": 2}` desenha uma seta grossa (amarelo, contorno preto, sombra) que entra com "pop" e avança/recua sobre o alvo (`x`,`y` = ponta). `angulo` = para onde a seta aponta (0 direita, 90 baixo, 180 esquerda, 270 cima). Opcionais: `tam`, `cor`, `pulsa` (true), `som` (pop automático). Número em destaque no gancho: overlay `contador` com `de` igual a `para`. Só entra no plano que tem o overlay; os demais renderizam idêntico (mudança é só um novo tipo no dispatcher).

### Overlays `placa` e `cronometro`, vfx `faiscas`/`lascas`/`nuvem_poeira` (18/12/2026, V6)
- `{"tipo": "placa", "texto": "DIA 3", "x": 540, "y": 520, "em": 0.2}`: placa (amarelo, contorno preto, poste de madeira) com pop; `texto` pode ser lista de linhas; `largura`, `cor`, `cor_texto`, `poste`, `inclina`.
- `{"tipo": "cronometro", "de": 10, "para": 0, "y": 300, "em": 0.2}`: relógio digital mm:ss contando (`centesimos` para ss:cc); vermelho ao contar para baixo.
- `vfx` (no plano): `{"tipo": "faiscas", "x": 540, "y": 1000, "em": 0.2}` (`n`, `angulo` [min, max], `forca`), `{"tipo": "lascas", ...}` (`cor`, `n`), `{"tipo": "nuvem_poeira", ...}` (`cor`, `largura`). Duração padrão 0,8 / 1,1 / 1,2 s; sem som automático.

