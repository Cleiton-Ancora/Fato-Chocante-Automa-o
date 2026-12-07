# Video 07/12/2026: "O pirata que queimou o proprio navio" (brulotes ingleses contra a Invencivel Armada em Calais, 1588).
# Modelo Virada V4, fundos 3D. Gera palavras.json (tempos reais da voz, alinhados ao roteiro) e projeto.json.
# [ID] marca o inicio de um plano na palavra seguinte.
import json, re, difflib, unicodedata, os

ROTEIRO = open("roteiro.txt", encoding="utf-8").read()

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
    elif j2 > j1:   # "1588" x "mil quinhentos e oitenta e oito": divide o intervalo
        st, en = tr[j1]["start"], tr[j2 - 1]["end"]; n = i2 - i1
        for k in range(n): mapa[i1 + k] = (st + (en - st) * k / n, st + (en - st) * (k + 1) / n)
pal = []
for i, w in enumerate(words):
    st, en = mapa.get(i, (pal[-1]["end"] if pal else 0, (pal[-1]["end"] if pal else 0) + .2))
    pal.append({"w": w, "start": round(st, 3), "end": round(en, 3)})
json.dump(pal, open("palavras.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
INI = {v: (0.0 if k == 0 else round(pal[k]["start"] - .04, 3)) for k, v in marks.items()}
FIM = pal[-1]["end"]
def W(palavra, plano):   # tempo (relativo ao plano) em que a palavra comeca
    i0 = [k for k, v in marks.items() if v == plano][0]
    for k in range(i0, len(words)):
        if norm(words[k]) == norm(palavra): return round(max(0, pal[k]["start"] - INI[plano]), 2)
    raise KeyError(palavra)

FD = os.environ.get("FUNDOS_DIR", "/home/claude/fato-chocante-automa-o/fundos")

# ---- elenco (mesma roupa a historia toda) ----
PIR = dict(chapeu="capitao", cor_chapeu=[40, 30, 30], roupa=[150, 40, 45], detalhe="cinto", bigode=True, seed=1)   # o pirata da rainha
MA1 = dict(chapeu="bandana", cor_chapeu=[190, 50, 40], roupa=[60, 110, 170], detalhe="botoes", seed=2)
MA2 = dict(chapeu="bone", cor_chapeu=[50, 60, 90], roupa=[228, 222, 205], detalhe="cinto", bigode=True, seed=3)
REI = dict(chapeu="coroa", roupa=[38, 36, 44], detalhe="botoes", bigode=True, seed=4)                              # rei da Espanha
ESP = dict(chapeu="capacete", cor_chapeu=[170, 170, 180], roupa=[205, 160, 50], detalhe="cinto", bigode=True, seed=5)
SO2 = dict(chapeu="capacete", cor_chapeu=[150, 150, 160], roupa=[170, 50, 45], detalhe="cinto", seed=6)
ENG = dict(chapeu="cabelo", roupa=[70, 120, 80], detalhe="gravata", bigode=True, seed=7)                         # engenheiro italiano
RAI = dict(chapeu="coroa", roupa=[235, 215, 160], detalhe="botoes", seed=8)                                       # a rainha
def at(base, anc, **kw): d = dict(base); d["ancora"] = anc; d.update(kw); return d
BUSTO = lambda i, z, **kw: dict({"ator": i, "parte": "busto", "zoom": z}, **kw)
ROSTO = lambda i, z, **kw: dict({"ator": i, "parte": "rosto", "zoom": z}, **kw)
LINHAS = lambda em, x, y, **kw: dict({"tipo": "linhas", "em": em, "x": x, "y": y}, **kw)
def cen(nome, ang, hora=None):
    c = {"tipo": "placa3d", "nome": nome, "angulo": ang}
    if hora: c["hora"] = hora
    return c
def obj(nome, x, larg, vista="frente", **kw): return dict({"tipo": "objeto3d", "nome": nome, "vista": vista, "largura": larg * .55, "x": (900 if x > 540 else 180), "y": 1640, "frente": True, "desfoque": 6}, **kw)
def frota(hora, **kw): return dict({"tipo": "frota", "nome": "navio", "angulo": "direita", "hora": hora}, **kw)
def mapa(modo, hora="noite", **kw): return dict({"tipo": "mapa", "nome": "tribunal", "angulo": "close_mesa", "hora": hora, "modo": modo}, **kw)
FOGO = lambda x, y, l, h, **kw: dict({"tipo": "fogo", "x": x, "y": y, "largura": l, "altura": h, "intensidade": 1.0}, **kw)
HZ = 1073   # horizonte do navio/direita no projeto
def brulote(x, esc, vx=0, vy=0, vesc=0, **kw): return dict({"x": x, "y": 1612, "esc": esc, "tipo": "fogo", "vx": vx, "vy": vy, "vesc": vesc}, **kw)

P = {
 # ---------- gancho: 3 planos em 3 s ----------
 "S01": dict(cenario=cen("navio", "frente", "noite"), entrada="snap", desfoque_fundo=3,
             camera={"de": BUSTO(0, 1.45, rot=-7, dx=60), "para": BUSTO(0, 1.62, rot=-4, dx=80)},
             atores=[at(PIR, "frente:0", expr="bravo", pose="ergue", fala=True, expr_em=[[.45, "sorriso_largo"]], ancora_dx=40)],
             vfx=[FOGO(760, 1330, 560, 640), {"tipo": "brilho", "em": 0, "x": 760, "y": 1100, "raio": 420, "cor": [255, 140, 60]},
                  LINHAS(.03, 318, 880), {"tipo": "tremor", "em": 0, "forca": 9, "dur": .5}],
             sfx=[{"em": 0, "nome": "impacto"}, {"em": .05, "nome": "fogo"}]),
 "S01B": dict(cenario=cen("navio", "frente", "noite"), camera={"de": [560, 1280, 1.35, 5], "para": [540, 520, 1.55, -3]},
              vfx=[FOGO(700, 1420, 420, 420), FOGO(380, 1380, 300, 320), FOGO(470, 640, 260, 300),
                   {"tipo": "brilho", "em": 0, "x": 540, "y": 700, "raio": 520, "cor": [255, 140, 60]}, {"tipo": "fumaca", "x": 540, "y": 300, "largura": 460, "escura": True}],
              sfx=[{"em": .05, "nome": "whoosh"}]),
 "S01C": dict(cenario=frota("noite", meialua={"cx": 1000, "y": 1612, "n": 11, "larg": 1000, "esc": .2},
                            navios=[brulote(80, .5, vx=330, vesc=.08)]),
              camera={"de": [300, 930, 1.6, 4], "para": [620, 930, 1.3, -2]}, vfx=[LINHAS(.2, 540, 900, estilo="velocidade")],
              sfx=[{"em": .1, "nome": "whoosh"}]),
 # ---------- deboche ----------
 "S02": dict(cenario=cen("taverna_cozinha", "frente", "noite"), desfoque_fundo=3, camera={"de": [560, 1100, 1.2, 3], "para": [600, 1020, 1.45, -2]},
             atores=[at(MA1, "frente:2", expr="neutro", expr_em=[[.35, "chocado"]], pose_em=[[.35, "maos_rosto"]], ancora_dx=120),
                     at(MA2, "frente:3", expr="neutro", espelhar=True, expr_em=[[.5, "chocado"]], pose_em=[[.5, "bracos_cima"]], ancora_dx=-150)],
             vfx=[LINHAS(.4, 620, 820)], props=[obj("barril", 120, 640, "frente")]),
 "S02B": dict(cenario=cen("taverna_cozinha", "esquerda", "noite"), desfoque_fundo=7, camera={"de": ROSTO(0, 3.4, rot=8), "para": ROSTO(0, 4.0, rot=6)},
              atores=[at(MA1, "esquerda:0", expr="chocado", pose="aponta", fala=True, suor=True, expr_em=[[.8, "assustado"]])],
              vfx=[LINHAS(.1, 586, 760, estilo="impacto")]),
 "S02C": dict(cenario=cen("taverna_cozinha", "direita", "noite"), desfoque_fundo=5, camera={"de": BUSTO(0, 1.5, rot=-4, dx=-40), "para": BUSTO(0, 1.78, rot=-7, dx=-40)},
              atores=[at(PIR, "direita:0", expr="convencido", pose="cintura", fala_em=[[W("Era", "S02C"), W("Era", "S02C") + .6]], olhar_em=[[0, "dir"], [.6, "centro"]],
                      expr_em=[[W("Era", "S02C"), "sorriso_largo"]], pose_em=[[W("Era", "S02C"), "dedo_riste"]])],
              props=[obj("garrafa", 980, 520)], sfx=[{"em": W("Era", "S02C"), "nome": "pop"}]),
 # ---------- contexto ----------
 "S04": dict(cenario=cen("palacio", "frente", "dia"), camera={"de": [540, 700, 1.3, 0], "para": [540, 1150, 1.15, 2]},
             atores=[at(REI, "frente:2", expr="convencido", pose="cintura", ancora_dx=420, escala_k=1.05),
                     at(ESP, "frente:0", expr="neutro", olhar_em=[[0, "dir"]], ancora_dx=60)],
             sfx=[{"em": .05, "nome": "whoosh"}]),
 "S05": dict(cenario=cen("palacio", "direita", "dia"), desfoque_fundo=6, camera={"de": BUSTO(0, 1.5, rot=5), "para": BUSTO(0, 1.75, rot=8)},
             atores=[at(REI, "direita:0", expr="bravo", pose="aponta", fala=True, expr_em=[[.7, "convencido"]])],
             vfx=[LINHAS(.6, 493, 760)], sfx=[{"em": .6, "nome": "pop"}]),
 "S05B": dict(cenario=cen("rua_epoca", "frente", "dia"), camera={"de": [500, 1250, 1.15, -2], "para": [600, 1050, 1.35, 2]},
              atores=[at(ESP, "frente:2", x=60, para_ancora="frente:2", andando=True, expr="convencido", dur_mov=1.6),
                      at(SO2, "frente:3", x=1100, para_ancora="frente:3", andando=True, expr="bravo", dur_mov=1.6, espelhar=True),
                      at(ESP, "frente:1", expr="bravo", pose="corre", x=1150, para_ancora="frente:1", dur_mov=2.2, espelhar=True)],
              props=[obj("barril", 120, 600, "frente")]),
 "S06": dict(cenario=frota("dia", meialua={"cx": 830, "y": 1612, "n": 9, "larg": 1250, "esc": .42}),
             camera={"de": [380, 980, 1.35, -3], "para": [700, 940, 1.2, 2]},
             atores=[at(ESP, "direita:1", expr="convencido", pose="aponta", expr_em=[[1.2, "sorriso_largo"]], ancora_dx=-260)],
             sfx=[{"em": .3, "nome": "whoosh"}]),
 "S07": dict(cenario=mapa("batalha", "dia", t0=0), camera={"de": [460, 900, 1.5, -3], "para": [560, 950, 1.3, 2]},
             vfx=[LINHAS(.2, 450, 820)], sfx=[{"em": .1, "nome": "impacto"}, {"em": .5, "nome": "impacto"}]),
 "S07B": dict(cenario=cen("tribunal", "frente", "dia"), desfoque_fundo=3, camera={"de": [600, 1100, 1.2, 2], "para": [560, 1000, 1.45, -3]},
              atores=[at(PIR, "frente:2", expr="bravo", pose="martela", rosto=[200, 120, 150], vapor=True, ancora_dx=160, pose_em=[[1.4, "mao_cabeca"]]),
                      at(MA2, "frente:3", expr="triste", espelhar=True, ancora_dx=-120, olhar_em=[[0, "esq"]])],
              vfx=[LINHAS(.3, 360, 800)], sfx=[{"em": .3, "nome": "impacto"}, {"em": .72, "nome": "impacto"}]),
 # ---------- virada ----------
 "S08": dict(cenario=mapa("ancora", "dia", t0=.3), camera={"de": [620, 1050, 1.25, 2], "para": [700, 1110, 1.6, -2]},
             sfx=[{"em": .4, "nome": "pop"}], vfx=[{"tipo": "brilho", "em": .4, "x": 740, "y": 1093, "raio": 120, "cor": [255, 230, 160]}]),
 "S09": dict(cenario=cen("fabrica", "frente", "noite"), camera={"de": [520, 1150, 1.2, -3], "para": [620, 1020, 1.45, 3]},
             atores=[at(MA1, "frente:2", expr="bravo", pose="empurra_forte", ancora_dx=100, expr_em=[[1.4, "convencido"]]),
                     at(MA2, "frente:3", expr="neutro", pose="ergue", espelhar=True, ancora_dx=-160)],
             props=[{"tipo": "barril_piche", "esc": 1.1, "x": 470, "y": 1325}, {"tipo": "barril_piche", "esc": 1.0, "x": 760, "y": 1330}, obj("barril", 980, 640, "frente")],
             vfx=[{"tipo": "brilho", "em": 0, "x": 700, "y": 900, "raio": 300, "cor": [255, 170, 80]}]),
 "S09B": dict(cenario=cen("fabrica", "direita", "noite"), desfoque_fundo=4, camera={"de": BUSTO(0, 1.4, rot=-5, dx=80), "para": BUSTO(0, 1.65, rot=-8, dx=60)},
              atores=[at(MA2, "direita:0", expr="bravo", pose="empurra_forte", suor=True, expr_em=[[.9, "sorriso_largo"]])],
              props=[{"tipo": "canhao", "esc": 1.25, "x": 830, "y": 1460}], vfx=[LINHAS(.8, 700, 1300)], sfx=[{"em": .8, "nome": "impacto"}]),
 "S09C": dict(cenario=mapa("brulotes", "noite", t0=0), camera={"de": [380, 880, 1.55, -4], "para": [560, 920, 1.3, 2]},
              sfx=[{"em": .05, "nome": "fogo"}]),
 "S10": dict(cenario=frota("noite", meialua={"cx": 1150, "y": 1612, "n": 9, "larg": 800, "esc": .24},
                           navios=[brulote(200, .55, vx=160, vesc=.04), brulote(520, .42, vx=-260, vy=0, gira=-6, t0=.8), brulote(760, .38, vx=330, gira=6, t0=.8)]),
             camera={"de": [450, 900, 1.35, 3], "para": [560, 960, 1.22, -2]},
             atores=[at(SO2, "direita:1", expr="assustado", pose="empurra_forte", suor=True, ancora_dx=200, expr_em=[[1.6, "convencido"]])],
             vfx=[LINHAS(.8, 620, 900, estilo="velocidade")], sfx=[{"em": .8, "nome": "whoosh"}]),
 "S11": dict(cenario=cen("navio", "frente", "noite"), camera={"de": [540, 1150, 1.2, 3], "para": [560, 1050, 1.42, -4]},
             atores=[at(ESP, "frente:2", x=60, para_ancora="frente:3", andando=True, pose="corre", expr="assustado", suor=True, dur_mov=1.8),
                     at(SO2, "frente:1", expr="chocado", pose="bracos_cima", espelhar=True, expr_em=[[.4, "assustado"]]),
                     at(MA1 | dict(chapeu="capacete", cor_chapeu=[150, 150, 160], roupa=[205, 160, 50]), "frente:0", expr="assustado", pose="maos_rosto", ancora_dx=40)],
             vfx=[{"tipo": "brilho", "em": 0, "x": 540, "y": 900, "raio": 500, "cor": [255, 130, 50]}, LINHAS(.4, 760, 830), {"tipo": "tremor", "em": .2, "forca": 6, "dur": 1}],
             sfx=[{"em": .3, "nome": "pop"}]),
 "S11B": dict(cenario={"tipo": "corda", "nome": "navio", "angulo": "close_chao", "hora": "noite", "corte": .55}, camera={"de": [560, 1250, 1.3, -4], "para": [520, 1200, 1.55, 3]},
              vfx=[{"tipo": "tremor", "em": .55, "forca": 10, "dur": .4}, LINHAS(.55, 570, 1250)], sfx=[{"em": .55, "nome": "impacto"}]),
 "S11C": dict(cenario=frota("noite", meialua={"cx": 820, "y": 1612, "n": 11, "larg": 900, "esc": .26, "dispersa": .05},
                            navios=[brulote(600, .5, vx=40), brulote(1050, .4, vx=-30)]),
              camera={"de": [540, 950, 1.5, -3], "para": [560, 920, 1.18, 3]}, sfx=[{"em": .05, "nome": "whoosh"}]),
 "S12": dict(cenario=cen("palacio", "esquerda", "noite"), desfoque_fundo=5, camera={"de": BUSTO(0, 1.45, rot=-5), "para": BUSTO(0, 1.7, rot=-7)},
             atores=[at(REI, "esquerda:0", expr="desconfiado", pose="segura", expr_em=[[.9, "convencido"]], olhar_em=[[0, "esq"], [.9, "centro"]])],
             props=[{"tipo": "objeto3d", "nome": "pergaminho", "vista": "frente", "largura": 210, "x": 660, "y": 1180}]),
 # ---------- explicacao ----------
 "S13": dict(cenario=cen("laboratorio", "direita", "noite"), desfoque_fundo=7, camera={"de": ROSTO(0, 3.3, rot=7), "para": ROSTO(0, 3.8, rot=9)},
             atores=[at(ENG, "direita:0", expr="convencido", olhar_em=[[0, "dir"], [.35, "centro"]])]),
 "S14": dict(cenario=cen("rua_epoca", "direita"), look="entardecer", camera={"de": [540, 1200, 1.15, -2], "para": [520, 1000, 1.38, 2]},
             atores=[at(ENG, "direita:1", x=1050, para_ancora="direita:1", andando=True, expr="convencido", dur_mov=1.4),
                     at(SO2, "direita:2", expr="neutro", olhar_em=[[0, "dir"]])]),
 "S14B": dict(cenario=cen("laboratorio", "frente", "noite"), desfoque_fundo=4, camera={"de": BUSTO(0, 1.4, rot=4, dx=60), "para": BUSTO(0, 1.62, rot=7, dx=60)},
              atores=[at(ENG, "frente:0", expr="sorriso_largo", pose="martela")],
              props=[{"tipo": "barril_piche", "esc": 1.0, "x": 470, "y": 1460}], vfx=[LINHAS(.3, 400, 1250)], sfx=[{"em": .3, "nome": "impacto"}]),
 "S14C": dict(cenario=cen("fabrica", "esquerda", "noite"), camera={"de": [600, 1150, 1.2, 3], "para": [520, 1050, 1.45, -3]},
              atores=[at(ENG, "esquerda:1", expr="convencido", pose="empurra_forte", espelhar=True, expr_em=[[1.6, "sorriso_largo"]]),
                      at(MA1, "esquerda:2", expr="assustado", pose="mao_cabeca", olhar_em=[[0, "esq"]], ancora_dx=-60)],
              props=[{"tipo": "barril_piche", "esc": .9, "x": 270, "y": 1360}, {"tipo": "barril_piche", "esc": .9, "x": 180, "y": 1380}, obj("barril", 980, 640, "frente")],
              sfx=[{"em": .8, "nome": "pop"}]),
 "S15": dict(cenario=cen("rua_epoca", "frente", "noite"), look="fogo", camera={"de": [540, 950, 1.15, 0], "para": [540, 1000, 1.35, 4]},
             vfx=[{"tipo": "explosao", "em": .1, "x": 540, "y": 1000, "tam": 760}, {"tipo": "tremor", "em": .1, "forca": 22, "dur": 1.0},
                  {"tipo": "fumaca", "x": 540, "y": 900, "largura": 600, "escura": True}], transicao="flash",
             sfx=[{"em": .1, "nome": "impacto"}, {"em": .2, "nome": "rumble"}]),
 "S15B": dict(cenario=cen("rua_epoca", "esquerda", "noite"), look="fogo", camera={"de": [560, 1150, 1.25, 3], "para": [520, 1050, 1.45, -3]},
              atores=[at(SO2, "esquerda:1", x=900, para_ancora="esquerda:2", andando=True, pose="corre", expr="assustado", suor=True, dur_mov=1.6),
                      at(ESP, "esquerda:0", expr="chocado", pose="bracos_cima", ancora_dx=60, expr_em=[[.5, "assustado"]])],
              vfx=[FOGO(560, 760, 760, 400), {"tipo": "fumaca", "x": 540, "y": 520, "largura": 520, "escura": True}, {"tipo": "tremor", "em": 0, "forca": 8, "dur": 1.5}],
              sfx=[{"em": 0, "nome": "fogo"}]),
 "S15C": dict(cenario=cen("rua_epoca", "direita", "noite"), look="fogo", desfoque_fundo=3, camera={"de": [560, 1300, 1.2, -3], "para": [540, 700, 1.4, 3]},
              vfx=[FOGO(280, 1100, 520, 700), FOGO(800, 1060, 560, 760), FOGO(540, 950, 420, 560), {"tipo": "brilho", "em": .3, "x": 540, "y": 700, "raio": 560, "cor": [255, 110, 40]},
                   {"tipo": "explosao", "em": 1.2, "x": 540, "y": 640, "tam": 360}],
              sfx=[{"em": 1.2, "nome": "impacto"}]),
 "S16": dict(cenario=cen("palacio", "frente", "dia"), look="dia", camera={"de": [560, 1100, 1.2, -2], "para": [600, 1000, 1.45, 2]},
             atores=[at(RAI, "frente:3", expr="convencido", pose="cintura", espelhar=True, ancora_dx=-160, expr_em=[[1.5, "sorriso_largo"]]),
                     at(ENG, "frente:2", expr="sorriso_largo", pose="acena", ancora_dx=200, olhar_em=[[0, "dir"]])],
             props=[obj("bau", 120, 620, "tres_quartos")], vfx=[{"tipo": "brilho", "em": 1.4, "x": 760, "y": 760, "raio": 220, "cor": [255, 230, 150]}]),
 # ---------- climax ----------
 "S17": dict(cenario=mapa("bagunca", "noite", t0=.1), camera={"de": [620, 950, 1.55, 3], "para": [600, 930, 1.25, -3]},
             vfx=[{"tipo": "tremor", "em": .1, "forca": 7, "dur": .6}], sfx=[{"em": .1, "nome": "whoosh"}]),
 "S17B": dict(cenario=mapa("ataque", "noite", t0=0), camera={"de": [560, 900, 1.25, -2], "para": [640, 980, 1.5, 3]},
              vfx=[LINHAS(.2, 620, 950)], sfx=[{"em": .1, "nome": "impacto"}, {"em": .6, "nome": "impacto"}]),
 "S18": dict(cenario=cen("palacio", "esquerda", "noite"), look="tempestade", desfoque_fundo=6, camera={"de": ROSTO(0, 3.3, rot=-8), "para": ROSTO(0, 3.9, rot=-6)},
             atores=[at(REI, "esquerda:0", expr="desconfiado", expr_em=[[.6, "assustado"]], olhar_em=[[0, "esq"], [.6, "centro"]], suor=True)],
             vfx=[LINHAS(.6, 586, 760, estilo="impacto")]),
 "S19": dict(cenario=mapa("deriva", "noite", t0=0), camera={"de": [540, 900, 1.25, 3], "para": [420, 760, 1.55, -4]},
             vfx=[{"tipo": "tremor", "em": 0, "forca": 6, "dur": 1.4}], sfx=[{"em": .1, "nome": "whoosh"}]),
 "S19B": dict(cenario=cen("navio", "frente", "noite"), look="tempestade", camera={"de": [540, 1100, 1.2, -6], "para": [560, 1000, 1.38, 7]},
              atores=[at(ESP, "frente:2", expr="assustado", pose="bracos_cima", suor=True, ancora_dx=80),
                      at(SO2, "frente:3", expr="chocado", pose="maos_rosto", espelhar=True, ancora_dx=-60)],
              vfx=[{"tipo": "chuva"}, {"tipo": "onda", "em": 1.45, "dur": .9, "de": "esquerda"}, {"tipo": "tremor", "em": 0, "forca": 12, "dur": 2.5}],
              sfx=[{"em": .2, "nome": "rumble"}]),
 "S20": dict(cenario=frota("noite", pedras=0, escuro=.95, navios=[{"x": 600, "y": 1612, "esc": .62, "tipo": "esp", "vx": 380, "gira": 16}, {"x": 1250, "y": 1612, "esc": .4, "tipo": "esp", "vx": 180, "gira": 10, "esp": True}]),
             look="tempestade", transicao="flash", camera={"de": [560, 950, 1.3, -6], "para": [640, 980, 1.45, 5]},
             vfx=[{"tipo": "desabamento", "em": None, "dur": 1.0, "material": "madeira"}, {"tipo": "explosao", "em": None, "x": 760, "y": 1000, "tam": 600},
                  {"tipo": "tremor", "em": 0, "forca": 18, "dur": 9}],
             sfx=[{"em": 0, "nome": "onda"}]),
}
shots = []
for k in sorted(P, key=lambda k: INI[k]):
    sh = P[k]; sh["inicio"] = INI[k]; sh["id"] = k; sh.setdefault("limitar_camera", True)
    if sh["cenario"]["tipo"] == "mapa": sh.setdefault("desfoque_fundo", 3)
    shots.append(sh)
tc = round(max(.15, pal[-1]["start"] - INI["S20"] - .05), 2)
P["S20"]["vfx"][0]["em"] = tc; P["S20"]["vfx"][1]["em"] = tc
cfg = {"audio": "voz.mp3", "palavras": "palavras.json", "extras": "extras_placas_3d.py", "volume_sfx": .25, "shots": shots, "v4": True,
       # arco: noite do brulote (gancho) -> palacio/mar de dia -> entardecer em Calais -> meia-noite dos brulotes -> fogo de Antuerpia -> dia (rainha) -> noite -> tempestade
       "arco": [[0, "noite"], [INI["S04"], "dia"], [INI["S08"], "entardecer"], [INI["S09"], "noite"], [INI["S14"], "entardecer"], [INI["S15"], "fogo"],
                [INI["S16"], "dia"], [INI["S17"], "noite"], [INI["S18"], "tempestade"]]}
json.dump(cfg, open("projeto.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
durs = [round((shots[i + 1]["inicio"] if i + 1 < len(shots) else FIM) - s["inicio"], 2) for i, s in enumerate(shots)]
print("planos", len(shots), "media", round(sum(durs) / len(durs), 2), "max", max(durs), [s["id"] for s, d in zip(shots, durs) if d > 3.5])
print(" ".join(f"{s['id']}:{d}" for s, d in zip(shots, durs)))
lug = {}
for s, d in zip(shots, durs):
    n = s["cenario"].get("nome", s["cenario"]["tipo"]); lug[n] = lug.get(n, 0) + d
print("lugares %:", {k: round(100 * v / FIM, 1) for k, v in sorted(lug.items(), key=lambda x: -x[1])})
