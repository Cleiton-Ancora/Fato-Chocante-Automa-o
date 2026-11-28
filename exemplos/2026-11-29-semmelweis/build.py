# Gera palavras.json (tempos estimados, sem audio) e projeto.json do video "O medico que mandou lavar as maos".
# Cada [ID] no roteiro marca o inicio de um plano na palavra seguinte.
import json, re

DUR_ALVO = 65.0

ROTEIRO = """
[A1] Ele obrigou os médicos a [A2] lavarem as mãos com cloro. [B1] E foi chamado de louco.
[C1] Viena, 1847. [C2] Na ala dos médicos, [D1] uma em cada dez mães [D2] morria depois do parto.
[E1] Na ala das parteiras, bem menos.
[F1] As grávidas imploravam de joelhos [F2] pra não ir pros médicos. [F3] Algumas preferiam parir na rua.
[G1] Até que um jovem doutor [G2] reparou num detalhe.
[H1] Os médicos vinham direto [H2] da sala de autópsia. [I1] E iam fazer parto [I2] sem lavar a mão.
[J1] Então ele colocou [J2] uma bacia de cloro na porta.
[K1] "Ninguém entra sem lavar."
[L1] Os médicos riram. [M1] "Agora a culpa é da nossa mão?"
[N1] Só que as mortes despencaram. [N2] De dezoito por cento pra pouco mais de um, no ano seguinte.
[P1] E mesmo assim, o chefe não aceitou. [Q1] Ele perdeu o cargo, [R1] foi ridicularizado [S1] e morreu num hospício.
[T1] Sabe por quê? [U1] Ninguém nunca tinha visto um germe. [U2] Nem ele.
[V1] Ele estava certo, mas não tinha como provar [V2] o que estava matando.
[W1] Anos depois, o microscópio [W2] mostrou o assassino invisível.
[X0] O louco do cloro estava certo. [X1] E hoje, todo hospital do mundo [Y1] tem uma pia na porta.
"""

# ---- tempos (ritmo de narracao ~2,6 palavras/s, pausas em pontuacao) ----
toks = ROTEIRO.split(); marks = {}; words = []
for tk in toks:
    m = re.fullmatch(r"\[(\w+)\]", tk)
    if m: marks[len(words)] = m.group(1); continue
    words.append(tk)
def peso(w):
    l = len(re.sub(r"\W", "", w)); p = .16 + .052 * l
    if w.endswith((".", "?", "!")): p += .42
    elif w.endswith((",", ":")): p += .2
    return p
import os, difflib, unicodedata
def norm(w): return re.sub(r"\W", "", unicodedata.normalize("NFD", w.lower()).encode("ascii", "ignore").decode())
if os.path.exists("voz_palavras.json"):
    # tempos reais da transcricao do ElevenLabs, alinhados as palavras do roteiro (numeros escritos por extenso na voz)
    tr = [x for x in json.load(open("voz_palavras.json", encoding="utf-8")) if norm(x["w"])]
    a = [norm(w) for w in words]; b = [norm(x["w"]) for x in tr]
    mapa = {}
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1): mapa[i1 + k] = (tr[j1 + k]["start"], tr[j1 + k]["end"])
        elif j2 > j1:  # bloco diferente (ex.: 1847 x mil oitocentos...): divide o intervalo
            st, en = tr[j1]["start"], tr[j2 - 1]["end"]; n = i2 - i1
            for k in range(n): mapa[i1 + k] = (st + (en - st) * k / n, st + (en - st) * (k + 1) / n)
    pal = []
    for i, w in enumerate(words):
        if i in mapa: st, en = mapa[i]
        else: st = pal[-1]["end"] if pal else 0; en = st + .2
        pal.append({"w": w, "start": round(st, 3), "end": round(en, 3)})
else:
    tot = sum(peso(w) for w in words); esc = (DUR_ALVO - .5) / tot
    pal, t = [], .15
    for w in words:
        d = peso(w) * esc; fala = d - (.42 * esc if w.endswith((".", "?", "!")) else .2 * esc if w.endswith((",", ":")) else 0)
        pal.append({"w": w, "start": round(t, 3), "end": round(t + max(.12, fala - .03), 3)}); t += d
json.dump(pal, open("palavras.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
inicio = {mk: (0.0 if i == 0 else pal[i]["start"] - .04) for i, mk in marks.items()}

# ---- elenco ----
DR = dict(chapeu="cabelo", cor_chapeu=[95, 60, 35], roupa=[55, 70, 115], detalhe="gravata", bigode=True, seed=1)
MED = dict(chapeu="cartola", cor_chapeu=[35, 35, 40], roupa=[45, 45, 52], detalhe="botoes", seed=2)
MED2 = dict(MED, chapeu="coco", bigode=True, seed=3)
CHEFE = dict(chapeu="cartola", cor_chapeu=[30, 30, 34], roupa=[35, 35, 40], bigode=True, detalhe="botoes", seed=4)
GRAV = dict(chapeu="bandana", cor_chapeu=[235, 225, 215], roupa=[185, 120, 165], largura_corpo=250, seed=5)
PART = dict(chapeu="bandana", cor_chapeu=[245, 245, 245], roupa=[70, 110, 170], detalhe="avental", seed=6)
def at(base, **kw): d = dict(base); d.update(kw); return d
ROSTO = lambda i, z, **kw: dict({"ator": i, "parte": "rosto", "zoom": round(z * 1.4, 2)}, **kw)
CORPO = lambda i, z, **kw: dict({"ator": i, "parte": "corpo", "zoom": z}, **kw)

P = {}
P["A1"] = dict(cenario={"tipo": "porta"}, camera={"de": CORPO(0, 2.7, dx=40), "para": ROSTO(0, 2.6)},
               atores=[at(DR, x=430, y=1700, escala=1.15, expr="convencido", pose="segura", olhar="dir")],
               props=[{"tipo": "bacia", "x": 760, "y": 1720, "escala": 1.0}])
P["A2"] = dict(transicao="corte", cenario={"tipo": "maos"}, camera={"de": [540, 1050, 1.25], "para": [540, 1080, 1.45]})
P["B1"] = dict(transicao="whip", cenario={"tipo": "porta"}, camera={"de": [540, 1250, 1.45, -2], "para": [540, 1230, 1.7, 2]},
               atores=[at(MED, x=280, y=1640, expr="rindo", pose="aponta"), at(CHEFE, x=540, y=1600, escala=1.05, expr="rindo", pose="cintura"),
                       at(MED2, x=800, y=1640, expr="rindo", pose="aponta", espelhar=True)])
P["C1"] = dict(transicao="dissolve", cenario={"tipo": "viena", "luz": "por_do_sol"}, camera={"de": [540, 1000, 1.05], "para": [540, 940, 1.2]},
               texto_tela={"texto": "VIENA, 1847", "em": 0.2, "y": 330, "tam": 80})
P["C2"] = dict(transicao="corte", cenario={"tipo": "porta", "placa": "ALA DOS MÉDICOS"}, camera={"de": [540, 980, 1.4], "para": [540, 940, 1.6]},
               atores=[at(MED, x=800, y=1500, escala=.75, expr="convencido", pose="cruzado", espelhar=True)])
P["D1"] = dict(transicao="corte", cenario={"tipo": "enfermaria", "luz": "fria"}, camera={"de": [540, 1150, 1.15], "para": [540, 1120, 1.35]},
               texto_tela={"texto": "1 EM CADA 10", "em": 0.3, "y": 360, "tam": 96}, luz_cor="fria")
P["D2"] = dict(transicao="corte", cenario={"tipo": "enfermaria", "luz": "noite"}, desfoque_fundo=6, camera={"de": [440, 1300, 2.2, 3], "para": [520, 1330, 2.6, 0]},
               atores=[at(MED2, x=540, y=1700, escala=.9, expr="triste", pose="normal")], luz_cor="noite")
P["E1"] = dict(transicao="whip", cenario={"tipo": "enfermaria", "luz": "quente"}, camera={"de": [540, 1300, 1.5], "para": [560, 1280, 1.75]},
               atores=[at(PART, x=380, y=1680, expr="feliz", pose="explica"), at(GRAV, x=720, y=1690, expr="feliz", espelhar=True)], luz_cor="quente")
P["F1"] = dict(transicao="corte", cenario={"tipo": "porta", "placa": "ALA DOS MÉDICOS", "parede": [150, 130, 105]}, desfoque_fundo=7,
               camera={"de": ROSTO(0, 2.4), "para": ROSTO(0, 3.0, rot=-2)},
               atores=[at(GRAV, x=540, y=1760, expr="triste", pose="segura", suor=True, fala=True)])
P["F2"] = dict(transicao="corte", cenario={"tipo": "porta", "placa": "ALA DOS MÉDICOS"}, camera={"de": [540, 1200, 1.4], "para": [540, 1180, 1.6]},
               atores=[at(MED, x=540, y=1600, expr="convencido", pose="cruzado"), at(GRAV, x=300, y=1760, escala=.9, expr="assustado", pose="segura", olhar="dir")])
P["F3"] = dict(transicao="whip", cenario={"tipo": "viena", "luz": "noite"}, camera={"de": [540, 1250, 1.5], "para": [520, 1230, 1.75]},
               atores=[at(GRAV, x=760, y=1720, para=[420, 1730], expr="assustado", pose="segura", andando=True, suor=True)], luz_cor="noite")
P["G1"] = dict(transicao="dissolve", cenario={"tipo": "enfermaria", "luz": "noite"}, desfoque_fundo=8,
               camera={"de": CORPO(0, 1.8), "para": ROSTO(0, 3.2)}, atores=[at(DR, x=540, y=1700, expr="pensando", pose="mao_cabeca", olhar="esq")], luz_cor="noite")
P["G2"] = dict(transicao="corte", cenario={"tipo": "enfermaria", "luz": "noite"}, camera={"de": [540, 1250, 1.3], "para": [540, 1230, 1.5]},
               atores=[at(MED, x=300, y=1650, para=[560, 1640], expr="neutro", andando=True), at(DR, x=840, y=1690, escala=.9, expr="desconfiado", olhar="esq", espelhar=True)], luz_cor="noite")
P["H2"] = dict(transicao="corte", cenario={"tipo": "autopsia"}, camera={"de": [560, 1300, 1.8, -3], "para": [540, 1290, 2.1, 0]}, luz_cor="fria",
               atores=[at(MED2, x=690, y=1500, escala=.85, expr="convencido", pose="explica", espelhar=True)])
P["H1"] = dict(transicao="whip", cenario={"tipo": "autopsia"}, camera={"de": [540, 1100, 1.15], "para": [540, 1080, 1.3]},
               atores=[at(MED, x=300, y=1500, escala=.85, expr="neutro", pose="explica"), at(MED2, x=790, y=1500, escala=.85, expr="convencido", espelhar=True)], luz_cor="fria")
P["I1"] = dict(transicao="corte", cenario={"tipo": "porta"}, camera={"de": [480, 1250, 1.5], "para": [600, 1230, 1.6]},
               atores=[at(MED, x=180, y=1720, para=[620, 1700], escala=1.0, expr="convencido", andando=True)])
P["I2"] = dict(transicao="corte", cenario={"tipo": "maos", "sujas": True, "fundo": [80, 50, 50]}, camera={"de": [540, 1050, 1.3], "para": [540, 1020, 1.6]})
P["J1"] = dict(transicao="whip", cenario={"tipo": "porta"}, camera={"de": [540, 1300, 1.35], "para": [580, 1300, 1.55]},
               atores=[at(DR, x=400, y=1720, escala=1.1, expr="convencido", pose="segura", olhar="dir")],
               props=[{"tipo": "bacia", "x": 760, "y": 1740, "escala": 1.0, "em": 0.4, "pop": True}])
P["J2"] = dict(transicao="corte", cenario={"tipo": "maos"}, camera={"de": [540, 1150, 1.05], "para": [540, 1120, 1.3]}, sfx=[{"em": 0.1, "nome": "pop"}])
P["K1"] = dict(transicao="corte", cenario={"tipo": "porta"}, desfoque_fundo=7,
               camera={"de": ROSTO(0, 2.6), "para": ROSTO(0, 3.3)}, atores=[at(DR, x=540, y=1720, expr="bravo", pose="aponta", fala=True)])
P["L1"] = dict(transicao="corte", cenario={"tipo": "porta"}, camera={"de": [540, 1250, 1.5, 3], "para": [540, 1240, 1.75, -3], "tremor": 4},
               atores=[at(MED, x=270, y=1650, expr="rindo", pose="aponta"), at(CHEFE, x=540, y=1610, expr="rindo", pose="cintura"),
                       at(MED2, x=810, y=1650, expr="rindo", pose="aponta", espelhar=True)])
P["M1"] = dict(transicao="corte", cenario={"tipo": "porta"}, desfoque_fundo=7,
               camera={"de": ROSTO(0, 2.6, rot=2), "para": ROSTO(0, 3.2)}, atores=[at(CHEFE, x=540, y=1720, expr="convencido", pose="explica", fala=True)])
P["N1"] = dict(transicao="corte", cenario={"tipo": "enfermaria", "luz": "dia"}, camera={"de": [540, 1300, 1.5], "para": [540, 1280, 1.8]},
               atores=[at(DR, x=380, y=1690, expr="sorriso_largo", pose="bracos_cima"), at(GRAV, x=720, y=1700, expr="feliz", espelhar=True)], luz_cor="quente")
P["N2"] = dict(transicao="flash", cenario={"tipo": "grafico", "t2": 1.5}, camera={"de": [540, 1150, 1.0], "para": [540, 1150, 1.1]})
P["P1"] = dict(transicao="whip", cenario={"tipo": "porta", "parede": [140, 90, 80]}, desfoque_fundo=7,
               camera={"de": ROSTO(0, 2.3), "para": ROSTO(0, 3.0)}, atores=[at(CHEFE, x=540, y=1720, expr="bravo", pose="cruzado", rosto=[170, 110, 200], vapor=True)], luz_cor=[255, 80, 60])
P["Q1"] = dict(transicao="corte", cenario={"tipo": "porta", "parede": [120, 120, 130]}, camera={"de": [540, 1250, 1.4], "para": [450, 1260, 1.55]},
               atores=[at(DR, x=760, y=1760, para=[330, 1770], escala=1.2, expr="triste", pose="segura", andando=True)], luz_cor="fria")
P["R1"] = dict(transicao="corte", cenario={"tipo": "porta"}, camera={"de": [540, 1240, 1.9, -4], "para": [540, 1240, 2.2, 3], "tremor": 5},
               atores=[at(MED, x=330, y=1660, expr="rindo", pose="aponta"), at(MED2, x=750, y=1660, expr="rindo", pose="aponta", espelhar=True)])
P["S1"] = dict(transicao="dissolve", cenario={"tipo": "hospicio"}, vfx=[{"tipo": "chuva"}], camera={"de": [540, 1050, 1.05], "para": [540, 1000, 1.3]}, luz_cor="noite")
P["T1"] = dict(transicao="dissolve", cenario={"tipo": "maos", "sujas": True, "fundo": [40, 45, 70]}, camera={"de": [540, 1000, 1.6], "para": [540, 980, 2.1]})
P["U1"] = dict(transicao="corte", cenario={"tipo": "microscopio"}, camera={"de": [540, 800, 1.0], "para": [540, 800, 1.15]},
               texto_tela={"texto": "GERME", "em": 1.0, "y": 1640, "tam": 90})
P["U2"] = dict(transicao="corte", cenario={"tipo": "enfermaria", "luz": "noite"}, desfoque_fundo=8,
               camera={"de": ROSTO(0, 2.8), "para": ROSTO(0, 3.4)}, atores=[at(DR, x=540, y=1720, expr="pensando", pose="mao_cabeca")], luz_cor="noite")
P["V1"] = dict(transicao="dissolve", cenario={"tipo": "enfermaria", "luz": "noite"}, desfoque_fundo=8,
               camera={"de": ROSTO(0, 2.4), "para": ROSTO(0, 3.0)}, atores=[at(DR, x=540, y=1720, expr="triste", pose="mao_cabeca")], luz_cor="noite")
P["V2"] = dict(transicao="corte", cenario={"tipo": "enfermaria", "luz": "noite", "pacientes": True}, camera={"de": [540, 1250, 1.2], "para": [540, 1300, 1.45]}, luz_cor="noite")
P["W1"] = dict(transicao="whip", cenario={"tipo": "microscopio"}, camera={"de": [540, 800, 1.1], "para": [540, 800, 1.4]})
P["W2"] = dict(transicao="flash", cenario={"tipo": "microscopio", "forte": True}, camera={"de": [540, 800, 1.5, 0], "para": [540, 800, 2.1, 4], "tremor": 8},
               sfx=[{"em": 0.0, "nome": "impacto"}])
P["X0"] = dict(transicao="dissolve", cenario={"tipo": "porta", "placa": "ALA DOS MÉDICOS"}, desfoque_fundo=7,
               camera={"de": ROSTO(0, 2.4), "para": ROSTO(0, 3.1)}, atores=[at(DR, x=540, y=1720, expr="convencido", pose="cintura")], luz_cor="quente")
P["X1"] = dict(transicao="dissolve", cenario={"tipo": "hospital"}, camera={"de": [540, 1050, 1.05], "para": [540, 1020, 1.2]},
               atores=[at(dict(chapeu="nenhum", roupa=[90, 170, 200], detalhe=None, seed=7), x=260, y=1760, escala=.85, expr="feliz"),
                       at(dict(chapeu="cabelo", cor_chapeu=[40, 30, 25], roupa=[240, 240, 245], seed=8), x=830, y=1760, escala=.85, expr="neutro", espelhar=True)])
P["Y1"] = dict(transicao="corte", cenario={"tipo": "hospital"}, camera={"de": [540, 900, 1.7], "para": [540, 880, 2.3]})

shots = []
for mk in sorted(P, key=lambda k: inicio[k]):
    s = dict(P[mk]); s["inicio"] = round(inicio[mk], 3); s["id"] = mk; shots.append(s)
cfg = {"palavras": "palavras.json", "extras": "extras.py", "shots": shots}
if os.path.exists("voz.mp3"): cfg.update({"audio": "voz.mp3", "volume_sfx": 0.30})
else: cfg.update({"sem_audio": True, "duracao": round(pal[-1]["end"] + 0.35, 2)})
json.dump(cfg, open("projeto.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(words), "palavras |", len(shots), "planos")
for s in shots: print(s["id"], s["inicio"], end=" ; ")
