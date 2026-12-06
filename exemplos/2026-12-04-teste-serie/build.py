"""Teste do motor serie-sobrevivencia (04/12/2026): episódio 7, elenco travado, cenário do dia, voz sintética.
python3 ../../motor/voz_sintetica.py roteiro.txt . -> python3 build.py -> python3 ../../motor/serie.py episodio.json teste.mp4"""
import json
pal = json.load(open("palavras.json")); fr = []; cur = None
for p in pal:
    if cur is None: cur = p["start"]
    if p["w"][-1] in ".!?": fr.append(round(max(0, cur - .1), 2)); cur = None
fr[0] = 0
ZE = "Zé Palito"; NECA = "Dona Neca"
serie = {"nome": "Sobrevivendo 100 dias", "formato_episodio": "Dia {n}: <acontecimento>", "episodio": 7, "total": 100,
         "acontecimento": "A tempestade", "gancho": "Amanhã: a água acaba",
         "elenco": [{"nome": ZE, "papel": "protagonista", "aparencia": {"chapeu": "bone", "cor_chapeu": [200, 40, 40], "roupa": [40, 62, 125], "detalhe": "cinto", "seed": 7}},
                    {"nome": NECA, "papel": "parceira", "aparencia": {"chapeu": "bandana", "cor_chapeu": [240, 200, 60], "roupa": [150, 60, 110], "seed": 21}}],
         "evolucao": [{"dias": [1, 5], "cenario": {"tipo": "placa3d", "nome": "fazenda", "hora": "dia"}, "look": "dia"},
                      {"dias": [6, 100], "cenario": {"tipo": "placa3d", "nome": "fazenda", "hora": "dia"}, "look": "entardecer"}],
         "props_do_dia": [{"desde": 5, "angulo": "frente", "prop": {"tipo": "objeto3d", "nome": "barril", "vista": "frente", "x": 860, "y": 1700, "largura": 260}}]}
shots = [
 {"id": "S1", "inicio": 0, "cenario": {"do_dia": True, "angulo": "frente"}, "entrada": "snap",
  "camera": {"de": {"ator": 0, "parte": "corpo", "zoom": 1.3}, "para": {"ator": 0, "parte": "busto", "zoom": 1.7}},
  "atores": [{"personagem": ZE, "ancora": "frente:0", "expr": "assustado", "pose": "mao_cabeca", "fala": True}]},
 {"id": "S2", "inicio": fr[2], "cenario": {"do_dia": True, "angulo": "direita"},
  "camera": {"de": {"ator": 0, "parte": "busto", "zoom": 1.8}, "para": {"ator": 0, "parte": "rosto", "zoom": 2.4}},
  "atores": [{"personagem": NECA, "ancora": "direita:0", "expr": "convencido", "pose": "cruzado", "fala": True}]},
 {"id": "S3", "inicio": fr[3], "cenario": {"do_dia": True, "angulo": "frente"},
  "camera": {"de": [540, 960, 1.0], "para": [540, 980, 1.15]},
  "atores": [{"personagem": ZE, "ancora": "frente:0", "expr": "chocado", "pose": "bracos_cima"}], "vfx": [{"tipo": "tremor", "em": .3, "forca": 16, "dur": 1.0}]},
 {"id": "S4", "inicio": fr[4], "cenario": {"do_dia": True, "angulo": "esquerda"}, "look": "tempestade",
  "camera": {"de": [540, 900, 1.0], "para": [540, 900, 1.12]}, "vfx": [{"tipo": "chuva"}],
  "atores": [{"personagem": ZE, "ancora": "esquerda:0", "expr": "assustado", "pose": "maos_rosto"}, {"personagem": NECA, "ancora": "esquerda:1", "expr": "assustado", "pose": "bracos_cima"}]},
 {"id": "S5", "inicio": fr[5], "cenario": {"do_dia": True, "angulo": "frente"}, "look": "tempestade", "vfx": [{"tipo": "chuva"}],
  "camera": {"de": [540, 960, 1.0], "para": [600, 960, 1.15]},
  "atores": [{"personagem": ZE, "ancora": "frente:1", "para_ancora": "frente:0", "pose": "corre", "expr": "bravo", "dur_mov": 2}, {"personagem": NECA, "ancora": "frente:2", "pose": "corre", "expr": "assustado"}]},
 {"id": "S6", "inicio": fr[6], "cenario": {"do_dia": True, "angulo": "frente"},
  "camera": {"de": {"ator": 0, "parte": "busto", "zoom": 1.6}, "para": {"ator": 0, "parte": "rosto", "zoom": 2.2}},
  "atores": [{"personagem": ZE, "ancora": "frente:0", "expr": "triste", "pose": "normal"}, {"personagem": NECA, "ancora": "frente:1", "expr": "triste", "pose": "normal"}]}]
cfg = {"formato": "9:16", "audio": "voz.wav", "palavras": "palavras.json", "extras": "extras_placas_3d.py", "v4": True, "volume_sfx": .25, "serie": serie, "shots": shots}
json.dump(cfg, open("episodio.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
ruim = json.loads(json.dumps(cfg)); ruim["shots"][1]["atores"][0]["roupa"] = [0, 200, 0]
json.dump(ruim, open("episodio_aparencia_errada.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok", fr)
