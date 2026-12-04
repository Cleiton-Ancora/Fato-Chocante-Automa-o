# Video diario 04/12/2026: "O almirante que explodiu Londres" (Modelo Virada V4, Grande Incendio de Londres, 1666).
# Gera palavras.json (tempos reais da voz em voz_palavras.json, alinhados ao roteiro) e projeto.json.
# Cada [ID] no roteiro marca o inicio de um plano na palavra seguinte.
import json, re, difflib, unicodedata

ROTEIRO = """
[S01] O almirante [S01B] explodiu casas no meio de Londres. [S01C] De propósito.
[S02] O povo correu gritando: [S03] "Ele ficou louco! [S04] Tá explodindo a cidade!"
[S05] Mas a cidade já estava pegando fogo. [S06] Três dias antes, uma brasa escapou do forno de uma padaria, [S07] à uma da manhã.
[S08] O prefeito foi ver [S09] e deu risada: [S10] "Isso aí, uma mulher apaga com xixi." [S11] E voltou pra cama.
[S13] Londres era feita de madeira, palha e piche. [S15] E o vento soprava forte.
[S16] O fogo pulava de telhado em telhado. [S17] Virou um paredão de chamas [S17B] de mais de um quilômetro e meio.
[S18] O rei mandou derrubar casas [S18B] com ganchos. [S19] Não deu tempo.
[S20] Um funcionário da Marinha [S21] enterrou até o queijo parmesão no quintal.
[S22] Então a Marinha teve uma ideia maluca: [S23] em vez de apagar o fogo, [S24] tirar a comida dele.
[S25] Barris de pólvora dentro das casas, [S26] na frente das chamas. [S27] Os vizinhos ficaram apavorados. [S27B] Mas funcionou.
[S28] Sabe por quê? [S29] Fogo não anda. Ele come. [S30] Sem casa, sobra um buraco, [S31] e a chama não tem onde pisar.
[S32] Isso tem nome: aceiro.
[S33] O fogo já tinha engolido mais de 13 mil casas. [S34] Até que o vento finalmente caiu.
[S35] As chamas chegaram na última rua... [S36] a Marinha acendeu os barris... [S37] e o fogo morreu bem ali.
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
ALM = dict(chapeu="capitao", roupa=[35, 55, 115], detalhe="botoes", bigode=True, seed=1)                       # o almirante (protagonista)
PREF = dict(chapeu="cartola", cor_chapeu=[35, 35, 40], roupa=[160, 35, 45], detalhe="gravata", bigode=True, seed=2)  # o prefeito
REI = dict(chapeu="coroa", roupa=[110, 50, 140], detalhe="cinto", seed=3)                                       # o rei
FUN = dict(chapeu="cabelo", cor_chapeu=[95, 65, 40], roupa=[150, 100, 60], detalhe="gravata", seed=4)           # funcionario da Marinha
POV1 = dict(chapeu="bone", cor_chapeu=[60, 110, 60], roupa=[70, 110, 160], detalhe="cinto", seed=5)            # morador 1
POV2 = dict(chapeu="cabelo", cor_chapeu=[150, 100, 50], roupa=[175, 120, 70], detalhe="avental", seed=6)       # moradora 2
PAD = dict(chapeu="chef", roupa=[235, 235, 235], detalhe="avental", seed=7)                                     # o padeiro
MAR = dict(chapeu="bandana", cor_chapeu=[200, 40, 40], roupa=[225, 225, 232], detalhe="botoes", seed=8)         # marinheiro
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
LON = lambda **kw: dict({"tipo": "londres"}, **kw)
TEL = lambda **kw: dict({"tipo": "telhados"}, **kw)
DIAG = lambda modo, **kw: dict({"tipo": "diagrama", "modo": modo}, **kw)
FOGO = lambda x, y, l, h, **kw: dict({"tipo": "fogo", "x": x, "y": y, "largura": l, "altura": h}, **kw)
BRECHA = [700, 960]
CASA_T = lambda i: [(-30 + 210) / 1.5, (395 + 200) / 1.5, (800 + 215) / 1.5, (1235 + 210) / 1.5][i]   # centro x (projeto) das casas do "telhados"

P = {
 # ---- 1. gancho-acao ----
 "S01": dict(cenario=cen("rua_epoca", "frente"), entrada="snap", desfoque_fundo=4, camera={"de": BUSTO(0, 1.55, rot=-6), "para": BUSTO(0, 1.75, rot=-2)},
             atores=[at(ALM, "frente:2", expr="convencido", pose="empurra_forte", expr_em=[[.3, "sorriso_largo"]])],
             props=[obj("barril", 960, 620)],
             vfx=[{"tipo": "explosao", "em": .02, "x": 760, "y": 980, "tam": 520}, {"tipo": "linhas", "em": .05, "x": 244, "y": 860},
                  {"tipo": "tremor", "em": .02, "forca": 12, "dur": .5}], sfx=[{"em": 0, "nome": "impacto"}]),
 "S01B": dict(cenario=TEL(ceu="entardecer", explode=[1, .15], fogo=[[0, 0], [3, .1]]), camera={"de": [540, 880, 1.6, 4], "para": [540, 1300, 1.12, -2]},
              vfx=[{"tipo": "explosao", "em": .15, "x": CASA_T(1), "y": 1150, "tam": 560}, {"tipo": "tremor", "em": .15, "forca": 14, "dur": .6},
                   {"tipo": "desabamento", "em": .2, "dur": 1.0, "material": "madeira", "x": CASA_T(1), "largura": 260, "chao": 1500, "pecas": 14}],
              sfx=[{"em": .15, "nome": "impacto"}]),
 "S01C": dict(cenario=cen("rua_epoca", "esquerda"), desfoque_fundo=6, camera={"de": ROSTO(0, 3.0, rot=8), "para": ROSTO(0, 3.5, rot=6)},
              atores=[at(ALM, "esquerda:0", expr="convencido", olhar_em=[[0, "dir"], [.5, "centro"]], expr_em=[[.45, "sorriso_largo"]])],
              vfx=[{"tipo": "linhas", "em": .45, "x": 586, "y": 900}]),
 # ---- 2. deboche ----
 "S02": dict(cenario=cen("rua_epoca", "direita"), props=[obj("lampiao", 960, 420)], camera={"de": [540, 1150, 1.2, -3], "para": [600, 1080, 1.45, 3]},
             atores=[at(POV1, "direita:2", pose="corre", para=[900, 1400], expr="assustado", suor=True, fala=True),
                     at(POV2, "direita:3", pose="corre", para=[1000, 1500], expr="chocado", suor=True)],
             vfx=[FOGO(250, 1150, 380, 420), {"tipo": "linhas", "em": .1, "x": 540, "y": 900, "estilo": "velocidade"}]),
 "S03": dict(cenario=cen("rua_epoca", "frente"), desfoque_fundo=6, camera={"de": ROSTO(0, 3.3, rot=-8), "para": ROSTO(0, 3.8, rot=-10)},
             atores=[at(POV1, "frente:1", expr="assustado", fala=True, suor=True, pose="maos_rosto", expr_em=[[.5, "chocado"]])],
             vfx=[{"tipo": "linhas", "em": .2, "x": 836, "y": 870}]),
 "S04": dict(cenario=LON(ceu="entardecer", fogo=[0, 690], brecha=BRECHA, explode=.25), camera={"de": [560, 1150, 1.4, -3], "para": [540, 1220, 1.15, 3]},
             vfx=[{"tipo": "explosao", "em": .25, "x": 553, "y": 1180, "tam": 600}, {"tipo": "tremor", "em": .25, "forca": 14, "dur": .6},
                  {"tipo": "desabamento", "em": .3, "dur": 1.0, "material": "madeira", "x": 553, "largura": 200, "chao": 1265, "pecas": 14}],
             sfx=[{"em": .25, "nome": "impacto"}]),
 # ---- 3. contexto ----
 "S05": dict(cenario=LON(ceu="fogo", fogo=[0, 1620]), camera={"de": [540, 760, 1.25, -2], "para": [540, 1300, 1.02, 2]}, sfx=[{"em": 0, "nome": "fogo"}]),
 "S06": dict(transicao="dissolve", cenario=cen("taverna_cozinha", "direita", "noite"), camera={"de": [430, 1150, 1.45, -3], "para": [520, 1160, 1.85, 2]},
             atores=[at(PAD, "direita:2", expr="dormindo", pose="cruzado")],
             vfx=[FOGO(617, 1165, 90, 70, em=.5, cresce=.8), {"tipo": "brilho", "em": .5, "x": 617, "y": 1140, "raio": 200, "cor": [255, 140, 60]},
                  {"tipo": "linhas", "em": .6, "x": 617, "y": 1120}]),
 "S07": dict(cenario=cen("rua_epoca", "frente", "noite"), camera={"de": [540, 600, 1.3, 2], "para": [540, 1050, 1.2, -2]},
             props=[obj("lampiao", 120, 420)], vfx=[FOGO(300, 1180, 220, 260, cresce=1.2)]),
 "S08": dict(cenario=cen("rua_epoca", "direita", "noite"), props=[obj("barril", 960, 620)], camera={"de": [500, 1150, 1.25, 2], "para": [540, 1100, 1.45, -2]},
             atores=[at(PREF, "direita:2", para_ancora="direita:0", andando=True, expr="desconfiado", olhar_em=[[0, "dir"], [.6, "centro"]])],
             vfx=[FOGO(900, 1150, 260, 300)]),
 "S09": dict(cenario=cen("rua_epoca", "direita", "noite"), desfoque_fundo=6, camera={"de": ROSTO(0, 3.0, rot=7), "para": ROSTO(0, 3.5, rot=9)},
             atores=[at(PREF, "direita:0", expr="desconfiado", expr_em=[[.25, "rindo"]], pose="cintura")],
             vfx=[{"tipo": "linhas", "em": .25, "x": 493, "y": 860}]),
 "S10": dict(cenario=cen("rua_epoca", "esquerda", "noite"), desfoque_fundo=4, camera={"de": BUSTO(0, 1.6, rot=-5), "para": BUSTO(0, 1.9, rot=-8)},
             atores=[at(PREF, "esquerda:0", expr="rindo", fala=True, pose="dedo_riste", expr_em=[[1.3, "sorriso_largo"]], pose_em=[[1.3, "cintura"]]),
                     at(POV2, "esquerda:2", expr="chocado", pose="maos_rosto", olhar_em=[[0, "esq"]])],
             vfx=[FOGO(950, 1200, 240, 260)]),
 "S11": dict(cenario=cen("rua_epoca", "frente", "noite"), props=[obj("barril", 120, 620)], camera={"de": [540, 1150, 1.25, 3], "para": [500, 1080, 1.4, -2]},
             atores=[at(PREF, "frente:1", para_ancora="frente:2", andando=True, expr="dormindo", pose="cintura")],
             vfx=[FOGO(820, 1150, 300, 260, cresce=1.6), {"tipo": "linhas", "em": .7, "x": 820, "y": 900}]),
 "S13": dict(cenario=TEL(ceu="entardecer"), props=[obj("caixote", 960, 560)], camera={"de": [280, 950, 1.55, -3], "para": [800, 1050, 1.5, 3]},
             atores=[at(POV2, x=760, y=1700, escala=1.0, expr="feliz", pose="segura", olhar_em=[[0, "esq"], [1.4, "dir"]])],
             vfx=[{"tipo": "brilho", "em": .1, "x": 760, "y": 300, "raio": 260}]),
 "S15": dict(cenario=LON(ceu="entardecer", fogo=[0, 380], vento=520), camera={"de": [360, 1150, 1.5, -4], "para": [620, 1180, 1.3, 2]},
             vfx=[{"tipo": "linhas", "em": .05, "x": 540, "y": 900, "estilo": "velocidade"}, {"tipo": "linhas", "em": .9, "x": 540, "y": 1000, "estilo": "velocidade"}],
             sfx=[{"em": 0, "nome": "whoosh"}]),
 "S16": dict(cenario=TEL(ceu="fogo", fogo=[[0, 0], [1, .45], [2, .9], [3, 1.35]]), props=[obj("balde", 120, 420)], camera={"de": [260, 900, 1.6, -3], "para": [820, 950, 1.45, 3]},
             vfx=[{"tipo": "linhas", "em": .45, "x": CASA_T(1), "y": 650}, {"tipo": "linhas", "em": 1.35, "x": CASA_T(3), "y": 650}], sfx=[{"em": 0, "nome": "fogo"}]),
 "S17": dict(cenario=LON(ceu="fogo", fogo=[0, 1620], fogo_t=[0, 1.0]), camera={"de": [540, 1250, 1.35, 2], "para": [540, 1080, 1.08, -2]},
             vfx=[{"tipo": "tremor", "em": .2, "forca": 6, "dur": .8}]),
 "S17B": dict(cenario=LON(ceu="fogo", fogo=[0, 1620]), camera={"de": [300, 1450, 1.5, -3], "para": [540, 1250, 1.02, 0]}),
 "S18": dict(cenario=cen("palacio", "frente"), props=[obj("vela", 960, 300)], camera={"de": [560, 1080, 1.25, -3], "para": [540, 1020, 1.5, 2]},
             atores=[at(REI, "frente:0", expr="bravo", pose="aponta", fala=True, pose_em=[[.9, "dedo_riste"]]),
                     at(FUN, "frente:3", expr="assustado", pose="segura", olhar_em=[[0, "esq"]], expr_em=[[.8, "chocado"]])],
             vfx=[{"tipo": "linhas", "em": .5, "x": 244, "y": 830}]),
 "S18B": dict(cenario=TEL(ceu="fogo", fogo=[[3, 0]], explode=[2, .45]), camera={"de": [600, 1250, 1.4, 3], "para": [640, 1300, 1.25, -2]},
              atores=[at(MAR, x=420, y=1760, escala=1.15, expr="bravo", pose="empurra_forte", suor=True), at(POV1, x=250, y=1800, escala=1.2, expr="bravo", pose="empurra_forte")],
              vfx=[{"tipo": "desabamento", "em": .45, "dur": .8, "material": "madeira", "x": CASA_T(2), "largura": 260, "chao": 1500, "pecas": 12}]),
 "S19": dict(cenario=cen("rua_epoca", "direita", "noite"), look="fogo", props=[obj("barril", 960, 620)], camera={"de": [560, 1150, 1.3, -3], "para": [520, 1180, 1.15, 3]},
             atores=[at(MAR, "direita:1", pose="corre", para=[100, 1450], expr="assustado", suor=True), at(POV1, "direita:0", pose="corre", para=[-50, 1500], expr="chocado", suor=True)],
             vfx=[FOGO(800, 1250, 700, 700), {"tipo": "linhas", "em": .1, "x": 540, "y": 900, "estilo": "velocidade"}], sfx=[{"em": 0, "nome": "fogo"}]),
 # ---- funcionario e o queijo ----
 "S20": dict(cenario=cen("taverna_cozinha", "esquerda", "noite"), desfoque_fundo=4, camera={"de": BUSTO(0, 1.5, rot=4), "para": BUSTO(0, 1.8, rot=7)},
             atores=[at(FUN, "esquerda:0", expr="assustado", pose="segura", suor=True, olhar_em=[[0, "esq"], [.6, "dir"], [1.0, "centro"]], expr_em=[[.8, "chocado"]])],
             props=[{"tipo": "queijo", "w": 300, "elev": 270, "x": 610, "y": 1462}]),
 "S21": dict(cenario={"tipo": "quintal", "t0": .25}, camera={"de": [540, 1150, 1.25, -3], "para": [540, 1330, 1.6, 2]}, sfx=[{"em": .9, "nome": "pop"}]),
 # ---- 4. virada: a ideia da Marinha ----
 "S22": dict(cenario=cen("navio", "frente"), look="entardecer", props=[obj("caixote", 120, 560)], camera={"de": [540, 1150, 1.15, -2], "para": [560, 1030, 1.4, 2]},
             atores=[at(ALM, "frente:1", expr="pensando", pose="coca_cabeca", expr_em=[[.7, "sorriso_largo"]], pose_em=[[.7, "dedo_riste"]]),
                     at(MAR, "frente:2", expr="desconfiado", pose="cruzado", olhar_em=[[0, "dir"]])],
             vfx=[{"tipo": "linhas", "em": .7, "x": 802, "y": 820}, {"tipo": "brilho", "em": .7, "x": 802, "y": 700, "raio": 160}]),
 "S23": dict(cenario=cen("navio", "direita"), look="entardecer", desfoque_fundo=4, camera={"de": BUSTO(0, 1.6, rot=-6), "para": BUSTO(0, 1.9, rot=-8)},
             atores=[at(ALM, "direita:0", expr="convencido", pose="explica", fala=True, pose_em=[[.7, "aponta"]])]),
 "S24": dict(cenario=DIAG("come", t0=.05), camera={"de": [540, 1000, 1.2, -2], "para": [540, 950, 1.4, 2]}),
 "S25": dict(cenario=cen("taverna_cozinha", "frente"), look="fogo", camera={"de": [520, 1150, 1.25, 3], "para": [560, 1080, 1.5, -2]},
             atores=[at(MAR, "frente:0", expr="bravo", pose="empurra_forte", suor=True, expr_em=[[1.0, "convencido"]]), at(ALM, "frente:3", expr="convencido", pose="aponta")],
             props=[{"tipo": "objeto3d", "nome": "barril", "vista": "frente", "largura": 260, "x": 400, "y": 1450},
                    {"tipo": "objeto3d", "nome": "barril", "vista": "frente", "largura": 230, "x": 700, "y": 1330}],
             vfx=[{"tipo": "linhas", "em": .3, "x": 244, "y": 860}]),
 "S26": dict(cenario=TEL(ceu="fogo", barris=True, fogo=[[0, 0]]), props=[obj("barril", 960, 620)], camera={"de": [300, 1350, 1.35, -3], "para": [880, 1300, 1.4, 3]}),
 "S27": dict(cenario=cen("rua_epoca", "frente", "noite"), look="fogo", props=[obj("balde", 960, 420)], camera={"de": [540, 1100, 1.25, 3], "para": [540, 1020, 1.55, -2]},
             atores=[at(POV2, "frente:0", expr="assustado", pose="maos_rosto", suor=True, expr_em=[[.9, "chocado"]]),
                     at(POV1, "frente:3", expr="chocado", pose="bracos_cima", olhar_em=[[0, "esq"], [1.0, "centro"]])],
             vfx=[{"tipo": "linhas", "em": .5, "x": 244, "y": 820}, FOGO(760, 1150, 300, 300)]),
 "S27B": dict(cenario=TEL(ceu="fogo", fogo=[[0, 0], [1, 0]], explode=[2, .1]), camera={"de": [700, 1150, 1.5, -3], "para": [700, 1250, 1.25, 3]},
              vfx=[{"tipo": "explosao", "em": .1, "x": CASA_T(2), "y": 1100, "tam": 600}, {"tipo": "tremor", "em": .1, "forca": 16, "dur": .6},
                   {"tipo": "desabamento", "em": .15, "dur": .9, "material": "madeira", "x": CASA_T(2), "largura": 260, "chao": 1500, "pecas": 14}],
              sfx=[{"em": .1, "nome": "impacto"}]),
 # ---- 5. explicacao ----
 "S28": dict(cenario=cen("navio", "esquerda"), look="entardecer", desfoque_fundo=6, camera={"de": ROSTO(0, 3.0, rot=-8), "para": ROSTO(0, 3.4, rot=-6)},
             atores=[at(ALM, "esquerda:0", expr="convencido", pose="dedo_riste", fala=True, expr_em=[[.5, "sorriso_largo"]])],
             vfx=[{"tipo": "linhas", "em": .3, "x": 586, "y": 900}]),
 "S29": dict(cenario=DIAG("come", t0=.0), camera={"de": [380, 1050, 1.5, -2], "para": [700, 1000, 1.5, 2]}),
 "S30": dict(cenario=DIAG("buraco", t0=.2), camera={"de": [700, 1000, 1.6, 2], "para": [620, 950, 1.35, -2]}),
 "S31": dict(cenario=DIAG("para", t0=.2), camera={"de": [600, 1000, 1.3, -2], "para": [640, 1030, 1.6, 2]}, vfx=[{"tipo": "linhas", "em": .7, "x": 660, "y": 1020}]),
 "S32": dict(cenario=DIAG("para", t0=-2, rotulo=True), camera={"de": [600, 820, 1.4, 3], "para": [660, 700, 1.85, -2]}, vfx=[{"tipo": "linhas", "em": .9, "x": 660, "y": 510}],
             sfx=[{"em": .9, "nome": "pop"}]),
 # ---- 6. climax ----
 "S33": dict(cenario=LON(ceu="fogo", fogo=[0, 690], brecha=BRECHA, ruinas=True), camera={"de": [540, 700, 1.3, -2], "para": [540, 1250, 1.05, 2]}),
 "S34": dict(transicao="dissolve", look="noite", cenario=LON(ceu="noite", fogo=[0, 690], brecha=BRECHA, ruinas=True, vento=0), camera={"de": [380, 1100, 1.5, 2], "para": [460, 1200, 1.3, -2]},
             vfx=[{"tipo": "brilho", "em": .2, "x": 250, "y": 1000, "raio": 260, "cor": [255, 140, 60]}]),
 "S35": dict(cenario=TEL(ceu="fogo", barris=True, fogo=[[0, 0], [1, .5]]), props=[obj("lampiao", 120, 420)], camera={"de": [320, 1250, 1.3, -3], "para": [520, 1300, 1.55, 3]},
             atores=[at(ALM, x=900, y=1780, escala=1.2, expr="convencido", pose="cruzado", olhar_em=[[0, "esq"]], expr_em=[[1.0, "bravo"]])],
             vfx=[{"tipo": "linhas", "em": 1.0, "x": 900, "y": 1150}]),
 "S36": dict(cenario=cen("rua_epoca", "close_chao", "noite"), look="fogo",
             camera={"de": [540, 1250, 1.15, -4], "para": [540, 1150, 1.45, 2]},
             props=[{"tipo": "objeto3d", "nome": "barril", "vista": "frente", "cenario": "rua_epoca", "close": "close_chao", "ancora": "close_chao", "aumento": .35}],
             vfx=[FOGO(540, 1010, 70, 110, em=.3, cresce=.3), {"tipo": "brilho", "em": .3, "x": 540, "y": 980, "raio": 200, "cor": [255, 180, 80]},
                  {"tipo": "linhas", "em": .35, "x": 540, "y": 980}]),
 "S37": dict(transicao="flash", cenario=LON(ceu="fogo", fogo=[0, 690], brecha=BRECHA, explode=.05, morre=.3), camera={"de": [520, 1180, 1.35, -3], "para": [540, 1230, 1.12, 3]},
             vfx=[{"tipo": "explosao", "em": .05, "x": 553, "y": 1180, "tam": 700}, {"tipo": "tremor", "em": 0, "forca": 18, "dur": 1.2},
                  {"tipo": "fumaca", "em": .4, "x": 250, "y": 1250, "largura": 260, "vento": 0},
                  {"tipo": "desabamento", "em": .1, "dur": .9, "material": "madeira", "x": 553, "largura": 200, "chao": 1265, "pecas": 16}],
             sfx=[{"em": 0, "nome": "impacto"}, {"em": .1, "nome": "rumble"}]),
}
shots = []
for k in sorted(P, key=lambda k: INI[k]):
    sh = P[k]; sh["inicio"] = INI[k]; sh["id"] = k; sh.setdefault("limitar_camera", True); shots.append(sh)
cfg = {"audio": "voz.mp3", "palavras": "palavras.json", "extras": "extras_placas_3d.py", "volume_sfx": .25, "shots": shots, "v4": True,
       # arco de luz: fogo (dia 3, explosoes) -> noite (a brasa a 1 da manha, o prefeito) -> entardecer (cidade de madeira, vento) ->
       # fogo (paredao) -> interior (o rei) -> fogo -> noite (o queijo) -> entardecer (a Marinha) -> interior (diagrama) -> fogo -> interior -> fogo -> noite (vento cai) -> fogo (climax)
       "arco": [[0, "entardecer"], [INI["S05"], "fogo"], [INI["S06"], "noite"], [INI["S13"], "entardecer"], [INI["S16"], "fogo"], [INI["S18"], "interior"], [INI["S18B"], "fogo"],
                [INI["S20"], "noite"], [INI["S22"], "entardecer"], [INI["S24"], "interior"], [INI["S25"], "fogo"], [INI["S28"], "entardecer"],
                [INI["S29"], "interior"], [INI["S33"], "fogo"], [INI["S34"], "noite"], [INI["S35"], "fogo"]]}
json.dump(cfg, open("projeto.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
durs = [round((shots[i + 1]["inicio"] if i + 1 < len(shots) else DUR) - s["inicio"], 2) for i, s in enumerate(shots)]
print("planos", len(shots), "media", round(sum(durs) / len(durs), 2), "max", max(durs), [(s["id"], d) for s, d in zip(shots, durs) if d > 3.5 or d < .5], "dur", DUR)
