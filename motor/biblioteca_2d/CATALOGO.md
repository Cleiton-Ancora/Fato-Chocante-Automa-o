# Biblioteca 2D – catálogo

Os cenários e props 2D dos vídeos anteriores podem ser reaproveitados sem reescrever código. O `extras_placas_3d.py` carrega todos sozinho.

- No projeto: `"cenario": {"tipo": "<colecao>.<nome>", ...}` e `"props": [{"tipo": "<colecao>.<nome>", ...}]`.
- No `extras.py` da história (carregado como EXTRAS_BASE), `BIB["<colecao>"]` dá acesso às funções auxiliares. Exemplo: `BIB["para_raios"].relampago(fr, w2s, fator, x0, y0, x1, y1, seed)`.
- Só escreva cenário novo no `extras.py` quando nenhum daqui servir. Se servir, reaproveite.
- Ao fim do dia, copie o `extras.py` novo para `motor/biblioteca_2d/<colecao>.py`, sem alterar o código, e acrescente as linhas da nova coleção aqui.
- Mundo 1620×2880. A hora e o céu saem do parâmetro `ceu`/`luz`. Confira na folha de planos.

## caixa_vazia (16/12/2026 – humor: a caixa de pizza vazia)
Efeitos e objetos POR CIMA de fundos 3D (o lugar continua sendo o fundo 3D do catálogo; não é cenário 2D).
| tipo | parâmetros | o que é |
|---|---|---|
| caixa_vazia.mesa | nome, close_mesa, hora, modo fechada/beijo/pizza/abre/vazia/foge, t0, t1, cx, by, W | caixa de pizza sobre a superfície do close: logo PIZZA, marca de batom + corações, pizza de calabresa com azeitona e vapor, tampa abrindo com brilho, caixa vazia (azeitona, migalhas, manchas, mosca voando), mosca fugindo com a azeitona |
| caixa_vazia.fx | nome, angulo, hora, janela [x, y, w, h], luz, notas, vapor, escurece [[t, a]], explode t, mosca {t0, de, para, dur, tam0, tam1}, relogio [x, y, r], gira, racha {t0, rect}, caixa_mov {de, para, em, dur, w}, coracoes {x, y, t0} | fundo 3D + janela acesa com notas musicais/vapor, vidro explodindo para fora, mosca com azeitona, ponteiros de relógio girando, vidro rachando, caixa acompanhando quem corre, corações |
| caixa_vazia.lousa | modo comeu/dobra/firme/cheia, t0, rotulo | lousinha de giz (sala_aula close_mesa): pizza sumindo fatia por fatia (NHAC!), tampa dobrada por dentro em zigue-zague, caixa firme x caixa afundando, PARECE CHEIA |
| prop caixa_vazia.caixa / bolo / cafe / salgadinho / sofa / calendario / queijo | w, elev | caixa de pizza fechada, fatia de bolo, xícara de café, prato de coxinhas, sofá, calendário SEXTA com pizza circulada, queijo escorrendo |

Depende da coleção `grisu` (`_placa`, `_lousa_base`; importa a irmã quando carregada pela biblioteca).

## armada (07/12/2026 – brulotes ingleses contra a Invencível Armada em Calais, 1588)
Efeitos e objetos POR CIMA de fundos 3D (o lugar continua sendo o fundo 3D do catálogo; não é cenário 2D).
| tipo | parâmetros | o que é |
|---|---|---|
| armada.frota | nome (navio), angulo (direita), hora, navios [{x, y, esc, tipo esp/ing/fogo, vx, vy, vesc, t0, gira, esp}], meialua {cx, y, n, larg, esc, dispersa}, pedras t0, corte_y, escuro | fundo 3D do convés + galeões no horizonte (atrás da amurada: some tudo abaixo de corte_y); "fogo" = brulote em chamas; meia-lua espanhola que se espalha em "dispersa"; rochedos com espuma |
| armada.mapa | nome (tribunal), close_mesa, hora, modo meialua/batalha/ancora/brulotes/bagunca/ataque/deriva, t0, rotulo | pergaminho sobre a mesa: Inglaterra, França, CALAIS, meia-lua de galeões; tiros, âncoras, brulotes chegando, frota espalhando, deriva até a costa com X vermelho e chuva |
| armada.corda | nome (navio), close_chao, hora, corte t | cabo grosso da âncora e machado que corta em t (lascas, pontas chicoteando) |
| prop armada.canhao / armada.barril_piche | esc | canhão de bronze na carreta / barril de piche |

Depende da coleção `londres` (`_fogo`; importa a irmã quando carregada pela biblioteca).

## grisu (06/12/2026 – o mineiro que queimava o grisu de propósito, minas de carvão)
Efeitos e objetos POR CIMA de fundos 3D (o lugar continua sendo o fundo 3D do catálogo; não é cenário 2D).
| tipo | parâmetros | o que é |
|---|---|---|
| grisu.mina | nome (mina ou outro fundo), angulo, hora, gas h ou [[t, h]], gas_y, gas_x, vara [x0, y0, x1, y1], vara_mov, fogo {t, x, y, h, some}, puff {t, x ("vara" = ponta da vara), y, tam}, bolhas {x, y, taxa}, deitado {x, y, s, ator, expr_em, mov, ang, vara_ang, vara_len, vara} | fundo 3D + faixa de gás no teto, vara com vela acesa, estouro pequeno, rio de fogo correndo pelo teto, bolhas de gás e **boneco deitado de barriga** (boneco do motor girado ~86°, desenhado no dyn; registra a cabeça para a legenda desviar) |
| grisu.quadro | nome (sala_aula), close_mesa, hora, modo rocha/sobe/teto/dia/noite, t0, rotulo, rotulo_t | lousinha de giz: veio de carvão soltando gás, galeria em corte com o gás subindo e grudando no teto, mineiros indo e vindo (dia), lua e faixa engrossando (noite) |
| grisu.jarro | nome (laboratorio), close_mesa, hora, chama [[t, 0..1]], rotulo | redoma de vidro com etiqueta (GRISU), gás tremulando e chaminha na boca |
| prop grisu.saco / grisu.vela | w, elev / elev | saco de estopa encharcado pingando / vela acesa (elev = espaço transparente embaixo, para ficar na altura das mãos) |

Dica: boneco deitado no motor (`inclina_corpo` ~90) sai cortado (o giro não expande a imagem); use `deitado` do grisu.mina.

## bessemer (05/12/2026 – conversor de Bessemer, ar frio no ferro derretido)
Efeitos e objetos POR CIMA de fundos 3D (o lugar continua sendo o fundo 3D do catálogo; não é cenário 2D).
| tipo | parâmetros | o que é |
|---|---|---|
| bessemer.fx | nome, angulo, hora, conv {x, y, h, esp}, taxa [[t, faíscas/s]], chama [[t, 0..1]], erupcao t0, jatos [{x, y, taxa, t0, vel, larg}], forno {x, y, h}, barra [x0, y0, x1, y1] | fundo 3D + conversor de chapa rebitada (cano de ar e volante), faíscas balísticas, chama branca, erupção com ferro em brasa e clarões; "jatos" = faíscas saindo de qualquer ponto (telhado, chaminé); forno de pudlagem com barra |
| bessemer.lousa | nome (sala_aula), angulo close_mesa, hora, modo corte/esfria/carbono/queima/calor/vento, t0 | lousinha de giz em pé sobre a mesa do close: conversor em corte com bolhas de ar, metal esfriando, carbono queimando, termômetro subindo |
| bessemer.casca | nome (fabrica), close_mesa, modo vento/casca, t0 | pedaços de ferro no caminho do vento; casca brilhante de aço |
| bessemer.trilho | nome (estacao_trem), close_chao, racha [t0, t1] | trilho de ferro gasto rachando |
| prop bessemer.forno / bessemer.barra | h / comp, ang | forno de pudlagem de tijolo com porta em brasa / barra de ferro |

## londres (04/12/2026 – Grande Incêndio de Londres, 1666)
| tipo | parâmetros | o que é |
|---|---|---|
| londres.londres | ceu, fogo [x0, x1], fogo_t [t0, t1], brecha [g0, g1], explode t, morre t, ruinas, barcos, vento | vista do rio: fileira de casas de enxaimel (Tudor), torre de igreja, barcos com gente fugindo; parede de fogo animada que avança, brecha (aceiro) com casas que explodem em t, chamas que apagam a partir de "morre" |
| londres.telhados | ceu, fogo [[i, t0], ...], barris, explode [i, t], vento | rua com 4 sobrados de enxaimel de perto; casa i pega fogo em t0; barris de pólvora nas portas; casa i some em t (explosão/derrubada) |
| londres.diagrama | modo come/buraco/para, t0, rotulo | pergaminho sobre a mesa do palácio: fileira de casinhas, fogo comendo casa por casa, brecha tracejada e rótulo "ACEIRO" |
| londres.quintal | t0 | close do chão de terra à noite (fazenda close_chao) com cova, pá, garrafas e queijo descendo na cova |
| prop londres.queijo | w, elev | roda de queijo parmesão (elev = espaço transparente embaixo, para ficar na altura das mãos) |

Funções auxiliares em `BIB["londres"]`: `_fogo` (chamas em coordenadas do mundo, `glow=False` para paredão), `_fumaca_dyn`, `_casa_tudor`, `_fileira`, `_torre_igreja`, `_barco`. Depende da coleção `para_raios` (importa a irmã quando carregada pela biblioteca).

## leiden (03/12/2026 – cerco de Leiden, diques abertos em 1574)
| tipo | parâmetros | o que é |
|---|---|---|
| leiden.dique | ceu, rachado, quebra, jorro t0, inunda [t0, t1, n0, n1] | dique entre o mar e o campo (moinho, casa, feno); rachadura esguichando, jorro pelo rombo e campo alagando |
| leiden.campo | ceu, agua, sobe [t0, t1, a0, a1], barcos [[x, y, esc]], navega px/s, encalhado, forte | campo plano com forte espanhol e cidade murada no horizonte; poças/lama ou lago; frota de barcos de fundo chato (bandeira laranja-branco-azul) navegando ou encalhada |
| leiden.forte | ceu, agua | close do forte de terra espanhol (bandeira com cruz em X); bonecos no topo em y≈1213 do projeto |
| leiden.muralha | ceu, desaba t | muralha de tijolo da cidade com torre, fosso e acampamento (tendas, canhão, fogueira); trecho do meio desaba em t |
| leiden.diagrama | modo barco/exercito, sobe [t0, t1] | pergaminho sobre a mesa do palácio: barco de fundo chato flutuando ("FUNDO CHATO") ou soldado e canhão atolados ("ATOLADO"), água subindo |

Funções auxiliares em `BIB["leiden"]`: `_moinho`, `_casa`, `_arvore`, `_ondas`, `_barco_img` (sprite do barco), `_leiden` (silhueta da cidade murada), `_forte`, `_muro`.

## para_raios (02/12/2026 – para-raios)
| tipo | parâmetros | o que é |
|---|---|---|
| para_raios.telhado | ceu, vara, corrente [t0,t1], raios | telhado de casa com vara de ferro e fio descendo |
| para_raios.torre | ceu, listrada, vara, balanca, corrente, chao_brilho, multi, raios | torre de igreja com sino (multi = 3 torres) |
| para_raios.sino | ceu, balanca, choque t, mao [x,y] | sala do sino, corda até o sineiro, choque |
| para_raios.diagrama | modo caminho/ponta/fio/sino | quadro-negro com desenho em giz |
| para_raios.paiol | – | porão de pedra com barris de pólvora |
| para_raios.brescia | ceu, explode t | cidade italiana com bastião que explode (clímax) |
| para_raios.placa_raio | nome, angulo, hora, raios | fundo 3D + relâmpagos por cima |

O parâmetro `raios` é `[[t, x0, y0, x1, y1, seed, dur], ...]`: relâmpago com clarão. Os valores de `ceu` são dia, entardecer, tempestade, noite e fogo.
Funções auxiliares em `BIB["para_raios"]`:
- `_ceu(im, ceu)`: céu com nuvens
- `_casas(d, yb, seed, ceu)`: fileira de sobrados
- `relampago(...)` e `_brilho(fr, x, y, r, cor)`
- `_corrente(...)`: corrente correndo no fio
- `_vara(...)`, `_torre(...)`, `_sino_desenho(...)`, `_barril(...)`
- `_compor(...)`: cola uma imagem do mundo no quadro

## pagodes (29/11/2026 – pagodes do Japão)
| tipo | parâmetros | o que é |
|---|---|---|
| pagodes.asakusa_anim | modo parado/tremor/queda, amp, rachar [ini,fim], queda {...} | camadas 3D de Asakusa animadas: pagode balançando por andar, torre rígida rachando e caindo |
| pagodes.diagrama | modo solto/monta/balanca/pilar | pergaminho com o corte do pagode (sobre o close da mesa oriental) |
| prop pagodes.tronco | – | tora de madeira em pé |

## semmelweis (29/11/2026 – lavar as mãos, Viena 1847)
| tipo | parâmetros | o que é |
|---|---|---|
| semmelweis.enfermaria | luz, pacientes | enfermaria com camas |
| semmelweis.autopsia | – | sala de autópsia |
| semmelweis.porta | parede, placa | porta com placa |
| semmelweis.viena | luz | exterior de cidade europeia (horizonte) |
| semmelweis.hospicio | – | hospício à noite |
| semmelweis.hospital | – | fachada de hospital, dia |
| semmelweis.microscopio | forte | visão de microscópio (círculo) |
| semmelweis.maos | fundo, sujas | close de mãos (limpas/sujas) |
| semmelweis.grafico | t2 | gráfico de queda (evite: regra "sem gráfico em fundo liso") |
| prop semmelweis.bacia / semmelweis.caixa_pertences | – | bacia de lavar / caixa de pertences |
