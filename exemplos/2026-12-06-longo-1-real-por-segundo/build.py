"""Longo "E se voce ganhasse R$ 1 a cada SEGUNDO?" (lote-mxbhw00r-01) - planos da abertura (previa de 10 s, 06/12/2026).
Voz da previa: bloco 1 ja gerado (ElevenLabs, so para a previa; no final a voz sai do Voice Studio do PC).
python3 build.py [vs]  ->  FUNDOS_DIR=../../fundos python3 ../../motor/motor_16x9.py projeto.json previa.mp4 --ate 10"""
import json, sys
VS = sys.argv[1:] == ["vs"]; SUF = "_vs" if VS else ""
pal = json.load(open(f"voz{SUF}_palavras.json", encoding="utf-8"))
T = lambda i: round(max(0, pal[i]["start"] - .08), 2) if i < len(pal) else 999  # noqa: E731  inicio do plano = palavra i (999 = voz curta nao chega)
QN = {"tipo": "placa3d", "nome": "quarto", "hora": "noite"}
PIX = {"app": "Meu Banco", "titulo": "Pix recebido", "texto": "Você recebeu R$ 1,00"}
shots = [
    # "Meia-noite em ponto." - quarto escuro, camera entrando devagar
    {"id": "S01", "inicio": 0, "cenario": dict(QN, angulo="frente"), "entrada": "snap",
     "camera": {"de": [960, 560, 1.0], "para": [960, 600, 1.14]}},
    # "Seu celular vibra em cima da cama." - close na cama, celular aceso
    {"id": "S02", "inicio": T(3), "cenario": dict(QN, angulo="cama"),
     "camera": {"de": [960, 560, 1.05], "para": [980, 620, 1.3]}},
    # "Pix recebido: um real." - tela do celular de perto, 00:00
    {"id": "S03", "inicio": T(10), "cenario": dict(QN, angulo="cama"), "desfoque_fundo": 8, "transicao": "flash",
     "camera": {"de": [980, 620, 1.3], "para": [980, 620, 1.36]},
     "overlays": [{"tipo": "celular", "tela": "notificacao", "pos": "close", "hora": "00:00", "data": "domingo, 7 de dezembro",
                   "notificacoes": [dict(PIX, em=.15)]}]},
    # "Voce nem conhece quem mandou. Deve ser golpe." - remetente desconhecido
    {"id": "S04", "inicio": T(14), "cenario": dict(QN, angulo="frente"), "desfoque_fundo": 6,
     "camera": {"de": [960, 560, 1.08], "para": [960, 560, 1.16]},
     "overlays": [{"tipo": "celular", "tela": "notificacao", "pos": "centro", "hora": "00:00", "data": "domingo, 7 de dezembro",
                   "notificacoes": [dict(PIX, em=0), {"app": "Meu Banco", "titulo": "Remetente", "texto": "*** desconhecido ***", "em": .9}]}]},
    # "Um segundo depois, vibra de novo. Mais um real." - pilha de Pix comecando
    {"id": "S05", "inicio": T(22), "cenario": dict(QN, angulo="cama"), "desfoque_fundo": 6, "transicao": "flash",
     "camera": {"de": [980, 600, 1.2], "para": [980, 620, 1.3]},
     "overlays": [{"tipo": "celular", "tela": "notificacao", "pos": "close", "hora": "00:00", "data": "domingo, 7 de dezembro",
                   "notificacoes": [dict(PIX, em=0), dict(PIX, em=1.25), dict(PIX, em=2.75)]}]},
    # "E de novo. E de novo. E de novo." - contador comeca a correr
    {"id": "S06", "inicio": T(31), "cenario": dict(QN, angulo="frente"), "desfoque_fundo": 8,
     "camera": {"de": [960, 560, 1.1], "para": [960, 560, 1.22]},
     "overlays": [{"tipo": "contador", "de": 3, "para": 6, "passo": 1, "prefixo": "R$ ", "casas": 2, "rotulo": "00:00:06", "fundo": True,
                   "em": .1, "conta_dur": 2.2}]},
]
shots = [s for s in shots if s["inicio"] < pal[-1]["start"]]   # voz curta (teste): so os planos que ela cobre
cfg = {"audio": f"voz{SUF}.wav", "palavras": f"voz{SUF}_palavras.json", "extras": "../../motor/extras_placas_3d.py", "volume_sfx": .25, "v4": True,
       "duracao": round(pal[min(39, len(pal) - 1)]["end"] + .5, 2), "shots": shots}
json.dump(cfg, open(f"projeto{SUF}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("projeto.json", len(shots), "planos", [s["inicio"] for s in shots])
