# PADRÃO OBRIGATÓRIO – "Modelo Virada" (vigente desde 28/11/2026)

Todo vídeo diário do Fato Chocante segue ESTE documento. Ele substitui o padrão "vídeo explicativo animado" (@22clipsx, cards/karaokê/enquete) e a skill `anthropic-skills:video-explicativo-animado` — **não carregar essa skill**. Backup do padrão antigo: `claude/Backup padrao-obrigatorio-videos V1.md`. Motor de render: `motor/motor_cinematico.py` do repositório `Cleiton-Ancora/Fato-Chocante-Automa-o` (**V4 desde 29/11/2026**, ligado com `"v4": true`; a cópia `claude/motor_cinematico.py` do projeto é a V3.1 antiga — use sempre a do repositório), ver seções 9, 10 e **11 (regras V4, obrigatórias)**.

Origem: engenharia reversa de 5 Shorts do canal @RicksClips3000 (217 mil inscritos, 150 vídeos) e da lista completa de Shorts do canal (28/11/2026). Usar só estrutura e estilo; roteiro, personagens e cenários sempre originais.

## 0. A mina de ouro (o que explica as views)

O canal mudou de formato há ~2 meses. Comparação na própria aba Shorts:
- Formato antigo (piada/sketch curta, título com emoji): 50 mil – 4,5 mi views.
- Formato novo (**história real e curiosa com virada**, título "Por que… / O X que… / Como…"): **6 – 35 mi views** por vídeo. Ex.: O Jarro Antigo que Alertou um Império 35 mi · Por que ferrovias perfeitas não funcionam 32 mi · O trabalho que ninguém quer no Japão 19 mi · Por que os marinheiros levavam óleo para tempestades 17 mi · A Zona Secreta de Ideias do Seu Cérebro 16 mi · A janela que burla a lei de jogos de azar do Japão 16 mi · O Verdadeiro Significado do Sino no Túmulo 14 mi · Este formato salvou as montanhas-russas 13 mi · O instinto que faz você bater 12 mi.
- Os vídeos têm áudio dublado em vários idiomas (inclusive pt) — o formato funciona fora do idioma original.

A fórmula, que se repete nos 5 vídeos analisados:
**alguém faz uma coisa que parece absurda → todo mundo ri/duvida → parece que deu errado → a realidade prova que ele estava certo, num clímax visual → explicação curta do porquê → corte seco no impacto.**
O espectador fica até o fim porque quer saber *por que* a coisa absurda funciona. A resposta só vem nos últimos 15 s.

## 1. Tema (escolha diária)

- Um fato **real, verificável e contraintuitivo**: invenção antiga, truque de engenharia, costume estranho, lei curiosa, experimento científico, hábito de profissão, mecanismo do corpo/cérebro.
- Teste do tema: dá para contar como "alguém fez X, pareceu loucura, e funcionou por causa de Y"? Se não tem personagem fazendo algo estranho + virada, o tema não serve.
- **Teste do clímax (V2):** a consequência final precisa ser um EVENTO VISUAL grande (explosão, onda, desabamento, trem voando, multidão correndo, máquina disparando). Se o final da história é só "e hoje todo mundo faz assim", o tema é fraco para este formato.
- Bons territórios: história antiga (China, Japão, Roma, piratas, faroeste), engenharia do dia a dia (trilhos, pontes, montanha-russa, estrada), trabalho/leis estranhas de países, ciência do corpo e do sono, truques de cassino/loteria, golpes famosos.
- Evitar: tragédia recente, política partidária, acusação criminal a pessoa viva, tema que exija número em reais (não é formato de escala de dinheiro).
- Data em alta é bônus, não obrigação (o formato é perene).
- **Bloco 6:** dar preferência a temas cujos lugares existam no catálogo de fundos 3D (`claude/biblioteca-fundos-3d.md`).
- Toda afirmação do roteiro precisa de fonte. Guardar tabela fato | fonte.

## 2. Título

- Padrões: "Por que [coisa] [fato estranho]" · "O/A [coisa] que [fez algo impossível]" · "Como [coisa] [salvou/enganou/alertou] [alguém]".
- Até ~50 caracteres, sem emoji, sem número de reais, sem "você sabia". + `#shorts` no YouTube.

## 3. Roteiro (190–210 palavras ≈ 60–70 s na voz Matheus — duração obrigatória definida pelo usuário: 1:00 a 1:10)

Narrador em 3ª pessoa contando uma história (às vezes 2ª pessoa: "Se você dormir segurando…"). Frases curtas, tom de conversa, humor seco. Personagens chamados pelo papel ("o inventor", "o chefe", "o cozinheiro", "o capitão"); o nome real, se houver, só aparece no fim ou nem aparece.

| Bloco | Tempo | O que faz | Exemplo de estrutura (não copiar) |
|---|---|---|---|
| 1. Gancho-ação | 0–3 s | A ação absurda, já no meio da cena. Sem pergunta, sem "você sabia", sem introdução. **V4:** 1ª frase = quem + verbo de ação + coisa absurda, falada desde o quadro 1; 3 planos em 3 s (seção 11). | "Ele serrou buracos nos trilhos a cada doze metros." |
| 2. Deboche | 3–10 s | Alguém ri, chama de louco, ameaça demitir. | "O chefe ficou roxo. 'Você tá destruindo minha ferrovia!'" |
| 3. Contexto + aposta | 10–30 s | O que estava em jogo; o rival faz "do jeito certo" e parece vencer. | "A outra empresa assentou os trilhos colados. Liso. Silencioso." |
| 4. Virada | 30–45 s | Algo muda (tempo passa, estação, noite, tempestade). Tensão sobe. Começa com "Até que…/Então…/Só que…". | "Até que chegou o verão." |
| 5. Explicação | 45–55 s | O porquê em 2–3 frases simples ("Sabe por quê?", "Acontece que…"). Uma palavra técnica no máximo (e vira rótulo na tela). | "Metal dilata no calor. Os buracos eram espaço pra ele crescer." |
| 6. Clímax + fim seco | últimos 3–6 s | A consequência visual (explosão, onda, terremoto, trilho torto) e uma frase final que fecha o círculo. **Sem CTA, sem pergunta, sem "segue o canal".** Termina no impacto → o vídeo volta ao início (loop). | "…e o trem perfeito saiu voando do cânion." |

Regras extras: uma fala direta curta entre aspas a cada ~15 s (deixa a história viva); números falados por extenso e arredondados; nada de lista de dados.
**V2:** a duração vem do tamanho do roteiro, nunca de desacelerar a voz (atempo) nem de silêncio no fim. Os 5 vídeos de referência não têm nenhuma pausa > 0,25 s e terminam na última palavra.

Legenda do post (fora do vídeo): 1 frase de curiosidade + pergunta curta para comentário + 3–5 hashtags (#curiosidades #história #fatoscuriosos + tema). O CTA fica no post, nunca no vídeo.

## 4. Visual (engenharia reversa das câmeras, cortes, personagens)

**Personagens (elenco por história, 2–4 bonecos):** cabeça redonda branca com contorno preto grosso e sombreado leve (volume), olhos de ponto, sobrancelhas que fazem a expressão, corpo em cápsula colorida com sombra lateral, braços e pernas de palito. O papel é dito pelo chapéu/roupa (chef, capitão, coroa, boné listrado, cartola, capacete, chapéu-coco, cabelo). Expressões fortes e exageradas: desconfiado, bravo (rosto pode ficar roxo + vapor), rindo, chocado (olhos grandes), assustado (dentes + suor), convencido. O protagonista mantém a mesma roupa a história toda. Desenho próprio — não reproduzir personagens do canal de referência.
→ No motor: `atores` com `chapeu`, `roupa`, `expr`, `pose`, `rosto` (cor), `bigode`, `suor`, `vapor`, `fala`/`fala_em`, `andando`, `para`; V2: `expr_em`, `pose_em`; V3.1: `ancora` (seção 10).

**Câmera (nunca parada):** todo plano tem movimento contínuo — push-in lento (padrão), pan lateral, subida/descida, rotação ±3–10° (dutch nos closes de reação), tremor no clímax. Ângulos variados: plano geral de estabelecimento (cenário grande, boneco pequeno), plano médio com 2 bonecos (conversa/deboche), **close de rosto na reação** (cabeça ocupa ~50% da largura, fundo desfocado), insert/detalhe do objeto-chave, contra-plongée/POV ocasional.
→ No motor: `camera.de/para` = `[cx, cy, zoom, rot]` ou `{"ator":0, "parte":"rosto|busto|corpo|pes", "zoom":z}`; `desfoque_fundo` (6–10) nos closes; `vfx tremor`.

**Ritmo de corte:** troca de plano a cada 1–3 s (média ~2 s → 25–35 planos por vídeo de 60 s). Cada frase importante = novo plano. Mistura sugerida: 35% plano médio, 25% close de reação, 20% plano geral, 20% insert/explicação.

**Transições (revisto no V4):** a referência quase não tem corte seco (0–2 por vídeo): a câmera viaja de um lugar ao outro. No V4 o motor escolhe sozinho: `viagem` (zoom atravessando) quando muda o lugar e `deslize` (pan lateral com borrão) no mesmo lugar; `dissolve` para passagem de tempo; `flash` no clímax. Corte seco só com `"corte_seco": true` (impacto proposital).
→ No motor: `transicao`: `viagem | deslize | dissolve | flash | whip | corte`.

**Luz que conta a história:** começo em luz quente/dia → virada em noite/fria/tempestade → clímax com fogo, pôr do sol ou flash. Cenários "render 3D" com profundidade (horizonte, piso em perspectiva, brilho de luz, vinheta).
→ No motor: **fundos 3D `placa3d` (seção 10) sempre que o lugar existir no catálogo**; senão cenários `interior`, `exterior` (dia/por_do_sol/noite/tempestade), `mar` (ondas animadas), `spot` (sala escura com lâmpada), `cor`; cenário específico da história vai em `extras.py`.

**Explicação visual:** o bloco 5 ganha plano próprio com diagrama simples desenhado (corte do objeto, setas, rótulo de 1 palavra tipo "HIPNAGOGIA", "DILATAÇÃO"). É o único texto além da legenda, junto com rótulos diegéticos (jornal, placa).

**Legenda:** 1–2 palavras por vez, branca, Poppins Bold ~66 px (medido na referência: letra com ~48 px de altura em 1920), contorno preto fino + sombra leve, centralizada em y≈1350 (faixa 69–72% da altura). Sem cor de destaque, sem karaokê, sem cards, sem enquete.

**1º quadro:** já na ação — protagonista em plano médio/close segurando ou fazendo a coisa absurda, com a legenda já visível. Nada de logo, título ou tela vazia.

**Último plano:** o clímax (1–3 s) e corte seco na última palavra.

**Som:** voz normalizada (-15 LUFS); música ambiente opcional bem baixa (≤10%) — *padrão antigo; o padrão NOVO para vídeos novos é a seção "Padrão de áudio e vida (vertical e horizontal)" abaixo*; SFX: whoosh nos whips, impacto/rumble no clímax, pop nas linhas de impacto, impacto no flash (o motor gera sozinho).

**Formato técnico:** 1080×1920, 30 fps, **60–70 s** (definido pelo usuário em 28/11/2026).

## 5. Fluxo diário (pipeline)

1. Tema (seção 1) + 3 títulos candidatos → escolher 1.
2. Pesquisa: tabela fato | fonte.
3. Roteiro na estrutura da seção 3 (190–210 palavras, 60–70 s).
4. Voz ElevenLabs (Matheus, eleven_v4) + transcrição → `voz_palavras.json` → **V4: `python3 motor/apertar_pausas.py voz.mp3 voz_palavras.json`** (corta pausas > 0,16 s, guarda o original) → build → `palavras.json`.
   - **Alternativa local – Voice Studio** (MCP `voicestudio`, OmniVoice, definido pelo usuário em 06/12/2026): perfil clonado "Wesley Bessa (ref ElevenLabs)" `profile_id 9fcea9bf` (clonado dos 15 s iniciais de `exemplos/2026-12-06-longo-1-real-por-segundo/voz_bloco1.mp3`), `language "pt"`, **`speed 1.0` (velocidade normal — padrão definido pelo usuário em 06/12/2026; não acelerar)**, `steps 8`. Texto longo dá erro (HTTP 500 a partir de ~600 caracteres): gerar em partes de até 250 caracteres, cortadas em fim de frase, e juntar as partes do bloco com `ffmpeg -f concat`. Saída WAV 24 kHz → `ffmpeg -ar 44100 -ac 1 -b:a 192k` para MP3. O id ElevenLabs (`WFSxKvz27RguNRD3Phoq`) não existe no Voice Studio, que cai em outra voz sem avisar. Não devolve tempos de palavra (transcrever à parte). `*.mp3` está no `.gitignore` (usar `git add -f`).
5. Decupagem: tabela plano | tempo (início pelo `start` da palavra) | frase | enquadramento | câmera | transição | atores/expressão. Plano novo a cada 1–3 s.
6. `projeto.json` (com `"v4": true` e `"arco"`) + `extras.py` (cenário/props específicos da história) → **V4: `python3 motor/auditoria_v4.py projeto.json` até sair OK (gancho ≥ 90, demais ≥ 80)** → `python3 motor_cinematico.py projeto.json saida.mp4`. Com fundos 3D: `"extras": "extras_placas_3d.py"` e o `extras.py` da história como `EXTRAS_BASE` (seção 10).
7. Revisão em loop (máx. 3): folha com 3 quadros por plano antes do render (enquadramento) e folha com 1 quadro por plano/segundo depois; conferir: nenhum plano > 3,5 s, nenhum plano sem movimento, closes nítidos, legenda legível sem cobrir o rosto principal, 1º quadro com ação + legenda, fim seco no clímax, duração 60–70 s, e o checklist V2 (seção 9).
8. Entrega/agendamento pelo GitHub (claude/metodo-imagens-codigo.md).

## 6. projeto.json (motor_cinematico.py)

```json
{"audio": "voz.mp3", "palavras": "palavras.json", "extras": "extras.py", "musica": null,
 "shots": [
  {"inicio": 0.0, "cenario": {"tipo": "interior", "luz": "quente", "parede": [150,40,45], "tapete": [120,25,35], "luminaria": true},
   "camera": {"de": [560,1180,1.7], "para": [540,1150,1.95]},
   "atores": [{"x": 430, "y": 1640, "escala": 1.15, "expr": "desconfiado", "chapeu": "imperador", "roupa": "azul", "detalhe": "cinto", "pose": "aponta", "fala": true},
              {"x": 760, "y": 1600, "escala": 0.9, "expr": "neutro", "chapeu": "coroa", "roupa": "vermelho", "espelhar": true}],
   "props": [{"tipo": "caixa", "x": 700, "y": 1660, "w": 260, "h": 300, "cor": "dourado", "escala": 0.8}]},
  {"inicio": 2.0, "transicao": "corte", "desfoque_fundo": 8, "cenario": {"tipo": "interior", "luz": "quente"},
   "camera": {"de": {"ator": 0, "parte": "rosto", "zoom": 4.2, "rot": -3}, "para": {"ator": 0, "parte": "rosto", "zoom": 4.8}},
   "atores": [{"x": 540, "y": 1700, "expr": "rindo", "chapeu": "coroa", "roupa": "vermelho"}]},
  {"inicio": 3.6, "transicao": "whip", "cenario": {"tipo": "exterior", "luz": "noite", "caminho": [90,90,110]},
   "camera": {"de": [540,1100,1.25], "para": [540,1000,1.4]},
   "atores": [{"x": 300, "y": 1650, "para": [700,1600], "expr": "assustado", "andando": true, "suor": true}]},
  {"inicio": 6.0, "transicao": "dissolve", "cenario": {"tipo": "mar", "luz": "tempestade", "ondas": 2.0}, "vfx": [{"tipo": "chuva"}],
   "camera": {"de": [540,1000,1.2,4], "para": [560,1050,1.35,-4]}},
  {"inicio": 8.4, "transicao": "flash", "cenario": {"tipo": "exterior", "luz": "por_do_sol"},
   "vfx": [{"tipo": "explosao", "em": 0.3, "x": 540, "y": 1150, "tam": 520}, {"tipo": "tremor", "em": 0.3, "forca": 22}],
   "texto_tela": {"texto": "DILATAÇÃO", "em": 0.5, "y": 520}}
 ]}
```
- `fim` de cada plano = `inicio` do próximo (automático). Coordenadas em 1080×1920; atores pelos pés (`y`).
- Expressões: neutro, desconfiado, bravo, feliz, rindo, chocado, assustado, triste, convencido, dormindo, sorriso_largo, pensando.
- Poses: normal, cintura, aponta, bracos_cima, explica, segura, cruzado, acena, mao_cabeca, empurra (ou `bracos` com ângulos próprios). **V3:** `coca_cabeca` (coça o lado da cabeça), `dedo_riste` (dedo levantado balançando, outra mão na cintura), `maos_rosto` (mãos nas bochechas), `comemora` (punhos para cima + pulinho). Valem em `pose` e `pose_em`.
- Chapéus: nenhum, cabelo, chef, capitao, coroa, bone, cartola, coco, capacete, imperador, bandana (`cor_chapeu`).
- Detalhes: gravata, cinto, avental, botoes. Extras: `bigode`, `suor`, `vapor`, `rosto` (ex. [150,90,200] para raiva roxa).
- `fala_em`: [[ini, fim], …] (segundos relativos ao plano) para a boca mexer só quando o boneco fala. **V3:** com `fala`/`fala_em` ativo a boca sincroniza com as sílabas do `palavras.json` (aberta/média/redonda/fechada, respeitando a expressão); `"boca_sync": false` (projeto ou ator) volta a boca piscando.
- **V3 – virar a cabeça:** `"olhar_em": [[0, "esq"], [1.2, "dir"], [2, "centro"]]` (ou número de -1 a 1) vira a cabeça com transição suave (olhos + boca + inclinação leve; `"gira_auto": false` tira a inclinação). `"gira"`/`"gira_em": [[t, graus]]` inclina a cabeça.
- **V3.1 – âncora (Bloco 6):** `"ancora": "<angulo>:<índice>"` (ex. `"frente:1"`; ou só `"1"` = índice no ângulo do plano; ou `"close_mesa"` em props) → o motor põe `x`, `y` e `escala` pela calibração do fundo 3D. Valores explícitos no ator vencem (ex. `"x": 1020` com `"ancora"` para entrar andando); `"ancora_dx"`/`"ancora_dy"` deslocam, `"escala_k"` multiplica a escala, `"para_ancora": "frente:3"` dá o destino de quem anda.
- **V3.1 – câmera limitada às bordas:** nos planos `placa3d` a câmera nunca mostra fora do fundo (sem faixa preta). Em cenário próprio do `extras.py` (1620×2880), ligar com `"limitar_camera": true` no plano.
- `props`: caixa, placa (texto curto, ex. jornal), imagem (PNG desenhado por código), `objeto3d` (seção 10), ou PROPS do `extras.py`.
- `vfx`: explosao, tremor, chuva, poeira, brilho, linhas (V2). **V3 (clímax):** `fogo` {x, y (base), largura, altura, intensidade}, `fumaca` {x, y, largura, escura, vento; `"cobre": true` enche o quadro}, `onda` {em, dur, `"de": "esquerda"`} (parede de água que cobre o quadro e fica), `desabamento` {em, dur, material: pedra|madeira|tijolo|misto, chao, pecas, nevoa}. Onda e desabamento já tremem a câmera; fogo, onda e desabamento já tocam SFX. `sfx`: [{"em": 0.2, "nome": "pop|whoosh|impacto|rumble|fogo|onda|desabamento"}].
- `extras.py`: `CENARIOS = {"ferrovia": func(p) -> (Image 1620×2880 RGBA, dyn|None)}`, `PROPS = {"jarro": func(p) -> Image RGBA}`. `dyn(fr, t, w2s, fator, lt)` desenha por quadro (animação de cenário).
- Render: ~40 s para 12 s de vídeo (~3 min para 60 s) no V2; V3 com fundos 3D + VFX ≈ 5 s por segundo de vídeo (~5 min para 60 s). Exemplos no repositório: `exemplos/2026-11-28-demo-bloco5/` (recursos V3) e `exemplos/2026-11-29-pagodes/` (vídeo completo com fundos 3D, âncora, closes, camadas animadas).

## 7. Pós-publicação (48 h depois)

- Retenção média (meta 75%+), duração média vs. total, ponto onde a curva cai, e **% que assistiu de novo (loop)** — o fim seco existe para isso.
- Vídeo fraco não se apaga.

## Checklist final

- Gancho é uma AÇÃO absurda nos primeiros 3 s (não pergunta).
- Tem deboche, virada, explicação e clímax visual.
- Sem CTA/pergunta dentro do vídeo; termina seco no impacto.
- Todo fato confere com a fonte.
- Plano novo a cada 1–3 s; nenhum plano parado.
- Closes de reação nítidos com fundo desfocado.
- Legenda 1–2 palavras, branca, ~66 px, y≈1350.
- Personagens e cenários originais (desenhados por código / Blender por código).
- 60–70 s.
- Checklist V2 da seção 9.
- **V4:** `auditoria_v4.py` OK antes do render e de novo com o vídeo (`auditoria_v4.py projeto.json saida.mp4`); checklist da seção 11.

## 8. Regras de coerência (lições da revisão de 28/11/2026)

O 1º demo falhou porque os planos foram feitos sem olhar a frase: "a corte caiu na gargalhada" em cima de um cozinheiro no mar, "o chão abriu" numa sala escura. Regras:
- **Cada plano nasce da frase que está sendo dita.** Decupar marcando o início do plano na palavra (`[ID]` no roteiro, como em `claude/exemplo-virada-build.py`): o que a legenda diz tem que estar na tela (falou "bacia" → bacia aparece; "riram" → bonecos rindo; "germe" → germe).
- Mesmo personagem = mesma roupa/chapéu em todos os planos; cada papel com chapéu próprio.
- Placa/texto de cenário só onde aparece inteiro no enquadramento; senão, tirar.
- Cabeça nunca cortada pela borda; pés só podem sair do quadro no enquadramento `busto` (corpo cortado na cintura/peito pela borda de baixo, como na referência). Conferir no último quadro do plano (a câmera se move).
- Legenda nunca em cima de rosto: o motor desvia sozinho (abaixo ou acima das cabeças); conferir na folha.
- Insert de objeto (mãos, gráfico, microscópio) precisa ser legível em 1 s: objeto grande, fundo limpo.
- Nenhum plano acima de 3,5 s: frase longa vira 2 planos.
- Brilho/luz sem borda quadrada (corrigido no motor).
- Vídeo só visual para validar: `"sem_audio": true, "duracao": X` no projeto.json + palavras.json com tempos estimados (o build de exemplo gera).

Exemplo completo aprovado para revisão (28/11/2026): "O médico que mandou lavar as mãos" (Semmelweis, Viena 1847), 164 palavras, 64,6 s, 35 planos (média 1,85 s). Arquivos: `claude/exemplo-virada-build.py` (roteiro com marcas + decupagem) e `claude/exemplo-virada-extras.py` (cenários: enfermaria, autópsia, porta, Viena, hospício, hospital, microscópio, mãos, gráfico).

## 9. Calibração V2 – Semmelweis × canal de referência (28/11/2026)

Comparação quadro a quadro do vídeo final do Semmelweis (63 s, 38 planos) com os 5 exemplos do canal (Downloads/Exemplo 1–5.mp4). Nota geral: **acuracidade de formato 76%**, **modelagem visual 44%**, média ponderada **58%**. O formato (ritmo, duração, legenda, gancho, estrutura) já está perto; o que mais separa é o visual (cenário, composição, atuação, cor) e o clímax.

| Critério | Referência | Semmelweis | Nota |
|---|---|---|---|
| Ritmo de corte | ~1–2 s, câmera sempre em movimento | 1,64 s de média, 5% de quadros parados | 9/10 |
| Duração | 60–65 s | 63 s | 10/10 |
| Legenda | 1–3 palavras, ~48 px de letra, y 69–72% | 1–2 palavras, 78 px (grande demais) | 8/10 |
| Gancho-ação | ação já acontecendo no quadro 1 | boneco parado ao lado da bacia | 7/10 |
| Estrutura absurdo → deboche → virada → prova | completa | completa, mas o final é triste e sem evento | 7/10 |
| Clímax visual + fim seco | explosão/onda/desabamento na última palavra | pia do banheiro + 1 s de silêncio | 3/10 |
| Áudio | sem nenhuma pausa > 0,25 s, -14 LUFS | 3 pausas, voz desacelerada 6% | 6/10 |
| Cenários | densos, 3 camadas de profundidade, contorno preto, muita cor | paredes lisas, poucos objetos, tons marrons | 3/10 |
| Composição | bonecos fora do centro, sobrepostos, objeto em primeiro plano | boneco centralizado de frente, sem primeiro plano | 4/10 |
| Atuação | expressão muda dentro do plano a cada fala, linhas de impacto | expressão fixa por plano | 4/10 |
| Cor e luz | saturada, arco dia → noite → fogo | dessaturada, quase tudo marrom/cinza | 4/10 |
| Variedade de lugar | cenário muda com a história | "porta" em 14 de 38 planos (37%) | 5/10 |
| Texto na tela | quase zero (só placas diegéticas) | cards "VIENA, 1847", "1 EM CADA 10" e gráfico de barras | 5/10 |

### O que o motor V2 já faz sozinho
- Legenda 66 px, y 1350, sombra mais leve.
- Saturação 1,22 e contraste 1,06 em todo quadro (mudar com `"saturacao"`/`"contraste"` no projeto.json).
- Câmera com `de` = `para` vira push-in de 6% (nenhum plano parado).
- Rotação sem cantos pretos (o zoom de compensação antigo era insuficiente acima de ~3°).
- SFX automático: pop nas linhas de impacto, impacto no flash.

### Recursos novos do motor V2 (usar em todo vídeo)
- `"expr_em": [[0.8, "chocado"]]` e `"pose_em": [[0.8, "bracos_cima"]]` no ator: a reação acontece na palavra, dentro do plano. **Mínimo 1 a cada 3 planos com bonecos.**
- Prop com `"frente": true` (opcional `"paralaxe": 1.35`, `"desfoque": 6`): objeto grande e desfocado em primeiro plano, na borda do quadro. **Mínimo 6 planos por vídeo** (os fundos 3D já trazem objetos de 1º plano em cada ângulo; prop `objeto3d` com `"frente": true` em y≈1640 e largura 300–350 aparece na borda de baixo).
- `{"tipo": "linhas", "em": 0.8, "x": .., "y": .., "estilo": "impacto|velocidade"}`: linhas de ênfase em susto, grito, corrida (x/y no centro da cabeça).
- Câmera `"parte": "busto"`: plano médio com o corpo cortado pela borda de baixo (o enquadramento mais usado na referência).
- `M.contorno(im, 6)` no extras.py: contorno preto em qualquer camada/objeto (estilo cel-shading).

### Regras novas de decupagem e cenário
1. **Cenário denso:** todo cenário do extras.py tem 3 camadas (fundo, meio, objetos perto), pelo menos 8 objetos da época/lugar, 1 fonte de luz com `brilho`, contorno preto nos objetos e cores saturadas. Parede lisa ou piso vazio = refazer.
2. **Variedade:** nenhum cenário em mais de 25% dos planos. Cada lugar novo entra com whip ou dissolve.
3. **Composição:** boneco fora do centro (terço esquerdo/direito), 2–3 bonecos sobrepostos em profundidade no deboche, dutch de 6–10° nos closes de reação.
4. **Texto:** nada de card de título ("CIDADE, ANO") nem gráfico de barras em fundo liso. Dado vira objeto da cena (placa na parede, quadro-negro, jornal na mão do personagem).
5. **Clímax:** os últimos 3–6 s são um evento visual grande com `flash` + `tremor` + `explosao`/VFX, e a última palavra coincide com o impacto. Nada de plano calmo no final.
6. **Áudio:** duração pelo roteiro (190–210 palavras), sem `atempo` e sem silêncio no fim; nenhum trecho mudo > 0,25 s.
7. **1º quadro:** ação em andamento (mão no objeto, objeto caindo, boneco correndo), não pose parada.

### Checklist V2 (somar à revisão em loop)
- Folha 1 quadro/s: nenhum cenário em > 25% dos planos; ≥ 6 planos com primeiro plano; ≥ 1/3 dos planos com bonecos usando `expr_em`.
- Nenhum card de texto/gráfico em fundo liso.
- Últimos 3 s: evento visual + flash/tremor, corte na última palavra.
- `silencedetect=n=-40dB:d=0.4` no mp4 final: zero ocorrências (nenhum buraco de áudio, nem no fim).
- Cantos do quadro sem preto nos planos com rotação.

### Próximo nível
- Híbrido 3D: **ativo desde 29/11/2026 (Bloco 6)** na forma de fundos pré-renderizados no Blender + bonecos/VFX do motor 2D (seção 10). Documentação: `claude/modelo-3d-hibrido.md`.
- 3D completo (vídeo inteiro em 3D, render no PC do usuário): `claude/modelo-3d-completo.md` — stand-by, só se o usuário pedir.

## 10. Fundos 3D (regra obrigatória desde 29/11/2026 – Bloco 6)

**Regra:** usar `placa3d` sempre que existir fundo para o lugar. Se o lugar não existir no catálogo (`claude/biblioteca-fundos-3d.md`):
- **com o PC do usuário disponível** (sessão acompanhada, app do Claude aberto e pasta `Downloads\piloto3d` conectada): gerar o cenário com `blender/biblioteca_3d.py` (novo `cenarios_loteN.py`, 3 ângulos × dia/noite, 4 pontos de calibração, ≥15 objetos, 1º plano com `fp()`), testar em 0,2× na nuvem, renderizar no PC, subir em `fundos/<cenario>/` e acrescentar a linha no catálogo;
- **sem o PC** (tarefa agendada na nuvem): cenário 2D desenhado no `extras.py` (como no Semmelweis) e anotar no histórico o cenário que vale gerar depois.

**Uso no projeto.json** (repositório clonado; `FUNDOS_DIR=<clone>/fundos`, `OBJETOS_DIR` padrão `<clone>/objetos`):
- `"extras": "extras_placas_3d.py"` (copiar de `motor/`) e o `extras.py` da história ao lado (é carregado como `EXTRAS_BASE`: cenários/props 2D próprios continuam valendo).
- Plano: `"cenario": {"tipo": "placa3d", "nome": "<cenario>", "angulo": "frente|direita|esquerda|close_mesa|close_chao", "hora": "dia|noite"}`.
- Atores: `"ancora": "<angulo>:<índice>"` (ex. `"frente:1"`) — posição e escala pela calibração, sem conta manual. Os pontos 0–1 ficam perto da câmera (escala ~2: usar `busto`/close), 2–3 mais ao fundo (~1,3: plano médio/geral).
- Inserts: close (`close_mesa`/`close_chao`) + prop `{"tipo": "objeto3d", "nome": "lupa", "vista": "tres_quartos", "cenario": "<cenario>", "close": "close_mesa", "ancora": "close_mesa"}` (tamanho real automático).
- Cenário próprio que reaproveita a calibração de um fundo: incluir `"nome"` e `"angulo"` no dicionário do cenário (ex. `{"tipo": "asakusa_anim", "nome": "asakusa", "angulo": "alto"}`) e `"limitar_camera": true` no plano.
- **Animar partes do fundo 3D** (prédio balançando, desabando): o Blender grava camadas do ângulo (`render_camadas` em `blender/cenarios_lote4.py`: base sem as peças + PNG transparente de cada peça + camada `frente` com o que fica na frente) e o `extras.py` compõe por quadro com `dyn` (exemplo: `exemplos/2026-11-29-pagodes/extras.py`, `asakusa_anim`).
- Variedade (seção 9): ângulos diferentes do mesmo cenário contam como planos diferentes, mas o mesmo cenário não deve passar de ~30% dos planos.

Vídeo-teste do Bloco 6 (29/11/2026): "Por que os pagodes do Japão não caem" (67,2 s, 32 planos) — resultado e nota na seção 9 do plano `claude/plano-biblioteca-3d.md`.

## 11. V4 – 2ª calibração com os 5 vídeos do canal (29/11/2026) – OBRIGATÓRIO

Reabertos os 5 exemplos (Downloads/Exemplo 1–5.mp4) e comparados com o vídeo do pagode (V3.1, agendado para 30/11). O pagode ficou em **~72%**; os tópicos abaixo de 80% viraram regra e recurso do motor V4. Vídeo-teste com o mesmo roteiro/voz do pagode no V4 (`exemplos/2026-11-29-v4-teste-pagodes/`, não publicado): nota na tabela. Versão anterior deste padrão: histórico do git (`docs/padrao-obrigatorio-videos.md`, antes do PR #10).

| Tópico | Referência (5 vídeos) | Pagode V3.1 | Teste V4 |
|---|---|---|---|
| Gancho | ação absurda no quadro 1, 2–3 planos em 3 s | 50% (carpinteiro parado 2,5 s) | ~90% |
| Câmera e transição | câmera viaja; 0–2 cortes secos por vídeo | 50% (27 cortes secos, push-in de 6%) | ~85% |
| Cor e luz | arco dia → noite/tempestade → fogo, feixes de luz, brilho | 55% (só dia, luz chapada) | ~85% |
| Atuação | expressão e corpo mudam dentro do plano | 60% | ~82% |
| Visual | bonecos com volume integrados à luz, profundidade | 55% | ~80% |
| Desenvolvimento | lugar/hora mudam com a história | 75% | ~85% |
| Retenção (estimada) | gancho forte, 0 pausas > 0,25 s, fim seco | 65% | ~85% |

**Onde está o V4:** `motor/` do `main` do repositório. Se `motor/auditoria_v4.py` não existir no `main` (PR #10 "Motor V4" ainda não mergeado), no clone rode `git fetch --depth 1 origin motor-v4 && git checkout -B motor-v4 FETCH_HEAD` e use essa branch (motor e exemplo). Base do próximo vídeo: `exemplos/2026-11-29-v4-teste-pagodes` (gancho em 3 planos, `"v4": true`, `"arco"`).

### Regras V4 (somam às seções 3–10)
1. **Gancho (meta 90–95%)**
   - 1ª palavra em 0,0 s; frase 1 = quem + verbo de AÇÃO + coisa absurda ("O carpinteiro martelou…", "Ele serrou buracos no trilho…"). Nada de contexto antes da ação.
   - **3 planos nos primeiros 3 s** (marcar `[S01] … [S01B] … [S01C]` no roteiro): 1º plano ≤ 1,2 s com o protagonista FAZENDO a ação (`pose`: `martela`, `serra`, `ergue`, `empurra_forte`, `corre`, ou objeto caindo/VFX), `"entrada": "snap"`, `vfx linhas` e `sfx impacto` em 0 s; 2º plano mostra o resultado/objeto em movimento de câmera grande (grua/tilt); 3º plano já é a consequência ou o diagrama montando.
   - O 1º quadro tem ação + legenda; a expressão muda dentro do 1º plano (`expr_em`).
2. **Câmera e transições:** `"v4": true` liga câmera viva (plano que se move pouco ganha dolly de 18% + deriva lateral, tremido de mão, arranque rápido `out2`) e transições automáticas sem corte seco (`viagem`/`deslize` + whoosh). Escrever movimentos grandes: grua (`cy` mudando 300–600), órbita (`cx` + `rot`), dolly (zoom ±25%).
3. **Cor e luz:** sempre `"arco": [[t, look], …]` no projeto.json com **≥ 3 looks**, terminando em `fogo`, `noite`, `entardecer` ou `tempestade` (looks: `dia`, `entardecer`, `noite`, `tempestade`, `fogo`, `interior`). O look aplica tom frio nas sombras/quente nas luzes, brilho (bloom) e feixes de luz; em `noite` o fundo `placa3d` troca sozinho para a versão noturna. Look por plano: `"look": "noite"`; ajuste fino: `"look_ajuste": {"sat": 1.4}`; sem feixes: `"raios": false`. A luz tem que ser coerente com o fato (ex.: terremoto de Kanto ao meio-dia → `tempestade` de poeira, não noite; incêndio de Kanto → `fogo`).
4. **Atuação:** automática no V4 (balanço do corpo, cabeça/corpo no ritmo da fala, "pop" com pulinho na troca de expressão/pose, inclinação do gesto, entrada com escala). Na decupagem: ≥ 85% dos planos com bonecos com alguma mudança interna (`expr_em`, `pose_em`, `olhar_em`, `fala`, gesto) e ≥ 4 planos com gesto de ação.
5. **Visual:** boneco integrado à luz da cena (tinta ambiente + luz de recorte + volume no corpo e brilho na cabeça, tudo automático no V4); desfoque de fundo automático pelo zoom (close ≥ 2,6 → 7; médio ≥ 1,6 → 3); ≥ 50% dos planos com 1º plano ou desfoque; ≥ 12 enquadramentos de cenário distintos (lugar × ângulo × modo).
6. **Desenvolvimento:** nenhum lugar > 30% do tempo; trocar de lugar ou hora em toda janela de 12 s; um evento visual (gesto de ação, linhas, tremor, brilho, VFX) em toda janela de 8 s.
7. **Retenção:** `apertar_pausas.py` sempre (zero pausa > 0,25 s), 55–66 s, evento nos últimos 3 s, fim seco na última palavra, -14 LUFS (o V4 normaliza sozinho).
8. **Auditoria:** `python3 motor/auditoria_v4.py projeto.json` antes do render (corrigir até OK) e `… projeto.json saida.mp4` depois. As notas são proxies objetivos; a revisão visual (folha 1 quadro/s) continua obrigatória.

### Recursos novos do motor V4 (`"v4": true`; opções em `"v4_cfg"`)
- Projeto: `"arco"`, `"v4_cfg": {"tremido": 1.0, "camera_viva": true, "atuacao": true, "integra": true, "sem_corte_seco": true, "dur_transicao": 0.26, "tom": 0.24}`, `"lufs"` (padrão -14 no V4).
- Plano: `"entrada": "snap"`, `"look"`, `"look_ajuste"`, `"raios"`, `"raios_de": [x, y]` (fração da tela), `"camera_viva": false`, `"tremido": 0`, `"corte_seco": true`, `"transicao": "viagem|deslize"`.
- Ator: poses `martela` (martelo na mão), `serra` (serrote), `ergue`, `empurra_forte`, `corre` (anda sozinho, braços bombeando); `"inclina_corpo": graus`; `"atua": false` / `"integra": false` desligam no ator.
- Ferramentas: `motor/apertar_pausas.py`, `motor/auditoria_v4.py`. Regressão: projeto sem `"v4"` renderiza idêntico ao V3.1 (pagode inteiro, 2.016 quadros, 0 diferentes).
- Render: ~0,3 s por quadro (≈ 10 min para 65 s na nuvem, 2 CPUs).


## Ponte por telas (V5, 12/12/2026) · transição suave entre lugares, vale para Shorts 9:16 e longo 16:9
Opt-in: `"ponte_telas": true` no `projeto.json` (com `"v4": true`). Sem ela, tudo renderiza **idêntico** (teste de regressão por hash: 901 quadros iguais, motor antigo x novo).
Com ela, toda troca de LUGAR (cenário diferente) que não tem `transicao` explícita vira `"tela"` (mesmo lugar continua `deslize`). `"transicao": "tela"` força numa troca.
A câmera sai da cena A por uma **tela** (computador), atravessa um palco e **mergulha numa segunda tela** (telão) onde a cena B já está rodando, até ela preencher o quadro.
Três fases de `dur_transicao` (padrão 0,26 s) cada, com os MESMOS parâmetros de câmera do motor, sem inventar movimento novo:
1. **viagem** (zoom que sai da cena A até a tela do computador): ease `out2`, desfoque radial `_zblur` com sin(pi k);
2. **deslize** (pan lateral até o telão): ease `inout`, desfoque de movimento `whip()`; `dir_whip` alterna o lado;
3. **viagem** (zoom que entra no telão até a cena B preencher o quadro): ease `out2`.
Câmera de mão do V4 (4/z px e 0,3° de rotação) ativa durante a ponte e zerada nos extremos: o 1º quadro é IDÊNTICO à cena A e o último à cena B. As cenas A e B seguem vivas (como na `viagem`).
Som automático: whoosh na saída, whoosh no pan e pop ao entrar no telão. Funciona nos dois motores (`motor_cinematico.py` e `motor_16x9.py`); as telas acompanham a proporção do quadro (vertical nos Shorts).
Não altera a câmera de cada plano (de/para, push-in, câmera viva, snap, tremor): continuam como na seção 4.

---

## Padrão de áudio e vida (vertical **e** horizontal)

Incorporado em dez/2026 a partir da comparação com a skill `cartoon-audio-short`. Vale para **9:16 e 16:9** (nada depende do formato). Tudo é **opt-in** por chave do projeto: projetos antigos continuam com os mesmos quadros e o mesmo áudio (validado por `motor/teste_regressao.py`). **Vídeos novos devem ligar tudo.**

**Atalho: `"padrao": "v5"` no projeto liga tudo de uma vez** (`v4`, `mix_relativo`, `antecipa_reacao_quadros: 2`, `v4_cfg.vida`, `v4_cfg.dof` e trilha gerada `misterio` 100 BPM). Para a música parar na virada, informe `"virada": SEG` (segundo da frase da virada). Qualquer chave escrita à mão no projeto vence o atalho. Câmera (`efeito`, `foco`, `travelling`, `chutes`) e `enfase` continuam por plano. Projetos sem `"padrao"` ficam exatamente como antes.

| Chave do projeto | O que faz |
|---|---|
| `"mix_relativo": true` | Mixa por nível **relativo à voz**: trilha = 50% do RMS (com gate) da voz (−6 dB); SFX ≤ 50% e pico ≤ 0,7× o pico da voz; sem ducking nem compressão; depois só ganho linear até −14 LUFS + limitador de pico −1 dBFS. Imprime os níveis medidos (`mix_relativo: {...}`): conferir música ≈ −6 dB. (`motor/mix_relativo.py`) |
| `"trilha": {"bpm":100,"clima":"misterio","virada":SEG,"seed":7}` | Trilha **gerada por código** (`motor/trilha.py`, só numpy). Climas: misterio, tenso, leve, epico. Na `virada` a música **para**, entra um golpe grave (sting) e um drone baixo até o fim. Qualquer duração. `"musica": "arquivo"` continua valendo e tem prioridade. |
| `eventos` com `sting` | SFX de golpe grave extra (usar na frase da virada, junto do push-in). |
| `"antecipa_reacao_quadros": 2` | Reações (`expr_em`/`pose_em`) caem 0–3 quadros **antes** da palavra. |
| `v4_cfg.vida: true` (ou `vida` no ator) | Personagem **nunca congela**: balanço sutil contínuo + cabecada nas palavras listadas em `enfase: [t,...]` (segundos locais do plano). |
| `v4_cfg.dof` (ou `dof` no plano) | Desfoque de fundo em planos fechados (zoom ≥ `z_min`, padrão 1,25; `raio` padrão 4). Atores ficam nítidos. Ex.: `"dof": {"z_min":1.3,"raio":5}`. |

**Câmera (dentro de `camera` do plano; opt-in, mesmas coordenadas do motor em 9:16 e 16:9):**

| Chave | Efeito |
|---|---|
| `"efeito": "drone"` | Arco lateral + sobe + abre com leve giro (revelação). Usa `de`/`para` como início e fim. |
| `"efeito": "empurrao"` | Push-in que chega girando ~4° (frase da virada, junto do `sting`). |
| `"efeito": "recuo"` | Afastamento: começa fechado e abre revelando o cenário. |
| `"efeito": "grua"` | Varredura vertical mantendo o zoom. |
| `"caminho": [[cx,cy,zoom,rot], ...]` | Caminho curvo próprio (Catmull-Rom), pontos igualmente espaçados no plano. |
| `"chutes": [{"em":s,"forca":.12,"dur":.3}]` | Tranco de zoom em impacto. |
| `"travelling": {"dx":90,"forca":1,"mapa":"prof.png"}` | Câmera "atravessando" o cenário: paralaxe 2,5D, o primeiro plano desliza mais que o fundo. Sem `mapa`, usa gradiente (embaixo = perto). `mapa` = PNG em tons de cinza (claro = perto), ex. passe de profundidade do Blender. Não é 3D real: o cenário continua sendo a imagem pré-renderizada. |
| `"foco": [{"em":0,"ator":0},{"em":1.2,"ator":1,"dur":.4},{"em":2.5,"ator":"fundo"}]` (no **plano**, não na câmera) | Rack focus: só o ator em foco fica nítido, os outros e o fundo desfocam; `"ator":"fundo"` deixa o cenário nítido. `foco_raio` (padrão 5) no plano. |
| `tremor` / `vfx tremor` | Tremida já existente (impactos). |

Sem essas chaves, a câmera segue `de`→`para` como antes. Regra: plano sem movimento por 4+ quadros não existe; ritmo = recuo/grua/drone nos planos de revelação, push-in na virada, chute nos impactos.

**Regras de roteiro/cena (valem para os dois formatos):**
- Fato real: **checar na web antes** de oferecer; lenda vira "diz a lenda". Nenhuma pessoa real viva como alvo de piada.
- Texto dentro da cena em PT-BR com acentuação correta e **nunca espelhado**.
- A luz marca o momento (dia = normal, dourada = declínio/drama, azul-noite = explicação). **Salto de tempo/lugar = flash branco** (transição `flash`).
- Frase da **virada**: música para + sting + push-in (com leve rotação). O desfecho físico cai na palavra final.
- Nada parado por 4+ quadros: câmera viva, ator com `vida`, movimento secundário.
- **Antes de renderizar vídeo longo:** rodar `python3 motor/lint_projeto.py projeto.json` (erros: parede vazia com personagem, texto espelhado; avisos: plano longo/curto, nada se mexendo, mix/trilha/vida desligados) **e** gerar a folha de contato (`motor/folha_planos.py`) para olhar quadro estreito, ângulo vazio, personagem escondido e contraste. Só então renderizar.

---

## Padrão V6 (18/12/2026) · a ficha dos 44 Shorts virais manda
Decisão do usuário: onde a ficha do Gemini dos canais @ricksclips3000 e @gustales3200 diverge do motor, **vale a ficha** (dados e limites em `docs/segredo-viral-rick-gustales.md`). Atalho: `"padrao": "v6"` no `projeto.json` (superconjunto do v5: liga tudo do v5 + o que está abaixo). Projetos sem `"padrao": "v6"` renderizam como antes.

| Campo da ficha (44 vídeos) | Antes no motor | V6 (`padrao: "v6"`) |
|---|---|---|
| Transição: corte seco predominante (18 de 18 dos mais vistos; zoom in a cada plano) | `sem_corte_seco`: toda troca virava viagem/deslize | transição padrão = **corte seco** (`v4_cfg.sem_corte_seco` false); viagem/deslize/tela só se o plano pedir |
| Câmera: intensa e variada: zoom in em 41 de 44 vídeos, pan/travelling em 30+, zoom out e aéreo, mudança a cada ~2,5 s; shake raro (5 de 44) | push-in de 6–18% e tremido de mão em todo plano | `v4_cfg.camera_intensa` (liga no v6): plano com movimento fraco recebe, em rodízio, push-in forte (×1,38), travelling lateral, push-in com giro, recuo, grua ou arranque (×1,48); câmera escrita à mão no plano não muda; tremido de mão 0 (`v4_cfg.tremido`) |
| Legenda: 2,5 palavras por bloco (1 a 3); palavra falada em cor em 37 de 44 | 1–2 palavras, branca, sem destaque | blocos de até 3 palavras (18 caracteres) e a **palavra falada em amarelo** (`legenda_ativa`) |
| Lip sync: não em 31 de 44 | boca em sincronia com a fala (V3) | `boca_sync` false (boca do V2, sem sincronia) |
| Ritmo: 24 cortes por ~60 s, plano médio 2,5 s, estímulo novo a cada 2,6 s | 25–35 planos, média ~2 s, plano ≤ 3,5 s | `lint_projeto.py` avisa fora de 18–34 planos, média 2,0–3,2 s ou plano > 4,5 s |
| SFX: mediana 3 por vídeo (impactos) | whoosh em toda transição | sem whoosh automático (corte seco não gera); SFX só nos eventos pedidos |
| Efeitos: faíscas, partículas de madeira, poeira | só poeira em desabamento | novos `vfx`: `faiscas`, `lascas`, `nuvem_poeira` |
| Gráficos: setas, placa de dias, cronômetro, número | contador, celular | novos `overlays`: `seta`, `placa`, `cronometro` (número em destaque = `contador` com de=para) |
| Voz: masculina, energia alta, rápida, sem pausa | Matheus (ElevenLabs) | voz Fenrir do Gemini (seção abaixo) |
| Roteiro/virada: virada 35–41 s, payoff 50–54 s, ~195 palavras | igual (30–45 s / 45–55 s) | sem mudança (já bate) |
| Gancho: ação no quadro 1, 3 planos em 3 s | V4 | sem mudança; `lint_projeto.py` avisa |

**Limite da ficha:** ela dá o tipo e a frequência dos movimentos, não a amplitude; as amplitudes da câmera intensa (×1,10 a ×1,48, giro de 2–3,5°) são ajuste meu, calibrar vendo o primeiro vídeo V6.

**O que não entrou:** física/ragdoll 3D (11 de 35 vídeos do Rick citam; os mais vistos usam estilos misturados, então não há sinal de causa).

### V6 · segunda rodada (18/12/2026): conferência com o Gemini lado a lado
Amostra de 8 s do motor comparada pelo Gemini com 3 Shorts de 36 mi, 34 mi e 9,8 mi de views. Nota inicial 4,5; melhor nota depois dos ajustes 5,8 (limites do juiz abaixo). Ajustes que entraram, todos só com `padrao: "v6"`:
- **Plano longo vira vários cortes de câmera na mesma cena** (`plano_max_s` 1,8 s; `plano_max_vazio_s` 1,2 s para cenário sem personagem; 0 desliga; `nao_dividir` no plano). Cada corte muda o enquadramento (zoom ×1,0/.72/1,48/.82/1,7) e entra com snap. Plano com ator que anda (`para`) não divide.
- **Snap de zoom em todo corte** (`entrada: snap`, ~28% decaindo em 0,3 s), tremido de mão leve (0,6) em vez de 0.
- **Legenda**: caixa alta, grande, contorno grosso, 2 palavras por bloco, sem pontuação final, palavra falada em amarelo. (A ficha tem caixa alta em 11 de 44, mas nos 3 vídeos comparados é caixa alta.)
- **Personagem flat** (sem luz 3D integrada, traço ×1,5, corpo mais cheio e mais curto, sombra de contato escura nos pés).
- **Boneco cápsula (rodada 3)**: membros ×1,4, olhos ×1,4, corpo 245 de largura × 285 de altura, perna 140 (globais `LIMB`, `OLHO`, `ALT_CORPO`, `PERNA`, `LARG_CORPO`, ligados no `v6`). Mesmo desenhador do palito, então chapéus, expressões, gestos e boca continuam funcionando; sem v6 o boneco é idêntico ao anterior.
- **Cena mais clara**: bloom 40%, sem raios de luz, brilho +16%, vinheta 85.
- **Fogo**: camada própria com brilho suave nas bordas, luz laranja oscilante sobre cenário e personagens (`LUZ_FOGO`), fumaça sem fatias.
Sem efeito em projetos sem `padrao: "v6"` (teste de regressão por quadro).

**Limites do juiz Gemini (não confiar numa nota só):** a nota varia de 4 a 6 entre rodadas e a lista de correções se contradiz (uma rodada pede mais luz de fogo, a seguinte pede menos bloom). Mesmo a 24 fps ele enxerga só os cortes de cena (1,0/3,0/5,5/7,1 s) e não os cortes de câmera dentro da cena, e diz "câmera estática" num trecho com zoom, giro e grua. Cota gratuita: modelos grandes esgotam em ~8 chamadas por dia (429); os leves alucinam ("plano único sem cortes"). Para o vídeo inteiro (60 s) a leitura é mais confiável que em amostra de 8 s.

**Teste de premissa (antes de escrever o roteiro).** O pacote decide mais que a produção (Gus Tales: mesma produção, 7,5 mil a 9,8 mi). Reprovou, trocar o tema:
1. Há um **paradoxo concreto**: "X que deveria funcionar não funciona" / "alguém fez Y absurdo e deu certo" / "regra estranha de um lugar real".
2. O substantivo central é **cotidiano e visualizável** (trilho, loteria, óleo no mar, emprego, janela, estrada, escudo), não conceito abstrato.
3. O título promete a **resposta escondida** sem entregá-la ("Por que… não funciona", "O X que Y", "O trabalho que ninguém quer no Japão").
Evitar: "Como X realmente funciona", "A ciência por trás de X", "Ele + verbo + objeto banal" sem paradoxo, temas distópicos/abstratos. Ao montar a pauta, copiar a fase boa do canal de referência (outubro/início de novembro do Rick), não os 5 últimos vídeos.

### Voz dos Shorts do Fato Chocante (18/12/2026): Gemini Fenrir
Aprovada pelo usuário numa amostra de 11 s. Fica gravada em `motor/voz_fato_chocante.json` (nome "Fenrir - Shorts Fato Chocante", modelos em ordem de tentativa, estilo "tom narrativo, rápido e enérgico"). Gerar: `GEMINI_API_KEY=… python3 motor/voz_gemini.py roteiro.txt pasta_saida`.
Tratamento feito pelo motor (o Gemini não faz): cada silêncio é comprimido para no máximo 0,16 s direto no áudio e a fala começa em 0,0 s; backup `voz_original.mp3` nunca sobrescrito; tempos de palavra por faster-whisper se instalado, senão estimativa por letras sobre a fala real; loudness vai a -14 LUFS no mix (`mix_relativo`). Cota grátis: 20 pedidos por dia por modelo (a chave tem rodízio de modelos). A voz Matheus (ElevenLabs) segue disponível para os outros formatos.
