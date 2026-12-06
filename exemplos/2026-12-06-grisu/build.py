# Video 06/12/2026: "O mineiro que explodia o gas de proposito" (o 'fireman' das minas de carvao queimando o grisu).
# Modelo Virada V4, fundos 3D. Gera palavras.json (tempos reais da voz, alinhados ao roteiro) e projeto.json.
# [ID] marca o inicio de um plano na palavra seguinte.
import json, re, difflib, unicodedata, os

ROTEIRO = """
[S01] O mineiro rastejou [S01B] pra dentro da mina [S01C] com uma vela na ponta de uma vara. [S02] Pra explodir o gás. [S03] De propósito.
[S04] O novato gritou: [S04B] "Ele vai mandar a mina pelos ares!"
[S05] Os veteranos riram: [S05B] "Todo dia ele faz isso."
[S06] Inglaterra, antes da lâmpada de segurança. [S07] Mineiro trabalhava com vela acesa. [S08] E a mina soltava um gás invisível, [S08B] o grisu. [S09] Uma faísca, e tudo explodia.
[S10] Em 1812, uma explosão [S10B] matou 92 homens e meninos.
[S11] Por isso ele se cobria com um saco encharcado. [S12] Deitava de barriga no chão. [S12B] E empurrava a vela na frente. [S13] Em alguns lugares, era trabalho de condenado. [S13B] Quem sobrevivia ganhava o perdão.
[S14] Só que naquela manhã, [S15] a mina passou a noite juntando gás. [S16] O capataz segurou o braço dele: [S16B] "Hoje não. Tem gás demais."
[S17] Sabe por que funcionava? [S18] O grisu é mais leve que o ar. [S19] Sobe e gruda no teto. [S20] De dia, o vai e vem dos mineiros mexe o ar. [S21] De noite, o gás se acumula. [S22] Pouco gás vira uma chaminha. [S23] Muito gás vira uma bomba.
[S24] A vela encostou no teto. [S25] E o teto inteiro virou um rio de fogo, [S26] rasgando por cima das costas dele.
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
    elif j2 > j1:   # "1812" x "mil oitocentos e doze": divide o intervalo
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

# ---- calibracao dos fundos (para o mineiro deitado e a vara) ----
FD = os.environ.get("FUNDOS_DIR", "/home/claude/fato-chocante-automa-o/fundos")
CAL = {n: json.load(open(f"{FD}/{n}/calibracao.json")) for n in ("mina",)}
def ponto(nome, anc):
    ang, i = anc.split(":"); c = CAL[nome][ang][int(i)]
    return c["pe"][0] / 1.5, c["pe"][1] / 1.5, ((c["pe"][1] - c["topo"][1]) / 1.5) / 359

# ---- elenco (mesma roupa a historia toda) ----
MIN = dict(chapeu="bone", cor_chapeu=[62, 56, 50], roupa=[128, 98, 58], detalhe="cinto", seed=1)   # roupa de estopa
NOV = dict(chapeu="cabelo", roupa=[60, 112, 168], detalhe="botoes", seed=2)
VE1 = dict(chapeu="bone", cor_chapeu=[92, 62, 40], roupa=[96, 96, 110], detalhe="cinto", bigode=True, seed=3)
VE2 = dict(chapeu="bandana", cor_chapeu=[172, 45, 40], roupa=[142, 76, 46], detalhe="cinto", seed=4)
CAP = dict(chapeu="coco", cor_chapeu=[35, 30, 28], roupa=[52, 88, 64], detalhe="gravata", bigode=True, seed=5)
JUI = dict(chapeu="cartola", cor_chapeu=[25, 25, 30], roupa=[34, 34, 42], detalhe="gravata", seed=6)
CON = dict(chapeu="cabelo", roupa=[215, 140, 40], detalhe="botoes", seed=7)
MUL = dict(chapeu="cabelo", roupa=[150, 62, 112], seed=8)
def at(base, anc, **kw): d = dict(base); d["ancora"] = anc; d.update(kw); return d
BUSTO = lambda i, z, **kw: dict({"ator": i, "parte": "busto", "zoom": z}, **kw)
ROSTO = lambda i, z, **kw: dict({"ator": i, "parte": "rosto", "zoom": z}, **kw)
LINHAS = lambda em, x, y, **kw: dict({"tipo": "linhas", "em": em, "x": x, "y": y}, **kw)
def cen(nome, ang, hora=None):
    c = {"tipo": "placa3d", "nome": nome, "angulo": ang}
    if hora: c["hora"] = hora
    return c
def obj(nome, x, larg, vista="frente", **kw): return dict({"tipo": "objeto3d", "nome": nome, "vista": vista, "largura": larg * .55, "x": (900 if x > 540 else 180), "y": 1640, "frente": True, "desfoque": 6}, **kw)

# mineiro deitado de barriga: desenhado pelo extras (boneco girado no dyn do cenario "mina"), cabeca para a direita
def dei(anc, dx=0, **kw):
    x, y, s = ponto("mina", anc)
    d = dict(x=round((x + dx) * 1.5, 1), y=round(y * 1.5, 1), s=round(s, 3), ator=dict(MIN, pose="bracos_cima", expr="convencido", suor=True, andando=True))
    d.update(kw); return d
def geo(d, lt=0.0):   # mesma conta do extras: (cabeca, mao, ponta da vara) no PROJETO
    import math
    H = 538 * d["s"]; ang = math.radians(d.get("ang", -86)); ux, uy = math.sin(-ang), -math.cos(-ang)
    px, py = d["x"], d["y"] - .12 * H
    cab = (px + ux * H * .82, py + uy * H * .82 - .05 * H)
    mao = (px + ux * H * 1.02, py + uy * H * 1.02 + .05 * H)
    va = d.get("vara_ang", 35); va = va[-1][1] if isinstance(va, list) else va; va = math.radians(va); L = d.get("vara_len", .9) * H
    pt = (mao[0] + L * math.cos(va), mao[1] - L * math.sin(va))
    return tuple((round(a / 1.5, 1), round(b / 1.5, 1)) for a, b in (cab, mao, pt))
def mina(ang, hora="noite", **kw): return dict({"tipo": "mina", "nome": "mina", "angulo": ang, "hora": hora}, **kw)
def quadro(modo, **kw): return dict({"tipo": "quadro", "nome": "sala_aula", "angulo": "close_mesa", "hora": "dia", "modo": modo}, **kw)
def jarro(**kw): return dict({"tipo": "jarro", "nome": "laboratorio", "angulo": "close_mesa", "hora": "noite"}, **kw)
GY = 420   # teto (faixa de gas) no mundo
D1 = dei("frente:2", -110, vara_len=.68, vara_ang=40, mov=[[0, 0], [1, 60]], expr_em=[[.5, "sorriso_largo"]]); C1, M1, T1 = geo(D1)
D1C = dei("direita:2", -100, vara_len=.7, mov=[[0, 0], [2, 70]], vara_ang=[[0, 30], [2, 50]], expr_em=[[1.2, "sorriso_largo"]]); C2, M2, T2 = geo(D1C)
D2 = dei("esquerda:1", -60, vara_ang=[[0, 35], [.45, 62]], vara_len=1.05); C3, M3, T3 = geo(D2)
D3 = dei("frente:2", -60, ator=dict(MIN, pose="bracos_cima", expr="neutro", suor=True), expr_em=[[.25, "convencido"], [.7, "sorriso_largo"]]); C4, _, _ = geo(D3)
D12 = dei("direita:2", -40, mov=[[0, -40], [1.5, 60]]); C5, M5, T5 = geo(D12)
D24 = dei("direita:2", -40, vara_ang=[[0, 40], [.65, 64]], vara_len=1.1, expr_em=[[.65, "assustado"]]); C6, M6, T6 = geo(D24)
D25 = dei("frente:2", -60, vara=False, ator=dict(MIN, pose="bracos_cima", expr="assustado", suor=True)); C7, _, _ = geo(D25)
D26 = dei("esquerda:1", -60, vara=False, ator=dict(MIN, pose="bracos_cima", expr="assustado", suor=True), expr_em=[[.9, "chocado"]]); C8, _, _ = geo(D26)
J = (540, 1490)   # boca da redoma no projeto ~ (810, 2240-950)/1.5

P = {
 # ---------- gancho: 3 planos em 3 s ----------
 "S01": dict(cenario=mina("frente", gas=220, deitado=D1), entrada="snap", desfoque_fundo=4,
             camera={"de": [M1[0] - 50, M1[1] - 110, 1.3, -6], "para": [M1[0] - 10, M1[1] - 140, 1.4, -2]},
             vfx=[LINHAS(.03, C1[0], C1[1]), {"tipo": "tremor", "em": 0, "forca": 8, "dur": .5}, {"tipo": "brilho", "em": 0, "x": T1[0], "y": T1[1] - 30, "raio": 200, "cor": [255, 200, 110]},
                  {"tipo": "fogo", "x": T1[0], "y": T1[1] - 40, "largura": 46, "altura": 70, "intensidade": .8}],
             sfx=[{"em": 0, "nome": "impacto"}, {"em": .1, "nome": "whoosh"}]),
 "S01B": dict(cenario=mina("close_chao", vara=[200, 2560, 760, 2120], vara_mov=[[0, -260, 30], [1.0, 330, -40]]),
              camera={"de": [540, 1560, 1.35, 5], "para": [560, 1300, 1.7, -2]}, vfx=[LINHAS(.1, 540, 1350, estilo="velocidade")],
              sfx=[{"em": .05, "nome": "whoosh"}]),
 "S01C": dict(cenario=mina("direita", gas=[[0, 200], [2, 300]], deitado=D1C, bolhas={"x": [300, 1400], "y": 2050, "taxa": 9}),
              camera={"de": [M2[0] - 40, M2[1] - 170, 1.5, 4], "para": [600, 1000, 1.22, -2]},
              vfx=[LINHAS(.9, T2[0], T2[1] - 40, estilo="impacto")]),
 "S02": dict(cenario=mina("esquerda", gas=260, deitado=D2, puff={"t": .45, "x": "vara", "y": GY - 60, "tam": 320}),
             camera={"de": [600, 1000, 1.25, -3], "para": [620, 860, 1.45, 3]},
             vfx=[{"tipo": "tremor", "em": .45, "forca": 9, "dur": .6}, LINHAS(.45, T3[0], (GY + 60) / 1.5)],
             sfx=[{"em": .45, "nome": "impacto"}]),
 "S03": dict(cenario=mina("frente", gas=200, deitado=D3), desfoque_fundo=6,
             camera={"de": [C4[0], C4[1], 3.2, 8], "para": [C4[0] + 10, C4[1], 3.7, 6]}),
 "S04": dict(cenario=cen("taverna_cozinha", "esquerda"), desfoque_fundo=7,
             camera={"de": ROSTO(0, 3.5, rot=8), "para": ROSTO(0, 4.1, rot=6)},
             atores=[at(NOV, "esquerda:0", expr="neutro", expr_em=[[.25, "chocado"]], olhar_em=[[0, "esq"], [.25, "centro"]])],
             vfx=[LINHAS(.25, 586, 760, estilo="impacto")]),
 "S04B": dict(cenario=cen("taverna_cozinha", "esquerda"), desfoque_fundo=5,
              camera={"de": BUSTO(0, 1.5, rot=-4, dx=-60), "para": BUSTO(0, 1.8, rot=-6, dx=-70)},
              atores=[at(NOV, "esquerda:0", expr="assustado", pose="maos_rosto", fala=True, suor=True, pose_em=[[1.0, "bracos_cima"]], expr_em=[[1.0, "chocado"]]),
                      at(VE1, "esquerda:2", expr="desconfiado", olhar_em=[[0, "esq"]])],
              vfx=[LINHAS(1.0, 586, 700)], props=[obj("barril", 120, 640, "frente")]),
 "S05": dict(cenario=cen("taverna_cozinha", "frente"), desfoque_fundo=3, camera={"de": [560, 1080, 1.25, 3], "para": [600, 1040, 1.5, -2]},
             atores=[at(VE1, "frente:3", expr="rindo", pose="cintura", expr_em=[[.4, "sorriso_largo"]], ancora_dx=-120),
                     at(VE2, "frente:1", expr="rindo", pose="mao_cabeca", espelhar=True, pose_em=[[.5, "aponta"]]),
                     at(NOV, "frente:0", expr="chocado", olhar_em=[[0, "dir"]], ancora_dx=60)],
             vfx=[LINHAS(.3, 760, 820)]),
 "S05B": dict(cenario=cen("taverna_cozinha", "direita"), desfoque_fundo=5,
              camera={"de": BUSTO(0, 1.55, rot=4), "para": BUSTO(0, 1.8, rot=7)},
              atores=[at(VE1, "direita:0", expr="rindo", pose="dedo_riste", fala=True, expr_em=[[1.0, "convencido"]])],
              props=[obj("barril", 980, 620)]),
 # ---------- contexto ----------
 "S06": dict(cenario=cen("rua_epoca", "frente"), camera={"de": [540, 1320, 1.15, -2], "para": [580, 1000, 1.3, 1]},
             atores=[at(VE2, "frente:3", x=1060, para_ancora="frente:3", andando=True, expr="neutro", dur_mov=1.8, expr_em=[[1.2, "convencido"]]),
                     at(VE1, "frente:2", x=100, para_ancora="frente:2", andando=True, expr="neutro", dur_mov=1.6),
                     at(MIN, "frente:1", expr="convencido", olhar_em=[[0, "esq"], [1.4, "centro"]], pose="segura")],
             props=[{"tipo": "saco", "w": 240, "elev": 60, "_anc": "rua_epoca:frente:1", "dx": 70}, obj("lampiao", 120, 420, "tres_quartos")]),
 "S07": dict(cenario=cen("rua_epoca", "direita"), desfoque_fundo=5,
             camera={"de": BUSTO(0, 1.45, rot=-4, dx=40), "para": BUSTO(0, 1.7, rot=-2, dx=40)},
             atores=[at(VE1, "direita:0", expr="neutro", pose="segura", expr_em=[[.7, "convencido"]], olhar_em=[[0, "dir"], [.7, "centro"]])],
             props=[{"tipo": "vela", "elev": 230, "_anc": "rua_epoca:direita:0", "dx": 150, "escala": 1.3, "pop": True}]),
 "S08": dict(cenario=quadro("rocha"), camera={"de": [540, 1300, 1.45, -3], "para": [540, 1050, 1.25, 2]}, sfx=[{"em": .3, "nome": "whoosh"}]),
 "S08B": dict(cenario=jarro(), camera={"de": [540, 1250, 1.35, 3], "para": [540, 1220, 1.6, -1]}, sfx=[{"em": .05, "nome": "pop"}]),
 "S09": dict(cenario=jarro(), camera={"de": [540, 1180, 1.5, -3], "para": [540, 1150, 1.7, 2]},
             vfx=[{"tipo": "brilho", "em": .3, "x": J[0], "y": J[1] + 40, "raio": 120, "cor": [255, 240, 180]}, LINHAS(.3, J[0], J[1] + 40),
                  {"tipo": "explosao", "em": 1.2, "x": 540, "y": 1250, "tam": 640}, {"tipo": "tremor", "em": 1.2, "forca": 16, "dur": .9}],
             sfx=[{"em": .3, "nome": "pop"}, {"em": 1.2, "nome": "impacto"}]),
 "S10": dict(cenario=cen("rua_epoca", "frente", "noite"), look="noite", camera={"de": [540, 1100, 1.2, 3], "para": [540, 900, 1.42, -2]},
             atores=[at(MUL, "frente:0", x=200, para_ancora="frente:2", andando=True, expr="assustado", pose="corre", dur_mov=1.6),
                     at(NOV, "frente:1", x=900, para_ancora="frente:3", andando=True, expr="assustado", pose="corre", dur_mov=1.6)],
             vfx=[{"tipo": "fumaca", "x": 540, "y": 640, "largura": 380, "escura": True}, {"tipo": "fogo", "x": 540, "y": 700, "largura": 300, "altura": 260, "intensidade": 1.0},
                  {"tipo": "brilho", "em": 0, "x": 540, "y": 620, "raio": 380, "cor": [255, 150, 70]}, {"tipo": "tremor", "em": .2, "forca": 10, "dur": 1.2}],
             sfx=[{"em": .2, "nome": "rumble"}]),
 "S10B": dict(cenario=cen("rua_epoca", "esquerda", "noite"), look="noite", desfoque_fundo=5,
              camera={"de": BUSTO(0, 1.45, rot=5, dx=-40), "para": BUSTO(0, 1.7, rot=7, dx=-40)},
              atores=[at(MUL, "esquerda:0", expr="triste", pose="maos_rosto", expr_em=[[1.0, "chocado"]]),
                      at(VE2, "esquerda:2", expr="triste", olhar_em=[[0, "dir"]])],
              props=[obj("lampiao", 980, 420, "frente")]),
 # ---------- aposta ----------
 "S11": dict(cenario=cen("fabrica", "direita"), desfoque_fundo=4, camera={"de": BUSTO(0, 1.35, rot=3, dx=60), "para": BUSTO(0, 1.6, rot=-2, dx=60)},
             atores=[at(MIN, "direita:2", expr="convencido", pose="segura", olhar_em=[[0, "dir"], [1.0, "centro"]], expr_em=[[1.2, "sorriso_largo"]])],
             props=[{"tipo": "saco", "w": 270, "elev": 70, "_anc": "fabrica:direita:2", "dx": 75}],
             sfx=[{"em": .8, "nome": "pop"}]),
 "S12": dict(cenario=mina("direita", "dia", gas=90, deitado=D12), look="interior",
             camera={"de": [M5[0] - 160, M5[1] - 120, 1.55, -4], "para": [M5[0] - 80, M5[1] - 150, 1.8, 2]}, vfx=[{"tipo": "brilho", "em": 0, "x": T5[0], "y": T5[1] - 30, "raio": 180, "cor": [255, 200, 110]}]),
 "S12B": dict(cenario=mina("close_chao", "dia", vara=[160, 2600, 720, 2160], vara_mov=[[0, -180, 20], [1.7, 260, -30]]), look="interior",
              camera={"de": [480, 1520, 1.5, -4], "para": [600, 1420, 1.75, 3]}, vfx=[LINHAS(.5, 560, 1380, estilo="velocidade")]),
 "S13": dict(cenario=cen("tribunal", "frente"), desfoque_fundo=3, camera={"de": [600, 1150, 1.15, 2], "para": [640, 1000, 1.38, -2]},
             atores=[at(JUI, "frente:3", expr="bravo", pose="martela", pose_em=[[1.2, "aponta"]]),
                     at(CON, "frente:0", expr="triste", olhar_em=[[0, "dir"]], ancora_dx=80, suor=True)],
             vfx=[LINHAS(.4, 860, 760)], sfx=[{"em": .4, "nome": "impacto"}]),
 "S13B": dict(cenario=cen("tribunal", "direita"), desfoque_fundo=5, camera={"de": BUSTO(0, 1.5, rot=-4), "para": BUSTO(0, 1.8, rot=-7)},
              atores=[at(CON, "direita:0", expr="triste", expr_em=[[1.3, "sorriso_largo"]], pose_em=[[1.3, "comemora"]])],
              vfx=[LINHAS(1.3, 493, 760)], sfx=[{"em": 1.3, "nome": "pop"}]),
 # ---------- virada ----------
 "S14": dict(cenario=cen("rua_epoca", "direita"), look="entardecer", camera={"de": [560, 1150, 1.2, -2], "para": [520, 1050, 1.42, 2]},
             atores=[at(MIN, "direita:1", x=1000, para_ancora="direita:1", andando=True, expr="convencido", dur_mov=1.1)]),
 "S15": dict(cenario=mina("frente", gas=[[0, 120], [2, 520]], bolhas={"x": [200, 1420], "y": 2150, "taxa": 14}), transicao="dissolve",
             camera={"de": [540, 1200, 1.2, 0], "para": [540, 700, 1.45, 3]}, sfx=[{"em": .2, "nome": "whoosh"}]),
 "S16": dict(cenario=cen("fabrica", "frente"), look="entardecer", camera={"de": [700, 1100, 1.25, 3], "para": [740, 1050, 1.5, -2]},
             atores=[at(CAP, "frente:3", expr="bravo", pose="segura", ancora_dx=-150, pose_em=[[.6, "empurra"]], espelhar=True),
                     at(MIN, "frente:2", expr="neutro", ancora_dx=150, expr_em=[[.6, "desconfiado"]], olhar_em=[[0, "dir"]])],
             vfx=[LINHAS(.6, 760, 780)]),
 "S16B": dict(cenario=cen("fabrica", "esquerda"), look="entardecer", desfoque_fundo=7,
              camera={"de": ROSTO(0, 3.4, rot=-8), "para": ROSTO(0, 3.9, rot=-6)},
              atores=[at(CAP, "esquerda:0", expr="bravo", pose="dedo_riste", fala=True, rosto=[200, 120, 160], vapor=True)],
              vfx=[LINHAS(.1, 586, 760, estilo="impacto")]),
 # ---------- explicacao ----------
 "S17": dict(cenario=cen("sala_aula", "frente"), desfoque_fundo=5, camera={"de": BUSTO(0, 1.5, rot=-4, dx=40), "para": BUSTO(0, 1.72, rot=-6, dx=40)},
             atores=[at(MIN, "frente:0", expr="convencido", pose="dedo_riste", fala=True)], props=[obj("livro", 980, 460, "tres_quartos")]),
 "S18": dict(cenario=quadro("sobe"), camera={"de": [540, 1300, 1.45, -2], "para": [540, 1100, 1.25, 2]}, vfx=[LINHAS(.3, 540, 960, estilo="velocidade")], sfx=[{"em": .2, "nome": "whoosh"}]),
 "S19": dict(cenario=quadro("teto", rotulo="GRISU"), camera={"de": [540, 1150, 1.3, 2], "para": [540, 980, 1.75, -2]}, sfx=[{"em": .3, "nome": "pop"}],
             vfx=[{"tipo": "brilho", "em": .3, "x": 540, "y": 960, "raio": 260, "cor": [210, 255, 160]}]),
 "S20": dict(cenario=quadro("dia"), camera={"de": [480, 1150, 1.3, -3], "para": [600, 1120, 1.42, 2]}, vfx=[LINHAS(1.2, 540, 1000, estilo="velocidade")]),
 "S21": dict(cenario=quadro("noite"), camera={"de": [600, 1050, 1.5, 2], "para": [540, 1150, 1.25, -2]}),
 "S22": dict(cenario=jarro(chama=[[0, 0], [.35, .55]]), camera={"de": [540, 1350, 1.45, -3], "para": [540, 1300, 1.7, 2]}, sfx=[{"em": .35, "nome": "pop"}]),
 "S23": dict(cenario=cen("laboratorio", "frente", "noite"), camera={"de": [560, 1050, 1.25, -3], "para": [580, 980, 1.45, 2]},
             atores=[at(VE1, "frente:2", expr="desconfiado", pose="cintura", expr_em=[[1.25, "assustado"]], pose_em=[[1.25, "bracos_cima"]]),
                     at(NOV, "frente:3", expr="neutro", espelhar=True, expr_em=[[1.25, "chocado"]], pose_em=[[1.25, "maos_rosto"]])],
             vfx=[{"tipo": "explosao", "em": 1.22, "x": 560, "y": 1000, "tam": 560}, {"tipo": "tremor", "em": 1.22, "forca": 16, "dur": .7}],
             sfx=[{"em": 1.22, "nome": "impacto"}]),
 # ---------- climax ----------
 "S24": dict(cenario=mina("direita", gas=520, deitado=D24, puff={"t": .65, "x": "vara", "y": GY - 60, "tam": 380}),
             camera={"de": [M6[0], M6[1] - 250, 1.55, 3], "para": [700, 820, 1.3, -3]},
             vfx=[LINHAS(.65, T6[0], (GY + 40) / 1.5), {"tipo": "tremor", "em": .65, "forca": 10, "dur": .8}], sfx=[{"em": .65, "nome": "impacto"}]),
 "S25": dict(cenario=mina("frente", gas=520, deitado=D25, fogo={"t": [.05, 1.3], "x": [1700, -100], "y": GY - 160, "h": 640}), transicao="flash",
             camera={"de": [540, 1000, 1.12, -3], "para": [560, 1120, 1.3, 3]},
             vfx=[{"tipo": "tremor", "em": 0, "forca": 14, "dur": 2.4}, {"tipo": "fumaca", "x": 540, "y": 380, "largura": 520, "escura": True}],
             sfx=[{"em": 0, "nome": "fogo"}, {"em": .2, "nome": "rumble"}]),
 "S26": dict(cenario=mina("esquerda", gas=0, deitado=D26, fogo={"t": [0, .3], "x": [1750, -150], "y": GY - 200, "h": 1300}), transicao="flash", desfoque_fundo=3,
             camera={"de": [C8[0] - 120, C8[1] - 330, 1.55, -6], "para": [C8[0] - 160, C8[1] - 380, 1.38, 4]},
             vfx=[{"tipo": "tremor", "em": 0, "forca": 16, "dur": 9}, {"tipo": "explosao", "em": None, "x": 540, "y": 520, "tam": 620}]),
}
shots = []
for k in sorted(P, key=lambda k: INI[k]):
    if k in ("S18", "S20", "S21", "S08", "S22"): P[k].setdefault("desfoque_fundo", 3)
    sh = P[k]; sh["inicio"] = INI[k]; sh["id"] = k; sh.setdefault("limitar_camera", True)
    for a_ in sh.get("atores", []):
        if a_.get("para", 0) is None: a_.pop("para")
    for pr in sh.get("props", []):
        if pr.get("_anc"):   # objeto nas maos do boneco (pe + 10, espaco transparente embaixo)
            nome, ang, i = pr.pop("_anc").split(":"); c = json.load(open(f"{FD}/{nome}/calibracao.json"))[ang][int(i)]
            pr["x"] = round(c["pe"][0] / 1.5 + pr.pop("dx", 0), 1); pr["y"] = round(c["pe"][1] / 1.5 + 10, 1)
    shots.append(sh)
P["S26"]["vfx"][1]["em"] = round(max(.2, pal[-1]["start"] - INI["S26"] - .05), 2)
cfg = {"audio": "voz.mp3", "palavras": "palavras.json", "extras": "extras_placas_3d.py", "volume_sfx": .25, "shots": shots, "v4": True,
       # arco: dentro da mina (interior) -> vila/tribunal de dia -> a noite em que o gas junta -> explicacao (interior) -> fogo no teto
       "arco": [[0, "interior"], [INI["S06"], "dia"], [INI["S15"], "noite"], [INI["S17"], "interior"], [INI["S24"], "fogo"]]}
json.dump(cfg, open("projeto.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
durs = [round((shots[i + 1]["inicio"] if i + 1 < len(shots) else FIM) - s["inicio"], 2) for i, s in enumerate(shots)]
print("planos", len(shots), "media", round(sum(durs) / len(durs), 2), "max", max(durs), [s["id"] for s, d in zip(shots, durs) if d > 3.5])
print(" ".join(f"{s['id']}:{d}" for s, d in zip(shots, durs)))
lug = {}
for s, d in zip(shots, durs):
    n = s["cenario"].get("nome", s["cenario"]["tipo"]); lug[n] = lug.get(n, 0) + d
print("lugares %:", {k: round(100 * v / FIM, 1) for k, v in sorted(lug.items(), key=lambda x: -x[1])})
