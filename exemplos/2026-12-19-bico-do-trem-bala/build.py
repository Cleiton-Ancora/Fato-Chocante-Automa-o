# Video 19/12/2026: "O passaro que consertou o trem-bala" (Shinkansen serie 500, bico de martim-pescador, Eiji Nakatsu).
# Padrao v6 (ficha dos 44 Shorts), voz Gemini Fenrir (voz_palavras.json vem de motor/voz_gemini.py). [ID] marca o inicio de um plano.
# Fatos conferidos na web (18/12/2026): bico inspirado no martim-pescador, engenheiro-observador de passaros Eiji Nakatsu (JR West), teste atirando
# modelos num tubo, serie 500 em servico em marco de 1997 a 300 km/h; 10% mais rapido e 15% menos energia sao numeros de relatos secundarios (dito "segundo os relatos").
import json, re, os
MOTOR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "motor"))
ROTEIRO = open("roteiro.txt", encoding="utf-8").read()
toks = ROTEIRO.split(); marks = {}; words = []
for tk in toks:
    m = re.fullmatch(r"\[(\w+)\]", tk)
    if m: marks[len(words)] = m.group(1); continue
    words.append(tk)
tr = json.load(open("voz_palavras.json", encoding="utf-8"))
assert len(tr) == len(words), (len(tr), len(words))
pal = [{"w": w, "start": t["start"], "end": t["end"]} for w, t in zip(words, tr)]
json.dump(pal, open("palavras.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
INI = {v: (0.0 if k == 0 else round(pal[k]["start"] - .04, 3)) for k, v in marks.items()}

ENG = dict(chapeu="cabelo", roupa=[70, 120, 80], detalhe="gravata", bigode=True, seed=7)        # Eiji Nakatsu
MOR = dict(chapeu="nenhum", roupa=[170, 90, 60], detalhe="botoes", seed=11)                      # morador
MAQ = dict(chapeu="capacete", cor_chapeu=[60, 90, 160], roupa=[60, 110, 170], detalhe="cinto", seed=12)   # maquinista
ANC_NOVA = {"esquerda:0": "frente:0", "direita:0": "frente:1"}
def at(base, anc, **kw): d = dict(base); d["ancora"] = ANC_NOVA.get(anc, anc); d.update(kw); return d
BUSTO = lambda i, z, **kw: dict({"ator": i, "parte": "busto", "zoom": z}, **kw)
ROSTO = lambda i, z, **kw: dict({"ator": i, "parte": "rosto", "zoom": z}, **kw)
LINHAS = lambda em, x, y, **kw: dict({"tipo": "linhas", "em": em, "x": x, "y": y}, **kw)
# Cenarios novos (imagens IA do Flow, 19/12/2026): fundos/tb_*. Todos so tem angulo "frente" e hora "dia" (a rua ja e noturna na imagem).
NOVO = {"rua_epoca": "tb_rua", "cidade_noite": "tb_rua", "mina": "tb_tunel", "estacao_trem": "tb_estacao", "escritorio": "tb_escritorio", "laboratorio": "tb_lab", "fazenda": "tb_rio",
        "mergulho": "tb_mergulho", "trem_close": "tb_trem"}
def cen(nome, ang, hora=None):
    return {"tipo": "placa3d", "nome": NOVO.get(nome, nome), "angulo": "frente", "hora": "dia"}
def obj(nome, x, larg, vista="frente", **kw): return dict({"tipo": "objeto3d", "nome": nome, "vista": vista, "largura": larg * .55, "x": (900 if x > 540 else 180), "y": 1640, "frente": True, "desfoque": 6}, **kw)
PLACA = lambda txt, x, y, em=.15, **kw: {"tipo": "placa", "texto": txt, "x": x, "y": y, "em": em, **kw}
TREM = [60, 110, 170]

P = {
 "S01": dict(cenario=cen("rua_epoca", "frente", "noite"), entrada="snap", desfoque_fundo=3,
             camera={"de": BUSTO(0, 1.5, rot=-5, dx=40), "para": BUSTO(0, 1.7, rot=-3, dx=50)},
             atores=[at(MOR, "frente:2", expr="assustado", pose="bracos_cima", fala=True, suor=True, ancora_dx=30)],
             vfx=[{"tipo": "tremor", "em": 0, "forca": 16, "dur": 1.6}, LINHAS(.05, 330, 860, estilo="impacto")], sfx=[{"em": 0, "nome": "impacto"}, {"em": .05, "nome": "rumble"}]),
 "S01B": dict(cenario=cen("fazenda", "direita", "dia"), camera={"de": [560, 1250, 1.3, -3], "para": [600, 980, 1.6, 2]},
              overlays=[PLACA("PÁSSARO?", 540, 430, .25, largura=520, cor=[255, 214, 40])], vfx=[LINHAS(.2, 540, 900, estilo="velocidade")], sfx=[{"em": .25, "nome": "pop"}]),
 "S02": dict(cenario=cen("estacao_trem", "esquerda", "dia"), desfoque_fundo=3, camera={"de": BUSTO(0, 1.4, rot=4, dx=-40), "para": BUSTO(0, 1.7, rot=6, dx=-30)},
             atores=[at(MAQ, "esquerda:0", expr="convencido", pose="aponta", fala=True)],
             overlays=[PLACA(["JAPÃO", "ANOS 90"], 800, 420, .2, largura=480, cor=[240, 240, 245], cor_texto=[30, 30, 40])]),
 "S02B": dict(cenario=cen("mina", "frente", "dia"), camera={"de": [540, 1150, 1.15, -2], "para": [540, 1000, 1.5, 3]},
              atores=[at(MAQ, "frente:2", expr="neutro", olhar_em=[[0, "dir"]], ancora_dx=-120)], vfx=[LINHAS(.3, 540, 900, estilo="velocidade")], sfx=[{"em": .05, "nome": "whoosh"}]),
 "S02C": dict(cenario=cen("escritorio", "frente", "dia"), desfoque_fundo=3, camera={"de": BUSTO(0, 1.35, rot=3, dx=-60), "para": BUSTO(0, 1.6, rot=-2, dx=-70)},
              atores=[at(ENG, "frente:2", expr="pensando", pose="explica", fala=True, ancora_dx=-130)],
              props=[obj("garrafa", 980, 760, "frente")]),
 "S03": dict(cenario=cen("mina", "frente", "noite"), camera={"de": [540, 1100, 1.4, 2], "para": [540, 1000, 1.8, -3]},
             vfx=[{"tipo": "faiscas", "em": .3, "x": 540, "y": 1000}, {"tipo": "tremor", "em": .3, "forca": 18, "dur": 1.2}], sfx=[{"em": .3, "nome": "impacto"}]),
 "S03B": dict(cenario=cen("estacao_trem", "direita", "noite"), desfoque_fundo=4, camera={"de": BUSTO(0, 1.5, rot=-4), "para": BUSTO(0, 1.8, rot=-6)},
              atores=[at(MOR, "direita:0", expr="chocado", pose="maos_rosto", suor=True)], vfx=[LINHAS(.1, 700, 800, estilo="impacto")]),
 "S03C": dict(cenario=cen("cidade_noite", "frente", "noite"), camera={"de": [540, 1100, 1.25, -3], "para": [560, 1000, 1.5, 3]},
              atores=[at(MOR, "frente:2", expr="assustado", pose="bracos_cima", ancora_dx=120), at(dict(MOR, roupa=[90, 120, 170], seed=13), "frente:3", expr="chocado", pose="maos_rosto", espelhar=True, ancora_dx=-130)],
              vfx=[{"tipo": "tremor", "em": 0, "forca": 12, "dur": 1.4}], sfx=[{"em": 0, "nome": "rumble"}]),
 "S04": dict(cenario=cen("rua_epoca", "direita", "dia"), desfoque_fundo=4, camera={"de": BUSTO(0, 1.45, rot=5), "para": BUSTO(0, 1.75, rot=8)},
             atores=[at(MOR, "direita:0", expr="bravo", pose="aponta", fala=True, vapor=True)], vfx=[LINHAS(.4, 520, 780)], sfx=[{"em": .4, "nome": "pop"}]),
 "S04B": dict(cenario=cen("escritorio", "direita", "dia"), camera={"de": [520, 1150, 1.2, 2], "para": [620, 1020, 1.5, -3]},
              overlays=[PLACA(["BARULHO", "DEMAIS"], 540, 420, .2, largura=560, cor=[220, 50, 45], cor_texto=[255, 255, 255])], sfx=[{"em": .2, "nome": "impacto"}]),
 "S05": dict(cenario=cen("escritorio", "frente", "dia"), desfoque_fundo=3, camera={"de": BUSTO(0, 1.4, rot=-4, dx=40), "para": BUSTO(0, 1.7, rot=-6, dx=30)},
             atores=[at(ENG, "frente:2", expr="sorriso_largo", pose="comemora", fala=True, ancora_dx=100)]),
 "S05B": dict(cenario=cen("escritorio", "esquerda", "dia"), desfoque_fundo=7, camera={"de": ROSTO(0, 3.0, rot=6), "para": ROSTO(0, 3.6, rot=4)},
              atores=[at(ENG, "esquerda:0", expr="convencido", pose="dedo_riste")],
              overlays=[PLACA(["EIJI", "NAKATSU"], 780, 520, .15, largura=500, cor=[255, 214, 40])], sfx=[{"em": .15, "nome": "pop"}]),
 "S06": dict(cenario=cen("fazenda", "frente", "dia"), camera={"de": [520, 1250, 1.2, 2], "para": [560, 1050, 1.5, -3]},
             atores=[at(ENG, "frente:2", expr="chocado", pose="aponta", olhar_em=[[0, "dir"]], ancora_dx=-100)], vfx=[LINHAS(.5, 800, 800)], sfx=[{"em": .5, "nome": "pop"}]),
 "S06B": dict(cenario=cen("mergulho", "frente", "dia"), camera={"de": [600, 800, 1.3, -3], "para": [560, 1300, 1.5, 3]},
              overlays=[PLACA(["MARTIM-", "PESCADOR"], 540, 440, .25, largura=560, cor=[60, 170, 220], cor_texto=[255, 255, 255])],
              vfx=[LINHAS(.4, 540, 900, estilo="velocidade")], sfx=[{"em": .9, "nome": "whoosh"}]),
 "S07": dict(cenario=cen("laboratorio", "frente", "dia"), desfoque_fundo=3, camera={"de": BUSTO(0, 1.4, rot=-3, dx=60), "para": BUSTO(0, 1.7, rot=-5, dx=50)},
             atores=[at(ENG, "frente:2", expr="neutro", pose="explica", fala=True, ancora_dx=110)]),
 "S07B": dict(cenario=cen("laboratorio", "direita", "dia"), camera={"de": [380, 1100, 1.4, -3], "para": [700, 1050, 1.25, 3]},
              overlays=[PLACA("TUBO DE TESTE", 540, 470, .2, largura=620, cor=[240, 240, 245], cor_texto=[30, 30, 40])], vfx=[LINHAS(.7, 520, 900, estilo="velocidade")], sfx=[{"em": .7, "nome": "whoosh"}]),
 "S07C": dict(cenario=cen("laboratorio", "close_mesa", "dia"), camera={"de": [810, 1650, 1.4, 3], "para": [810, 1500, 1.9, -3]},
              vfx=[{"tipo": "faiscas", "em": .9, "x": 810, "y": 1450}, {"tipo": "tremor", "em": .9, "forca": 10, "dur": .5}], sfx=[{"em": .9, "nome": "impacto"}]),
 "S08": dict(cenario=cen("laboratorio", "esquerda", "dia"), desfoque_fundo=4, camera={"de": BUSTO(0, 1.45, rot=5), "para": BUSTO(0, 1.8, rot=8)},
             atores=[at(ENG, "esquerda:0", expr="sorriso_largo", pose="comemora")], vfx=[{"tipo": "faiscas", "em": .3, "x": 540, "y": 800}], sfx=[{"em": .3, "nome": "pop"}]),
 "S08B": dict(cenario=cen("trem_close", "frente", "dia"), camera={"de": [540, 1200, 1.2, -2], "para": [560, 1000, 1.6, 3]},
              atores=[at(ENG, "frente:2", expr="convencido", pose="aponta", ancora_dx=120)], overlays=[PLACA(["NARIZ =", "BICO"], 540, 430, .3, largura=520, cor=[255, 214, 40])], sfx=[{"em": .3, "nome": "pop"}]),
 "S09": dict(cenario=cen("escritorio", "direita", "dia"), desfoque_fundo=4, camera={"de": BUSTO(0, 1.5, rot=-5), "para": BUSTO(0, 1.8, rot=-7)},
             atores=[at(ENG, "direita:0", expr="chocado", pose="bracos_cima")], vfx=[LINHAS(.2, 640, 780, estilo="impacto")]),
 "S09B": dict(cenario=cen("estacao_trem", "direita", "dia"), camera={"de": [450, 1150, 1.3, -3], "para": [650, 1050, 1.6, 3]},
              overlays=[PLACA(["+10%", "VELOCIDADE"], 540, 470, .25, largura=620, cor=[60, 190, 90], cor_texto=[255, 255, 255])], vfx=[LINHAS(.3, 540, 900, estilo="velocidade")], sfx=[{"em": .25, "nome": "pop"}]),
 "S09C": dict(cenario=cen("estacao_trem", "esquerda", "dia"), camera={"de": [650, 1100, 1.3, 3], "para": [450, 1050, 1.6, -3]},
              overlays=[PLACA(["-15%", "ENERGIA"], 540, 470, .2, largura=620, cor=[60, 150, 220], cor_texto=[255, 255, 255])], vfx=[LINHAS(.25, 540, 900, estilo="velocidade")], sfx=[{"em": .2, "nome": "pop"}]),
 "S10": dict(cenario=cen("estacao_trem", "frente", "dia"), camera={"de": BUSTO(0, 1.3, rot=-3, dx=60), "para": BUSTO(0, 1.65, rot=-5, dx=50)},
             atores=[at(MAQ, "frente:2", expr="sorriso_largo", pose="cintura", fala=True, ancora_dx=110)], overlays=[PLACA("1997", 560, 440, .2, largura=420, cor=[255, 214, 40])]),
 "S10B": dict(cenario=cen("estacao_trem", "direita", "dia"), camera={"de": [380, 1050, 1.5, -4], "para": [720, 1000, 1.25, 3]},
              overlays=[PLACA(["300", "KM/H"], 540, 470, .2, largura=520, cor=[220, 50, 45], cor_texto=[255, 255, 255])], vfx=[LINHAS(.1, 540, 900, estilo="velocidade")], sfx=[{"em": .1, "nome": "whoosh"}]),
 "S11": dict(cenario=cen("laboratorio", "frente", "dia"), desfoque_fundo=3, camera={"de": BUSTO(0, 1.4, rot=3, dx=-60), "para": BUSTO(0, 1.7, rot=5, dx=-50)},
             atores=[at(ENG, "frente:2", expr="convencido", pose="cintura", fala=True, ancora_dx=-120)]),
 "S11B": dict(cenario=cen("estacao_trem", "direita", "dia"), camera={"de": BUSTO(0, 1.5, rot=-4, dx=30), "para": BUSTO(0, 1.9, rot=-6, dx=20)},
              atores=[at(ENG, "direita:0", expr="sorriso_largo", pose="aponta", fala=True)], sfx=[{"em": .6, "nome": "pop"}]),
}
ordem = [v for _, v in sorted(marks.items())]
FIM = pal[-1]["end"] + .3
# V6-ref (19/12/2026): nos 2 modelos reais o plano mediano e de 3,6 s (7-11 cortes duros por minuto, camera continua dentro do plano).
# Funde planos curtos: o plano seguinte entra no anterior (cenario e camera do primeiro; placas/vfx/sfx do segundo deslocados no tempo).
PLANO_ALVO, PLANO_TETO = 3.6, 6.5
def dur_(i): return (INI[ordem[i + 1]] if i + 1 < len(ordem) else FIM) - INI[ordem[i]]
# agrupa so planos consecutivos do MESMO cenario (fundo novo) ate ~3,6 s; planos curtos de cenarios diferentes ficam separados
def dur_(i): return (INI[ordem[i + 1]] if i + 1 < len(ordem) else FIM) - INI[ordem[i]]
def nome_(i): return P[ordem[i]]["cenario"]["nome"]
grupos, i = [], 0
while i < len(ordem):
    g = [i]; d = dur_(i)
    while g[-1] + 1 < len(ordem) and d + dur_(g[-1] + 1) <= 6.0 and ((d < 3.0 and nome_(g[-1] + 1) == nome_(i)) or (dur_(g[-1] + 1) < 1.4 and not P[ordem[g[-1] + 1]].get("atores"))):
        g.append(g[-1] + 1); d += dur_(g[-1])
    grupos.append(g); i = g[-1] + 1
shots = []
for g in grupos:
    pid = ordem[g[0]]; sh = dict(P[pid]); sh["inicio"] = INI[pid]; sh["id"] = "+".join(ordem[k] for k in g); sh.setdefault("limitar_camera", True)
    for k in g[1:]:
        o = INI[ordem[k]] - INI[pid]; q = P[ordem[k]]
        for ch in ("overlays", "vfx", "sfx"):
            for it in q.get(ch, []):
                it = dict(it); it["em"] = it.get("em", 0) + o; sh[ch] = list(sh.get(ch, [])) + [it]
    if len(shots) % 2 and isinstance(sh.get("camera"), dict) and "de" in sh["camera"] and "para" in sh["camera"]:   # modelos: zoom in ~50% do tempo; alterna aproximar/afastar
        sh["camera"] = dict(sh["camera"], de=sh["camera"]["para"], para=sh["camera"]["de"])
    shots.append(sh)
# Camera dos modelos (19/12/2026, medida/vista quadro a quadro): movimento AMPLO e continuo por plano (travelling aereo, empurrar, recuar, tilt, panoramica),
# fundo NITIDO (sem desfoque de profundidade), alternando tipo de plano em plano. Substitui as cameras curtas de cada plano.
ATOR_CAM = ["push", "pull", "push_dx", "pull_dx"]
CENA_CAM = ["tilt_down", "pan_lr", "push", "tilt_up", "pan_rl", "pull"]
def cam_ator(tipo):   # amplitude ~55% da v6: a v6 mediu zoom 9,6 %/s e pan y 9,3 (modelos: 2,6-5,6 e 2,3-2,8)
    if tipo == "push":    return {"de": BUSTO(0, 1.5, rot=0, dx=-50), "para": BUSTO(0, 1.8, rot=-2, dx=-20)}
    if tipo == "pull":    return {"de": BUSTO(0, 1.8, rot=2, dx=30), "para": BUSTO(0, 1.5, rot=0, dx=60)}
    if tipo == "push_dx": return {"de": BUSTO(0, 1.5, rot=-1, dx=110), "para": BUSTO(0, 1.8, rot=2, dx=40)}
    return {"de": BUSTO(0, 1.8, rot=1, dx=-90), "para": BUSTO(0, 1.5, rot=-1, dx=-30)}
def cam_cena(tipo):   # sem 'travelling' (descobria a borda da imagem)
    c = {"tilt_down": ([540, 980, 1.6, 0], [540, 1050, 1.6, 0]), "tilt_up": ([540, 1050, 1.6, 0], [540, 985, 1.6, 0]),
         "pan_lr": ([420, 1010, 1.6, -1], [680, 1030, 1.6, 1]), "pan_rl": ([680, 1030, 1.6, 1], [420, 1010, 1.6, -1]),
         "push": ([540, 1050, 1.25, 0], [550, 1010, 1.6, 2]), "pull": ([550, 1010, 1.6, -2], [540, 1050, 1.25, 0])}[tipo]
    return {"de": c[0], "para": c[1]}
ia = isc = 0
for k_, sh in enumerate(shots):
    sh["desfoque_fundo"] = 0
    if sh["cenario"]["nome"] in ("tb_trem", "tb_mergulho"): sh["atores"] = []   # planos de detalhe sem personagem (fundo sem chao calibrado)
    dsh = (shots[k_ + 1]["inicio"] if k_ + 1 < len(shots) else FIM) - sh["inicio"]
    if sh.get("atores"): sh["camera"] = cam_ator(ATOR_CAM[ia % len(ATOR_CAM)]); ia += 1
    elif sh["cenario"]["nome"] == "tb_trem": sh["camera"] = {"de": [420, 1050, 1.2, -1], "para": [600, 1250, 1.65, 2]}
    elif sh["cenario"]["nome"] == "tb_mergulho": sh["camera"] = {"de": [540, 800, 1.35, -1], "para": [580, 1250, 1.7, 2]}
    else: sh["camera"] = cam_cena(CENA_CAM[isc % len(CENA_CAM)]); isc += 1
    if dsh < 1.7:   # plano muito curto: movimento contido (camera rapida demais em 1 s)
        c_ = sh["camera"]
        for lado in ("de", "para"):
            v_ = c_[lado]
            if isinstance(v_, dict): v_["zoom"] = 1.45 + (v_["zoom"] - 1.5) * .25
            else: v_[2] = 1.45 + (v_[2] - 1.5) * .25; v_[0] = 540 + (v_[0] - 540) * .3; v_[1] = 1150 + (v_[1] - 1150) * .3
        c_.pop("travelling", None)
# Acao dentro do plano (modelos: carros/trem/aves se movem no quadro): sprites desenhados por codigo (motor/overlays.py, tipo "sprite")
SPRITES = False   # testado 19/12/2026: sprites chapados flutuam sobre a arte IA (nao ancoram na cena); desligado, v10 e a melhor
fa = 0
for k_, sh in enumerate(shots):
    if not SPRITES: break
    dsh = (shots[k_ + 1]["inicio"] if k_ + 1 < len(shots) else FIM) - sh["inicio"]; nm = sh["cenario"]["nome"]; ov = list(sh.get("overlays", []))
    if dsh < 1.2: continue
    if nm == "tb_tunel":   # trem sai da boca do tunel (canto superior direito) e cresce; so aqui o sprite casa com a cena (nao cobre o personagem)
        ov.append({"tipo": "sprite", "obj": "trem_frente", "de": [720, 520], "para": [860, 1050], "larg": 700, "esc_de": .12, "esc_para": .95, "em": .2, "dur": min(1.6, dsh - .3), "ease": "io"})
    if ov: sh["overlays"] = ov
cfg = {"audio": "voz.mp3", "palavras": "palavras.json", "extras": os.path.join(MOTOR, "extras_placas_3d.py"), "volume_sfx": 0.25, "padrao": "v6", "v4_cfg": {"dof": False}, "legenda_estilo": "ref", "plano_max_s": 7.0, "plano_max_vazio_s": 5.0, "lufs": -13, "vinheta": 110,
       "virada": INI["S08"], "arco": [[0, "noite"], [INI["S01B"], "dia"], [INI["S11B"], "entardecer"]], "shots": shots}
json.dump(cfg, open("projeto.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(shots), "planos; virada em", INI["S08"], "s; fim", pal[-1]["end"])
