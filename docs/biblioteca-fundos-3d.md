# Biblioteca de fundos 3D (catálogo)

Fundos pré-renderizados no Blender (`claude/biblioteca_3d.py` + `claude/cenarios_lote1.py`) para o cenário `placa3d` do motor 2D V2 (`claude/extras_placas_3d.py`).
Repositório: `Cleiton-Ancora/Fato-Chocante-Automa-o`, pasta `fundos/<cenario>/` — arquivos `<cenario>_<angulo>_<hora>.jpg` (1620×2880, JPG 92) + `calibracao.json`.
Ângulos: `frente`, `direita`, `esquerda`. Horas: `dia`, `noite` (noite real do Blender: luar azul + luminárias acesas; não precisa escurecer na pós).

Uso no plano: `"cenario": {"tipo": "placa3d", "nome": "palacio", "angulo": "frente", "hora": "noite"}` com `FUNDOS_DIR=<clone>/fundos`.
Boneco no ponto i: `x = pe_x/1,5`, `y = pe_y/1,5`, `escala = ((pe_y − topo_y)/1,5)/359` (topo = cabeça de boneco de 1,92 m).

| Cenário | Ângulos | Horas | Lugar/época | Objetos principais | Caminho no repo | Pontos de calibração (pe x,y px – frente) |
|---|---|---|---|---|---|---|
| `hospital` | frente, direita, esquerda | dia, noite | Viena, 1847 – corredor de hospital | porta dupla 'ALA DOS MÉDICOS', janelas c/ cortina, arandelas, quadros, banco, armário c/ frascos, pedestal c/ bacia de cloro, cabideiro c/ cartola (124 peças) | `fundos/hospital/` | 11 pontos; frente: 919,2157; 1376,2148; 636,1965; 1537,2029 |
| `palacio` | frente, direita, esquerda | dia, noite | Europa, séc. XVII–XIX – salão do trono | trono dourado, tapete vermelho, 6 colunas de mármore, 3 lustres, 4 estandartes, 4 armaduras, vitral, retratos, velas, cordão de veludo (419 peças) | `fundos/palacio/` | 12 pontos; frente: 366,2166; 1254,2166; 307,1965; 1294,1985 |
| `navio` | frente, direita, esquerda | dia, noite | Mar aberto, séc. XVII–XVIII – convés de veleiro | 2 mastros c/ velas, enxárcias, 8 canhões, barris, caixotes, timão, rolos de corda, escotilha, lanternas, mar e céu (235 peças) | `fundos/navio/` | 12 pontos; frente: 417,2244; 1203,2244; 355,2011; 1263,2044 |
| `rua_epoca` | frente, direita, esquerda | dia, noite | Cidade, séc. XIX – rua de paralelepípedo | fachadas c/ lojas (PADARIA, BOTICA, ALFAIATE, TABERNA, RELOJOARIA, ARMAZÉM), lampiões, carroça, barris, varal, torre do relógio, placa RUA DIREITA (882 peças) | `fundos/rua_epoca/` | 12 pontos; frente: 358,2270; 1262,2270; 302,2026; 1320,2062 |
| `laboratorio` | frente, direita, esquerda | dia, noite | Séc. XVIII–XIX – laboratório antigo | bancadas, vidraria colorida (alguns líquidos brilham à noite), quadro-negro c/ fórmulas, estantes, potes, 2 microscópios de latão, alambique, globo, lampião (442 peças) | `fundos/laboratorio/` | 12 pontos; frente: 366,2166; 1254,2166; 307,1965; 1294,1985 |
| `fabrica` | frente, direita, esquerda | dia, noite | Revolução Industrial – galpão/oficina | engrenagens, eixo c/ polias e correias, caldeira c/ fogo, bancada de ferramentas, caixotes, barris, talha c/ gancho, pendentes, janelas altas c/ chaminés e fumaça lá fora (256 peças) | `fundos/fabrica/` | 12 pontos; frente: 366,2166; 1254,2166; 307,1965; 1294,1985 |

## Como gerar um cenário novo

1. Escrever `def meu_cenario():` com as peças do kit (`B.sala`, `B.janela`, `B.porta`, `B.quadro`, `B.luminaria(arandela|lampiao|lustre|pendente|vela)`, `B.mesa`, `B.cadeira`, `B.banco`, `B.armario`, `B.estante`, `B.barril`, `B.caixote`, `B.tapete`, `B.cortina`; exterior: `B.ceu`, `B.sol_lua`, `B.chao(paralelepipedo|terra|grama|areia|concreto)`, `B.fachada`, `B.montanhas`, `B.mar`) e terminar com `B.luz_geral(...)`.
2. Registrar em `CENARIOS` (com ângulos/pontos próprios se o padrão não servir) e rodar 1 processo por ângulo: `blender -b --python cenarios_loteN.py -- <saida> <cenario> <angulo>` (na nuvem: `python3 ...`; `PLACA_ESC=0.2` para teste).
3. Converter PNG→JPG 92, copiar `calibracao.json`, subir em `fundos/<cenario>/` e acrescentar a linha neste catálogo.

Tempos medidos (Bloco 1, nuvem 2 CPUs, 1620×2880, 8 amostras): ~40–90 s por imagem; ~2 min por ângulo (dia+noite) incluindo montagem. Memória: 1 processo por ângulo (vários ângulos no mesmo processo estouram 6 GB na nuvem).
