# Video diario 02/12/2026: "O inventor que chamou o raio pro telhado" (Modelo Virada V4, para-raios).
# Gera palavras.json (tempos reais da voz em voz_palavras.json, alinhados ao roteiro) e projeto.json.
# Cada [ID] no roteiro marca o inicio de um plano na palavra seguinte.
import json, re, difflib, unicodedata

ROTEIRO = """
[S01] O inventor [S01B] pregou uma vara de ferro [S01C] no telhado pra chamar o raio.
[S02] Muita gente surtou. [S03] "Tá maluco? [S04] Isso vai trazer o raio pra cá!"
[S05] Um pastor foi mais longe: [S06] culpou as varas de ferro por um terremoto.
[S07] O jeito certo era outro.
[S08] Na tempestade, [S09] o sineiro subia na torre [S10] e tocava o sino com força, [S11] pra espantar o raio.
[S12] "Toca mais forte!"
[S13] Ferro no telhado? [S14] Em Siena chamavam aquilo de [S15] "vara herética".
[S16] Só que os raios continuavam caindo nas torres. [S17] Bem em cima do sineiro, [S18] agarrado na corda molhada.
[S19] Em 33 anos, [S20] mais de 100 sineiros morreram assim.
[S21] Até que a catedral de Siena [S22] aceitou a vara do inventor.
[S23] E veio um raio enorme na torre.
[S24] Ele desceu pela vara... [S25] e sumiu no chão. [S26] A igreja nem arranhou.
[S27] Sabe por quê? [S28] O raio procura o caminho mais fácil até a terra.
[S29] A ponta de ferro vira esse caminho, [S30] e o fio leva a descarga pro chão, [S30B] por fora da casa.
[S31] Já a corda molhada do sino [S32] levava o raio direto pra mão do sineiro.
[S33] Em Brescia, na Itália, [S34] Veneza guardava 90 toneladas de pólvora.
[S35] Um raio caiu ali... [S36] e um sexto da cidade [S37] foi pelos ares.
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
    elif j2 > j1:   # "33" x "trinta e tres": divide o intervalo
        st, en = tr[j1]["start"], tr[j2 - 1]["end"]; n = i2 - i1
        for k in range(n): mapa[i1 + k] = (st + (en - st) * k / n, st + (en - st) * (k + 1) / n)
pal = []
for i, w in enumerate(words):
    st, en = mapa.get(i, (pal[-1]["end"] if pal else 0, (pal[-1]["end"] if pal else 0) + .2))
    pal.append({"w": w, "start": round(st, 3), "end": round(en, 3)})
json.dump(pal, open("palavras.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
INI = {v: (0.0 if k == 0 else round(pal[k]["start"] - .04, 3)) for k, v in marks.items()}
DUR = round(tr[-1]["end"] + .05, 2)

# ---- elenco (mesma roupa a historia toda) ----
INV = dict(chapeu="cabelo", cor_chapeu=[205, 205, 212], roupa=[125, 78, 42], detalhe="botoes", seed=1)     # o inventor
VIZ1 = dict(chapeu="cartola", cor_chapeu=[40, 40, 45], roupa=[55, 115, 75], detalhe="gravata", seed=2)
VIZ2 = dict(chapeu="coco", cor_chapeu=[95, 62, 40], roupa=[175, 60, 50], detalhe="botoes", bigode=True, seed=3)
PAS = dict(chapeu="coco", cor_chapeu=[25, 25, 30], roupa=[38, 38, 48], detalhe="gravata", seed=4)              # o pastor / o clero
SIN = dict(chapeu="bandana", cor_chapeu=[125, 92, 60], roupa=[92, 66, 46], detalhe="cinto", seed=5)            # o sineiro
GUA = dict(chapeu="capacete", roupa=[165, 35, 45], detalhe="cinto", seed=6)                                     # guarda veneziano
def at(base, anc=None, **kw):
    d = dict(base)
    if anc: d["ancora"] = anc
    d.update(kw); return d
BUSTO = lambda i, z, **kw: dict({"ator": i, "parte": "busto", "zoom": z}, **kw)
ROSTO = lambda i, z, **kw: dict({"ator": i, "parte": "rosto", "zoom": z}, **kw)
def cen(nome, ang, hora=None):
    c = {"tipo": "placa3d", "nome": nome, "angulo": ang}
    if hora: c["hora"] = hora
    return c
def chuva_rua(nome, ang, raios): return {"tipo": "placa_raio", "nome": nome, "angulo": ang, "hora": "noite", "raios": raios}
def obj(nome, x, larg, vista="frente", **kw):
    return dict({"tipo": "objeto3d", "nome": nome, "vista": vista, "largura": larg * .55, "x": 900 if x > 540 else 180, "y": 1640,
                 "frente": True, "desfoque": 6}, **kw)
TEL = lambda **kw: dict({"tipo": "telhado"}, **kw)
TOR = lambda **kw: dict({"tipo": "torre"}, **kw)
SIEN = lambda **kw: dict({"tipo": "torre", "listrada": True, "vara": True, "nome": "siena"}, **kw)
SIN_C = lambda **kw: dict({"tipo": "sino"}, **kw)
DIAG = lambda modo: {"tipo": "diagrama", "modo": modo}
BRE = lambda **kw: dict({"tipo": "brescia"}, **kw)
PONTA_SIENA = (810, 70)   # mundo (px 1620x2880)
MAO = (705, 1450)         # maos do sineiro na pose 'ergue' (mundo) - conferido na folha

P = {
 # ---- 1. gancho-acao ----
 "S01": dict(cenario=TEL(ceu="dia"), entrada="snap", camera={"de": BUSTO(0, 1.9, rot=-6), "para": BUSTO(0, 2.25, rot=-2)},
             atores=[at(INV, x=430, y=1140, escala=1.5, expr="convencido", pose="martela", expr_em=[[.35, "sorriso_largo"]])],
             vfx=[{"tipo": "linhas", "em": .05, "x": 520, "y": 690}], sfx=[{"em": 0, "nome": "impacto"}, {"em": .35, "nome": "pop"}]),
 "S01B": dict(cenario=TEL(ceu="dia"), camera={"de": [580, 1080, 2.2, 4], "para": [580, 430, 1.5, -2]},
              vfx=[{"tipo": "brilho", "em": .6, "x": 580, "y": 315, "raio": 200}, {"tipo": "linhas", "em": .7, "x": 580, "y": 330, "estilo": "velocidade"}]),
 "S01C": dict(look="tempestade", cenario=TEL(ceu="tempestade", raios=[[.15, 600, -150, 870, 470, 4, .7], [1.0, 1150, -150, 870, 470, 7, .5]], corrente=[.25, 1.3]),
              camera={"de": [560, 700, 1.15, -3], "para": [600, 860, 1.4, 3]},
              atores=[at(INV, x=400, y=1140, escala=1.5, expr="chocado", pose="bracos_cima", expr_em=[[.5, "sorriso_largo"]], pose_em=[[.5, "comemora"]])],
              vfx=[{"tipo": "tremor", "em": .15, "forca": 10, "dur": .5}, {"tipo": "chuva"}], sfx=[{"em": .15, "nome": "impacto"}]),
 # ---- 2. deboche ----
 "S02": dict(cenario=cen("taverna_cozinha", "frente"), camera={"de": [560, 1060, 1.25, -3], "para": [540, 1000, 1.5, 2]},
             atores=[at(VIZ1, "frente:0", expr="chocado", pose="maos_rosto", expr_em=[[.5, "assustado"]]),
                     at(VIZ2, "frente:3", expr="bravo", pose="aponta", vapor=True, rosto=[200, 120, 160], pose_em=[[.6, "dedo_riste"]])],
             vfx=[{"tipo": "linhas", "em": .45, "x": 260, "y": 820}]),
 "S03": dict(cenario=cen("taverna_cozinha", "esquerda"), camera={"de": ROSTO(0, 3.3, rot=8), "para": ROSTO(0, 3.8, rot=6)},
             atores=[at(VIZ2, "esquerda:0", expr="bravo", fala=True, vapor=True, rosto=[200, 120, 160], expr_em=[[.4, "assustado"]])],
             vfx=[{"tipo": "linhas", "em": .2, "x": 586, "y": 900}]),
 "S04": dict(cenario=cen("taverna_cozinha", "direita"), camera={"de": BUSTO(0, 1.5, rot=-4), "para": BUSTO(0, 1.75, rot=-1)},
             atores=[at(VIZ1, "direita:0", expr="assustado", pose="dedo_riste", fala=True, suor=True, expr_em=[[1.0, "bravo"]]),
                     at(INV, "direita:1", expr="convencido", pose="cruzado", olhar_em=[[0, "esq"], [1.0, "centro"]])],
             props=[obj("barril", 960, 620)]),
 "S05": dict(cenario=cen("rua_epoca", "frente"), camera={"de": BUSTO(0, 1.45, rot=3), "para": BUSTO(0, 1.7, rot=0)},
             atores=[at(PAS, "frente:1", expr="bravo", pose="aponta", fala=True, pose_em=[[.8, "dedo_riste"]]),
                     at(VIZ2, "frente:2", expr="desconfiado", olhar_em=[[0, "dir"]])],
             props=[obj("lampiao", 120, 420)]),
 "S06": dict(cenario=cen("rua_epoca", "direita"), camera={"de": [380, 1000, 1.3, 4], "para": [400, 1040, 1.5, -4]},
             atores=[at(PAS, "direita:0", expr="bravo", pose="aponta", fala=True, expr_em=[[1.4, "assustado"]]),
                     at(VIZ1, "direita:1", expr="assustado", pose="maos_rosto", suor=True, expr_em=[[1.5, "chocado"]])],
             vfx=[{"tipo": "tremor", "em": 1.45, "forca": 18, "dur": .9}, {"tipo": "poeira"}, {"tipo": "linhas", "em": 1.5, "x": 517, "y": 820, "estilo": "impacto"}],
             props=[obj("barril", 960, 620)]),
 # ---- 3. contexto + aposta: o sino ----
 "S07": dict(cenario=TOR(ceu="entardecer", balanca=.25), camera={"de": [540, 1550, 1.3, -2], "para": [540, 820, 1.55, 2]},
             atores=[at(SIN, x=260, y=1660, escala=1.0, para=[470, 1660], andando=True, expr="convencido", dur_mov=1.3)],
             props=[obj("sino", 960, 420)]),
 "S08": dict(cenario=chuva_rua("rua_epoca", "frente", [[.25, 1200, -100, 810, 760, 5, .5]]), camera={"de": [540, 1050, 1.05, 2], "para": [540, 980, 1.25, -2]},
             atores=[at(VIZ2, "frente:2", x=120, para_ancora="frente:3", andando=True, pose="corre", expr="assustado", suor=True, dur_mov=.9)],
             vfx=[{"tipo": "chuva"}], sfx=[{"em": .25, "nome": "rumble"}]),
 "S09": dict(cenario=SIN_C(ceu="tempestade", balanca=0, raios=[[.6, 300, 900, 380, 1750, 5, .35]]), camera={"de": [560, 1150, 1.1, 2], "para": [520, 1180, 1.32, -2]},
             atores=[at(SIN, x=980, y=1533, escala=1.6, para=[470, 1533], andando=True, expr="convencido", dur_mov=1.2)],
             vfx=[{"tipo": "chuva"}]),
 "S10": dict(cenario=SIN_C(ceu="tempestade", balanca=.5, mao=MAO), camera={"de": [600, 520, 1.6, 4], "para": [520, 950, 1.3, -2]},
             atores=[at(SIN, x=470, y=1533, escala=1.6, expr="bravo", pose="ergue", expr_em=[[.7, "sorriso_largo"]])],
             vfx=[{"tipo": "linhas", "em": .3, "x": 600, "y": 700}], sfx=[{"em": .3, "nome": "pop"}]),
 "S11": dict(cenario=TOR(ceu="tempestade", balanca=.5, raios=[[.5, 100, -100, 180, 1900, 9, .45]]), camera={"de": [540, 820, 1.55, 3], "para": [540, 1000, 1.25, -2]},
             vfx=[{"tipo": "chuva"}, {"tipo": "linhas", "em": .15, "x": 540, "y": 760}], props=[obj("sino", 120, 420)], sfx=[{"em": .5, "nome": "rumble"}]),
 "S12": dict(cenario=chuva_rua("rua_epoca", "esquerda", [[.6, 1300, -100, 1200, 1300, 6, .4]]), camera={"de": ROSTO(0, 2.9, rot=-8), "para": ROSTO(0, 3.4, rot=-6)},
             atores=[at(PAS, "esquerda:0", expr="bravo", fala=True, rosto=[200, 120, 160], vapor=True, expr_em=[[.5, "convencido"]])],
             vfx=[{"tipo": "chuva"}, {"tipo": "linhas", "em": .3, "x": 727, "y": 900}]),
 # ---- deboche do clero (flashback ao entardecer) ----
 "S13": dict(look="entardecer", cenario=cen("rua_epoca", "direita", "dia"), camera={"de": BUSTO(0, 1.5, rot=-3), "para": BUSTO(0, 1.7, rot=2)},
             atores=[at(PAS, "direita:0", expr="rindo", pose="cintura", pose_em=[[.5, "aponta"]], expr_em=[[.4, "sorriso_largo"]]),
                     at(INV, "direita:1", expr="desconfiado", pose="cruzado", olhar_em=[[0, "esq"]])],
             props=[obj("barril", 960, 620)]),
 "S14": dict(look="entardecer", cenario=TOR(ceu="entardecer", listrada=True, nome="siena"), camera={"de": [540, 1500, 1.2, 2], "para": [540, 760, 1.45, -2]},
             atores=[at(PAS, x=330, y=1680, escala=.9, expr="rindo", pose="aponta", expr_em=[[.8, "sorriso_largo"]]), at(VIZ2, x=760, y=1690, escala=.9, expr="rindo", pose="cintura")],
             props=[obj("lampiao", 960, 420)]),
 "S15": dict(look="entardecer", cenario=cen("rua_epoca", "esquerda", "dia"), camera={"de": ROSTO(0, 3.0, rot=8), "para": ROSTO(0, 3.5, rot=10)},
             atores=[at(PAS, "esquerda:0", expr="bravo", fala=True, rosto=[200, 120, 160], vapor=True, expr_em=[[.5, "desconfiado"]])],
             vfx=[{"tipo": "linhas", "em": .3, "x": 727, "y": 900}]),
 # ---- os raios continuam ----
 "S16": dict(cenario=TOR(ceu="tempestade", multi=True, raios=[[.2, 700, -150, 820, 550, 2, .45], [.9, 100, -150, 230, 913, 3, .45], [1.6, 1500, -150, 1320, 985, 4, .45], [2.2, 900, -150, 820, 550, 5, .45]]),
             camera={"de": [420, 1000, 1.15, -3], "para": [700, 950, 1.32, 3]}, vfx=[{"tipo": "chuva"}, {"tipo": "tremor", "em": .2, "forca": 8, "dur": .3}],
             sfx=[{"em": .2, "nome": "impacto"}, {"em": 1.6, "nome": "rumble"}]),
 "S17": dict(cenario=SIN_C(ceu="tempestade", balanca=.5, mao=MAO, raios=[[.15, 250, 880, 420, 1800, 8, .5]]), camera={"de": BUSTO(0, 1.6, rot=5), "para": BUSTO(0, 1.85, rot=8)},
             atores=[at(SIN, x=470, y=1533, escala=1.6, expr="assustado", pose="ergue", suor=True, olhar_em=[[0, "esq"], [.6, "centro"]], expr_em=[[.2, "chocado"]])],
             vfx=[{"tipo": "linhas", "em": .2, "x": 470, "y": 820}, {"tipo": "tremor", "em": .15, "forca": 9, "dur": .4}], sfx=[{"em": .15, "nome": "impacto"}]),
 "S18": dict(cenario=SIN_C(ceu="tempestade", balanca=.5, mao=MAO), camera={"de": ROSTO(0, 3.6, rot=-8), "para": ROSTO(0, 4.2, rot=-6)},
             atores=[at(SIN, x=470, y=1533, escala=1.6, expr="assustado", pose="ergue", suor=True, olhar_em=[[0, "dir"], [.9, "esq"]])]),
 "S19": dict(cenario=chuva_rua("rua_epoca", "frente", [[.9, 300, -100, 810, 760, 9, .4]]), camera={"de": [540, 1150, 1.15, 0], "para": [540, 1050, 1.35, 3]},
             atores=[at(VIZ1, "frente:0", expr="triste", pose="normal", expr_em=[[.6, "chocado"]], pose_em=[[.6, "maos_rosto"]]),
                     at(VIZ2, "frente:1", expr="triste", pose="normal", expr_em=[[.8, "assustado"]])],
             vfx=[{"tipo": "chuva"}]),
 "S20": dict(cenario=TOR(ceu="tempestade", balanca=.5, raios=[[.35, 500, -150, 810, 450, 13, .6], [1.5, 1200, -150, 810, 450, 14, .4]]),
             camera={"de": [540, 1150, 1.15, -3], "para": [540, 760, 1.9, 2]},
             vfx=[{"tipo": "chuva"}, {"tipo": "tremor", "em": .35, "forca": 12, "dur": .5}, {"tipo": "linhas", "em": .4, "x": 540, "y": 700}],
             props=[obj("sino", 960, 420)], sfx=[{"em": .35, "nome": "impacto"}]),
 # ---- 4. virada: Siena aceita a vara ----
 "S21": dict(cenario=SIEN(ceu="entardecer", vara=False), camera={"de": [540, 1350, 1.15, 2], "para": [540, 1000, 1.35, -2]},
             atores=[at(INV, x=160, y=1800, escala=1.4, para=[360, 1800], andando=True, expr="convencido", dur_mov=1.2)],
             props=[obj("lampiao", 960, 420)]),
 "S22": dict(cenario=SIEN(ceu="entardecer"), camera={"de": [540, 520, 1.9, -4], "para": [540, 400, 1.55, 2]},
             vfx=[{"tipo": "brilho", "em": .25, "x": 540, "y": 50, "raio": 220}, {"tipo": "linhas", "em": .3, "x": 540, "y": 90}], sfx=[{"em": .3, "nome": "pop"}]),
 "S23": dict(cenario=SIEN(ceu="tempestade", raios=[[.42, 400, -200, 810, 70, 11, .9]]), camera={"de": [540, 950, 1.05, 3], "para": [540, 720, 1.3, -3]},
             vfx=[{"tipo": "chuva"}, {"tipo": "tremor", "em": .42, "forca": 14, "dur": .6}], sfx=[{"em": .42, "nome": "impacto"}]),
 "S24": dict(cenario=SIEN(ceu="tempestade", corrente=[0.0, 1.5]), camera={"de": [600, 380, 1.7, -3], "para": [690, 1450, 1.5, 2]},
             vfx=[{"tipo": "chuva"}]),
 "S25": dict(cenario=SIEN(ceu="tempestade", chao_brilho=.05), camera={"de": [660, 1560, 1.8, -3], "para": [640, 1580, 2.1, 2]},
             atores=[at(INV, x=470, y=1690, escala=1.1, expr="convencido", pose="cruzado", expr_em=[[.4, "sorriso_largo"]])],
             vfx=[{"tipo": "chuva"}, {"tipo": "linhas", "em": .1, "x": 700, "y": 1690}]),
 "S26": dict(cenario=chuva_rua("rua_epoca", "frente", []), camera={"de": [560, 1100, 1.2, -2], "para": [540, 1040, 1.42, 2]},
             atores=[at(PAS, "frente:0", expr="chocado", pose="maos_rosto", expr_em=[[.3, "assustado"]]), at(VIZ1, "frente:2", expr="chocado", olhar_em=[[0, "dir"], [.8, "centro"]]),
                     at(INV, "frente:1", expr="convencido", pose="cruzado", pose_em=[[.7, "comemora"]], expr_em=[[.7, "sorriso_largo"]])],
             vfx=[{"tipo": "chuva"}, {"tipo": "linhas", "em": .3, "x": 239, "y": 820}]),
 # ---- 5. explicacao ----
 "S27": dict(cenario=cen("laboratorio", "frente"), camera={"de": BUSTO(0, 1.5, rot=6), "para": BUSTO(0, 1.75, rot=8)},
             atores=[at(INV, "frente:1", expr="convencido", pose="dedo_riste", fala=True, expr_em=[[.4, "sorriso_largo"]])]),
 "S28": dict(cenario=DIAG("caminho"), camera={"de": [540, 900, 1.15, -2], "para": [540, 860, 1.32, 2]}, vfx=[{"tipo": "linhas", "em": .45, "x": 727, "y": 500}]),
 "S29": dict(cenario=DIAG("ponta"), camera={"de": [690, 620, 1.6, -3], "para": [725, 520, 2.0, 2]}),
 "S30": dict(cenario=DIAG("fio"), camera={"de": [760, 700, 1.5, 2], "para": [800, 1180, 1.38, -2]}),
 "S30B": dict(look="tempestade", cenario=TEL(ceu="tempestade", corrente=[0.0, 1.0]), camera={"de": [620, 380, 1.5, -3], "para": [880, 1350, 1.3, 2]}, vfx=[{"tipo": "chuva"}]),
 "S31": dict(cenario=DIAG("sino"), camera={"de": [560, 860, 1.2, -2], "para": [620, 1000, 1.5, 2]}),
 "S32": dict(look="tempestade", cenario=SIN_C(ceu="tempestade", balanca=.5, mao=MAO, choque=.42), camera={"de": BUSTO(0, 1.55, rot=-4), "para": BUSTO(0, 1.9, rot=-8)},
             atores=[at(SIN, x=470, y=1533, escala=1.6, expr="assustado", pose="ergue", suor=True, expr_em=[[.45, "chocado"]])],
             vfx=[{"tipo": "linhas", "em": .45, "x": 470, "y": 820}, {"tipo": "tremor", "em": .42, "forca": 14, "dur": .6}], sfx=[{"em": .42, "nome": "impacto"}]),
 # ---- 6. climax: Brescia ----
 "S33": dict(cenario=BRE(ceu="tempestade", raios=[[.8, 1400, -100, 1500, 1300, 21, .35]]), camera={"de": [540, 1350, 1.05, -2], "para": [540, 1120, 1.28, 2]},
             vfx=[{"tipo": "chuva"}], props=[obj("lampiao", 120, 420)]),
 "S34": dict(cenario={"tipo": "paiol"}, camera={"de": [380, 1080, 1.35, -3], "para": [700, 1040, 1.55, 2]},
             atores=[at(GUA, x=760, y=1560, escala=1.5, expr="convencido", pose="cintura", pose_em=[[1.3, "aponta"]], olhar_em=[[0, "esq"], [1.3, "centro"]])],
             props=[{"tipo": "placa", "texto": "PÓLVORA", "x": 560, "y": 790, "escala": .7}]),
 "S35": dict(look="tempestade", cenario=BRE(ceu="tempestade", raios=[[.28, 300, -150, 810, 802, 23, .9]]), camera={"de": [540, 900, 1.25, 3], "para": [540, 800, 1.7, -2]},
             vfx=[{"tipo": "chuva"}, {"tipo": "tremor", "em": .28, "forca": 12, "dur": .6}], sfx=[{"em": .28, "nome": "impacto"}]),
 "S36": dict(transicao="flash", cenario=BRE(ceu="fogo", explode=0.05), camera={"de": [540, 1000, 1.45, -2], "para": [540, 1060, 1.15, 3]},
             vfx=[{"tipo": "explosao", "em": .05, "x": 540, "y": 860, "tam": 720}, {"tipo": "tremor", "em": 0, "forca": 24, "dur": 1.3},
                  {"tipo": "desabamento", "em": .1, "dur": 1.4, "material": "pedra", "x": 540, "largura": 700, "chao": 1150, "pecas": 22},
                  {"tipo": "fogo", "em": .2, "x": 540, "y": 1150, "largura": 600, "altura": 420}]),
 "S37": dict(transicao="flash", cenario=BRE(ceu="fogo", explode=0.0), camera={"de": [540, 1060, 1.3, -3], "para": [540, 980, 1.05, 3]},
             vfx=[{"tipo": "explosao", "em": 0, "x": 540, "y": 950, "tam": 950}, {"tipo": "explosao", "em": .35, "x": 260, "y": 1300, "tam": 520},
                  {"tipo": "explosao", "em": .55, "x": 840, "y": 1280, "tam": 520}, {"tipo": "tremor", "em": 0, "forca": 26, "dur": 1.2},
                  {"tipo": "fogo", "em": .1, "x": 540, "y": 1300, "largura": 1000, "altura": 520}, {"tipo": "fumaca", "em": .2, "x": 540, "y": 900, "largura": 900, "escura": True}]),
}
shots = []
for k in sorted(P, key=lambda k: INI[k]):
    sh = P[k]; sh["inicio"] = INI[k]; sh["id"] = k; sh.setdefault("limitar_camera", True); shots.append(sh)
cfg = {"audio": "voz.mp3", "palavras": "palavras.json", "extras": "extras_placas_3d.py", "volume_sfx": .25, "shots": shots, "v4": True,
       # arco de luz: dia (o inventor) -> entardecer (o sino) -> tempestade (raios nas torres) -> entardecer (Siena aceita) ->
       # tempestade (raio na vara) -> interior (explicacao) -> noite (Brescia) -> fogo (explosao no climax)
       "arco": [[0, "dia"], [INI["S07"], "entardecer"], [INI["S08"], "tempestade"], [INI["S21"], "entardecer"], [INI["S23"], "tempestade"],
                [INI["S27"], "interior"], [INI["S33"], "noite"], [INI["S36"], "fogo"]]}
json.dump(cfg, open("projeto.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
durs = [round((shots[i + 1]["inicio"] if i + 1 < len(shots) else DUR) - s["inicio"], 2) for i, s in enumerate(shots)]
print("planos", len(shots), "media", round(sum(durs) / len(durs), 2), "max", max(durs), [s["id"] for s, d in zip(shots, durs) if d > 3.5 or d < .5], "dur", DUR)
