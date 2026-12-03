# Video diario 03/12/2026: "O principe que afogou o proprio pais" (Modelo Virada V4, cerco de Leiden 1574).
# Gera palavras.json (tempos reais da voz em voz_palavras.json, alinhados ao roteiro) e projeto.json.
# Cada [ID] no roteiro marca o inicio de um plano na palavra seguinte.
import json, re, difflib, unicodedata

ROTEIRO = """
[S01] O príncipe [S01B] arrebentou os diques [S01C] e alagou o próprio país.
[S02] Os fazendeiros surtaram. [S03] "Tá maluco? [S04] O mar vai engolir nossas fazendas!"
[S05] Afogar a própria terra [S05B] pra salvar uma cidade?
[S06] Só que a cidade de Leiden [S07] estava cercada por um exército espanhol.
[S08] Lá dentro, a comida tinha acabado. [S09] Milhares morriam de fome e de peste.
[S10] E os espanhóis, [S11] tranquilos nos fortes em volta, [S12] só esperavam. [S13] "Daqui a pouco eles se rendem."
[S14] O plano do príncipe era alagar o campo [S15] e mandar mais de duzentos barcos [S16] navegando por cima das plantações.
[S17] Mas a água subiu pouco. [S18] Os barcos encalharam no meio do pasto. [S19] "Cadê o mar?"
[S20] Semanas parados, no meio do nada. [S21] Os espanhóis riam lá de cima do forte.
[S22] Até que veio uma tempestade. [S23] O vento empurrou o mar [S24] pelos diques quebrados. [S25] A água subiu de uma vez, [S26] e a frota inteira voltou a navegar.
[S27] Sabe por quê? [S28] Os barcos tinham fundo chato: [S29] flutuavam em pouca água.
[S30] Já um exército a pé, [S31] com canhão e cavalo, [S32] não luta dentro de um lago.
[S33] Então, numa noite, [S34] um pedaço da muralha de Leiden [S35] desabou no escuro.
[S36] Os espanhóis acharam que era [S36B] mais um dique estourando... [S37] e fugiram correndo da água.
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
    elif j2 > j1:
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
PRI = dict(chapeu="coroa", roupa=[232, 118, 30], detalhe="botoes", seed=1)                                    # o principe (laranja)
FAZ1 = dict(chapeu="bone", cor_chapeu=[60, 110, 60], roupa=[70, 110, 160], detalhe="cinto", bigode=True, seed=2)  # fazendeiro 1
FAZ2 = dict(chapeu="cabelo", cor_chapeu=[150, 100, 50], roupa=[150, 95, 60], detalhe="avental", seed=3)          # fazendeiro 2
NOB = dict(chapeu="cartola", cor_chapeu=[35, 35, 40], roupa=[60, 50, 110], detalhe="gravata", seed=4)            # nobre da corte
ESP1 = dict(chapeu="capacete", roupa=[170, 35, 45], detalhe="cinto", bigode=True, seed=5)                        # oficial espanhol
ESP2 = dict(chapeu="capacete", roupa=[140, 45, 55], detalhe="botoes", seed=6)                                    # soldado espanhol
CAP = dict(chapeu="capitao", roupa=[40, 70, 140], detalhe="botoes", bigode=True, seed=7)                          # capitao da frota
MOR = dict(chapeu="coco", cor_chapeu=[90, 70, 55], roupa=[115, 108, 98], detalhe="botoes", seed=8)               # morador de Leiden
MOR2 = dict(chapeu="cabelo", cor_chapeu=[60, 45, 35], roupa=[95, 120, 110], detalhe="avental", seed=9)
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
def obj(nome, x, larg, vista="frente", **kw):
    return dict({"tipo": "objeto3d", "nome": nome, "vista": vista, "largura": larg * .55, "x": 900 if x > 540 else 180, "y": 1640,
                 "frente": True, "desfoque": 6}, **kw)
DIQ = lambda **kw: dict({"tipo": "dique"}, **kw)
CAM = lambda **kw: dict({"tipo": "campo"}, **kw)
FOR = lambda **kw: dict({"tipo": "forte"}, **kw)
MUR = lambda **kw: dict({"tipo": "muralha"}, **kw)
DIAG = lambda modo, **kw: dict({"tipo": "diagrama", "modo": modo}, **kw)
RAIO = lambda nome, ang, raios: {"tipo": "para_raios.placa_raio", "nome": nome, "angulo": ang, "hora": "noite", "raios": raios}
FROTA = [[260, 2050, 1.1], [900, 1850, .8], [1350, 2350, 1.3], [620, 1650, .55]]
FROTA_ENC = [[330, 2150, 1.15], [1200, 2000, .95], [760, 1720, .6]]
TOPO_FORTE = 1213   # y (projeto) do topo do forte no cenario "forte"

P = {
 # ---- 1. gancho-acao ----
 "S01": dict(cenario=DIQ(ceu="dia", rachado=True), entrada="snap", camera={"de": BUSTO(0, 1.9, rot=-6), "para": BUSTO(0, 2.25, rot=-2)},
             atores=[at(PRI, x=400, y=975, escala=1.45, expr="convencido", pose="martela", expr_em=[[.35, "sorriso_largo"]])],
             vfx=[{"tipo": "linhas", "em": .05, "x": 470, "y": 560}], sfx=[{"em": 0, "nome": "impacto"}, {"em": .35, "nome": "pop"}]),
 "S01B": dict(cenario=DIQ(ceu="dia", jorro=0.0), camera={"de": [540, 980, 2.1, 4], "para": [540, 1260, 1.35, -2]},
              vfx=[{"tipo": "linhas", "em": .15, "x": 540, "y": 1050, "estilo": "velocidade"}, {"tipo": "tremor", "em": .05, "forca": 9, "dur": .5}],
              sfx=[{"em": .05, "nome": "onda"}]),
 "S01C": dict(cenario=DIQ(ceu="dia", jorro=-1.0, inunda=[0.0, 1.4, .05, .75]), camera={"de": [560, 1250, 1.1, -3], "para": [540, 1480, 1.3, 2]},
              atores=[at(PRI, x=300, y=975, escala=.75, expr="convencido", pose="comemora", expr_em=[[.4, "sorriso_largo"]])]),
 # ---- 2. deboche ----
 "S02": dict(cenario=cen("taverna_cozinha", "frente"), camera={"de": [560, 1060, 1.25, -3], "para": [540, 1000, 1.5, 2]},
             atores=[at(FAZ2, "frente:0", expr="chocado", pose="maos_rosto", expr_em=[[.5, "assustado"]]),
                     at(FAZ1, "frente:3", expr="bravo", pose="aponta", vapor=True, rosto=[200, 120, 160], pose_em=[[.6, "dedo_riste"]])],
             vfx=[{"tipo": "linhas", "em": .45, "x": 260, "y": 820}]),
 "S03": dict(cenario=cen("taverna_cozinha", "esquerda"), camera={"de": ROSTO(0, 3.3, rot=8), "para": ROSTO(0, 3.8, rot=6)},
             atores=[at(FAZ1, "esquerda:0", expr="bravo", fala=True, vapor=True, rosto=[200, 120, 160], expr_em=[[.45, "assustado"]])],
             vfx=[{"tipo": "linhas", "em": .2, "x": 586, "y": 900}]),
 "S04": dict(cenario=DIQ(ceu="dia", jorro=-1.0, inunda=[0.0, 2.0, .1, .45]), camera={"de": BUSTO(0, 1.45, rot=-4), "para": BUSTO(0, 1.75, rot=-1)},
             atores=[at(FAZ2, x=330, y=1850, escala=1.35, expr="assustado", pose="aponta", fala=True, suor=True, expr_em=[[1.0, "chocado"]], pose_em=[[1.0, "maos_rosto"]]),
                     at(FAZ1, x=800, y=1880, escala=1.4, expr="bravo", pose="dedo_riste", olhar_em=[[0, "esq"], [1.0, "centro"]])], props=[obj("barril", 960, 620)]),
 "S05": dict(cenario=cen("palacio", "frente"), camera={"de": [540, 1080, 1.25, 3], "para": [560, 1020, 1.5, -2]},
             atores=[at(NOB, "frente:0", expr="rindo", pose="cintura", pose_em=[[.6, "aponta"]], expr_em=[[.5, "sorriso_largo"]]),
                     at(PRI, "frente:3", expr="convencido", pose="cruzado", olhar_em=[[0, "esq"], [.9, "centro"]])],
             vfx=[{"tipo": "linhas", "em": .5, "x": 250, "y": 830}]),
 "S05B": dict(cenario=cen("palacio", "direita"), camera={"de": ROSTO(0, 3.0, rot=-8), "para": ROSTO(0, 3.5, rot=-6)},
              atores=[at(PRI, "direita:0", expr="desconfiado", olhar_em=[[0, "dir"], [.6, "centro"]], expr_em=[[.7, "convencido"]])]),
 # ---- 3. contexto: Leiden cercada ----
 "S06": dict(cenario=MUR(ceu="entardecer"), camera={"de": [540, 700, 1.25, -2], "para": [540, 1150, 1.15, 2]},
             vfx=[{"tipo": "brilho", "em": .2, "x": 205, "y": 790, "raio": 160}], props=[obj("barril", 960, 620)]),
 "S07": dict(cenario=FOR(ceu="entardecer"), camera={"de": [540, 1000, 1.05, 2], "para": [520, 950, 1.3, -2]},
             atores=[at(ESP1, x=330, y=TOPO_FORTE, escala=1.25, expr="convencido", pose="cintura", pose_em=[[.9, "aponta"]]),
                     at(ESP2, x=760, y=TOPO_FORTE, escala=1.15, expr="convencido", pose="cruzado", olhar_em=[[0, "esq"]])],
             vfx=[{"tipo": "linhas", "em": .9, "x": 330, "y": 830}], props=[obj("caixote", 960, 560)]),
 "S08": dict(cenario=cen("taverna_cozinha", "direita", "noite"), camera={"de": BUSTO(0, 1.5, rot=4), "para": BUSTO(0, 1.75, rot=7)},
             atores=[at(MOR, "direita:0", expr="triste", pose="mao_cabeca", olhar_em=[[0, "esq"], [1.0, "centro"]], expr_em=[[1.0, "assustado"]]),
                     at(MOR2, "direita:1", expr="triste", pose="segura")],
             props=[obj("balde", 960, 420)]),
 "S09": dict(cenario=cen("rua_epoca", "frente", "noite"), camera={"de": [420, 1150, 1.2, -2], "para": [440, 1060, 1.4, 2]},
             atores=[at(MOR2, "frente:0", expr="triste", pose="maos_rosto", expr_em=[[.8, "chocado"]]), at(MOR, "frente:2", expr="triste", pose="mao_cabeca")],
             vfx=[{"tipo": "linhas", "em": .8, "x": 239, "y": 820}], props=[obj("lampiao", 120, 420)]),
 "S10": dict(cenario=FOR(ceu="entardecer"), camera={"de": BUSTO(0, 1.7, rot=-5), "para": BUSTO(0, 2.0, rot=-2)},
             atores=[at(ESP1, x=420, y=TOPO_FORTE, escala=1.25, expr="convencido", pose="cruzado", expr_em=[[.4, "sorriso_largo"]])]),
 "S11": dict(cenario=CAM(ceu="entardecer", agua=.1), camera={"de": [300, 1000, 1.4, -3], "para": [700, 1080, 1.2, 2]},
             props=[obj("caixote", 960, 560)]),
 "S12": dict(cenario=FOR(ceu="entardecer"), camera={"de": [560, 1050, 1.3, 3], "para": [560, 950, 1.55, -2]},
             atores=[at(ESP2, x=380, y=TOPO_FORTE, escala=1.2, expr="sorriso_largo", pose="cruzado", gira_em=[[0, 0], [.5, 10]]),
                     at(ESP1, x=720, y=TOPO_FORTE, escala=1.25, expr="convencido", pose="cintura", olhar_em=[[0, "esq"]])], props=[obj("barril", 120, 620)]),
 "S13": dict(cenario=FOR(ceu="entardecer"), camera={"de": ROSTO(0, 3.4, rot=8), "para": ROSTO(0, 3.9, rot=10)},
             atores=[at(ESP1, x=540, y=TOPO_FORTE, escala=1.25, expr="rindo", fala=True, pose="cintura", expr_em=[[.9, "sorriso_largo"]])],
             vfx=[{"tipo": "linhas", "em": .3, "x": 540, "y": 840}]),
 # ---- aposta: o plano do principe ----
 "S14": dict(cenario=cen("palacio", "esquerda"), camera={"de": BUSTO(0, 1.5, rot=5), "para": BUSTO(0, 1.8, rot=8)},
             atores=[at(PRI, "esquerda:0", expr="convencido", pose="explica", fala=True, pose_em=[[1.1, "aponta"]], expr_em=[[1.1, "sorriso_largo"]])]),
 "S15": dict(cenario=cen("navio", "frente"), camera={"de": [540, 1150, 1.15, -2], "para": [540, 1000, 1.4, 2]},
             atores=[at(CAP, "frente:1", expr="feliz", pose="acena", pose_em=[[.8, "comemora"]]), at(FAZ1, "frente:2", expr="sorriso_largo", pose="bracos_cima")],
             vfx=[{"tipo": "linhas", "em": .8, "x": 810, "y": 820}]),
 "S16": dict(cenario=CAM(ceu="dia", sobe=[0, 0, .82, .82], barcos=FROTA, navega=120), camera={"de": [380, 1150, 1.2, -2], "para": [720, 1250, 1.35, 2]}),
 # ---- deu errado ----
 "S17": dict(cenario=CAM(ceu="dia", sobe=[0, 1.2, .3, .18], barcos=FROTA_ENC, encalhado=True), camera={"de": [540, 1350, 1.15, 2], "para": [540, 1250, 1.38, -2]},
             props=[obj("barril", 120, 620)]),
 "S18": dict(cenario=CAM(ceu="dia", agua=.25, barcos=FROTA_ENC, encalhado=True), camera={"de": [260, 1350, 1.8, -4], "para": [320, 1420, 2.1, 2]},
             atores=[at(CAP, x=200, y=1350, escala=.75, expr="chocado", pose="empurra_forte", expr_em=[[.8, "bravo"]])],
             vfx=[{"tipo": "linhas", "em": .9, "x": 200, "y": 1130}]),
 "S19": dict(cenario=CAM(ceu="dia", agua=.25, barcos=FROTA_ENC, encalhado=True), camera={"de": ROSTO(0, 3.1, rot=-8), "para": ROSTO(0, 3.6, rot=-10)},
             atores=[at(CAP, x=430, y=1780, escala=1.4, expr="bravo", fala=True, pose="bracos_cima", vapor=True, rosto=[200, 120, 160])],
             vfx=[{"tipo": "linhas", "em": .15, "x": 430, "y": 1240}]),
 "S20": dict(transicao="dissolve", cenario=CAM(ceu="entardecer", agua=.25, barcos=FROTA_ENC, encalhado=True), camera={"de": [540, 1300, 1.25, 2], "para": [540, 1200, 1.5, -2]},
             atores=[at(CAP, x=700, y=1700, escala=1.1, expr="triste", pose="mao_cabeca", expr_em=[[1.4, "dormindo"]]), at(FAZ1, x=330, y=1750, escala=1.15, expr="triste", pose="cruzado", olhar_em=[[0, "dir"], [1.2, "esq"]])],
             props=[obj("caixote", 960, 560)]),
 "S21": dict(cenario=FOR(ceu="entardecer"), camera={"de": [560, 1000, 1.3, -3], "para": [540, 940, 1.55, 3]},
             atores=[at(ESP1, x=330, y=TOPO_FORTE, escala=1.25, expr="rindo", pose="aponta", expr_em=[[.8, "sorriso_largo"]]),
                     at(ESP2, x=740, y=TOPO_FORTE, escala=1.15, expr="rindo", pose="cintura", pose_em=[[.9, "comemora"]])],
             vfx=[{"tipo": "linhas", "em": .5, "x": 330, "y": 830}], props=[obj("caixote", 960, 560)]),
 # ---- 4. virada: a tempestade ----
 "S22": dict(look="tempestade", cenario=RAIO("navio", "frente", [[.3, 300, -100, 600, 1300, 5, .5], [1.1, 1300, -100, 1100, 1200, 8, .4]]),
             camera={"de": [540, 1100, 1.1, 3], "para": [560, 1000, 1.35, -3]},
             atores=[at(CAP, "frente:1", expr="chocado", pose="normal", pose_em=[[.4, "bracos_cima"]], expr_em=[[.35, "sorriso_largo"]])],
             vfx=[{"tipo": "chuva"}, {"tipo": "tremor", "em": .3, "forca": 9, "dur": .4}], sfx=[{"em": .3, "nome": "rumble"}]),
 "S23": dict(cenario=DIQ(ceu="tempestade", jorro=-1.0), camera={"de": [300, 700, 1.4, -4], "para": [600, 950, 1.6, 3]},
             vfx=[{"tipo": "chuva"}, {"tipo": "linhas", "em": .2, "x": 540, "y": 900, "estilo": "velocidade"}], sfx=[{"em": .1, "nome": "onda"}]),
 "S24": dict(cenario=DIQ(ceu="tempestade", jorro=-1.0, inunda=[0, 1.2, .2, .7]), camera={"de": [540, 950, 1.8, 3], "para": [540, 1350, 1.3, -2]},
             vfx=[{"tipo": "chuva"}, {"tipo": "tremor", "em": .1, "forca": 10, "dur": .5}], props=[obj("lampiao", 960, 420)]),
 "S25": dict(cenario=CAM(ceu="tempestade", sobe=[0, 1.0, .3, .82], barcos=FROTA), camera={"de": [540, 1500, 1.4, -2], "para": [540, 1150, 1.15, 2]},
             vfx=[{"tipo": "chuva"}, {"tipo": "linhas", "em": .5, "x": 540, "y": 1300, "estilo": "velocidade"}], sfx=[{"em": 0, "nome": "onda"}]),
 "S26": dict(cenario=CAM(ceu="tempestade", sobe=[0, 0, .82, .82], barcos=FROTA, navega=220), camera={"de": [300, 1250, 1.45, -3], "para": [800, 1200, 1.25, 3]},
             atores=[at(CAP, x=420, y=1330, escala=.65, expr="sorriso_largo", pose="comemora")],
             vfx=[{"tipo": "chuva"}, {"tipo": "linhas", "em": .3, "x": 420, "y": 1150}]),
 # ---- 5. explicacao ----
 "S27": dict(cenario=cen("palacio", "frente"), camera={"de": BUSTO(0, 1.5, rot=6), "para": BUSTO(0, 1.75, rot=8)},
             atores=[at(PRI, "frente:1", expr="convencido", pose="dedo_riste", fala=True, expr_em=[[.4, "sorriso_largo"]])]),
 "S28": dict(cenario=DIAG("barco", sobe=[.2, 1.2]), camera={"de": [540, 950, 1.15, -2], "para": [540, 900, 1.35, 2]}, vfx=[{"tipo": "linhas", "em": .6, "x": 540, "y": 470}]),
 "S29": dict(cenario=CAM(ceu="dia", sobe=[0, 0, .82, .82], barcos=FROTA, navega=150), camera={"de": [250, 1300, 2.0, -3], "para": [330, 1330, 1.7, 2]}),
 "S30": dict(cenario=FOR(ceu="dia", agua=.6), camera={"de": [540, 950, 1.3, -2], "para": [540, 1100, 1.5, 3]},
             atores=[at(ESP1, x=360, y=TOPO_FORTE, escala=1.25, expr="assustado", pose="maos_rosto", suor=True, expr_em=[[.6, "chocado"]]),
                     at(ESP2, x=740, y=TOPO_FORTE, escala=1.15, expr="assustado", pose="bracos_cima", olhar_em=[[0, "dir"], [.6, "esq"]])],
             vfx=[{"tipo": "linhas", "em": .6, "x": 360, "y": 840}], props=[obj("barril", 960, 620)]),
 "S31": dict(cenario=DIAG("exercito", sobe=[.1, 1.0]), camera={"de": [600, 1100, 1.4, 2], "para": [540, 1000, 1.2, -2]}),
 "S32": dict(cenario=FOR(ceu="dia", agua=.6), camera={"de": BUSTO(0, 1.6, rot=-6), "para": BUSTO(0, 1.9, rot=-9)},
             atores=[at(ESP1, x=480, y=TOPO_FORTE, escala=1.25, expr="assustado", pose="empurra_forte", suor=True, expr_em=[[.7, "chocado"]])],
             vfx=[{"tipo": "linhas", "em": .7, "x": 480, "y": 840}, {"tipo": "tremor", "em": .7, "forca": 8, "dur": .3}]),
 # ---- 6. climax: a muralha cai, os espanhois fogem ----
 "S33": dict(transicao="dissolve", cenario=MUR(ceu="noite"), camera={"de": [540, 650, 1.2, 2], "para": [540, 1150, 1.1, -2]},
             props=[obj("lampiao", 120, 420)]),
 "S34": dict(cenario=MUR(ceu="noite"), camera={"de": [555, 1250, 1.3, -3], "para": [555, 1050, 1.7, 2]}, props=[obj("barril", 120, 620)]),
 "S35": dict(cenario=MUR(ceu="noite", desaba=.12), camera={"de": [555, 1050, 1.5, 3], "para": [555, 1100, 1.25, -3]},
             vfx=[{"tipo": "desabamento", "em": .12, "dur": 1.2, "material": "tijolo", "x": 555, "largura": 300, "chao": 1200, "pecas": 18},
                  {"tipo": "tremor", "em": .12, "forca": 16, "dur": .8}, {"tipo": "poeira"}], sfx=[{"em": .12, "nome": "desabamento"}]),
 "S36": dict(cenario=MUR(ceu="noite", desaba=-5), camera={"de": ROSTO(0, 2.9, rot=8), "para": ROSTO(0, 3.4, rot=10)},
             atores=[at(ESP1, x=700, y=1760, escala=1.35, expr="chocado", suor=True, olhar_em=[[0, "esq"], [.7, "centro"]], expr_em=[[.6, "assustado"]])],
             vfx=[{"tipo": "linhas", "em": .5, "x": 700, "y": 1240}]),
 "S36B": dict(look="noite", cenario=DIQ(ceu="noite", jorro=0.0), camera={"de": [540, 1000, 1.9, -4], "para": [540, 1250, 1.4, 3]},
              vfx=[{"tipo": "tremor", "em": .05, "forca": 12, "dur": .6}, {"tipo": "linhas", "em": .1, "x": 540, "y": 1050, "estilo": "velocidade"}], sfx=[{"em": 0, "nome": "onda"}]),
 "S37": dict(transicao="flash", cenario=MUR(ceu="noite", desaba=-5), camera={"de": [540, 1350, 1.25, -2], "para": [600, 1400, 1.4, 4]},
             atores=[at(ESP1, x=380, y=1720, escala=1.25, pose="corre", para=[1050, 1720], expr="assustado", suor=True, dur_mov=1.6),
                     at(ESP2, x=150, y=1800, escala=1.35, pose="corre", para=[900, 1800], expr="assustado", suor=True, dur_mov=1.6)],
             vfx=[{"tipo": "onda", "em": .45, "dur": 1.3, "de": "esquerda"}, {"tipo": "tremor", "em": 0, "forca": 18, "dur": 1.8},
                  {"tipo": "linhas", "em": .1, "x": 380, "y": 1300, "estilo": "velocidade"}], sfx=[{"em": 0, "nome": "impacto"}]),
}
shots = []
for k in sorted(P, key=lambda k: INI[k]):
    sh = P[k]; sh["inicio"] = INI[k]; sh["id"] = k; sh.setdefault("limitar_camera", True); shots.append(sh)
cfg = {"audio": "voz.mp3", "palavras": "palavras.json", "extras": "extras_placas_3d.py", "volume_sfx": .25, "shots": shots, "v4": True,
       # arco de luz: dia (o dique estoura) -> entardecer (Leiden cercada) -> interior (fome) -> noite (rua) -> entardecer (espanhois) ->
       # interior (o plano) -> dia (a frota) -> entardecer (semanas parados) -> tempestade (a virada) -> interior (explicacao) -> dia -> noite (climax)
       "arco": [[0, "dia"], [INI["S06"], "entardecer"], [INI["S08"], "interior"], [INI["S09"], "noite"], [INI["S10"], "entardecer"],
                [INI["S14"], "interior"], [INI["S15"], "dia"], [INI["S20"], "entardecer"], [INI["S22"], "tempestade"], [INI["S27"], "interior"],
                [INI["S29"], "dia"], [INI["S33"], "noite"]]}
json.dump(cfg, open("projeto.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
durs = [round((shots[i + 1]["inicio"] if i + 1 < len(shots) else DUR) - s["inicio"], 2) for i, s in enumerate(shots)]
print("planos", len(shots), "media", round(sum(durs) / len(durs), 2), "max", max(durs), [(s["id"], d) for s, d in zip(shots, durs) if d > 3.5 or d < .5], "dur", DUR)
