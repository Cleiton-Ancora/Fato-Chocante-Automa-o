# "O cara que beijou a caixa de pizza" (humor, Modelo Virada V4, fundos 3D do catalogo + objetos/efeitos do extras.py).
# Gera palavras.json (tempos reais da voz em voz_palavras.json, alinhados ao roteiro) e projeto.json.
# Cada [ID] no roteiro marca o inicio de um plano na palavra seguinte. Atores posicionados por "ancora" (calibracao).
import json, re, os, difflib, unicodedata

ROTEIRO = """
[S01] Ele beijou uma [S01B] caixa de pizza [S01C] no meio da rua.
[S02] O porteiro gargalhou: [S03] "Calma, rapaz! [S04] É só uma pizza!"
[S05] Não era só uma pizza.
[S06] Sexta à noite. [S07] Ele esperou por ela o dia inteiro.
[S08] No escritório, recusou bolo, [S09] recusou café, [S10] recusou até o salgadinho da reunião.
[S11] Passou a tarde olhando o relógio.
[S12] O chefe riu: [S13] "Vai desmaiar de fome!"
[S14] "Hoje eu como uma pizza gigante. [S15] Sozinho."
Passou [S16] na pizzaria, [S17] pediu a maior do cardápio, [S18] calabresa com azeitona, [S19] e correu pra casa.
[S20] O colega de apartamento sorriu: [S21] "Deixa aí. Vai tomar banho que eu cuido dela."
[S22] Ele tomou banho cantando.
[S23] Vestiu o pijama.
[S24] Até que chegou a hora.
[S25] Sentou, respirou fundo [S26] e abriu a caixa com carinho.
[S27] Dentro: só uma azeitona, [S28] três migalhas e uma mosca.
[S29] Alguém comeu tudo [S30] e ainda dobrou a tampa pra disfarçar.
[S31] Sabe por que ele nem desconfiou?
[S32] Com a tampa dobrada por dentro, [S33] a caixa fica firme e não afunda no meio.
[S34] Parece cheia.
[S35] E o colega tava no sofá, [S36] com queijo no bigode, [S37] fingindo dormir.
[S38] Ele ficou roxo, [S39] encheu o peito e soltou um grito [S40] tão alto que o vidro da [S41] janela explodiu.
[S42] E a mosca fugiu com a última azeitona.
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
def T(sid, palavra):   # tempo (relativo ao plano sid) da 1a palavra 'palavra' depois do inicio do plano
    for x in pal:
        if x["start"] >= INI[sid] - .01 and norm(x["w"]) == norm(palavra): return round(x["start"] - INI[sid], 2)
    raise KeyError(palavra)

# ---- calibracao dos fundos ----
FUNDOS = os.environ.get("FUNDOS_DIR", "fundos"); _CAL = {}
def anc(nome, ang, i):
    if nome not in _CAL: _CAL[nome] = json.load(open(os.path.join(FUNDOS, nome, "calibracao.json")))
    pt = _CAL[nome][ang][i]; return pt["pe"][0] / 1.5, pt["pe"][1] / 1.5, ((pt["pe"][1] - pt["topo"][1]) / 1.5) / 359

# ---- elenco (mesma roupa a historia toda; pijama so depois do banho) ----
PROT = dict(chapeu="cabelo", roupa=[60, 110, 205], detalhe="botoes", seed=1)
PIJ = dict(PROT, roupa=[150, 195, 240])
PORT = dict(chapeu="bone", cor_chapeu=[40, 50, 95], roupa=[55, 65, 115], detalhe="gravata", seed=2)
COL1 = dict(chapeu="cabelo", roupa=[70, 150, 90], detalhe="cinto", seed=3)
CHEF = dict(chapeu="coco", cor_chapeu=[40, 40, 45], roupa=[95, 95, 108], detalhe="gravata", bigode=True, seed=4)
COLEGA = dict(chapeu="bone", cor_chapeu=[205, 60, 50], roupa=[235, 140, 50], detalhe="botoes", bigode=True, seed=5)
ROXO = [150, 90, 200]
def at(base, an, **kw): d = dict(base); d["ancora"] = an; d.update(kw); return d
BUSTO = lambda i, z, **kw: dict({"ator": i, "parte": "busto", "zoom": z}, **kw)
ROSTO = lambda i, z, **kw: dict({"ator": i, "parte": "rosto", "zoom": z}, **kw)
CORPO = lambda i, z, **kw: dict({"ator": i, "parte": "corpo", "zoom": z}, **kw)
def cen(nome, ang, hora): return {"tipo": "placa3d", "nome": nome, "angulo": ang, "hora": hora}
def fx(nome, ang, hora, **kw): return dict({"tipo": "fx", "nome": nome, "angulo": ang, "hora": hora}, **kw)
def mesa(nome, hora, modo, **kw): return dict({"tipo": "mesa", "nome": nome, "angulo": "close_mesa", "hora": hora, "modo": modo, "W": 900}, **kw)
def lousa(modo, **kw): return dict({"tipo": "lousa", "nome": "sala_aula", "angulo": "close_mesa", "hora": "dia", "modo": modo}, **kw)
def obj(nome, lado, larg, vista="frente", **kw): return dict({"tipo": "objeto3d", "nome": nome, "vista": vista, "largura": larg * .55, "x": 900 if lado > 0 else 180, "y": 1640, "frente": True, "desfoque": 6}, **kw)
def caixa_mao(nome, ang, i, frac=.40, wk=.40, dx=0, **kw):
    x, y, e = anc(nome, ang, i); H = 359 * e
    return dict({"tipo": "caixa", "w": int(H * wk), "elev": int(H * frac), "x": round(x + dx), "y": round(y + 10)}, **kw)
JAN = [1035, 1210, 70, 95]            # janela do apartamento no predio (cidade_noite frente, mundo)
JX, JY = (JAN[0] + JAN[2] / 2) / 1.5, (JAN[1] + JAN[3] / 2) / 1.5
JAN_TAV = [30, 1000, 280, 510]
_x2, _y2, _e2 = anc("cidade_noite", "frente", 2); _x3, _y3, _e3 = anc("cidade_noite", "frente", 3)
CM19 = {"de": [_x2 * 1.5 + 110, (_y2 - 359 * _e2 * .42) * 1.5], "para": [_x3 * 1.5 + 110, (_y3 - 359 * _e3 * .42) * 1.5], "em": 0, "dur": 1.2, "w": 359 * _e2 * .45 * 1.5}         # janela da taverna (taverna_cozinha esquerda, mundo)

P = {
 # ---- gancho: rua, entardecer ----
 "S01": dict(cenario=fx("cidade_noite", "direita", "entardecer", coracoes={"x": anc("cidade_noite", "direita", 0)[0] * 1.5, "y": 900, "t0": .15}),
             entrada="snap", camera={"de": CORPO(0, 1.15, rot=-6, dy=-150), "para": CORPO(0, 1.32, rot=-2, dy=-130)},
             atores=[at(PROT, "direita:0", expr="sorriso_largo", pose="ergue", expr_em=[[.35, "feliz"]])],
             props=[caixa_mao("cidade_noite", "direita", 0, frac=1.02, wk=.42)],
             vfx=[{"tipo": "linhas", "em": .05, "x": 540, "y": 700}], sfx=[{"em": 0, "nome": "impacto"}, {"em": .3, "nome": "pop"}]),
 "S01B": dict(cenario=mesa("cidade_noite", "entardecer", "beijo", t0=.12), camera={"de": [540, 1520, 2.1, 6], "para": [540, 1260, 1.45, -2]},
              vfx=[{"tipo": "linhas", "em": .15, "x": 600, "y": 1250}]),
 "S01C": dict(desfoque_fundo=3, cenario=cen("cidade_noite", "frente", "entardecer"), camera={"de": [560, 1300, 1.2, -3], "para": [540, 1260, 1.4, 2]},
              atores=[at(PROT, "frente:1", expr="feliz", pose="segura", olhar_em=[[0, "esq"], [.6, "centro"]]),
                      at(PORT, "frente:2", expr="desconfiado", expr_em=[[.4, "chocado"]], pose_em=[[.4, "maos_rosto"]])],
              props=[caixa_mao("cidade_noite", "frente", 1)], vfx=[{"tipo": "linhas", "em": .4, "x": 205, "y": 900, "estilo": "impacto"}]),
 "S02": dict(desfoque_fundo=3, cenario=cen("cidade_noite", "esquerda", "entardecer"), camera={"de": BUSTO(0, 1.45, rot=4), "para": BUSTO(0, 1.65, rot=0)},
             atores=[at(PORT, "esquerda:0", expr="sorriso_largo", pose="cintura", expr_em=[[.5, "rindo"]], pose_em=[[.6, "mao_cabeca"]]),
                     at(PROT, "esquerda:2", expr="feliz", pose="segura")],
             props=[caixa_mao("cidade_noite", "esquerda", 2)], vfx=[{"tipo": "linhas", "em": .6, "x": 600, "y": 820}]),
 "S03": dict(cenario=cen("cidade_noite", "direita", "entardecer"), desfoque_fundo=8, camera={"de": ROSTO(0, 3.8, rot=8), "para": ROSTO(0, 4.3, rot=6)},
             atores=[at(PORT, "direita:0", expr="rindo", fala=True, olhar_em=[[0, "dir"], [.5, "centro"]])]),
 "S04": dict(desfoque_fundo=3, cenario=cen("cidade_noite", "frente", "entardecer"), camera={"de": [560, 1240, 1.3, 2], "para": [520, 1210, 1.55, -3]},
             atores=[at(PORT, "frente:0", expr="rindo", pose="aponta", fala=True, expr_em=[[.8, "sorriso_largo"]]),
                     at(PROT, "frente:1", expr="convencido", pose="segura", olhar_em=[[0, "esq"]], expr_em=[[.7, "desconfiado"]])],
             props=[caixa_mao("cidade_noite", "frente", 1)]),
 # ---- escritorio, dia ----
 "S05": dict(cenario=cen("escritorio", "close_mesa", "dia"), camera={"de": [540, 1150, 1.3, -3], "para": [560, 1260, 1.75, 2]},
             props=[{"tipo": "calendario", "w": 460, "x": 540, "y": 1489, "pop": True}], vfx=[{"tipo": "brilho", "em": .4, "x": 540, "y": 1250, "raio": 260}]),
 "S06": dict(cenario=cen("escritorio", "close_mesa", "dia"), camera={"de": [620, 1300, 2.0, 4], "para": [696, 1332, 2.7, 6]},
             props=[{"tipo": "calendario", "w": 460, "x": 540, "y": 1489}], vfx=[{"tipo": "linhas", "em": .3, "x": 696, "y": 1332}]),
 "S07": dict(desfoque_fundo=3, cenario=cen("escritorio", "frente", "dia"), camera={"de": BUSTO(0, 1.3, rot=-3), "para": BUSTO(0, 1.55, rot=1)},
             atores=[at(PROT, "frente:1", expr="pensando", pose="cruzado", olhar_em=[[0, "esq"], [1.1, "centro"]], expr_em=[[1.2, "triste"]]),
                     at(COL1, "frente:2", expr="neutro", pose="explica")]),
 "S08": dict(desfoque_fundo=3, cenario=cen("escritorio", "direita", "dia"), camera={"de": [560, 1250, 1.25, 2], "para": [520, 1230, 1.45, -2]},
             atores=[at(COL1, "direita:0", expr="feliz", pose="segura", fala=True),
                     at(PROT, "direita:1", expr="neutro", pose="cintura", pose_em=[[T("S08", "bolo"), "dedo_riste"]], expr_em=[[T("S08", "bolo"), "convencido"]])],
             props=[caixa_mao("escritorio", "direita", 0, frac=.42, wk=.0) | {"tipo": "bolo", "w": int(359 * anc("escritorio", "direita", 0)[2] * .3), "pop": True}]),
 "S09": dict(cenario=cen("escritorio", "esquerda", "dia"), desfoque_fundo=6, camera={"de": BUSTO(0, 1.6, rot=-5, dx=60), "para": BUSTO(0, 1.85, rot=-7, dx=80)},
             atores=[at(PROT, "esquerda:0", expr="convencido", pose="dedo_riste", olhar_em=[[0, "dir"], [.5, "centro"]]),
                     at(COL1, "esquerda:2", expr="feliz", pose="segura", espelhar=True)],
             props=[caixa_mao("escritorio", "esquerda", 2, frac=.42, wk=0) | {"tipo": "cafe", "w": int(359 * anc("escritorio", "esquerda", 2)[2] * .2)}]),
 "S10": dict(desfoque_fundo=3, cenario=cen("escritorio", "frente", "dia"), camera={"de": [540, 1150, 1.1, 0], "para": [570, 1180, 1.32, 3]},
             atores=[at(CHEF, "frente:0", expr="feliz", pose="segura", expr_em=[[1.3, "chocado"]]), at(COL1, "frente:3", expr="neutro", olhar_em=[[0, "esq"]]),
                     at(PROT, "frente:1", expr="convencido", pose="cruzado", gira_em=[[0, 0], [.6, -8]])],
             props=[caixa_mao("escritorio", "frente", 0, frac=.42, wk=.0, dx=40) | {"tipo": "salgadinho", "w": int(359 * anc("escritorio", "frente", 0)[2] * .34)}],
             vfx=[{"tipo": "linhas", "em": 1.3, "x": 244, "y": 820}]),
 "S11": dict(cenario=fx("escritorio", "frente", "dia", relogio=[810, 1455, 66], gira=3.0), camera={"de": [540, 1300, 1.25, -2], "para": [540, 975, 2.6, 3]},
             atores=[at(PROT, "frente:2", expr="triste", olhar_em=[[0, "centro"]], gira_em=[[0, 0], [1, 10]])]),
 "S12": dict(desfoque_fundo=3, cenario=cen("escritorio", "direita", "dia"), camera={"de": [520, 1230, 1.3, -2], "para": [560, 1250, 1.5, 3]},
             atores=[at(CHEF, "direita:0", expr="rindo", pose="aponta", expr_em=[[.3, "sorriso_largo"]]), at(PROT, "direita:1", expr="triste", olhar_em=[[0, "esq"]])],
             vfx=[{"tipo": "linhas", "em": .2, "x": 495, "y": 830}]),
 "S13": dict(cenario=cen("escritorio", "esquerda", "dia"), desfoque_fundo=8, camera={"de": ROSTO(0, 3.8, rot=-8), "para": ROSTO(0, 4.4, rot=-6)},
             atores=[at(CHEF, "esquerda:0", expr="rindo", fala=True, expr_em=[[.8, "sorriso_largo"]])]),
 "S14": dict(cenario=cen("escritorio", "frente", "dia"), desfoque_fundo=4, camera={"de": BUSTO(0, 1.4, rot=-2), "para": BUSTO(0, 1.65, rot=2)},
             atores=[at(PROT, "frente:1", expr="convencido", pose="explica", fala=True, pose_em=[[T("S14", "gigante"), "bracos_cima"]], expr_em=[[T("S14", "gigante"), "sorriso_largo"]])],
             vfx=[{"tipo": "linhas", "em": T("S14", "gigante"), "x": 244, "y": 720}, {"tipo": "brilho", "em": T("S14", "gigante"), "x": 244, "y": 820, "raio": 300}]),
 "S15": dict(cenario=cen("escritorio", "direita", "dia"), desfoque_fundo=8, camera={"de": ROSTO(0, 3.6, rot=8), "para": ROSTO(0, 4.2, rot=9)},
             atores=[at(PROT, "direita:0", expr="convencido", gira_em=[[0, 0], [.5, 6]], olhar_em=[[0, "dir"], [.6, "centro"]])]),
 # ---- pizzaria, noite ----
 "S16": dict(desfoque_fundo=3, cenario=cen("cidade_noite", "direita", "noite"), camera={"de": [420, 1200, 1.2, -2], "para": [560, 1150, 1.35, 2]},
             atores=[at(PROT, "direita:1", x=-80, para_ancora="direita:1", pose="corre", andando=True, expr="sorriso_largo", dur_mov=.75)],
             vfx=[{"tipo": "linhas", "em": .1, "x": 300, "y": 900, "estilo": "velocidade"}]),
 "S17": dict(cenario=mesa("cidade_noite", "noite", "pizza"), camera={"de": [540, 1100, 1.3, -3], "para": [540, 1380, 1.7, 1]},
             vfx=[{"tipo": "brilho", "em": .5, "x": 540, "y": 1400, "raio": 340}]),
 "S18": dict(cenario=mesa("cidade_noite", "noite", "pizza"), camera={"de": [600, 1420, 2.4, -4], "para": [480, 1400, 2.9, 3]},
             vfx=[{"tipo": "brilho", "em": T("S18", "azeitona"), "x": 540, "y": 1400, "raio": 220}]),
 "S19": dict(cenario=fx("cidade_noite", "frente", "noite", caixa_mov=CM19), camera={"de": [420, 1250, 1.25, 3], "para": [640, 1230, 1.35, -2]},
             atores=[at(PROT, "frente:2", para_ancora="frente:3", pose="corre", andando=True, expr="sorriso_largo", dur_mov=1.2)],
             vfx=[{"tipo": "linhas", "em": .2, "x": 540, "y": 900, "estilo": "velocidade"}]),
 # ---- apartamento (taverna_cozinha), noite ----
 "S20": dict(desfoque_fundo=3, cenario=cen("taverna_cozinha", "frente", "noite"), camera={"de": [540, 1250, 1.3, 0], "para": [540, 1210, 1.5, -3]},
             atores=[at(COLEGA, "frente:0", expr="feliz", pose="acena", expr_em=[[.6, "sorriso_largo"]]), at(PROT, "frente:1", expr="feliz", pose="segura", olhar_em=[[0, "esq"]])],
             props=[caixa_mao("taverna_cozinha", "frente", 1)]),
 "S21": dict(cenario=cen("taverna_cozinha", "direita", "noite"), desfoque_fundo=8, camera={"de": ROSTO(0, 3.7, rot=-7), "para": ROSTO(0, 4.3, rot=-9)},
             atores=[at(COLEGA, "direita:0", expr="sorriso_largo", fala=True, olhar_em=[[0, "centro"], [1.3, "dir"], [1.9, "centro"]], expr_em=[[1.3, "convencido"]])]),
 "S22": dict(cenario=fx("cidade_noite", "frente", "noite", janela=JAN, vapor=True, notas=True), camera={"de": [560, 1100, 1.2, -2], "para": [JX, JY, 2.6, 3]},
             vfx=[{"tipo": "brilho", "em": .3, "x": JX, "y": JY, "raio": 200}]),
 "S23": dict(desfoque_fundo=3, cenario=cen("taverna_cozinha", "direita", "noite"), camera={"de": BUSTO(0, 1.35, rot=2), "para": BUSTO(0, 1.6, rot=-2)},
             atores=[at(PIJ, "direita:0", expr="feliz", pose="comemora", expr_em=[[.5, "sorriso_largo"]]),
                     at(COLEGA, "direita:2", expr="assustado", pose="mao_cabeca", suor=True, olhar_em=[[0, "dir"]])]),
 "S24": dict(cenario=fx("cidade_noite", "frente", "noite", janela=JAN, escurece=[[0, 0], [1.2, 110]]), camera={"de": [540, 1350, 1.15, 0], "para": [JX, JY - 40, 1.9, -3]},
             vfx=[{"tipo": "brilho", "em": .6, "x": JX, "y": JY, "raio": 220}]),
 "S25": dict(cenario=cen("taverna_cozinha", "frente", "noite"), camera={"de": BUSTO(0, 1.4, rot=-3), "para": BUSTO(0, 1.6, rot=1)},
             desfoque_fundo=5, atores=[at(PIJ, "frente:1", expr="feliz", pose="segura", olhar_em=[[0, "centro"]], expr_em=[[.7, "dormindo"], [1.4, "sorriso_largo"]], gira_em=[[0, 0], [.7, -6], [1.4, 4]])],
             props=[caixa_mao("taverna_cozinha", "frente", 1)]),
 "S26": dict(cenario=mesa("taverna_cozinha", "noite", "abre", t0=.2, t1=1.4), camera={"de": [540, 1350, 1.65, -3], "para": [540, 1180, 1.35, 1]}),
 "S27": dict(cenario=mesa("taverna_cozinha", "noite", "vazia"), camera={"de": [540, 1330, 1.5, 2], "para": [468, 1400, 2.6, -3]},
             vfx=[{"tipo": "linhas", "em": T("S27", "azeitona"), "x": 468, "y": 1400, "estilo": "impacto"}]),
 "S28": dict(cenario=mesa("taverna_cozinha", "noite", "vazia"), camera={"de": [520, 1400, 2.2, 3], "para": [612, 1300, 3.2, -4]},
             sfx=[{"em": T("S28", "mosca"), "nome": "pop"}], vfx=[{"tipo": "tremor", "em": T("S28", "mosca"), "forca": 8, "dur": .4}]),
 # ---- explicacao (lousinha) ----
 "S29": dict(cenario=lousa("comeu", t0=.05), camera={"de": [540, 1090, 1.3, -2], "para": [540, 1070, 1.55, 2]},
             vfx=[{"tipo": "linhas", "em": .1, "x": 690, "y": 770}]),
 "S30": dict(cenario=lousa("dobra", t0=.25), camera={"de": [540, 1120, 1.3, 3], "para": [560, 1110, 1.5, -2]}),
 "S31": dict(cenario=lousa("cheia", t0=.1, rotulo=False), camera={"de": [540, 1080, 1.45, -3], "para": [560, 1060, 1.25, 2]},
             vfx=[{"tipo": "brilho", "em": .4, "x": 767, "y": 947, "raio": 200}]),
 "S32": dict(cenario=lousa("dobra", t0=-3), camera={"de": [540, 1180, 1.3, 0], "para": [560, 1200, 1.6, 3]}),
 "S33": dict(cenario=lousa("firme", t0=.25), camera={"de": [600, 1160, 1.8, -3], "para": [540, 1100, 1.4, 1]},
             vfx=[{"tipo": "brilho", "em": 1.3, "x": 773, "y": 887, "raio": 180}]),
 "S34": dict(cenario=lousa("cheia", t0=0), camera={"de": [540, 1050, 1.4, 2], "para": [540, 1000, 1.7, -2]},
             vfx=[{"tipo": "linhas", "em": .2, "x": 540, "y": 870}]),
 # ---- o colega no sofa e o grito ----
 "S35": dict(desfoque_fundo=3, cenario=cen("taverna_cozinha", "direita", "noite"), camera={"de": [620, 1180, 1.3, 2], "para": [680, 1160, 1.55, -2]},
             atores=[at(COLEGA, "direita:1", expr="dormindo", ancora_dy=110), at(PIJ, "direita:0", expr="desconfiado", pose="aponta", espelhar=True, olhar_em=[[0, "dir"]])],
             props=[{"tipo": "sofa", "w": 600, "x": anc("taverna_cozinha", "direita", 1)[0], "y": anc("taverna_cozinha", "direita", 1)[1] + 150}]),
 "S36": dict(cenario=cen("taverna_cozinha", "direita", "noite"), desfoque_fundo=8, camera={"de": ROSTO(0, 3.6, rot=6), "para": ROSTO(0, 4.4, rot=8)},
             atores=[at(COLEGA, "direita:1", expr="dormindo", ancora_dy=110, gira_em=[[0, 0], [1, 5]])],
             props=[{"tipo": "sofa", "w": 600, "x": anc("taverna_cozinha", "direita", 1)[0], "y": anc("taverna_cozinha", "direita", 1)[1] + 150},
                    {"tipo": "queijo", "w": 46, "x": anc("taverna_cozinha", "direita", 1)[0], "y": 0, "_queijo": True}]),
 "S37": dict(cenario=cen("taverna_cozinha", "direita", "noite"), desfoque_fundo=8, camera={"de": ROSTO(0, 4.4, rot=-6), "para": ROSTO(0, 4.0, rot=-8)},
             atores=[at(COLEGA, "direita:1", expr="dormindo", ancora_dy=110, expr_em=[[.45, "desconfiado"]], olhar_em=[[.45, "esq"]])],
             props=[{"tipo": "sofa", "w": 600, "x": anc("taverna_cozinha", "direita", 1)[0], "y": anc("taverna_cozinha", "direita", 1)[1] + 150},
                    {"tipo": "queijo", "w": 46, "x": anc("taverna_cozinha", "direita", 1)[0], "y": 0, "_queijo": True}]),
 "S38": dict(cenario=cen("taverna_cozinha", "frente", "noite"), desfoque_fundo=8, camera={"de": ROSTO(0, 3.6, rot=9), "para": ROSTO(0, 4.4, rot=7)},
             atores=[at(PIJ, "frente:1", expr="bravo", rosto=ROXO, vapor=True, expr_em=[[.3, "bravo"]], gira_em=[[0, 0], [.6, -5]])],
             vfx=[{"tipo": "tremor", "em": .2, "forca": 6, "dur": .8}, {"tipo": "linhas", "em": .3, "x": 244, "y": 600, "estilo": "impacto"}]),
 "S39": dict(desfoque_fundo=3, cenario=cen("taverna_cozinha", "esquerda", "noite"), camera={"de": [560, 1200, 1.3, -2], "para": [560, 1180, 1.6, 3]},
             atores=[at(PIJ, "esquerda:0", expr="bravo", rosto=ROXO, vapor=True, pose="cintura", pose_em=[[T("S39", "grito"), "bracos_cima"]], expr_em=[[T("S39", "grito"), "chocado"]]),
                     at(COLEGA, "esquerda:2", expr="dormindo", expr_em=[[T("S39", "grito"), "assustado"]], pose_em=[[T("S39", "grito"), "maos_rosto"]], suor=True)],
             vfx=[{"tipo": "linhas", "em": T("S39", "grito"), "x": 586, "y": 700, "estilo": "impacto"}, {"tipo": "tremor", "em": T("S39", "grito"), "forca": 18, "dur": .5}]),
 "S40": dict(cenario=fx("taverna_cozinha", "esquerda", "noite", racha={"t0": .45, "rect": JAN_TAV}), camera={"de": [380, 1050, 1.35, 0], "para": [240, 880, 2.3, 5]},
             vfx=[{"tipo": "tremor", "em": 0, "forca": 14, "dur": 1.3}, {"tipo": "linhas", "em": .45, "x": 113, "y": 836, "estilo": "impacto"}]),
 # ---- climax: o vidro explode pra fora do predio; a mosca foge com a azeitona ----
 "S41": dict(transicao="flash", cenario=fx("cidade_noite", "frente", "noite", janela=JAN, explode=T("S41", "explodiu") - .05), camera={"de": [JX, JY, 2.5, 0], "para": [JX - 20, JY + 30, 1.8, -5]},
             vfx=[{"tipo": "explosao", "em": T("S41", "explodiu"), "x": JX, "y": JY, "tam": 300}, {"tipo": "tremor", "em": T("S41", "explodiu"), "forca": 24, "dur": .8}]),
 "S42": dict(cenario=fx("cidade_noite", "frente", "noite", janela=JAN, explode=-5, mosca={"t0": .05, "de": [JX * 1.5 + 20, JY * 1.5 + 40], "para": [560, 760], "dur": 1.9, "tam0": 30, "tam1": 190}),
             camera={"de": [JX, JY, 2.6, 2], "para": [470, 600, 1.55, 6]},
             vfx=[{"tipo": "tremor", "em": T("S42", "azeitona"), "forca": 16, "dur": .5}, {"tipo": "linhas", "em": T("S42", "azeitona"), "x": 373, "y": 560, "estilo": "impacto"},
                  {"tipo": "brilho", "em": T("S42", "azeitona"), "x": 373, "y": 560, "raio": 260}],
             sfx=[{"em": T("S42", "azeitona"), "nome": "impacto"}]),
}
for k in ("S36", "S37"):   # queijo no bigode do colega (na boca do boneco sentado)
    xq, yq, eq = anc("taverna_cozinha", "direita", 1); Hq = 359 * eq
    for pr in P[k]["props"]:
        if pr.pop("_queijo", False): yb = yq + 110 + 2; pr["y"] = round(yb); pr["x"] = round(xq); pr["elev"] = round(yb - (yq + 110 - Hq + .36 * Hq))
shots = []
for k in sorted(P, key=lambda k: INI[k]):
    sh = P[k]; sh["inicio"] = INI[k]; sh["id"] = k; sh.setdefault("limitar_camera", True); shots.append(sh)
cfg = {"audio": "voz.mp3", "palavras": "palavras.json", "extras": "extras_placas_3d.py", "volume_sfx": .25, "shots": shots, "v4": True,
       # entardecer na rua -> dia no escritorio -> tarde passando -> noite na pizzaria -> interior do apartamento -> noite no climax
       "arco": [[0, "entardecer"], [INI["S05"], "dia"], [INI["S11"], "entardecer"], [INI["S16"], "noite"], [INI["S20"], "interior"], [INI["S35"], "noite"]]}
json.dump(cfg, open("projeto.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
fim = pal[-1]["end"] + .3
durs = [round((shots[i + 1]["inicio"] if i + 1 < len(shots) else fim) - s["inicio"], 2) for i, s in enumerate(shots)]
print("planos", len(shots), "media", round(sum(durs) / len(durs), 2), "max", max(durs), [s["id"] for s, d in zip(shots, durs) if d > 3.5])
