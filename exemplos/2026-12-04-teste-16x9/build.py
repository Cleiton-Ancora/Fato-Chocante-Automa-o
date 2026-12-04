"""Teste do motor fc-v4-16x9 (04/12/2026): Semmelweis em 54 s, 3 capitulos, voz sintetica (espeak, sem ElevenLabs).
python3 ../../motor/voz_sintetica.py roteiro.txt .  ->  python3 build.py  ->  python3 ../../motor/motor_16x9.py projeto.json teste.mp4
Coordenadas do projeto em 1920x1080. Atores ancorados pela calibracao_16x9 dos fundos."""
import json
pal = json.load(open("palavras.json", encoding="utf-8"))
frases, cur = [], None
for p in pal:
    if cur is None: cur = p["start"]
    if p["w"][-1] in ".!?": frases.append(cur); cur = None
F = lambda i: round(max(0, frases[i] - .1), 2)  # noqa: E731

MEDICO = {"chapeu": "cabelo", "roupa": [235, 235, 238], "detalhe": "gravata", "seed": 4}
SEMMEL = {"chapeu": "cabelo", "roupa": [40, 52, 90], "detalhe": "botoes", "bigode": True, "seed": 7}
PROF = {"chapeu": "cartola", "roupa": [30, 30, 36], "detalhe": "gravata", "bigode": True, "seed": 11}
PARTEIRA = {"chapeu": "bandana", "cor_chapeu": [240, 240, 240], "roupa": [120, 150, 200], "seed": 3}
def ator(base, **k): return dict(base, **k)

shots = [
    {"id": "S01", "inicio": 0, "cenario": {"tipo": "placa3d", "nome": "hospital", "angulo": "frente"}, "entrada": "snap",
     "camera": {"de": [960, 560, 1.0], "para": [960, 540, 1.12]},
     "atores": [ator(MEDICO, ancora="frente:0", expr="desconfiado", pose="cintura"), ator(PARTEIRA, ancora="frente:1", expr="triste", pose="segura")]},
    {"id": "S02", "inicio": F(1), "cenario": {"tipo": "placa3d", "nome": "hospital", "angulo": "direita"},
     "camera": {"de": {"ator": 0, "parte": "corpo", "zoom": 1.4}, "para": {"ator": 0, "parte": "busto", "zoom": 1.8}},
     "atores": [ator(PARTEIRA, ancora="direita:0", expr="assustado", pose="maos_rosto", fala=True)],
     "vfx": [{"tipo": "linhas", "em": .3, "x": 700, "y": 400}]},
    {"id": "S03", "inicio": F(2), "cenario": {"tipo": "placa3d", "nome": "hospital", "angulo": "esquerda"},
     "camera": {"de": [960, 540, 1.0], "para": [900, 520, 1.15]},
     "atores": [ator(MEDICO, ancora="esquerda:0", expr="pensando", pose="coca_cabeca"), ator(MEDICO, seed=9, roupa=[220, 225, 230], ancora="esquerda:1", expr="desconfiado", pose="cruzado")]},
    {"id": "S04", "inicio": F(3), "cenario": {"tipo": "placa3d", "nome": "laboratorio", "angulo": "frente"},
     "camera": {"de": {"ator": 0, "parte": "corpo", "zoom": 1.2}, "para": {"ator": 0, "parte": "busto", "zoom": 1.6}},
     "atores": [ator(SEMMEL, ancora="frente:0", expr="pensando", pose="explica", fala=True)]},
    {"id": "S05", "inicio": F(4), "cenario": {"tipo": "placa3d", "nome": "laboratorio", "angulo": "frente"},
     "camera": {"de": {"ator": 0, "parte": "rosto", "zoom": 2.6}, "para": {"ator": 0, "parte": "rosto", "zoom": 3.0}},
     "atores": [ator(SEMMEL, ancora="frente:0", expr="chocado", pose="aponta", fala=True)], "vfx": [{"tipo": "linhas", "em": .2, "x": 960, "y": 300}]},
    {"id": "S06", "inicio": F(5), "cenario": {"tipo": "placa3d", "nome": "hospital", "angulo": "frente"},
     "camera": {"de": [960, 540, 1.05], "para": [1100, 560, 1.2]},
     "atores": [ator(MEDICO, ancora="frente:2", para_ancora="frente:1", expr="neutro", pose="corre", dur_mov=2.2)]},
    {"id": "S07", "inicio": F(6), "cenario": {"tipo": "placa3d", "nome": "hospital", "angulo": "frente"}, "transicao": "flash",
     "camera": {"de": {"ator": 0, "parte": "busto", "zoom": 2.2}, "para": {"ator": 0, "parte": "rosto", "zoom": 2.8}},
     "atores": [ator(MEDICO, ancora="frente:1", expr="convencido", pose="segura")], "texto_tela": {"texto": "SEM LAVAR AS MÃOS", "y": 140, "tam": 84}},
    {"id": "S08", "inicio": F(7), "cenario": {"tipo": "placa3d", "nome": "hospital", "angulo": "frente"},
     "camera": {"de": [960, 540, 1.0], "para": [960, 540, 1.1]},
     "atores": [ator(SEMMEL, ancora="frente:0", expr="bravo", pose="dedo_riste", fala=True), ator(MEDICO, ancora="frente:1", expr="assustado", pose="normal")]},
    {"id": "S09", "inicio": F(8), "cenario": {"tipo": "placa3d", "nome": "hospital", "angulo": "direita"},
     "camera": {"de": [960, 540, 1.0], "para": [960, 520, 1.15]},
     "atores": [ator(SEMMEL, ancora="direita:0", expr="feliz", pose="comemora"), ator(PARTEIRA, ancora="direita:1", expr="sorriso_largo", pose="bracos_cima")]},
    {"id": "S10", "inicio": F(9), "cenario": {"tipo": "placa3d", "nome": "tribunal", "angulo": "frente"},
     "camera": {"de": [960, 540, 1.0], "para": [960, 530, 1.12]},
     "atores": [ator(PROF, ancora="frente:0", expr="bravo", pose="cruzado"), ator(MEDICO, ancora="frente:1", expr="convencido", pose="cintura")]},
    {"id": "S11", "inicio": F(10), "cenario": {"tipo": "placa3d", "nome": "tribunal", "angulo": "frente"},
     "camera": {"de": {"ator": 0, "parte": "busto", "zoom": 2.0}, "para": {"ator": 0, "parte": "rosto", "zoom": 2.6}},
     "atores": [ator(PROF, ancora="frente:0", expr="convencido", pose="dedo_riste", fala=True)], "vfx": [{"tipo": "tremor", "em": .4, "forca": 10, "dur": .5}]},
    {"id": "S12", "inicio": F(11), "cenario": {"tipo": "placa3d", "nome": "hospital", "angulo": "esquerda"}, "look": "noite",
     "camera": {"de": {"ator": 0, "parte": "corpo", "zoom": 1.3}, "para": {"ator": 0, "parte": "busto", "zoom": 1.7}},
     "atores": [ator(SEMMEL, ancora="esquerda:0", expr="triste", pose="normal")], "vfx": [{"tipo": "chuva"}]},
    {"id": "S13", "inicio": F(12), "cenario": {"tipo": "placa3d", "nome": "laboratorio", "angulo": "frente"},
     "camera": {"de": [960, 540, 1.0], "para": [960, 540, 1.12]},
     "atores": [ator(MEDICO, ancora="frente:0", expr="feliz", pose="aponta"), ator(PARTEIRA, ancora="frente:1", expr="feliz", pose="acena")]},
    {"id": "S14", "inicio": F(13), "cenario": {"tipo": "placa3d", "nome": "hospital", "angulo": "frente"},
     "camera": {"de": [960, 540, 1.15], "para": [960, 540, 1.0]},
     "atores": [ator(SEMMEL, ancora="frente:0", expr="sorriso_largo", pose="comemora"), ator(PARTEIRA, ancora="frente:1", expr="feliz", pose="acena"),
                ator(MEDICO, ancora="frente:2", expr="feliz", pose="bracos_cima")], "vfx": [{"tipo": "brilho", "x": 960, "y": 300, "raio": 500}]},
]
cfg = {"audio": "voz.wav", "palavras": "palavras.json", "extras": "extras_placas_3d.py", "volume_sfx": .25, "v4": True,
       "arco": [[0, "dia"], [F(9), "interior"], [F(11), "noite"], [F(12), "dia"]],
       "capitulos": [{"t": 0, "titulo": "O segredo de Viena"}, {"t": F(3), "titulo": "A descoberta"}, {"t": F(9), "titulo": "O preço de estar certo"}],
       "shots": shots}
json.dump(cfg, open("projeto.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("projeto.json", len(shots), "planos")
