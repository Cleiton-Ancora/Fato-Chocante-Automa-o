# Biblioteca de fundos 3D (catálogo)

Fundos pré-renderizados no Blender (`claude/biblioteca_3d.py` + `claude/cenarios_lote1.py` / `cenarios_lote2.py` / `cenarios_lote3.py`) para o cenário `placa3d` do motor 2D V2 (`claude/extras_placas_3d.py`).
Repositório: `Cleiton-Ancora/Fato-Chocante-Automa-o`, pasta `fundos/<cenario>/` — arquivos `<cenario>_<angulo>_<hora>.jpg` (1620×2880, JPG 92) + `calibracao.json`.
Ângulos: `frente`, `direita`, `esquerda`. Horas: `dia`, `noite` (noite real do Blender: luar azul + luminárias acesas; não precisa escurecer na pós). Exceção: `cidade_noite` tem `entardecer` e `noite` (sem `dia`).

Uso no plano: `"cenario": {"tipo": "placa3d", "nome": "palacio", "angulo": "frente", "hora": "noite"}` com `FUNDOS_DIR=<clone>/fundos`.
Boneco no ponto i: `x = pe_x/1,5`, `y = pe_y/1,5`, `escala = ((pe_y − topo_y)/1,5)/359` (topo = cabeça de boneco de 1,92 m).
**Motor V3.1 (Bloco 6):** basta `"ancora": "<angulo>:<i>"` no ator (ex. `"frente:1"`) — o motor faz essa conta sozinho (`ANCORA` do `extras_placas_3d.py`). Valores explícitos (`x`, `y`, `escala`) vencem; `ancora_dx`/`ancora_dy`/`escala_k` ajustam; `para_ancora` dá o destino de quem anda.

| Cenário | Ângulos | Horas | Lugar/época | Objetos principais | Caminho no repo | Pontos de calibração (pe x,y px – frente) |
|---|---|---|---|---|---|---|
| `hospital` | frente, direita, esquerda | dia, noite | Viena, 1847 – corredor de hospital | porta dupla 'ALA DOS MÉDICOS', janelas c/ cortina, arandelas, quadros, banco, armário c/ frascos, pedestal c/ bacia de cloro, cabideiro c/ cartola (124 peças) | `fundos/hospital/` | 11 pontos; frente: 919,2157; 1376,2148; 636,1965; 1537,2029 |
| `palacio` | frente, direita, esquerda | dia, noite | Europa, séc. XVII–XIX – salão do trono | trono dourado, tapete vermelho, 6 colunas de mármore, 3 lustres, 4 estandartes, 4 armaduras, vitral, retratos, velas, cordão de veludo (419 peças) | `fundos/palacio/` | 12 pontos; frente: 366,2166; 1254,2166; 307,1965; 1294,1985 |
| `navio` | frente, direita, esquerda | dia, noite | Mar aberto, séc. XVII–XVIII – convés de veleiro | 2 mastros c/ velas, enxárcias, 8 canhões, barris, caixotes, timão, rolos de corda, escotilha, lanternas, mar e céu (235 peças) | `fundos/navio/` | 12 pontos; frente: 417,2244; 1203,2244; 355,2011; 1263,2044 |
| `rua_epoca` | frente, direita, esquerda | dia, noite | Cidade, séc. XIX – rua de paralelepípedo | fachadas c/ lojas (PADARIA, BOTICA, ALFAIATE, TABERNA, RELOJOARIA, ARMAZÉM), lampiões, carroça, barris, varal, torre do relógio, placa RUA DIREITA (882 peças) | `fundos/rua_epoca/` | 12 pontos; frente: 358,2270; 1262,2270; 302,2026; 1320,2062 |
| `laboratorio` | frente, direita, esquerda | dia, noite | Séc. XVIII–XIX – laboratório antigo | bancadas, vidraria colorida (alguns líquidos brilham à noite), quadro-negro c/ fórmulas, estantes, potes, 2 microscópios de latão, alambique, globo, lampião (442 peças) | `fundos/laboratorio/` | 12 pontos; frente: 366,2166; 1254,2166; 307,1965; 1294,1985 |
| `fabrica` | frente, direita, esquerda | dia, noite | Revolução Industrial – galpão/oficina | engrenagens, eixo c/ polias e correias, caldeira c/ fogo, bancada de ferramentas, caixotes, barris, talha c/ gancho, pendentes, janelas altas c/ chaminés e fumaça lá fora (256 peças) | `fundos/fabrica/` | 12 pontos; frente: 366,2166; 1254,2166; 307,1965; 1294,1985 |
| `mina` | frente, direita, esquerda | dia, noite | Séc. XIX – galeria de mina subterrânea | túnel com trilhos sumindo na escuridão, escoramentos de madeira, 2 vagonetes (1 tombado), cristais coloridos que brilham, pilhas de pedra, picaretas, pá, caixas de DINAMITE, escada, barris, lampiões (345 peças) | `fundos/mina/` | 12 pontos; frente: 366,2166; 1254,2166; 307,1965; 1294,1985 |
| `estacao_trem` | frente, direita, esquerda | dia, noite | Séc. XIX – plataforma de estação ferroviária | locomotiva a vapor '1889' c/ fumaça, tender e vagão, trilhos em perspectiva, cobertura c/ colunas de ferro, relógio suspenso, quadro PARTIDAS, BILHETERIA, prédio ESTAÇÃO CENTRAL, bancos, malas, latões de leite, sinal (873 peças) | `fundos/estacao_trem/` | 12 pontos; frente: 366,2166; 1254,2166; 307,1965; 1294,1985 |
| `tribunal` | frente, direita, esquerda | dia, noite | Séc. XIX–XX – sala de tribunal | tribuna do juiz c/ placa JUIZ, martelo, balança, brasão, letreiro JUSTIÇA, 2 bandeiras, janelas altas c/ cortinas, balaustrada, mesas das partes, júri, testemunha, escrivão c/ máquina de escrever, estantes, lustres (626 peças) | `fundos/tribunal/` | 12 pontos; frente: 366,2166; 1254,2166; 307,1965; 1294,1985 |
| `sala_aula` | frente, direita, esquerda | dia, noite | Séc. XX – sala de aula | quadro-negro ('LIÇÃO DE HOJE'), alfabeto, mesa do professor c/ globo e maçã, 18 carteiras c/ cadernos, mapa-múndi, relógio, mural, mochilas, estante, armário, janelas, pendentes (494 peças) | `fundos/sala_aula/` | 12 pontos (frente próprios: corredor entre carteiras); frente: 382,2186; 1238,2186; 462,1965; 1146,1975 |
| `taverna_cozinha` | frente, direita, esquerda | dia, noite | Séc. XVII–XIX – taverna com cozinha | balcão c/ canecas e banquetas, prateleiras c/ garrafas, placa TAVERNA DO PORTO, barris c/ torneira, presuntos e réstias de cebola, fogão a lenha c/ fogo e panelas, frigideiras, mesas c/ velas, sacos, lampiões (401 peças) | `fundos/taverna_cozinha/` | 12 pontos; frente: 366,2166; 1254,2166; 307,1965; 1294,1985 |
| `escritorio` | frente, direita, esquerda | dia, noite | Atual – escritório moderno (andar alto) | 2 fileiras de estações c/ monitores acesos, cadeiras giratórias, divisórias, logo 'GRUPO NOVA', relógio, janelões c/ prédios lá fora (janelas acesas à noite), quadro branco 'METAS DO MÊS', TV c/ gráfico, arquivos, bebedouro, impressora, estante, café, plantas, painéis de luz no teto (1236 peças) | `fundos/escritorio/` | 12 pontos; frente: 366,2166; 1253,2166; 306,1965; 1294,1984 |
| `cidade_noite` | frente, direita, esquerda | **entardecer, noite** (sem dia) | Atual – rua de cidade grande | prédios c/ janelas acesas, letreiros neon (FARMÁCIA 24H, PIZZARIA, HOTEL, CINEMA, LANCHES, BAR, MERCADO, ACADEMIA, SORVETES, BANCO), vitrines acesas, faixa de pedestre, 5 carros (1 c/ farol aceso), postes, semáforos, ponto de ÔNIBUS, árvores em canteiros, hidrante, lixeiras, cones, skyline (832 peças) | `fundos/cidade_noite/` | 12 pontos; frente: 357,2269; 1262,2269; 301,2026; 1320,2061 |
| `fazenda` | frente, direita, esquerda | dia, noite | Campo, séc. XX – fazenda | celeiro vermelho c/ lampião, silo, casa c/ varanda (janelas acesas à noite), trator antigo, fardos de feno redondos e quadrados, cercas, carroça, poço, catavento, milharal c/ espantalho, galinhas, abóboras, árvores, montanhas (415 peças) | `fundos/fazenda/` | 12 pontos; frente: 357,2269; 1262,2269; 301,2026; 1320,2061 |
| `faroeste` | frente, direita, esquerda | dia, noite | Velho Oeste, séc. XIX – rua de cidade | 10 fachadas de madeira c/ varanda e placa (SALOON c/ portas vaivém, BANCO, HOTEL, BARBEIRO, ARMAZÉM, XERIFE c/ estrela, CORREIO, FERREIRO, ESTÁBULO, DILIGÊNCIAS), cartazes PROCURADO, 3 cavalos selados, postes de amarrar, cocho, carroça, barris, cactos, bolas de mato, caixa-d'água, mesas de rocha vermelha no deserto, lampiões (565 peças) | `fundos/faroeste/` | 12 pontos; frente: 357,2269; 1262,2269; 301,2026; 1320,2061 |
| `asakusa` | frente, direita, esquerda, **alto** (contra-plongée) | dia, noite | Tóquio, era Taishō (~1920) – rua do bairro Asakusa | 10 sobrados de comércio (machiya) c/ treliça, noren e lanternas, portão vermelho c/ lanterna gigante, **pagode de 5 andares** (shinbashira, sinos) e **arranha-céu octogonal de tijolo de 12 andares** (janelas acesas à noite) ao fundo, varais de lanternas, postes c/ fios, riquixá, barris, caixotes, lanternas de pedra, cerejeira, pinheiro, telhados ao fundo (1256 peças). Camadas animáveis do `alto` em `camadas/` | `fundos/asakusa/` | 16 pontos; frente: 357,2269; 1262,2269; 301,2026; 1320,2061 (alto: pés pequenos, escala ~0,6–0,7) |
| `oriente` | frente, direita, esquerda | dia, noite | Japão/China antigos – pátio de palácio | salão c/ 2 telhados curvos, colunas vermelhas, portas de papel (acesas à noite), placa dourada, lanternas de papel, galerias laterais, lanternas de pedra, incensário de bronze, gongo, cerejeira, pinheiros, lago c/ carpas e ponte vermelha, jardim de pedras rastelado, bambus, vasos de porcelana, muro (535 peças) | `fundos/oriente/` | 12 pontos; frente: 357,2269; 1262,2269; 301,2026; 1320,2061 |

## Closes (inserts do objeto-chave) – Bloco 4

Cada cenário tem 2 closes, com fundo desfocado (profundidade de campo) e as mesmas horas dos fundos: `close_mesa` (superfície típica do lugar, câmera 35 mm a ~0,4 m do tampo) e `close_chao` (chão de perto, câmera a 0,55 m). Arquivos: `fundos/<cenario>/<cenario>_close_mesa_<hora>.jpg` e `..._close_chao_<hora>.jpg` (1620×2880, JPG 92). O objeto do dia **não** está desenhado: vem do `extras.py` (2D) ou de `objetos/`.
Calibração no mesmo `calibracao.json` do cenário, chave `close_mesa` / `close_chao`: `pe` = onde a base do objeto encosta (px 1620×2880), `px_por_m` = pixels por metro nesse ponto, `ref_30cm` = ponto 30 cm acima, `superficie`.
Uso: `"cenario": {"tipo": "placa3d", "nome": "laboratorio", "angulo": "close_mesa", "hora": "noite"}`; posição do objeto: `pos_close(nome, close)` → (x, y) do projeto (= pe/1,5).

| Cenário | Horas | `close_mesa` (superfície) | pe mesa (px) / px_por_m | `close_chao` pe (px) / px_por_m |
|---|---|---|---|---|
| `hospital` | dia, noite | mesa metálica branca | 810,2234 / 3191 | 810,2226 / 2307 |
| `palacio` | dia, noite | mesa c/ toalha de linho e franja dourada | 810,2234 / 3191 | 810,2226 / 2307 |
| `navio` | dia, noite | tampa de caixote grande | 810,2234 / 3191 | 810,2226 / 2307 |
| `rua_epoca` | dia, noite | banca c/ toalha vermelha | 810,2234 / 3191 | 810,2226 / 2307 |
| `laboratorio` | dia, noite | bancada de tampo escuro | 810,2234 / 3191 | 810,2226 / 2307 |
| `fabrica` | dia, noite | bancada de ferro | 810,2234 / 3191 | 810,2226 / 2307 |
| `mina` | dia, noite | tampa de caixote | 810,2234 / 3191 | 810,2226 / 2307 |
| `estacao_trem` | dia, noite | balcão de madeira | 810,2234 / 3191 | 810,2226 / 2307 |
| `tribunal` | dia, noite | mesa c/ feltro verde | 810,2234 / 3191 | 810,2226 / 2307 |
| `sala_aula` | dia, noite | mesa do professor | 810,2234 / 3191 | 810,2226 / 2307 |
| `taverna_cozinha` | dia, noite | balcão de madeira | 810,2234 / 3191 | 810,2226 / 2307 |
| `escritorio` | dia, noite | mesa de escritório branca | 810,2234 / 3191 | 810,2226 / 2307 |
| `cidade_noite` | entardecer, noite | mureta de concreto | 810,2234 / 3191 | 810,2226 / 2307 |
| `fazenda` | dia, noite | mesa rústica | 810,2234 / 3191 | 810,2226 / 2307 |
| `faroeste` | dia, noite | tampa de caixote | 810,2234 / 3191 | 810,2226 / 2307 |
| `oriente` | dia, noite | mesa baixa laqueada vermelha | 810,2347 / 3736 | 810,2226 / 2307 |

Gerador: `blender/closes_3d.py` (usa os `CENARIOS` dos 3 lotes; superfície por cenário no dicionário `SUP`; esconde o 1º plano `fp_*` e o que fica entre a câmera e o objeto). `blender -b --python closes_3d.py -- <saida> <cenario>` (nuvem: `python3 ...`, `PLACA_ESC=0.2` para teste). Folha: `blender/folha_closes.py`.

## Objetos 3D (figuras PNG transparentes) – Bloco 4

20 objetos genéricos em `objetos/<nome>_<vista>.png` (fundo transparente, recortados no contorno, ~1200 px no lado maior; mesmo estilo toon + contorno). Vistas: `frente`, `tres_quartos`, `lado` (simétricos: `frente`, `alto`). `objetos/catalogo.json`: `tamanho_real_m` (maior dimensão real) e, por vista, `arquivo`, `w`, `h`, `base` (centro de apoio em px).

| Objeto | Tamanho real (m) | Vistas |
|---|---|---|
| `lampiao` | 0.45 | frente, tres_quartos, lado |
| `barril` | 0.9 | frente, alto |
| `caixote` | 0.6 | frente, tres_quartos, lado |
| `bau` | 0.8 | frente, tres_quartos, lado |
| `espada` | 1.0 | frente, tres_quartos, lado |
| `livro` | 0.3 | frente, tres_quartos, lado |
| `pergaminho` | 0.45 | frente, tres_quartos, lado |
| `jornal` | 0.55 | frente, tres_quartos, lado |
| `saco_moedas` | 0.4 | frente, tres_quartos, lado |
| `relogio_bolso` | 0.12 | frente, tres_quartos, lado |
| `garrafa` | 0.3 | frente, alto |
| `frasco` | 0.2 | frente, alto |
| `vela` | 0.25 | frente, tres_quartos, lado |
| `bacia` | 0.4 | frente, alto |
| `balde` | 0.4 | frente, tres_quartos, lado |
| `roda_carroca` | 1.2 | frente, tres_quartos, lado |
| `ancora` | 1.4 | frente, tres_quartos, lado |
| `sino` | 0.4 | frente, alto |
| `chave` | 0.2 | frente, tres_quartos, lado |
| `lupa` | 0.25 | frente, tres_quartos, lado |

Uso no motor (com `"extras": "extras_placas_3d.py"`, `OBJETOS_DIR=<clone>/objetos` – padrão: pasta `objetos/` ao lado de `fundos/`):
```json
{"cenario": {"tipo": "placa3d", "nome": "laboratorio", "angulo": "close_mesa", "hora": "noite"},
 "props": [{"tipo": "objeto3d", "nome": "lupa", "vista": "tres_quartos", "cenario": "laboratorio", "close": "close_mesa",
            "x": 540, "y": 1490, "pop": true}]}
```
`x`, `y` = `pos_close("laboratorio", "close_mesa")`. O prop já sai no tamanho real do close (`tamanho_real_m × px_por_m`); `"aumento": 0.6` reduz (objetos > 0,5 m no `close_chao` passam da largura do quadro, ex.: baú, roda, âncora), `"espelhar": true` inverte. Fora dos closes: `"largura": <px do mundo>` (ex.: ao lado do boneco num fundo normal) ou o prop `imagem` com `"arquivo": "objetos/<nome>_<vista>.png"`.
Gerador: `blender/objetos_3d.py` (`OBJ_RES=300` para teste; ~1 min por objeto na nuvem).

## Como gerar um cenário novo

1. Escrever `def meu_cenario():` com as peças do kit (`B.sala`, `B.janela`, `B.porta`, `B.quadro`, `B.luminaria(arandela|lampiao|lustre|pendente|vela)`, `B.mesa`, `B.cadeira`, `B.banco`, `B.armario`, `B.estante`, `B.barril`, `B.caixote`, `B.tapete`, `B.cortina`; exterior: `B.ceu`, `B.sol_lua`, `B.chao(paralelepipedo|terra|grama|areia|concreto)`, `B.fachada`, `B.montanhas`, `B.mar`) e terminar com `B.luz_geral(...)`. Objetos de 1º plano: posicionar com `fp(angulo, 1.5, ±0.5)` (`cenarios_lote2.py`), que calcula o ponto a partir da câmera.
2. Registrar em `CENARIOS` (com ângulos/pontos próprios se o padrão não servir) e rodar 1 processo por ângulo (nuvem: `LOTE=cenarios_lote3.py blender/rodar_nuvem.sh <saida> <cenarios>`): `blender -b --python cenarios_loteN.py -- <saida> <cenario> <angulo>` (na nuvem: `python3 ...`; `PLACA_ESC=0.2` para teste).
3. Converter PNG→JPG 92, copiar `calibracao.json`, subir em `fundos/<cenario>/` e acrescentar a linha neste catálogo.

## Camadas animáveis (Bloco 6)

`blender/cenarios_lote4.py` → `render_camadas(nome, pasta, ang, hora, grupos)`: além das placas normais, grava em `fundos/<cenario>/camadas/` a **base** sem as peças (`<c>_<ang>_<hora>_base.jpg`), **1 PNG transparente por peça** (`_<grupo>.png`, a peça inteira, sem o resto da cena) e a camada **`frente`** (`_frente.png`, o que fica entre a câmera e as peças). Compor: base → peças animadas → frente. A calibração ganha `camadas.<ang>.<grupo>` com `base`, `topo`, `andares_y` (y em px de cada andar) e `quebra` (torre). Hoje: `asakusa` ângulo `alto`, hora `dia`, grupos `pagode` e `torre`. O `extras.py` da história anima com `dyn` (ex.: `exemplos/2026-11-29-pagodes/extras.py`: pagode fatiado por andar balançando em cobra, torre rígida tremendo, rachaduras e topo caindo atrás dos telhados).
O `asakusa` ainda não tem closes (`close_mesa`/`close_chao`): para inserts use os closes do `oriente`.

Hora extra (ex.: `entardecer`): `horas=("entardecer", "noite")` em `render_placas` + `hook_entardecer()` de `cenarios_lote3.py` (usa `B.HORA['hook']`).

Tempos medidos (Bloco 4: closes no PC ~2 min por cenário (4 imagens c/ montagem), na nuvem ~7 min; objetos na nuvem ~1 min cada (3 vistas). Bloco 3, PC: ~1,5 min por ângulo; nuvem: ~5 min por ângulo na cidade). (Bloco 2, PC i5-8250U: ~1,7 min por ângulo dia+noite incluindo montagem; nuvem: ~3–4 min). Bloco 1, nuvem 2 CPUs, 1620×2880, 8 amostras): ~40–90 s por imagem; ~2 min por ângulo (dia+noite) incluindo montagem. Memória: 1 processo por ângulo (vários ângulos no mesmo processo estouram 6 GB na nuvem).
