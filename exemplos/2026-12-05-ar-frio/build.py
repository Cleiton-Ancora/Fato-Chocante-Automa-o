# Video 05/12/2026: "O inventor que esquentou ferro com ar frio" (conversor de Bessemer). Modelo Virada V4, fundos 3D.
# Gera palavras.json (tempos reais da voz, alinhados ao roteiro) e projeto.json. [ID] marca o inicio de um plano na palavra seguinte.
import json, re, difflib, unicodedata

ROTEIRO = """
[S01] O inventor [S01B] soprou ar frio [S01C] dentro de ferro derretido.
[S02] O fundidor arregalou os olhos. [S03] "Ar frio? Isso vai virar um bloco só!"
[S04] Todo mundo sabia: [S05] ferro que esfria endurece na hora.
[S06] Londres, século 19. [S07] O aço custava tão caro [S07B] que trilho, ponte e navio eram de ferro. [S08] E trilho de ferro gastava em dois anos.
[S09] O jeito certo de limpar o ferro? [S10] Forno queimando carvão por horas, [S11] e um homem mexendo o metal com uma barra.
[S12] Só que o inventor tinha visto uma coisa estranha. [S13] Num forno dele, uns pedaços de ferro [S13B] ficaram no caminho do vento. [S14] Não derreteram. [S15] Viraram uma casca de aço.
[S16] Então ele ligou o sopro. [S17] Dez minutos de silêncio. [S18] Nada.
[S20] Até que saiu uma faísca. [S21] Depois cem. [S22] Depois uma chama branca, enorme, rugindo.
[S23] Sabe por quê? [S24] Ferro derretido tem carbono dentro. [S25] O oxigênio do ar queima esse carbono, [S26] e essa queima solta calor. [S27] O ar frio virou o combustível. [S28] Quanto mais vento, mais quente.
[S29] Só que agora ninguém chegava perto. [S30] "Desliga isso!" [S31] Vieram as explosões, uma atrás da outra. [S32] O forno virou um vulcão, [S33] cuspindo ferro em brasa até o teto. [S34] E dali saiu [S35] o primeiro aço barato do mundo.
"""

toks = ROTEIRO.split(); marks = {}; words = []
for tk in toks:
    m = re.fullmatch(r"\[(\w+)\]", tk)
    if m: marks[len(words)] = m.group(1); continue
    words.append(tk.replace('"', ""))
def norm(w): return re.sub(r"\W", "", unicodedata.normalize("NFD", w.lower()).encode("ascii", "ignore").decode())
tr = [x for x in json.load(open("voz_palavras.json", encoding="utf-8")) if norm(x["w"])]
a = [norm(w) for w in words]; b = [norm(x["w"]) for x in tr]; mapa = {}
for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
    if tag == "equal":
        for k in range(i2 - i1): mapa[i1 + k] = (tr[j1 + k]["start"], tr[j1 + k]["end"])
    elif j2 > j1:   # "19" x "dezenove": divide o intervalo
        st, en = tr[j1]["start"], tr[j2 - 1]["end"]; n = i2 - i1
        for k in range(n): mapa[i1 + k] = (st + (en - st) * k / n, st + (en - st) * (k + 1) / n)
pal = []
for i, w in enumerate(words):
    st, en = mapa.get(i, (pal[-1]["end"] if pal else 0, (pal[-1]["end"] if pal else 0) + .2))
    pal.append({"w": w, "start": round(st, 3), "end": round(en, 3)})
json.dump(pal, open("palavras.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
INI = {v: (0.0 if k == 0 else round(pal[k]["start"] - .04, 3)) for k, v in marks.items()}
FIM = pal[-1]["end"]

# ---- elenco (mesma roupa a historia toda) ----
INV = dict(chapeu="cartola", cor_chapeu=[30, 30, 36], roupa=[95, 45, 110], detalhe="gravata", bigode=True, seed=1)
FUN = dict(chapeu="bone", cor_chapeu=[70, 70, 80], roupa=[150, 105, 60], detalhe="avental", seed=2)
OP1 = dict(chapeu="bandana", cor_chapeu=[190, 40, 40], roupa=[45, 80, 140], detalhe="cinto", seed=3)
OP2 = dict(chapeu="cabelo", roupa=[70, 120, 70], detalhe="botoes", seed=4)
RIC = dict(chapeu="coco", cor_chapeu=[45, 32, 26], roupa=[45, 45, 58], detalhe="gravata", bigode=True, seed=5)
PUD = dict(chapeu="bone", cor_chapeu=[55, 55, 62], roupa=[130, 60, 45], detalhe="avental", seed=6)
def at(base, anc, **kw): d = dict(base); d["ancora"] = anc; d.update(kw); return d
BUSTO = lambda i, z, **kw: dict({"ator": i, "parte": "busto", "zoom": z}, **kw)
ROSTO = lambda i, z, **kw: dict({"ator": i, "parte": "rosto", "zoom": z}, **kw)
def cen(nome, ang, hora=None):
    c = {"tipo": "placa3d", "nome": nome, "angulo": ang}
    if hora: c["hora"] = hora
    return c
def conv(corpo_x, y, h=900, esp=False):   # x do CORPO do conversor (mundo); a imagem tem o cano de ar de um lado
    w = int(h * .56); return {"x": corpo_x + (w * .2 if esp else -w * .2), "y": y, "h": h, "esp": esp}
def fx(nome, ang, hora, **kw): return dict({"tipo": "fx", "nome": nome, "angulo": ang, "hora": hora}, **kw)
def lousa(modo, hora="dia", **kw): return dict({"tipo": "lousa", "nome": "sala_aula", "angulo": "close_mesa", "hora": hora, "modo": modo}, **kw)
def obj(nome, x, larg, vista="frente", **kw): return dict({"tipo": "objeto3d", "nome": nome, "vista": vista, "largura": larg * .55, "x": (900 if x > 540 else 180), "y": 1640, "frente": True, "desfoque": 6}, **kw)
LINHAS = lambda em, x, y, **kw: dict({"tipo": "linhas", "em": em, "x": x, "y": y}, **kw)
# conversor por angulo do laboratorio (mundo) -> boca ~1,1 h acima da base
CF = conv(900, 2010)                  # frente: entre o inventor (frente:0/2) e o fundidor (frente:1/3)
CD = conv(1120, 1990, 860, esp=True)  # direita
CE = conv(520, 1990, 860)             # esquerda (atras do fundidor no close)
BOCA_F = (900 / 1.5, (2010 - 990) / 1.5)  # boca no projeto (aprox.)

P = {
 # ---------- gancho: 3 planos em 3 s ----------
 "S01": dict(cenario=fx("laboratorio", "frente", "noite", conv=CF, taxa=70, chama=[[0, .35], [.8, .6]]), entrada="snap",
             desfoque_fundo=5, camera={"de": [360, 1020, 1.3, -6], "para": [390, 980, 1.48, -2]},
             atores=[at(INV, "frente:0", expr="convencido", pose="empurra_forte", expr_em=[[.45, "sorriso_largo"]])],
             vfx=[LINHAS(.03, 260, 820), {"tipo": "tremor", "em": 0, "forca": 8, "dur": .5}], sfx=[{"em": 0, "nome": "impacto"}, {"em": .1, "nome": "whoosh"}]),
 "S01B": dict(cenario=fx("laboratorio", "direita", "noite", conv=CD, taxa=110, chama=[[0, .5], [.7, .8]]),
              camera={"de": [1120 / 1.5, 1420, 2.3, 5], "para": [1120 / 1.5, 760, 1.7, -2]}, vfx=[LINHAS(.1, 747, 700, estilo="velocidade")]),
 "S01C": dict(cenario=lousa("corte"), camera={"de": [540, 1150, 1.4, -4], "para": [540, 1080, 1.15, 1]}, vfx=[LINHAS(.15, 540, 950)]),
 # ---------- deboche ----------
 "S02": dict(cenario=fx("laboratorio", "esquerda", "noite", conv=CE, taxa=40, chama=.3), desfoque_fundo=7,
             camera={"de": ROSTO(0, 3.6, rot=8), "para": ROSTO(0, 4.2, rot=6)},
             atores=[at(FUN, "esquerda:0", expr="neutro", expr_em=[[.35, "chocado"]], olhar_em=[[0, "esq"], [.35, "centro"]])],
             vfx=[LINHAS(.35, 586, 760, estilo="impacto")]),
 "S03": dict(cenario=fx("laboratorio", "frente", "noite", conv=CF, taxa=40, chama=.3), desfoque_fundo=5,
             camera={"de": BUSTO(0, 1.5, rot=4, dx=-60), "para": BUSTO(0, 1.75, rot=2, dx=-70)},
             atores=[at(FUN, "frente:1", expr="bravo", pose="dedo_riste", fala=True, expr_em=[[1.1, "rindo"]], espelhar=True),
                     at(INV, "frente:2", expr="desconfiado", olhar_em=[[0, "dir"]])]),
 "S04": dict(cenario=cen("taverna_cozinha", "direita"), camera={"de": [430, 1040, 1.3, 3], "para": [440, 1020, 1.5, -2]},
             atores=[at(OP1, "direita:0", expr="rindo", pose="cintura", expr_em=[[.4, "sorriso_largo"]]),
                     at(OP2, "direita:1", expr="rindo", pose="aponta", pose_em=[[.5, "mao_cabeca"]])],
             vfx=[LINHAS(.2, 353, 900)], props=[obj("barril", 960, 620)]),
 "S05": dict(cenario=lousa("esfria", t0=.15), camera={"de": [500, 1180, 1.35, 3], "para": [500, 1140, 1.55, -1]}, sfx=[{"em": .9, "nome": "pop"}]),
 # ---------- contexto + aposta ----------
 "S06": dict(cenario=cen("rua_epoca", "frente"), camera={"de": [540, 1300, 1.15, -2], "para": [540, 960, 1.35, 1]},
             atores=[at(RIC, "frente:3", x=1020, para_ancora="frente:3", andando=True, expr="convencido", dur_mov=1.6),
                     at(OP2, "frente:2", expr="neutro", olhar_em=[[0, "dir"], [1.0, "esq"]])]),
 "S07": dict(cenario=cen("rua_epoca", "direita"), desfoque_fundo=5, camera={"de": BUSTO(0, 1.5, rot=-4), "para": BUSTO(0, 1.75, rot=-2)},
             atores=[at(RIC, "direita:0", expr="convencido", pose="segura", expr_em=[[.8, "sorriso_largo"]], olhar_em=[[0, "dir"], [.8, "centro"]])],
             props=[obj("saco_moedas", 900, 560, "tres_quartos")],
             vfx=[LINHAS(.8, 353, 820)]),
 "S07B": dict(cenario=cen("estacao_trem", "frente"), camera={"de": [560, 1150, 1.1, 2], "para": [600, 1080, 1.45, -1]},
              atores=[at(PUD, "frente:3", expr="bravo", pose="martela", suor=True)], sfx=[{"em": .3, "nome": "impacto"}],
              props=[obj("caixote", 120, 640, "tres_quartos")]),
 "S08": dict(cenario={"tipo": "trilho", "nome": "estacao_trem", "angulo": "close_chao", "hora": "dia", "racha": [.25, 1.3]},
             camera={"de": [540, 1350, 1.2, -3], "para": [540, 1460, 1.55, 2]}, vfx=[LINHAS(.3, 540, 1520, estilo="impacto"), {"tipo": "tremor", "em": .3, "forca": 6, "dur": .4}],
             sfx=[{"em": .3, "nome": "impacto"}]),
 "S09": dict(cenario=cen("palacio", "esquerda"), desfoque_fundo=5, camera={"de": BUSTO(0, 1.55, rot=3), "para": BUSTO(0, 1.8, rot=6)},
             atores=[at(RIC, "esquerda:0", expr="convencido", pose="dedo_riste", fala=True, expr_em=[[.9, "sorriso_largo"]])],
             props=[obj("vela", 120, 420)]),
 "S10": dict(cenario=fx("fabrica", "frente", "dia", forno={"x": 1150, "y": 2100, "h": 760}, barra=[842, 1545, 1080, 1760]),
             camera={"de": [440, 1060, 1.2, -2], "para": [480, 1090, 1.38, 1]},
             atores=[at(PUD, "frente:0", ancora_dx=120, expr="bravo", pose="empurra_forte", suor=True, inclina_corpo=6, expr_em=[[1.0, "triste"]])],
             vfx=[{"tipo": "fogo", "x": 765, "y": 1290, "largura": 190, "altura": 170, "intensidade": .9}, {"tipo": "fumaca", "x": 850, "y": 600, "largura": 160}]),
 "S11": dict(cenario=fx("fabrica", "direita", "dia", forno={"x": 1000, "y": 2100, "h": 760}, barra=[585, 1580, 940, 1770]), desfoque_fundo=5,
             camera={"de": BUSTO(0, 1.6, rot=-5, dx=80), "para": BUSTO(0, 1.85, rot=-3, dx=90)},
             atores=[at(PUD, "direita:2", expr="triste", pose="empurra_forte", suor=True, vapor=True, pose_em=[[.9, "empurra"]], expr_em=[[.9, "bravo"]])],
             vfx=[{"tipo": "fogo", "x": 665, "y": 1290, "largura": 190, "altura": 170, "intensidade": .9}]),
 # ---------- a pista ----------
 "S12": dict(cenario=cen("rua_epoca", "esquerda"), desfoque_fundo=5, camera={"de": BUSTO(0, 1.35, rot=4, dx=-60), "para": BUSTO(0, 1.5, rot=6, dx=-60)},
             atores=[at(INV, "esquerda:0", expr="pensando", pose="coca_cabeca", olhar_em=[[0, "esq"], [1.0, "dir"]], expr_em=[[1.2, "desconfiado"]])],
             props=[obj("barril", 120, 620)]),
 "S13": dict(cenario={"tipo": "casca", "nome": "fabrica", "angulo": "close_mesa", "hora": "dia", "modo": "vento"},
             camera={"de": [420, 1480, 1.7, -3], "para": [560, 1500, 1.85, 0]}, sfx=[{"em": .1, "nome": "whoosh"}]),
 "S13B": dict(cenario={"tipo": "casca", "nome": "fabrica", "angulo": "close_mesa", "hora": "dia", "modo": "vento"}, desfoque_fundo=4,
             camera={"de": [760, 1450, 2.1, 4], "para": [620, 1470, 2.3, 1]}, vfx=[LINHAS(.2, 560, 1300, estilo="velocidade")]),
 "S14": dict(cenario={"tipo": "casca", "nome": "fabrica", "angulo": "close_mesa", "hora": "dia", "modo": "vento"},
             desfoque_fundo=4, camera={"de": [560, 1460, 2.4, -4], "para": [560, 1470, 2.7, -2]}),
 "S15": dict(cenario={"tipo": "casca", "nome": "fabrica", "angulo": "close_mesa", "hora": "dia", "modo": "casca", "t0": .1},
             camera={"de": [560, 1470, 2.6, -3], "para": [560, 1450, 2.1, 0]}, vfx=[{"tipo": "brilho", "em": .4, "x": 520, "y": 1380, "raio": 220}], sfx=[{"em": .3, "nome": "pop"}]),
 # ---------- virada ----------
 "S16": dict(cenario=cen("fabrica", "esquerda"), desfoque_fundo=4, camera={"de": [420, 1060, 1.3, 3], "para": [460, 1000, 1.55, -2]},
             atores=[at(INV, "esquerda:1", expr="convencido", pose="ergue", pose_em=[[.5, "empurra_forte"]], expr_em=[[.5, "sorriso_largo"]])],
             vfx=[LINHAS(.5, 380, 830, estilo="impacto"), {"tipo": "tremor", "em": .5, "forca": 7, "dur": .8}, {"tipo": "fumaca", "x": 150, "y": 1000, "largura": 260}],
             sfx=[{"em": .5, "nome": "whoosh"}, {"em": .55, "nome": "rumble"}]),
 "S17": dict(cenario=cen("estacao_trem", "frente"), camera={"de": [540, 700, 2.4, -3], "para": [540, 470, 3.0, 2]}),
 "S18": dict(cenario=fx("laboratorio", "frente", "noite", conv=CF, taxa=0, chama=0),
             camera={"de": [560, 1020, 1.25, 2], "para": [580, 1000, 1.38, -1]},
             atores=[at(INV, "frente:2", expr="neutro", olhar_em=[[0, "dir"]]), at(FUN, "frente:1", expr="desconfiado", pose="cruzado", espelhar=True, expr_em=[[.3, "convencido"]])]),
 "S20": dict(cenario=fx("laboratorio", "direita", "noite", conv=CD, taxa=[[0, 0], [.5, 3], [1.3, 8]], chama=0), desfoque_fundo=5,
             camera={"de": [1120 / 1.5, 760, 2.4, -4], "para": [1120 / 1.5, 700, 2.9, 3]}, vfx=[LINHAS(.5, 747, 620)], sfx=[{"em": .5, "nome": "pop"}]),
 "S21": dict(cenario=fx("rua_epoca", "frente", "noite", jatos=[{"x": 760, "y": 860, "taxa": 110, "t0": 0, "vel": 1.2, "larg": 60}]),
             camera={"de": [520, 820, 1.6, 3], "para": [510, 700, 2.0, -2]}, vfx=[{"tipo": "brilho", "em": .1, "x": 507, "y": 573, "raio": 200}]),
 "S22": dict(cenario=fx("laboratorio", "frente", "noite", conv=CF, taxa=120, chama=[[0, .25], [1.6, 1.0]]),
             camera={"de": [560, 1020, 1.25, -3], "para": [580, 860, 1.5, 2]},
             atores=[at(INV, "frente:2", expr="chocado", pose="bracos_cima", expr_em=[[.8, "sorriso_largo"]]),
                     at(FUN, "frente:1", expr="assustado", pose="maos_rosto", suor=True, espelhar=True)],
             vfx=[{"tipo": "tremor", "em": .4, "forca": 10, "dur": 2.2}, LINHAS(.4, 600, 600, estilo="impacto")], sfx=[{"em": .3, "nome": "fogo"}, {"em": .5, "nome": "rumble"}]),
 # ---------- explicacao ----------
 "S23": dict(cenario=cen("sala_aula", "frente"), desfoque_fundo=5, camera={"de": BUSTO(0, 1.5, rot=-4, dx=40), "para": BUSTO(0, 1.7, rot=-6, dx=40)},
             atores=[at(INV, "frente:0", expr="convencido", pose="dedo_riste", fala=True, olhar_em=[[0, "centro"]])]),
 "S24": dict(cenario=lousa("carbono"), camera={"de": [540, 1100, 1.2, 2], "para": [540, 1150, 1.45, -1]}),
 "S25": dict(cenario=lousa("queima"), camera={"de": [540, 1200, 1.55, -3], "para": [540, 1180, 1.75, 1]}, vfx=[{"tipo": "brilho", "em": .4, "x": 540, "y": 1250, "raio": 200}], sfx=[{"em": .4, "nome": "pop"}]),
 "S26": dict(cenario=lousa("calor"), camera={"de": [600, 1100, 1.3, 2], "para": [620, 1060, 1.5, -2]}),
 "S27": dict(cenario=cen("sala_aula", "direita"), desfoque_fundo=5, camera={"de": BUSTO(0, 1.5, rot=5), "para": BUSTO(0, 1.75, rot=3)},
             atores=[at(INV, "direita:0", expr="sorriso_largo", pose="explica", pose_em=[[.9, "comemora"]], fala=True)],
             vfx=[LINHAS(.9, 493, 780)], props=[obj("livro", 980, 460, "tres_quartos")]),
 "S28": dict(cenario=lousa("vento"), camera={"de": [560, 1240, 1.6, -2], "para": [580, 1000, 1.3, 2]}, sfx=[{"em": .2, "nome": "whoosh"}]),
 # ---------- climax ----------
 "S29": dict(cenario=fx("rua_epoca", "frente", "noite", jatos=[{"x": 760, "y": 860, "taxa": 160, "vel": 1.4, "larg": 90}]),
             camera={"de": [540, 1100, 1.15, -3], "para": [540, 1060, 1.35, 2]},
             atores=[at(OP1, "frente:2", x=420, para_ancora="frente:0", andando=True, expr="assustado", suor=True, dur_mov=1.4),
                     at(OP2, "frente:3", x=760, para_ancora="frente:1", andando=True, expr="assustado", pose="maos_rosto", dur_mov=1.4)],
             vfx=[{"tipo": "fogo", "x": 507, "y": 600, "largura": 260, "altura": 300}, {"tipo": "tremor", "em": 0, "forca": 8, "dur": 2}]),
 "S30": dict(cenario=fx("laboratorio", "esquerda", "noite", conv=CE, taxa=150, chama=1.0), desfoque_fundo=7,
             camera={"de": ROSTO(0, 3.6, rot=-8), "para": ROSTO(0, 4.3, rot=-10)},
             atores=[at(FUN, "esquerda:0", expr="assustado", fala=True, suor=True, pose="maos_rosto")],
             vfx=[LINHAS(.05, 586, 760, estilo="impacto"), {"tipo": "tremor", "em": 0, "forca": 9, "dur": 1}]),
 "S31": dict(cenario=fx("laboratorio", "frente", "noite", conv=CF, taxa=150, chama=1.0, erupcao=.1),
             camera={"de": [600, 1000, 1.2, 4], "para": [600, 940, 1.4, -4]},
             atores=[at(INV, "frente:2", expr="assustado", pose="maos_rosto", suor=True), at(FUN, "frente:3", expr="assustado", pose="bracos_cima", espelhar=True)],
             vfx=[{"tipo": "tremor", "em": .1, "forca": 18, "dur": 2.4}, {"tipo": "explosao", "em": .15, "x": 600, "y": 680, "tam": 300}, {"tipo": "explosao", "em": 1.1, "x": 600, "y": 660, "tam": 360}],
             sfx=[{"em": .1, "nome": "impacto"}, {"em": 1.1, "nome": "impacto"}]),
 "S32": dict(cenario=fx("rua_epoca", "frente", "noite", jatos=[{"x": 760, "y": 860, "taxa": 220, "vel": 1.8, "larg": 140}]), transicao="flash",
             camera={"de": [540, 900, 1.3, -2], "para": [540, 760, 1.55, 3]},
             vfx=[{"tipo": "fogo", "x": 507, "y": 600, "largura": 420, "altura": 520, "intensidade": 1.2}, {"tipo": "tremor", "em": 0, "forca": 16, "dur": 1.8},
                  {"tipo": "fumaca", "x": 507, "y": 420, "largura": 420, "escura": True}], sfx=[{"em": 0, "nome": "rumble"}]),
 "S33": dict(cenario=fx("laboratorio", "direita", "noite", conv=CD, taxa=200, chama=1.0, erupcao=0),
             camera={"de": [1120 / 1.5, 1250, 1.7, 5], "para": [1120 / 1.5, 520, 1.35, -3]},
             vfx=[{"tipo": "tremor", "em": 0, "forca": 14, "dur": 2.3}], sfx=[{"em": .2, "nome": "impacto"}]),
 "S34": dict(cenario=fx("rua_epoca", "direita", "noite", jatos=[{"x": 240, "y": 760, "taxa": 160, "vel": 1.5, "larg": 80}]),
             camera={"de": [380, 900, 1.4, 4], "para": [360, 820, 1.6, -2]}, vfx=[{"tipo": "brilho", "em": .2, "x": 160, "y": 507, "raio": 300}]),
 "S35": dict(cenario=fx("laboratorio", "frente", "noite", conv=CF, taxa=240, chama=1.0, erupcao=0), transicao="flash",
             desfoque_fundo=4, camera={"de": [430, 960, 1.3, -4], "para": [470, 900, 1.5, 3]},
             atores=[at(INV, "frente:0", expr="sorriso_largo", pose="comemora")],
             vfx=[{"tipo": "tremor", "em": 0, "forca": 16, "dur": 9}, {"tipo": "explosao", "em": max(.2, FIM - 0.45 - 0), "x": 600, "y": 650, "tam": 520}]),
}
P["S35"]["vfx"][1]["em"] = None  # preenchido abaixo (relativo ao inicio do plano)
shots = []
for k in sorted(P, key=lambda k: INI[k]):
    sh = P[k]; sh["inicio"] = INI[k]; sh["id"] = k; sh.setdefault("limitar_camera", True); shots.append(sh)
P["S35"]["vfx"][1]["em"] = round(max(.2, pal[-1]["start"] - INI["S35"] - .05), 2)
cfg = {"audio": "voz.mp3", "palavras": "palavras.json", "extras": "extras_placas_3d.py", "volume_sfx": .25, "shots": shots, "v4": True,
       # arco: oficina (interior) -> Londres de dia -> a noite do teste -> explicacao (interior) -> erupcao (fogo)
       "arco": [[0, "interior"], [INI["S06"], "dia"], [INI["S16"], "noite"], [INI["S23"], "interior"], [INI["S29"], "fogo"]]}
json.dump(cfg, open("projeto.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
durs = [round((shots[i + 1]["inicio"] if i + 1 < len(shots) else FIM) - s["inicio"], 2) for i, s in enumerate(shots)]
print("planos", len(shots), "media", round(sum(durs) / len(durs), 2), "max", max(durs), [s["id"] for s, d in zip(shots, durs) if d > 3.5])
print(" ".join(f"{s['id']}:{d}" for s, d in zip(shots, durs)))
