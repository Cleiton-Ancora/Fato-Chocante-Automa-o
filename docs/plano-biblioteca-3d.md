# Plano – Biblioteca 3D e melhorias pendentes (em blocos)

Criado em 28/11/2026. Cada bloco roda numa **conversa nova** (economia de tokens: a conversa nova não relê o histórico longo). Ao terminar um bloco, a conversa atualiza este arquivo (status + resultados) e entrega ao usuário a **mensagem pronta do próximo bloco**.

O padrão diário continuou no **2D V2** até o Bloco 6; desde 29/11/2026 usa os fundos 3D (`claude/padrao-obrigatorio-videos.md`, seção 10). Nada aqui altera a tarefa agendada nem `claude/padrao-obrigatorio-videos.md` antes do Bloco 6.

## Status

| Bloco | Conteúdo | Usa o PC | Status |
|---|---|---|---|
| 1 | Gerador de cenários + modo noite + lote 1 (5 cenários) + armazenamento no GitHub + catálogo | sim | **concluído** (28/11/2026; render final na nuvem) |
| 2 | Lote 2 (5 cenários) | sim | **concluído** (28/11/2026; render final no PC + nuvem) |
| 3 | Lote 3 (5 cenários) | sim | **concluído** (28/11/2026; render final no PC + nuvem) |
| 4 | Closes (superfícies para inserts) + 20 objetos como figuras PNG transparentes | sim | **concluído** (28/11/2026; closes no PC + nuvem, objetos na nuvem) |
| 5 | Motor 2D: boca sincronizada, virar a cabeça, gestos novos, efeitos de clímax (fogo, onda, desabamento) | não | **concluído** (28/11/2026; só nuvem) |
| 6 | Integração: regra no padrão, cenário automático por calibração, tarefa diária, vídeo-teste de 60 s com nota vs canal | sim (só p/ cenário novo) | **concluído** (29/11/2026; vídeo-teste aguardando aprovação do usuário) |
| — | 3D completo (`claude/modelo-3d-completo.md`) | sim | stand-by (só se o usuário pedir) |

## Regras comuns a todos os blocos

- Ler antes: este arquivo (bloco da vez), `claude/modelo-3d-hibrido.md` (seção 0 = fundos 3D), `claude/biblioteca_3d.py` + `claude/cenarios_lote1.py` + `claude/cenarios_lote2.py` + `claude/cenarios_lote3.py` (gerador e exemplos de cenário; `fp()` para 1º plano; hora extra `entardecer`), `claude/biblioteca-fundos-3d.md` (catálogo), `claude/extras_placas_3d.py`; para o Bloco 5, `claude/motor_cinematico.py`.
- **PC do usuário** (Windows, i5-8250U + Intel UHD 620): ferramentas `mcp__remote-devices__*` (PowerShell do Windows-MCP, `device_commit_files`, `device_stage_files`, `device_list_dir`). Blender 5.3.0 portátil: `C:\Users\cleiton.santos\Downloads\piloto3d\blender-5.3.0-windows-x64\blender.exe`. Comando: `blender.exe -b --python script.py -- <args>`. Chamadas de PowerShell expiram em ~140 s: rodar o Blender com `Start-Process` em segundo plano e acompanhar com `device_list_dir`. Tempo medido: ~18 s por fundo 1620×2880 (8 amostras) + ~45 s de preparação por execução.
- **Nuvem:** `pip install bpy==5.3.0 --break-system-packages` para testar em baixa resolução (`PLACA_ESC=0.2`, 1 amostra, ~30 s por cenário/ângulo). Render final no PC quando a pasta estiver conectada; senão na nuvem.
- **Lição do Bloco 1:** o PowerShell do PC responde, mas `device_stage_files`/`device_commit_files` só funcionam com a pasta `Downloads\piloto3d` **conectada** à sessão (o pedido de acesso precisa de um clique no PC; numa tarefa sem ninguém olhando ele fica esperando). Sem isso não dá para trazer os PNGs. O render final na nuvem é viável (1620×2880, 8 amostras: ~2 min por ângulo dia+noite; 6 cenários ≈ 40 min) e foi o usado no Bloco 1. **Bloco 2:** com o usuário presente o pedido de pasta foi aprovado na hora e o PC renderizou ~2× mais rápido que a nuvem — preferir PC + nuvem em paralelo (dividir cenários). Na nuvem rodar **1 processo por ângulo** (`blender/rodar_nuvem.sh` no repo), senão estoura a memória (6 GB).
- Se o PC não responder: testar tudo na nuvem em baixa resolução, salvar os scripts no projeto, avisar o usuário para ligar o PC com o app do Claude aberto e reenviar a mensagem do bloco (ou renderizar na nuvem, como no Bloco 1).
- Visual: tudo modelado por código (sem IA de imagem); originais (sem copiar o canal de referência); estilo igual ao piloto: sombreado toon, contorno preto, cores saturadas, câmera 24 mm a ~1,2 m de altura, 3 camadas de profundidade, ≥15 objetos por cenário, luz própria.
- Conferência: **1 folha por lote** (todas as imagens reduzidas numa só; `blender/folha_conferencia.py`), não imagem por imagem. Máx. 2 voltas de correção.
- **Armazenamento** (a tarefa diária roda na nuvem e não acessa o PC): repositório `Cleiton-Ancora/Fato-Chocante-Automa-o` (usuário autorizou escrita), pasta `fundos/<cenario>/` com `<cenario>_<angulo>_<hora>.jpg` (JPG qualidade 92, 1620×2880) + `calibracao.json`. Branch + PR + merge (PR #1, PR #2). Figuras de objetos em `objetos/<nome>_<vista>.png`.
- Catálogo: `claude/biblioteca-fundos-3d.md` (cenário | ângulos | horas | lugar/época | objetos principais | caminho no repo | pontos de calibração); cópia em `docs/` no repo.
- Respostas curtas em pt-BR. Nunca exibir senhas/tokens.
- **Fechamento de cada bloco:** atualizar a tabela de status e a seção do bloco (resultado, tempos, defeitos), salvar scripts no projeto, enviar ao usuário (SendUserMessage + PushNotification) um resumo curto, a folha de conferência (SendUserFile) e a **mensagem pronta do próximo bloco** (seção "Mensagem para iniciar").

---

## Bloco 1 – Gerador + modo noite + lote 1

**Objetivo:** criar `biblioteca_3d.py` (módulo Blender reutilizável) e os 5 primeiros cenários, já no repositório.

1. **Gerador** `biblioteca_3d.py`: extrair do `claude/piloto_3d_blender.py` as funções base (`lin`, `toon`, `emissivo`, `contorno`, `malha`, `esfera`, `capsula`, `caixa`, `cilindro`, `torno`, `tubo`, `texto`) e criar um kit de peças parametrizáveis:
   - interior: `sala(parede, lambri, piso=xadrez|tabua|pedra, teto=vigas|abobada|liso)`, `janela`, `porta`, `quadro`, `luminaria(arandela|lampiao|lustre)`, `mesa`, `cadeira`, `banco`, `armario`, `estante`, `barril`, `caixote`, `tapete`, `cortina`;
   - exterior: `ceu(gradiente)`, `chao(paralelepipedo|terra|grama|areia)`, `fachada(predio)`, `montanhas`, `mar(ondas)`, `sol_lua`;
   - `render_placas(nome, construir, angulos, pontos_cal, pasta)`: renderiza frente/direita/esquerda × dia/noite e grava `calibracao.json` (mesmo formato do hospital: `pe`/`topo` em pixels 1620×2880 para cada ponto do chão).
2. **Modo noite** de verdade no Blender: a rampa toon achata a luz. Na noite, escurecer e azular a rampa de todos os materiais (ex.: nó Mix multiplicando por (0,42; 0,48; 0,75) controlado por um valor global), janelas azul-escuras, luminárias acesas com brilho. Conferir que a noite fica claramente noturna; depois remover o escurecimento feito na pós em `extras_placas_3d.py` (ou deixar só como opção).
3. **Lote 1** (cada um com ≥15 objetos, 3 camadas, luz própria, 3 ângulos × dia/noite, 3–4 pontos de calibração por ângulo onde os bonecos ficam):
   - `palacio` – salão real europeu: trono, tapete vermelho, colunas, lustres, estandartes, guardas-armadura (objetos, não bonecos), vitral.
   - `navio` – convés de veleiro: mastros, velas, cordas, barris, timão, canhões, mar com ondas e céu.
   - `rua_epoca` – rua de paralelepípedo séc. XIX: fachadas, lampiões, carroça, placas de loja (texto em pt), barris, varal.
   - `laboratorio` – laboratório antigo: bancadas, vidraria colorida, quadro-negro, prateleiras, microscópio de latão, lampião.
   - `fabrica` – galpão/oficina: engrenagens, correias, caldeira, caixotes, ferramentas, janelas altas com chaminés lá fora.
4. Testar na nuvem em baixa resolução (folha), render final no PC (ou na nuvem, 1 processo por ângulo), trazer com `device_stage_files`, converter para JPG 92, conferir a folha final.
5. Subir ao repositório: `fundos/` dos 5 cenários **e** o `hospital` (PNGs em `Downloads\piloto3d\placas\`). Atualizar `extras_placas_3d.py` para aceitar `.jpg`/`.png` e o caminho `fundos/<nome>/`.
6. Criar `claude/biblioteca-fundos-3d.md` (catálogo) e salvar `claude/biblioteca_3d.py` e o `claude/extras_placas_3d.py` atualizado no projeto.
7. Fechamento (regras comuns).

**Pronto quando:** 6 cenários (hospital + 5) no repositório com calibração, noite funcionando, catálogo e gerador no projeto.

**Resultado (28/11/2026): concluído.**
- `claude/biblioteca_3d.py` (gerador; no repo em `blender/`): funções base + kit interior (`sala` com `parede_vaos` = paredes com aberturas reais, `janela`, `porta`, `quadro`, `luminaria` arandela/lampiao/lustre/pendente/vela, `mesa`, `cadeira`, `banco`, `armario`, `estante`, `barril`, `caixote`, `tapete`, `cortina`) e exterior (`ceu` gradiente + estrelas, `sol_lua`, `chao` paralelepipedo/terra/grama/areia/concreto, `fachada` com loja/placa em pt e janelas acesas à noite, `montanhas`, `mar` com ondas). Texturas por código em coordenadas do mundo: xadrez, tijolo/tábua/pedra (plano xz/yz para paredes), manchas (ruído), listras. `render_placas` grava `calibracao.json` (mesmo formato do hospital + `objetos`), somando execuções de 1 ângulo cada.
- **Modo noite real:** nó NOITE em todo material toon = multiplica por azul (0,13; 0,16; 0,38) e vira quente (1,0; 0,74; 0,44) onde a luz das luminárias é forte; sol vira luar azul fraco, mundo escurece, janelas azul-escuras, céu noturno com estrelas e lua, luminárias/lampiões acesos. Escurecida na pós removida do `extras_placas_3d.py` (fica só para arquivos antigos de `PLACAS_DIR` ou `"pos_noite": true`).
- `claude/cenarios_lote1.py`: hospital (refeito com o kit, mesmas câmeras/pontos do piloto, agora com noite real), palacio (418 peças), navio (235), rua_epoca (882), laboratorio, fabrica (256). 3 ângulos × dia/noite; 3–4 pontos de calibração por ângulo.
- Repositório: PR #2 (merge) → `fundos/<cenario>/` (36 JPG 92 + 6 `calibracao.json`, 16 MB), `blender/` (gerador, cenários, folha, script da nuvem), `motor/extras_placas_3d.py`, `docs/` (catálogo e este plano). Catálogo no projeto: `claude/biblioteca-fundos-3d.md`.
- **Tempos (nuvem, 2 CPUs):** teste 0,2× 1 amostra ≈ 30 s por cenário/ângulo; final 1620×2880 8 amostras: 82–187 s por ângulo (dia+noite); 36 imagens ≈ 38 min. O PC não foi usado no render (pasta não conectada; o pedido de acesso ficou aguardando clique no PC).
- **Defeitos/pendências:** (1) objetos de 1º plano quase não aparecem (ficam fora do quadro estreito 9:16 a 24 mm) — nos próximos lotes colocar a ±0,6 m do eixo da câmera; (2) `navio` frente: mastro no centro, atrás dos bonecos; (3) `laboratorio` frente: ilhas laterais só nas bordas; (4) `fabrica` noite só ~35% mais escura (pendentes acesos; janelas mostram céu noturno); (5) chão ocupa a metade de baixo em todos (inerente à câmera a 1,2 m; o motor recorta/dá zoom); (6) o hospital do repo é a versão refeita (os PNGs do piloto continuam no PC); (7) texto 3D usa Poppins na nuvem e Arial Bold no Windows.

---

## Bloco 2 – Lote 2

Mesmo processo do Bloco 1, usando `claude/biblioteca_3d.py` (novo arquivo `cenarios_lote2.py` no mesmo formato de `cenarios_lote1.py`):
- `mina` – túnel com vigas de madeira, trilhos, vagonete, lampiões, pedras, cristais.
- `estacao_trem` – plataforma, locomotiva a vapor, relógio, bancos, bilheteria, trilhos em perspectiva.
- `tribunal` – juiz (tribuna), bancos de madeira, balança, bandeiras, janelas altas.
- `sala_aula` – carteiras, quadro-negro, globo, mapa na parede, mesa do professor.
- `taverna_cozinha` – balcão, barris, panelas, fogão a lenha, mesas, prateleiras com garrafas.

Atualizar repositório, catálogo e o plano. **Pronto quando:** 11 cenários no repositório.

**Resultado (28/11/2026): concluído.**
- `claude/cenarios_lote2.py` (no repo em `blender/`): mina (345 peças), estacao_trem (873), tribunal (626), sala_aula (494), taverna_cozinha (401). 3 ângulos × dia/noite; 4 pontos de calibração por ângulo (sala_aula com pontos próprios na frente, no corredor entre as carteiras). Peças novas: `fp(angulo, d, lat)` (1º plano calculado pela câmera — resolveu o defeito 1 do Bloco 1), `relogio`, `placa_txt`, `rocha`, `cristais` (brilham à noite), `trilhos_x/_y`, `vagonete`, `picareta`, `pa`, `caixa_dinamite`, `escada`, `armacao`, `mala`, `latao_leite`, `coluna_ferro`, `locomotiva` (+ tender e vagão), `balanca`, `bandeira` (pano ondulado), `carteira`, `mochila`, `mapa_parede`, `garrafa`, `caneca`, `panela`, `fogao_lenha`. Reaproveita `roda`/`vaso_planta` do lote 1 (import).
- `blender/rodar_nuvem.sh` aceita `LOTE=cenarios_lote2.py` (e `cenarios_lote3.py` no Bloco 3).
- **PC usado de verdade:** pasta `Downloads\piloto3d` conectada (pedido aprovado na hora), scripts em `piloto3d\lote2\`, Blender em segundo plano via `Start-Process` + `rodar_pc.ps1` (1 processo por ângulo). PC: ~1,7 min por ângulo (dia+noite, com montagem) — quase 2× mais rápido que a nuvem (~3–4 min). Divisão usada: PC = mina, estação, tribunal, taverna (direita/esquerda); nuvem = sala_aula, taverna (frente). Total ≈ 20 min de render.
- Repositório: `fundos/<cenario>/` dos 5 (30 JPG 92 + 5 `calibracao.json`, 12 MB), `blender/cenarios_lote2.py`, `docs/` atualizados — PR #4 (merge) + PR #5 (este plano). Total no repo: 11 cenários (66 JPG + 11 `calibracao.json`).
- **Lições:** (1) na nuvem, 4 processos de Blender em paralelo estouram a memória (OOM) mesmo em 0,2× — máx. 2; (2) teste 0,2× pegou 1 erro real (locomotiva não chamada) e 1 visual (lampião de 1º plano estourado em branco) — 1 volta de correção bastou; (3) o repositório não vem liberado para escrita na sessão: tentar `add_repo` (push) logo no início com o usuário presente — sem aprovação o push dá 403; (4) textos 3D saem em Arial Bold nos fundos do PC e em Poppins nos da nuvem.
- **Defeitos/pendências:** (1) mina: dia e noite quase iguais (é subterrânea; a noite só escurece um pouco); (2) sala_aula/tribunal: teto ocupa o topo do quadro (câmera a 1,2 m; o motor recorta); (3) estação direita: locomotiva só na borda esquerda; (4) coifa do fogão da taverna parece solta no ângulo direita.


---

## Bloco 3 – Lote 3

- `escritorio` – escritório moderno: mesas com computadores, cadeiras, divisórias, relógio, plantas, janela com prédios.
- `cidade_noite` – rua moderna à noite: prédios iluminados, letreiros, carros, postes, faixa de pedestre (este cenário pode ter só a hora noite + entardecer).
- `fazenda` – campo: celeiro, cerca, trator antigo, feno, árvores, montanhas.
- `faroeste` – rua de cidade do velho oeste: saloon, xerife, cavalos-objeto, cactos, deserto ao fundo.
- `oriente` – pátio/salão de palácio oriental (Japão/China antigos): portas de papel, lanternas, telhados curvos, jardim de pedras.

**Pronto quando:** 16 cenários no repositório.

**Resultado (28/11/2026): concluído.**
- `claude/cenarios_lote3.py` (no repo em `blender/`): escritorio (1236 peças), cidade_noite (832), fazenda (415), faroeste (565), oriente (535). 3 ângulos; 4 pontos de calibração por ângulo (exteriores usam câmeras/pontos da `rua_epoca`). `cidade_noite` só tem `entardecer` + `noite`.
- **Hora extra `entardecer`:** `biblioteca_3d.set_hora` agora aceita qualquer hora ≠ `dia` (parte da noite) e chama `B.HORA['hook'](h)` no fim (dia/noite sem mudança; regressão zero). `hook_entardecer()` troca o azul da noite por roxo-alaranjado, céu de pôr do sol, sol baixo laranja e disco do sol no horizonte. `folha_conferencia.py` usa `entardecer` quando não há `dia`.
- Peças novas: `predio` (moderno, janelas acesas aleatórias, vitrine + letreiro neon, caixa-d'água/antena), `carro`, `poste_mod`, `semaforo`, `ponto_onibus`, `faixa_pedestre`, `hidrante`, `cone`, `lixeira`, `arvore`; `monitor`, `cadeira_esc`, `estacao` (mesa completa), `divisoria`, `arquivo`, `bebedouro`, `impressora`, `quadro_branco`, `planta_alta`, `predios_fora`; `celeiro`, `silo`, `casa`, `cerca`, `trator`, `fardo`/`fardo_redondo`, `catavento`, `poco`, `galinha`, `abobora`, `espantalho`, `milharal`; `oeste_predio` (fachada falsa + varanda + placa), `cavalo`, `cacto`, `cocho`, `cartaz` (PROCURADO), `caixa_dagua_oeste`, `bola_mato`; `telhado_curvo` (4 águas côncavo c/ pontas levantadas), `shoji`, `lanterna_papel`, `toro`, `cerejeira`, `pinheiro`, `ponte`, `incensario`, `gongo`, `bambu`, `vaso_porcelana`, `galeria`; utilitários `prisma` e `cache`.
- Teste 0,2× na nuvem (15 ângulos, 2 em paralelo, ~4 min) + 1 volta de correção (vitrines estouradas em branco → força 0,95; escritório com 2ª fileira de mesas; paredes sem manchas; folhas de bambu menores).
- **Render final:** PC = escritorio, fazenda, faroeste, oriente (12 ângulos, ~1,5 min cada, ~18 min); nuvem = cidade_noite (3 ângulos, ~5 min cada — muitas luzes; aviso "Shadow buffer full" sem defeito visível). O PC foi ~3× mais rápido: no próximo bloco, mandar quase tudo para o PC.
- Repositório: `fundos/<cenario>/` dos 5 (30 JPG 92 + 5 `calibracao.json`, 11,5 MB), `blender/cenarios_lote3.py`, `blender/biblioteca_3d.py` (hook), `blender/folha_conferencia.py`, `docs/`. Total no repo: 16 cenários (96 JPG + 16 `calibracao.json`).
- **Defeitos/pendências:** (1) escritório: teto e piso ocupam ~55% do quadro (câmera a 1,2 m; o motor recorta); (2) cidade_noite direita: lixeira de 1º plano grande; (3) faroeste esquerda: cavalete c/ sela de 1º plano parece placa; (4) faroeste/oriente noite: chão de areia fica cinza-azulado (efeito do nó NOITE); (5) folhas (plantas/bambu) são discos achatados — leitura ok no estilo toon.

---

## Bloco 4 – Closes + objetos

1. **Closes de superfície** (para inserts do objeto-chave): para cada cenário, 1–2 fundos em close (mesa/bancada/chão/convés de perto, fundo desfocado) com calibração do ponto onde o objeto fica. O objeto do dia continua desenhado no `extras.py` (2D) ou vem da biblioteca de objetos.
2. **20 objetos genéricos** renderizados como **figuras PNG transparentes** (`film_transparent`) em 2–3 vistas, para usar como prop `imagem` no motor 2D: lampião, barril, caixote, baú, espada, livro, pergaminho, jornal, saco de moedas, relógio de bolso, garrafa, frasco, vela, bacia, balde, roda de carroça, âncora, sino, chave grande, lupa.
3. Repositório `objetos/`, catálogo atualizado, exemplo de uso no catálogo.

**Pronto quando:** closes de todos os cenários + 20 objetos no repositório.

**Resultado (28/11/2026): concluído.**
- `claude/closes_3d.py` (no repo em `blender/`): 2 closes por cenário × horas do cenário = **64 fundos** (`fundos/<c>/<c>_close_mesa_<hora>.jpg` e `_close_chao_`). `close_mesa`: superfície típica do lugar construída no ponto dos bonecos da frente (mesa metálica, mesa c/ toalha, caixote, bancada, balcão, mesa c/ feltro, mesa de escritório, mureta, mesa baixa oriental – dicionário `SUP`), câmera 35 mm a ~0,4 m do tampo, DOF f/1,4 (fundo desfocado), pilha de livros/papéis desfocada no canto de trás, luz de apoio (fraca de dia, forte à noite). `close_chao`: câmera a 0,55 m do chão. Esconde o 1º plano `fp_*` e o que fica entre a câmera e o objeto. Calibração dentro do `calibracao.json` (chaves `close_mesa`/`close_chao`: `pe`, `px_por_m`, `ref_30cm`, `superficie`); mesa: pe ≈ (810, 2234), ~3191 px/m; chão: pe ≈ (810, 2226), ~2307 px/m.
- `claude/objetos_3d.py` (no repo em `blender/`): **20 objetos, 55 PNG transparentes** (`objetos/<nome>_<vista>.png`, ~1200 px, recortados) + `objetos/catalogo.json` (`tamanho_real_m`, `w`, `h`, `base`). Modelados em escala de vitrine para o contorno sair igual em todos. Vistas frente/tres_quartos/lado (simétricos: frente/alto).
- `claude/extras_placas_3d.py` (no repo em `motor/`): edição só aditiva — `OBJETOS_DIR`, `pos_close(nome, close)` e prop `objeto3d` (já no tamanho real do close; `aumento`, `espelhar`, `largura`). Closes usam o `placa3d` existente com `"angulo": "close_mesa"`. Testado: lupa no close da bancada (noite) e baú no convés.
- `blender/folha_closes.py` (folha de conferência dos closes, com o ponto do objeto marcado).
- **Tempos:** teste 0,2× na nuvem ~45 s por cenário (2 em paralelo); final PC ~2 min por cenário (13+2 cenários ≈ 30 min); nuvem ~7 min por cenário (hospital) com os objetos rodando junto; objetos na nuvem ~1 min cada (20 ≈ 25 min). 1 volta de correção (enfeites cortados na borda → só 1 pilha de livros; esconder o que invade a mesa; palácio: toalha clara sobre o tapete vermelho; faroeste: caixote em vez de balcão no meio da rua).
- **Defeitos/pendências:** (1) `mina close_chao noite` saiu preta no PC (render falhou sem erro) — refeito na nuvem; conferir a média de brilho das imagens do PC antes de subir; (2) hospital: ao esconder a cama sobra uma peça escura flutuando no alto do `close_chao` (desfocada); (3) vistas `lado` de objetos finos (espada, chave, jornal, lupa, pergaminho, roda) viram uma tira – usar frente/tres_quartos; (4) objetos > 0,5 m no `close_chao` passam da largura do quadro no tamanho real (usar `"aumento"` 0,5–0,7); (5) lupa e chave ficam em pé (pose de vitrine); (6) closes da mesma família têm o mesmo enquadramento em todos os cenários (frente).

---

## Bloco 5 – Motor 2D: atuação e efeitos (não usa o PC)

No `claude/motor_cinematico.py` (V3), com edições cirúrgicas e teste de regressão (o projeto do Semmelweis tem que continuar renderizando igual nos planos que não usam os recursos novos):
- **Boca sincronizada** com as sílabas a partir de `palavras.json` (aberta/fechada/média por vogal) quando `fala_em`/`fala` ativo.
- **Virar a cabeça** (`olhar` animado e leve inclinação) e gestos novos: `coca_cabeca`, `dedo_riste`, `maos_rosto`, `comemora`.
- **Efeitos de clímax 2D:** `fogo` (chamas animadas), `onda` (onda gigante cobrindo o quadro), `desabamento` (peças caindo + poeira), `fumaca`.
- Atualizar `claude/padrao-obrigatorio-videos.md` só na lista de recursos do motor (seção 6) e salvar o motor no projeto e no repositório (`motor/`).

**Pronto quando:** recursos testados num vídeo curto de demonstração enviado ao usuário.

**Resultado (28/11/2026): concluído.**
- `claude/motor_cinematico.py` **V3** (no repo em `motor/`; 694 → 954 linhas, edição só aditiva):
  - **Boca sincronizada:** com `fala`/`fala_em` ativo a boca segue o `palavras.json` sílaba a sílaba (vogal a → aberta, e/i → média, o/u → redonda; m/b/p fecham no início da sílaba; fechada entre palavras). Respeita a expressão (sorriso fala em meia-lua, bravo/assustado com dentes, triste invertida). `"boca_sync": false` (no projeto ou no ator) volta a boca piscando do V2.
  - **Virar a cabeça:** `"olhar_em": [[0, "esq"], [1.2, "dir"], [2, "centro"]]` (ou número de -1 a 1), transição de 0,25 s: olhos e boca deslocam e a cabeça inclina ~3,5° (`"gira_auto": false` desliga). `"gira"`/`"gira_em"` = inclinação em graus. A cabeça inclinada é desenhada numa camada própria e girada no pescoço.
  - **Gestos** (`pose`/`pose_em`; mão posicionada por IK de 2 segmentos): `coca_cabeca` (mão do lado da cabeça coçando), `dedo_riste` (dedo levantado balançando + outra mão na cintura), `maos_rosto` (mãos nas bochechas, tremendo), `comemora` (punhos para cima + pulinho).
  - **VFX de clímax** (`vfx`; x/y/largura/altura em coordenadas do projeto, acompanham a câmera): `fogo` (línguas em 3 camadas + brilho + brasas; `cresce`, `intensidade`, `seed`), `fumaca` (bolhas toon subindo; `escura`, `vento`, `vel`; `"cobre": true` enche o quadro), `onda` (parede de água diagonal com crista enrolando e espuma; cobre o quadro e fica; `"de": "esquerda"`), `desabamento` (pedras irregulares, vigas e tijolos caindo com gravidade e rotação, quique, poeira no impacto e névoa; `material` pedra|madeira|tijolo|misto, `chao`, `pecas`, `"nevoa": false`). Tremor automático em `onda`/`desabamento` (`"tremor": false` desliga) e SFX automáticos novos `fogo`, `onda`, `desabamento` (`"som": false` desliga).
- **Regressão:** Semmelweis inteiro (1871 quadros, hash por quadro V2 × V3): 1731 idênticos; os 140 diferentes estão todos nos 3 planos com `fala` (F1, K1, M1), que mudam só pela boca sincronizada. Ferramenta no repo: `motor/teste_regressao.py`.
- **Demo:** `exemplos/2026-11-28-demo-bloco5/` (6 planos, 17,6 s, fundos 3D palácio/escritório/cidade_noite/mina/navio): dedo em riste + olhar, coça a cabeça, fogo + fumaça com mãos no rosto, desabamento, onda gigante e comemoração, todos com boca sincronizada. Sem voz (silêncio + SFX); tempos de palavra estimados.
- **Tempo de render:** 92 s para 17,6 s de vídeo (≈ 5,2 s por segundo, 2 CPUs na nuvem) com fundos 3D + VFX, ~60% mais lento que o V2 com cenário 2D (≈ 5 min para 60 s).
- **Defeitos/pendências:** (1) câmera que passa da borda do fundo mostra faixa preta (já era assim no V2): no Bloco 6 o posicionamento automático deve limitar `cy ≤ (2880 − 1440/zoom)/1,5`, `cy ≥ 960/zoom` e `cx` entre `540/zoom` e `1080 − 540/zoom`; (2) chapéu alto cobre a mão se ela subir no topo da cabeça (por isso o `coca_cabeca` coça do lado); (3) a poeira do desabamento cobre o boneco no fim (bom no clímax; `"nevoa": false` e câmera mais alta se precisar mostrar o rosto); (4) a sincronia foi conferida com tempos estimados — com a voz do ElevenLabs, olhar 1 close no Bloco 6; (5) na escala da calibração (~2,0 no palácio) o boneco fica grande: usar busto/plano médio.
- **Lições:** (1) `gh pr create`/`gh pr merge` usam GraphQL, bloqueado na sessão: abrir PR com `gh api repos/Cleiton-Ancora/fato-chocante-automa-o/pulls -f title=.. -f head=.. -f base=main`; (2) o merge foi barrado pela trava de ações externas — pedir o OK do usuário antes de mergear (PR #8 do Bloco 5); (3) folha de conferência por plano (`folha_planos`, 3 quadros por plano) pegou todos os erros de enquadramento antes do render.

---

## Bloco 6 – Integração e vídeo-teste

1. **Cenário automático:** no projeto.json, `"cenario": {"tipo": "placa3d", "nome": "...", "angulo": "...", "hora": "..."}` e nos atores `"ancora": "<angulo>:<indice do ponto>"` para o motor posicionar e escalar o boneco pela calibração (sem conta manual). (`extras_placas_3d.py` já tem `calibracao(nome, angulo)`.)
2. **Regra no padrão** (`claude/padrao-obrigatorio-videos.md`): usar `placa3d` sempre que existir fundo; se o lugar não existir no catálogo: com o PC disponível, gerar com `biblioteca_3d.py` e adicionar à biblioteca; sem o PC, usar cenário 2D desenhado (como hoje).
3. **Tarefa agendada** "Video diario Fato Chocante": propor ao usuário a mudança (clonar o repositório para pegar `fundos/` e `objetos/`) e só alterar com autorização.
4. **Vídeo-teste completo** (60–70 s, tema novo do formato "virada") usando fundos, closes, objetos e os recursos do Bloco 5; medir nota contra os 5 exemplos do canal (método da seção 9 do padrão) e o tempo de render.

**Pronto quando:** vídeo-teste aprovado pelo usuário e regra/tarefa atualizadas.

**Resultado (29/11/2026): concluído.**
- **Motor V3.1** (`motor/motor_cinematico.py`, +27 linhas, só aditivo): `"ancora": "<angulo>:<i>"` (ou `"<i>"`, ou `"close_mesa"` em props) posiciona e escala atores/props pela calibração (`ANCORA` registrado pelo `extras_placas_3d.py`; valores explícitos vencem; `ancora_dx`/`ancora_dy`/`escala_k`/`para_ancora`). Câmera limitada às bordas do fundo nos planos `placa3d` (`"limitar_camera": true` liga em cenário próprio) — resolve o defeito 1 do Bloco 5. **Regressão:** Semmelweis inteiro (1891 quadros) V3 × V3.1 = **0 quadros diferentes**. Ferramenta nova `motor/folha_planos.py` (3 quadros por plano sem renderizar o vídeo: ~6 s para 8 planos).
- **Regra no padrão:** seção 10 nova em `claude/padrao-obrigatorio-videos.md` (placa3d sempre que houver fundo; sem fundo: com PC gera com `biblioteca_3d.py`, sem PC usa 2D; âncora; camadas animáveis) + ajustes nas seções 4, 5, 6 e 9.
- **Tarefa "Video diario Fato Chocante":** usuário autorizou; prompt atualizado (clona o repositório, motor V3.1 do repo, `extras_placas_3d.py` + `fundos/`/`objetos/` com âncora, cenário 2D quando o lugar não existe, entrega pelo GitHub em vez do Drive, PR do exemplo com merge só no "aprovar").
- **Cenário novo no PC** (o vídeo pedia Tóquio 1923): `blender/cenarios_lote4.py` → `asakusa` (1256 peças; 4 ângulos: frente/direita/esquerda + `alto` contra-plongée; dia/noite) + **camadas animáveis** (`render_camadas`: base sem as peças, pagode e torre em PNG transparente, camada `frente`, y dos andares/quebra na calibração). Teste 0,2× na nuvem (2 voltas: buracos no PNG da torre com holdout → camadas sem holdout + camada `frente`; lanterna gigante de 1º plano trocada por caixotes; céu mais alto). Render final no PC: **~5 min** para 4 ângulos × 2 horas + 4 camadas (~70 s por ângulo). Repo: `fundos/asakusa/` (8 JPG + 4 camadas + calibração, 8,2 MB).
- **Vídeo-teste:** "Por que os pagodes do Japão não caem" (pagode de andares soltos + shinbashira × arranha-céu de tijolo Ryōunkaku, terremoto de Kanto 1923). 201 palavras, voz Matheus 67,2 s (1.127 créditos), 32 planos (média 2,1 s, máx. 3,43 s), sem silêncio ≥ 0,4 s, sem quadro congelado, −15,1 LUFS, 50,6 MB. Usa fundos `oriente` (frente/direita/esquerda + close_mesa no diagrama), `asakusa` (3 ângulos) e `asakusa_anim` (camadas: pagode dançando andar a andar, torre tremendo, rachaduras, topo caindo atrás dos telhados + desabamento/explosão/flash), objetos 3D de 1º plano, diagrama animado (pergaminho com corte do pagode: monta, balança em cobra, pilar destacado + rótulo SHINBASHIRA), boca sincronizada, olhar_em, dedo_riste, maos_rosto, comemora. **Render: 4 min 11 s** para 67,2 s (≈ 3,7 s por segundo de vídeo, 2 CPUs na nuvem). Arquivos: `exemplos/2026-11-29-pagodes/`.
- **Nota vs canal (método da seção 9 do padrão, critérios e pesos do Semmelweis):** formato **84%** (ritmo 9, duração 9, legenda 9, gancho 7, estrutura 9, clímax 8, áudio 8) e visual **70%** (cenários 8, composição 6, atuação 7, cor/luz 6, variedade 6, texto 9) → ponderada **~76%** (Semmelweis 2D V2: 58%; piloto 3D de 5 s: ~80%). Medido contra os valores de referência já registrados na seção 9 (os 5 vídeos do canal não foram reabertos nesta sessão).
- **Defeitos/pendências:** (1) variedade: `oriente` e `asakusa_anim` em ~31–34% dos planos (a história gira em 2 prédios); (2) props `objeto3d` com `"frente": true` quase não aparecem (y≈1640 + paralaxe joga para fora do quadro; o 1º plano ficou por conta dos objetos `fp_*` dos fundos) — calibrar posição padrão; (3) arco de luz só de dia (o terremoto foi ao meio-dia); (4) rachaduras não acompanham a inclinação do topo na queda; (5) no ângulo `alto` os varais de lanternas cobrem parte dos prédios; (6) bonecos no ângulo `alto` ficam pequenos/escondidos; (7) `asakusa` ainda sem closes.
- **Lições:** (1) `add_repo` com push logo no início funcionou com o usuário presente; (2) pedido de pasta `piloto3d` aprovado na hora, PC renderizou ~2× mais rápido que a nuvem; (3) holdout no Blender fura a camada com tudo que está na frente — separar a camada `frente`; (4) 2 processos Blender em paralelo na nuvem ainda podem morrer em silêncio (OOM): rodar ângulos em sequência; (5) cenário próprio que usa âncora precisa de `"nome"`/`"angulo"` no dicionário do cenário.

---

## Mensagens para iniciar cada bloco (copiar numa conversa nova do projeto)

- **Bloco 1:** `Execute o Bloco 1 de claude/plano-biblioteca-3d.md. Meu PC está ligado com o app do Claude aberto.`
- **Bloco 2:** `Execute o Bloco 2 de claude/plano-biblioteca-3d.md. Meu PC está ligado com o app do Claude aberto.`
- **Bloco 3:** `Execute o Bloco 3 de claude/plano-biblioteca-3d.md. Meu PC está ligado com o app do Claude aberto.`
- **Bloco 4:** `Execute o Bloco 4 de claude/plano-biblioteca-3d.md. Meu PC está ligado com o app do Claude aberto.`
- **Bloco 5:** `Execute o Bloco 5 de claude/plano-biblioteca-3d.md.`
- **Bloco 6:** `Execute o Bloco 6 de claude/plano-biblioteca-3d.md. Meu PC está ligado com o app do Claude aberto.`
- **Depois do Bloco 6:** plano concluído. Próximos passos opcionais: closes do `asakusa` e correções das pendências do Bloco 6 (`Corrija as pendências do Bloco 6 de claude/plano-biblioteca-3d.md. Meu PC está ligado com o app do Claude aberto.`); 3D completo só se o usuário pedir.

Estimativa de consumo: cada bloco ≈ 0,3–0,5× a conversa de 28/11/2026 (análise + motor V2 + pilotos 3D).
