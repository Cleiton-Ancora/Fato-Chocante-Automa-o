# Demo do Bloco 5 (motor V3): boca sincronizada, virar a cabeca, gestos novos e efeitos de climax sobre fundos 3D.
# Gera palavras.json (tempos estimados por plano) + projeto.json. Sem voz (audio = silencio + SFX do motor).
import json, os, re
FUNDOS = os.environ.get("FUNDOS_DIR", "/home/claude/fato-chocante-automa-o/fundos")

def ancora(nome, i, angulo="frente"):
    p = json.load(open(f"{FUNDOS}/{nome}/calibracao.json"))[angulo][i]
    return dict(x=round(p["pe"][0] / 1.5), y=round(p["pe"][1] / 1.5), escala=round((p["pe"][1] - p["topo"][1]) / 1.5 / 359, 2))

REI = dict(chapeu="coroa", roupa=[150, 30, 45], detalhe="cinto", bigode=True, seed=1)
MIN = dict(chapeu="cartola", cor_chapeu=[35, 35, 40], roupa=[45, 60, 110], detalhe="gravata", seed=2)
MIN2 = dict(chapeu="coco", cor_chapeu=[90, 60, 35], roupa=[70, 110, 70], detalhe="botoes", seed=3)
def at(base, pos, **kw): d = dict(base); d.update(pos); d.update(kw); return d
BUSTO = lambda i, z, **kw: dict({"ator": i, "parte": "busto", "zoom": z}, **kw)

# (texto do plano, duracao, plano)
P = [
 ("O rei proibiu fogo no castelo.", 3.0, dict(
    cenario={"tipo": "placa3d", "nome": "palacio", "angulo": "frente", "hora": "dia"},
    camera={"de": [560, 1000, 1.5, -3], "para": [600, 980, 1.7, 0]},
    atores=[at(MIN, ancora("palacio", 0), x=300, y=1400, expr="desconfiado", olhar_em=[[0, "dir"], [1.6, "esq"]]),
            at(REI, ancora("palacio", 1), x=640, expr="bravo", pose="dedo_riste", fala=True, espelhar=True)])),
 ("O ministro coçou a cabeça.", 2.6, dict(transicao="whip",
    cenario={"tipo": "placa3d", "nome": "escritorio", "angulo": "frente", "hora": "dia"}, desfoque_fundo=5,
    camera={"de": BUSTO(0, 1.45, rot=3), "para": BUSTO(0, 1.65)},
    atores=[at(MIN, ancora("escritorio", 0), x=420, expr="pensando", pose="coca_cabeca", fala=True, olhar_em=[[0, "esq"], [1.0, "dir"], [1.9, "centro"]])])),
 ("Até que a cidade pegou fogo!", 3.0, dict(transicao="flash",
    cenario={"tipo": "placa3d", "nome": "cidade_noite", "angulo": "frente", "hora": "noite"},
    camera={"de": [540, 990, 1.05, 0], "para": [520, 1005, 1.15, -3]},
    vfx=[{"tipo": "fumaca", "x": 760, "y": 1250, "largura": 420}, {"tipo": "fogo", "x": 760, "y": 1500, "largura": 520, "altura": 560},
         {"tipo": "fogo", "x": 940, "y": 1430, "largura": 260, "altura": 330, "seed": 5}],
    atores=[at(MIN2, ancora("cidade_noite", 0), x=300, expr="chocado", pose="maos_rosto", fala=True, olhar_em=[[0, "dir"]])])),
 ("A mina desabou inteira.", 2.8, dict(transicao="whip",
    cenario={"tipo": "placa3d", "nome": "mina", "angulo": "frente", "hora": "dia"},
    camera={"de": [540, 1100, 1.25, 2], "para": [540, 1120, 1.35, -2]},
    vfx=[{"tipo": "desabamento", "em": 0.2, "dur": 2.2, "material": "misto", "chao": 1460}],
    atores=[at(MIN, ancora("mina", 2), x=430, expr="assustado", pose="mao_cabeca", fala=True, expr_em=[[1.0, "chocado"]], pose_em=[[1.0, "maos_rosto"]])])),
 ("E veio uma onda gigante.", 3.0, dict(transicao="whip",
    cenario={"tipo": "placa3d", "nome": "navio", "angulo": "frente", "hora": "dia"},
    camera={"de": [540, 1060, 1.2, -2], "para": [540, 1080, 1.35, 3]},
    vfx=[{"tipo": "onda", "em": 0.9, "dur": 1.7}],
    atores=[at(REI, ancora("navio", 2), x=420, expr="assustado", pose="bracos_cima", fala=True, olhar_em=[[0, "dir"], [0.5, "esq"]])])),
 ("Mas o rei comemorou: deu certo!", 3.2, dict(transicao="flash",
    cenario={"tipo": "placa3d", "nome": "palacio", "angulo": "frente", "hora": "dia"},
    camera={"de": [540, 1000, 1.1, 0], "para": [540, 1000, 1.25, 0]},
    atores=[at(MIN, ancora("palacio", 0), x=320, expr="sorriso_largo", pose="comemora", seed=4),
            at(REI, ancora("palacio", 1), x=760, expr="sorriso_largo", pose="comemora", fala=True, espelhar=True)])),
]

pal, shots, t = [], [], 0.0
for texto, dur, sh in P:
    ws = texto.split(); pesos = [len(re.sub(r"\W", "", w)) + 2 + (3 if w[-1] in ".!?:" else 0) for w in ws]
    tt = t + .12; esc = (dur - .35) / sum(pesos)
    for w, p in zip(ws, pesos):
        d = p * esc; fim = d - (3 * esc if w[-1] in ".!?:" else 0)
        pal.append({"w": w, "start": round(tt, 3), "end": round(tt + fim * .92, 3)}); tt += d
    sh["inicio"] = round(t, 3); shots.append(sh); t += dur
json.dump(pal, open("palavras.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
cfg = {"audio": "silencio.wav", "palavras": "palavras.json", "extras": "extras_placas_3d.py", "volume_sfx": 0.45, "shots": shots}
json.dump(cfg, open("projeto.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("duracao", round(t, 2), "planos", len(shots), "palavras", len(pal))
