"""Teste do celular/app animado e do contador grande no fc-v4-16x9 (06/12/2026): "E se caisse R$ 1 por segundo", ~23 s,
voz sintetica (espeak, sem ElevenLabs). Fundos 3D do laboratorio/hospital so como cenario de teste.
python3 ../../motor/voz_sintetica.py roteiro.txt .  ->  python3 build.py  ->  python3 ../../motor/motor_16x9.py projeto.json teste.mp4"""
import json
pal = json.load(open("palavras.json", encoding="utf-8"))
frases, cur = [], None
for p in pal:
    if cur is None: cur = p["start"]
    if p["w"][-1] in ".!?": frases.append(cur); cur = None
F = lambda i: round(max(0, frases[i] - .1), 2)  # noqa: E731
GUI = {"chapeu": "cabelo", "roupa": [40, 110, 200], "detalhe": "botoes", "seed": 5}
AMIGO = {"chapeu": "bone", "roupa": [200, 80, 50], "seed": 12}
PIX = lambda t: {"texto": "Pix recebido", "valor": "+R$ 1,00", "em": t}  # noqa: E731
shots = [
    {"id": "S01", "inicio": 0, "cenario": {"tipo": "placa3d", "nome": "laboratorio", "angulo": "frente"}, "entrada": "snap",
     "camera": {"de": [960, 540, 1.0], "para": [960, 540, 1.08]}, "desfoque_fundo": 3,
     "atores": [dict(GUI, ancora="frente:0", expr="desconfiado", pose="segura")],
     "overlays": [{"tipo": "celular", "tela": "saldo", "pos": "mao", "x": 1250, "nome": "Olá, Gui", "de": 0, "para": 3, "em": .3,
                   "conta_em": 1.0, "conta_dur": 2.4, "passo": 1, "extrato": [PIX(1.4), PIX(2.2), PIX(3.0)]}]},
    {"id": "S02", "inicio": F(1), "cenario": {"tipo": "placa3d", "nome": "laboratorio", "angulo": "direita"}, "desfoque_fundo": 8,
     "camera": {"de": [960, 540, 1.05], "para": [960, 540, 1.12]},
     "overlays": [{"tipo": "celular", "tela": "notificacao", "pos": "centro", "notificacoes": [
         {"app": "Meu Banco", "titulo": "Pix recebido", "texto": "Você recebeu R$ 1,00", "em": .4},
         {"app": "Meu Banco", "titulo": "Pix recebido", "texto": "Você recebeu R$ 1,00", "em": 1.2},
         {"app": "Meu Banco", "titulo": "Pix recebido", "texto": "Você recebeu R$ 1,00", "em": 2.0}]}]},
    {"id": "S03", "inicio": F(2), "cenario": {"tipo": "placa3d", "nome": "laboratorio", "angulo": "frente"}, "transicao": "flash",
     "camera": {"de": {"ator": 0, "parte": "busto", "zoom": 1.6}, "para": {"ator": 0, "parte": "rosto", "zoom": 2.0}}, "desfoque_fundo": 4,
     "atores": [dict(GUI, ancora="frente:0", expr="chocado", pose="maos_rosto")],
     "overlays": [{"tipo": "contador", "de": 0, "para": 86400, "prefixo": "R$ ", "rotulo": "em 1 dia", "fundo": True, "em": .5, "conta_dur": 2.0, "y": 300}]},
    {"id": "S04", "inicio": F(3), "cenario": {"tipo": "placa3d", "nome": "hospital", "angulo": "frente"},
     "camera": {"de": [960, 540, 1.0], "para": [900, 540, 1.1]},
     "atores": [dict(AMIGO, ancora="frente:0", expr="desconfiado", pose="cintura", fala=True)],
     "overlays": [{"tipo": "celular", "tela": "chat", "pos": "canto", "contato": "Bené", "mensagens": [
         {"de": "outro", "texto": "Cara, de onde saiu esse dinheiro??", "em": .5},
         {"de": "eu", "texto": "Nem eu sei. Só cai.", "em": 1.6},
         {"de": "outro", "texto": "Me empresta 50?", "em": 2.6}]}]},
    {"id": "S05", "inicio": F(4), "cenario": {"tipo": "placa3d", "nome": "laboratorio", "angulo": "esquerda"}, "transicao": "viagem",
     "camera": {"de": [960, 540, 1.0], "para": [960, 540, 1.15]}, "desfoque_fundo": 6,
     "overlays": [{"tipo": "contador", "de": 86400, "para": 31536000, "prefixo": "R$ ", "rotulo": "em 1 ano", "em": .2, "conta_dur": 2.2}]},
    {"id": "S06", "inicio": F(5), "cenario": {"tipo": "placa3d", "nome": "laboratorio", "angulo": "frente"}, "look": "noite",
     "camera": {"de": [960, 540, 1.0], "para": [960, 540, 1.1]}, "desfoque_fundo": 6,
     "overlays": [{"tipo": "celular", "tela": "notificacao", "pos": "close", "cor": [140, 30, 40], "hora": "23:58", "notificacoes": [
         {"app": "Receita Federal", "titulo": "Pendência no seu CPF", "texto": "Rendimentos de R$ 31.536.000,00 não declarados.", "em": .8}]}]},
]
cfg = {"audio": "voz.wav", "palavras": "palavras.json", "extras": "../../motor/extras_placas_3d.py", "volume_sfx": .25, "v4": True,
       "shots": shots}
json.dump(cfg, open("projeto.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("projeto.json", len(shots), "planos")
