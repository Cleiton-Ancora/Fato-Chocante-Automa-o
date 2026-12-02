# Video-teste do Bloco 6: "Por que os pagodes do Japao nao caem" (Modelo Virada, motor V3.1 + fundos 3D).
# Gera palavras.json (tempos reais da voz em voz_palavras.json, alinhados ao roteiro) e projeto.json.
# Cada [ID] no roteiro marca o inicio de um plano na palavra seguinte. Atores posicionados por "ancora" (calibracao).
import json, re, os, difflib, unicodedata

ROTEIRO = """
[S01] O carpinteiro [S01B] ergueu uma torre [S01C] de cinco andares [S02] e deixou o tronco do meio solto.
[S03] Os outros caíram na risada.
[S04] "Pilar solto? [S05] Isso cai no primeiro tremor!"
[S06] No Japão, a terra treme o tempo todo.
[S07] E mesmo assim ele não pregou um andar no outro. [S08] Cada um só apoiado no de baixo.
[S09] Séculos depois, Tóquio quis mostrar que era moderna.
[S10] No bairro do pagode, Asakusa, [S11] subiu um arranha-céu de tijolo. [S12] Doze andares. O primeiro elevador elétrico do Japão.
[S13] Pesado, rígido, reforçado com aço.
[S14] "Isso sim é construção!"
[S15] O velho pagode de madeira ficou ali do lado, [S16] parecendo brinquedo.
[S17] Até que, em 1923, [S18] veio o grande terremoto de Kanto.
[S19] O chão sacudiu Tóquio inteira.
[S20] A torre de tijolo ficou dura, travada... [S21] e começou a rachar.
[S22] E o pagode? Começou a dançar.
[S23] Sabe por quê? [S24] Andar solto não briga com o tremor.
[S25] Cada andar balança pro lado contrário do vizinho, feito uma cobra.
[S26] E o tronco do meio, o shinbashira, [S27] não deixa nenhum andar ir longe demais.
[S28] Em 1.400 anos, [S29] só dois pagodes caíram por terremoto no Japão.
[S30] Já a torre moderna não teve essa sorte.
[S31] O topo dela se partiu inteiro... [S32] e despencou lá de cima.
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
    elif j2 > j1:   # "1923" x "mil novecentos e vinte e tres": divide o intervalo
        st, en = tr[j1]["start"], tr[j2 - 1]["end"]; n = i2 - i1
        for k in range(n): mapa[i1 + k] = (st + (en - st) * k / n, st + (en - st) * (k + 1) / n)
pal = []
for i, w in enumerate(words):
    st, en = mapa.get(i, (pal[-1]["end"] if pal else 0, (pal[-1]["end"] if pal else 0) + .2))
    pal.append({"w": w, "start": round(st, 3), "end": round(en, 3)})
json.dump(pal, open("palavras.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
INI = {v: (0.0 if k == 0 else round(pal[k]["start"] - .04, 3)) for k, v in marks.items()}

# ---- elenco (mesma roupa a historia toda) ----
CARP = dict(chapeu="bandana", cor_chapeu=[235, 235, 228], roupa=[40, 62, 125], detalhe="cinto", seed=1)
RI1 = dict(chapeu="cabelo", roupa=[150, 92, 50], detalhe="botoes", seed=2)
RI2 = dict(chapeu="bandana", cor_chapeu=[190, 40, 40], roupa=[70, 112, 70], detalhe="cinto", seed=3)
ENG = dict(chapeu="cartola", cor_chapeu=[35, 35, 40], roupa=[85, 85, 100], detalhe="gravata", bigode=True, seed=4)
POV = dict(chapeu="bone", cor_chapeu=[60, 60, 72], roupa=[175, 140, 90], detalhe="botoes", seed=5)
def at(base, anc, **kw): d = dict(base); d["ancora"] = anc; d.update(kw); return d
BUSTO = lambda i, z, **kw: dict({"ator": i, "parte": "busto", "zoom": z}, **kw)
ROSTO = lambda i, z, **kw: dict({"ator": i, "parte": "rosto", "zoom": z}, **kw)
def cen(nome, ang, hora="dia"): return {"tipo": "placa3d", "nome": nome, "angulo": ang, "hora": hora}
ANIM = lambda **kw: dict({"tipo": "asakusa_anim", "nome": "asakusa", "angulo": "alto"}, **kw)
DIAG = lambda modo: {"tipo": "diagrama", "modo": modo}
def obj(nome, x, y, larg, vista="frente", **kw): x, y, larg = (900 if x > 540 else 180), 1640, larg * .55; return dict({"tipo": "objeto3d", "nome": nome, "vista": vista, "largura": larg, "x": x, "y": y, "frente": True, "desfoque": 6}, **kw)
TORRE_X, PAG_X = 700, 320   # x (projeto) dos predios no angulo 'alto'

P = {
 "S01": dict(cenario=cen("oriente", "frente"), entrada="snap", camera={"de": BUSTO(0, 1.9, rot=-6), "para": BUSTO(0, 2.25, rot=-2)},
             atores=[at(CARP, "frente:1", expr="convencido", pose="martela", expr_em=[[.45, "sorriso_largo"]])],
             props=[{"tipo": "tronco", "x": 760, "y": 1513, "h": 1150, "w": 150}],
             vfx=[{"tipo": "linhas", "em": .05, "x": 600, "y": 900}], sfx=[{"em": 0, "nome": "impacto"}, {"em": .4, "nome": "pop"}]),
 "S01B": dict(cenario=ANIM(modo="parado"), camera={"de": [PAG_X, 1500, 2.2, 4], "para": [PAG_X, 900, 1.6, -2]}),
 "S01C": dict(cenario=DIAG("monta"), camera={"de": [540, 900, 1.5, -3], "para": [540, 840, 1.25, 1]}, vfx=[{"tipo": "linhas", "em": .1, "x": 540, "y": 700}]),
 "S02": dict(transicao="corte", cenario=DIAG("solto"), camera={"de": [540, 880, 1.2], "para": [540, 840, 1.45]}),
 "S03": dict(transicao="whip", cenario=cen("oriente", "direita"), camera={"de": [430, 1040, 1.3, 2], "para": [440, 1020, 1.45, -2]},
             atores=[at(RI1, "direita:0", expr="rindo", pose="cintura", expr_em=[[.4, "sorriso_largo"]]), at(RI2, "direita:1", expr="rindo", pose="aponta", pose_em=[[.6, "mao_cabeca"]])],
             vfx=[{"tipo": "linhas", "em": .2, "x": 353, "y": 900}], props=[obj("barril", 960, 1980, 620)]),
 "S04": dict(cenario=cen("oriente", "esquerda"), desfoque_fundo=8, camera={"de": ROSTO(0, 3.8, rot=8), "para": ROSTO(0, 4.3, rot=6)},
             atores=[at(RI1, "esquerda:0", expr="rindo", fala=True, olhar_em=[[0, "dir"], [.7, "centro"]])]),
 "S05": dict(cenario=cen("oriente", "frente"), camera={"de": BUSTO(0, 1.35, rot=-4), "para": BUSTO(0, 1.55, rot=-2)},
             atores=[at(RI2, "frente:0", expr="convencido", pose="dedo_riste", fala=True, expr_em=[[.9, "rindo"]]), at(CARP, "frente:3", expr="desconfiado", olhar_em=[[0, "esq"]])],
             props=[obj("caixote", 120, 1990, 640, "tres_quartos")]),
 "S06": dict(transicao="whip", cenario=cen("oriente", "esquerda"), camera={"de": [600, 1020, 1.2, 0], "para": [610, 1040, 1.3, 3]},
             vfx=[{"tipo": "tremor", "em": .2, "forca": 12, "dur": 2.2}, {"tipo": "poeira"}],
             atores=[at(RI1, "esquerda:0", expr="assustado", pose="maos_rosto", suor=True), at(CARP, "esquerda:1", expr="convencido", pose="cruzado")]),
 "S07": dict(cenario=cen("oriente", "direita"), camera={"de": BUSTO(0, 1.5, rot=3), "para": BUSTO(0, 1.7, rot=1)},
             atores=[at(CARP, "direita:0", expr="convencido", pose="ergue", pose_em=[[1.0, "dedo_riste"]], olhar_em=[[0, "dir"], [1.0, "centro"]])],
             props=[obj("caixote", 980, 1990, 640)]),
 "S08": dict(transicao="corte", cenario=DIAG("monta"), camera={"de": [540, 860, 1.15], "para": [540, 840, 1.3]}),
 "S09": dict(transicao="dissolve", cenario=cen("asakusa", "frente"), camera={"de": [540, 1000, 1.05], "para": [570, 980, 1.2]},
             atores=[at(ENG, "frente:1", x=1020, para_ancora="frente:1", andando=True, expr="convencido", dur_mov=2.0)]),
 "S10": dict(cenario=cen("asakusa", "frente"), camera={"de": [540, 1050, 1.1, -2], "para": [470, 880, 1.55, 1]}),
 "S11": dict(cenario=ANIM(modo="parado"), camera={"de": [TORRE_X, 1250, 1.75], "para": [TORRE_X, 780, 1.75]}),
 "S12": dict(cenario=cen("asakusa", "direita"), camera={"de": BUSTO(0, 1.5, rot=-3, dx=120), "para": BUSTO(0, 1.6, dx=130)},
             atores=[at(ENG, "direita:0", expr="sorriso_largo", pose="explica", expr_em=[[1.2, "convencido"]])],
             props=[{"tipo": "placa", "texto": "ELEVADOR\nELÉTRICO", "x": 610, "y": 900, "escala": .6, "em": 1.0, "pop": True}, obj("lampiao", 980, 1960, 420)],
             vfx=[{"tipo": "linhas", "em": 1.0, "x": 610, "y": 860}]),
 "S13": dict(cenario=ANIM(modo="parado"), camera={"de": [TORRE_X, 980, 2.4, -3], "para": [TORRE_X, 900, 2.7, 0]}),
 "S14": dict(cenario=cen("asakusa", "esquerda"), desfoque_fundo=8, camera={"de": ROSTO(0, 3.8, rot=-8), "para": ROSTO(0, 4.4, rot=-6)},
             atores=[at(ENG, "esquerda:0", expr="convencido", fala=True, expr_em=[[.5, "sorriso_largo"]])],
             vfx=[{"tipo": "linhas", "em": .5, "x": 727, "y": 900}]),
 "S15": dict(cenario=cen("asakusa", "frente"), camera={"de": [700, 700, 1.6], "para": [300, 760, 1.6]}, vfx=[{"tipo": "brilho", "em": .3, "x": 330, "y": 640, "raio": 260}]),
 "S16": dict(cenario=cen("asakusa", "direita"), camera={"de": [420, 1020, 1.35, 3], "para": [430, 1000, 1.5, 0]},
             atores=[at(ENG, "direita:0", expr="rindo", pose="aponta", espelhar=True, pose_em=[[.8, "comemora"]]), at(POV, "direita:1", expr="rindo", pose="cintura", expr_em=[[.5, "sorriso_largo"]])],
             props=[obj("barril", 980, 1980, 620)]),
 "S17": dict(transicao="whip", cenario=cen("asakusa", "esquerda"), camera={"de": BUSTO(0, 1.55, rot=3), "para": BUSTO(0, 1.75, rot=0)},
             atores=[at(POV, "esquerda:0", expr="neutro", olhar_em=[[0, "esq"], [1.2, "dir"]], expr_em=[[1.6, "desconfiado"]])],
             props=[obj("caixote", 120, 1990, 640, "tres_quartos")]),
 "S18": dict(transicao="flash", cenario=cen("asakusa", "frente"), camera={"de": [540, 1000, 1.05, -3], "para": [540, 980, 1.3, 3]},
             vfx=[{"tipo": "tremor", "em": 0, "forca": 16, "dur": 2.2}, {"tipo": "poeira"}]),
 "S19": dict(cenario=cen("asakusa", "frente"), camera={"de": [540, 1020, 1.15, -3], "para": [540, 1040, 1.25, 3]},
             atores=[at(POV, "frente:0", x=160, para_ancora="frente:0", andando=True, expr="assustado", suor=True, dur_mov=1.8),
                     at(ENG, "frente:3", expr="chocado", pose="maos_rosto", expr_em=[[.8, "assustado"]])],
             vfx=[{"tipo": "tremor", "em": 0, "forca": 18, "dur": 2.0}, {"tipo": "poeira"}, {"tipo": "linhas", "em": .3, "x": 880, "y": 960, "estilo": "impacto"}],
             props=[obj("lampiao", 990, 1950, 430)]),
 "S20": dict(cenario=ANIM(modo="tremor", amp=20, amp_torre=4), camera={"de": [TORRE_X, 920, 2.0], "para": [TORRE_X, 880, 2.3]},
             vfx=[{"tipo": "tremor", "em": 0, "forca": 8, "dur": 3}]),
 "S21": dict(cenario=ANIM(modo="tremor", amp=20, amp_torre=6, rachar=[.25, 1.0]), camera={"de": [TORRE_X, 860, 3.0, 2], "para": [TORRE_X, 860, 3.6, -2]},
             vfx=[{"tipo": "tremor", "em": 0, "forca": 10, "dur": 2}, {"tipo": "poeira"}]),
 "S22": dict(cenario=ANIM(modo="tremor", amp=36, amp_torre=4, rachar=[0, .1]), camera={"de": [PAG_X, 1100, 1.5], "para": [PAG_X, 1060, 1.7]}),
 "S23": dict(cenario=cen("oriente", "frente"), camera={"de": BUSTO(0, 1.9, rot=6), "para": BUSTO(0, 2.2, rot=8)},
             atores=[at(CARP, "frente:1", expr="convencido", pose="cruzado", gira_em=[[0, 0], [.4, 6]])]),
 "S24": dict(transicao="dissolve", cenario=DIAG("balanca"), camera={"de": [540, 880, 1.15], "para": [540, 860, 1.25]}),
 "S25": dict(cenario=DIAG("balanca"), camera={"de": [540, 820, 1.4, -3], "para": [540, 800, 1.55, 2]}, vfx=[{"tipo": "tremor", "em": 0, "forca": 5, "dur": 3}]),
 "S26": dict(cenario=DIAG("pilar"), camera={"de": [540, 860, 1.25], "para": [540, 840, 1.4]}, vfx=[{"tipo": "brilho", "em": .5, "x": 540, "y": 800, "raio": 300}],
             texto_tela={"texto": "SHINBASHIRA", "em": .9, "y": 300, "tam": 70}),
 "S27": dict(cenario=DIAG("pilar"), camera={"de": [540, 700, 1.9, 3], "para": [540, 1000, 1.5, -2]}, vfx=[{"tipo": "linhas", "em": .3, "x": 540, "y": 800}]),
 "S28": dict(transicao="whip", cenario=cen("oriente", "frente"), camera={"de": [560, 1000, 1.25], "para": [560, 990, 1.4]},
             atores=[at(RI2, "frente:2", expr="desconfiado", expr_em=[[.6, "chocado"]]), at(RI1, "frente:0", expr="neutro", expr_em=[[.7, "chocado"]], pose_em=[[.7, "maos_rosto"]]),
                     at(CARP, "frente:1", expr="convencido", pose="cruzado")],
             vfx=[{"tipo": "linhas", "em": .7, "x": 239, "y": 920}]),
 "S29": dict(cenario=cen("oriente", "direita"), camera={"de": BUSTO(0, 1.6, rot=-4), "para": BUSTO(0, 1.85, rot=-6)},
             atores=[at(CARP, "direita:0", expr="convencido", pose="cruzado", pose_em=[[1.5, "comemora"]], expr_em=[[1.5, "sorriso_largo"]])],
             props=[obj("sino", 980, 1960, 460)]),
 "S30": dict(transicao="whip", cenario=ANIM(modo="tremor", amp=24, amp_torre=8, rachar=[0, .1]), camera={"de": [620, 960, 1.3, 3], "para": [640, 930, 1.45, -3]},
             vfx=[{"tipo": "tremor", "em": 0, "forca": 14, "dur": 2.3}, {"tipo": "poeira"}],
             atores=[at(ENG, "alto:2", expr="assustado", pose="maos_rosto", suor=True)]),
 "S31": dict(cenario=ANIM(modo="queda", amp=24, amp_torre=8, rachar=[0, .1], queda={"em": .8, "dur": 1.15, "th0": 0, "th1": 9, "dy0": 0, "dy1": 40}),
             camera={"de": [TORRE_X, 900, 1.9, 0], "para": [TORRE_X, 880, 2.1, 4]}, vfx=[{"tipo": "tremor", "em": .8, "forca": 12, "dur": 1.2}]),
 "S32": dict(transicao="flash", cenario=ANIM(modo="queda", amp=26, amp_torre=8, rachar=[0, .1], queda={"em": 0, "dur": 1.35, "th0": 9, "th1": 70, "dy0": 40, "dy1": 1300, "dx1": 160}),
             camera={"de": [640, 1000, 1.3, 0], "para": [630, 1040, 1.2, 4]},
             vfx=[{"tipo": "desabamento", "em": .35, "dur": 1.6, "material": "tijolo", "x": 760, "largura": 640, "chao": 1500, "pecas": 26},
                  {"tipo": "tremor", "em": .3, "forca": 24, "dur": 1.5}, {"tipo": "poeira"}, {"tipo": "explosao", "em": .9, "x": 760, "y": 1380, "tam": 420}]),
}
shots = []
for k in sorted(P, key=lambda k: INI[k]):
    sh = P[k]; sh["inicio"] = INI[k]; sh["id"] = k; sh.setdefault("limitar_camera", True); shots.append(sh)
cfg = {"audio": "voz.mp3", "palavras": "palavras.json", "extras": "extras_placas_3d.py", "volume_sfx": .25, "shots": shots, "v4": True,
       # arco de luz: passado dourado -> Toquio moderna de dia -> terremoto (ceu de poeira) -> explicacao -> incendio de Kanto no climax
       "arco": [[0, "entardecer"], [INI["S09"], "dia"], [INI["S18"], "tempestade"], [INI["S24"], "interior"], [INI["S28"], "entardecer"], [INI["S30"], "fogo"]]}
json.dump(cfg, open("projeto.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
durs = [round((shots[i + 1]["inicio"] if i + 1 < len(shots) else 66.53) - s["inicio"], 2) for i, s in enumerate(shots)]
print("planos", len(shots), "media", round(sum(durs) / len(durs), 2), "max", max(durs), [s["id"] for s, d in zip(shots, durs) if d > 3.5])
