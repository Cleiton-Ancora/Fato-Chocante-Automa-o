"""Longo "E se voce ganhasse R$ 1 a cada SEGUNDO?" (lote-mxbhw00r-01) - video completo (06/12/2026).
Entrada: voz.wav + voz_palavras.json (palavras com "b" = numero do bloco, gerados por voz_prep.py a partir de blocos/blocoNN.mp3).
python3 build_full.py  ->  FUNDOS_DIR=../../fundos python3 ../../motor/motor_16x9.py projeto_full.json video.mp4 --partes 4
Decupagem: cada plano e ancorado numa palavra do bloco (texto exato do roteiro); plano sem sobreposicao acima de 3,5 s
vira sub-planos com outro angulo/enquadramento do mesmo lugar (ritmo do DNA: 23 a 29 cortes/min)."""
import json, re, unicodedata, copy

pal = json.load(open("voz_palavras.json", encoding="utf-8"))
DUR = pal[-1]["end"] + 1.2


def norm(w):
    w = unicodedata.normalize("NFD", w.lower()); w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", w)


POR_BLOCO = {}
for i, p in enumerate(pal): POR_BLOCO.setdefault(p["b"], []).append(i)
_cursor = {}


def achar(b, frase):
    """indice global da 1a palavra de `frase` no bloco b, depois do ultimo achado nesse bloco."""
    alvo = [norm(x) for x in frase.split()]; idx = POR_BLOCO[b]; ini = _cursor.get(b, 0)
    for k in range(ini, len(idx) - len(alvo) + 1):
        if [norm(pal[idx[k + j]]["w"]) for j in range(len(alvo))] == alvo:
            _cursor[b] = k + 1; return idx[k]
    raise KeyError(f"bloco {b}: '{frase}' nao achado")


def T(b, frase): return round(max(0, pal[achar(b, frase)]["start"] - .08), 2)


# ---------------- elenco ----------------
VC = {"chapeu": "cabelo", "roupa": [40, 165, 90], "detalhe": "botoes", "seed": 5}           # voce (verde: o azul sumia nos fundos azuis)
VCP = dict(VC, roupa=[175, 220, 170], detalhe=None)                                           # voce de pijama
BENE = {"chapeu": "bone", "roupa": [230, 120, 40], "seed": 12}
MAE = {"chapeu": "cabelo", "cor_chapeu": [150, 150, 155], "roupa": [170, 60, 110], "detalhe": "avental", "seed": 21}
GER = {"chapeu": "cabelo", "cor_chapeu": [60, 45, 35], "roupa": [55, 55, 70], "detalhe": "gravata", "seed": 31}
CAIXA = {"chapeu": "cabelo", "cor_chapeu": [120, 60, 30], "roupa": [190, 50, 40], "detalhe": "avental", "seed": 41}
VEND = {"chapeu": "cabelo", "cor_chapeu": [30, 30, 30], "roupa": [30, 30, 40], "detalhe": "gravata", "seed": 51}
TERNO = {"chapeu": "coco", "roupa": [30, 32, 40], "detalhe": "gravata", "seed": 61}
REP = {"chapeu": "cabelo", "cor_chapeu": [200, 160, 60], "roupa": [200, 40, 60], "seed": 71}
PRIMO = {"chapeu": "bone", "cor_chapeu": [100, 60, 140], "roupa": [130, 80, 170], "seed": 81}
ADV = {"chapeu": "cabelo", "cor_chapeu": [90, 90, 95], "roupa": [50, 50, 80], "detalhe": "gravata", "seed": 91}
PERITO = {"chapeu": "cabelo", "cor_chapeu": [40, 40, 40], "roupa": [235, 235, 235], "detalhe": "botoes", "seed": 101}
JUIZ = {"chapeu": "cabelo", "cor_chapeu": [200, 200, 200], "roupa": [20, 20, 25], "seed": 111}
CORR = {"chapeu": "cabelo", "cor_chapeu": [70, 40, 20], "roupa": [90, 120, 160], "detalhe": "gravata", "seed": 121}
COACH = {"chapeu": "cabelo", "cor_chapeu": [240, 200, 60], "roupa": [240, 240, 240], "detalhe": "gravata", "seed": 131}
POVO = [{"chapeu": c, "roupa": r, "seed": 140 + k} for k, (c, r) in enumerate(
    [("bone", [120, 80, 160]), ("cabelo", [200, 160, 60]), ("coco", [90, 90, 90]), ("cabelo", [60, 140, 160]), ("bandana", [160, 60, 60])])]


def A(base, anc, expr="neutro", pose="normal", **kw):
    return dict(base, ancora=anc, expr=expr, pose=pose, **kw)


def C(nome, ang="frente", hora="dia"): return {"tipo": "placa3d", "nome": nome, "angulo": ang, "hora": hora}
def COR(c): return {"tipo": "cor", "cor": list(c)}


def push(z0=1.0, z1=1.12, x=960, y=540, dx=0, dy=0): return {"de": [x, y, z0], "para": [x + dx, y + dy, z1]}
def rosto(i=0, z0=1.6, z1=1.95, parte="rosto"): return {"de": {"ator": i, "parte": "busto", "zoom": z0}, "para": {"ator": i, "parte": parte, "zoom": z1}}
def busto(i=0, z0=1.25, z1=1.45): return {"de": {"ator": i, "parte": "busto", "zoom": z0}, "para": {"ator": i, "parte": "busto", "zoom": z1}}


PIX = {"app": "Meu Banco", "titulo": "Pix recebido", "texto": "Você recebeu R$ 1,00"}


def cel_saldo(de, para, pos="mao", x=None, **kw):
    o = {"tipo": "celular", "tela": "saldo", "pos": pos, "nome": "Olá, Gui", "de": de, "para": para, "em": .1, "conta_em": .4, "conta_dur": 2.0}
    if x: o["x"] = x
    o.update(kw); return o


def cel_notif(lista, pos="close", hora="10:12", **kw):
    return dict({"tipo": "celular", "tela": "notificacao", "pos": pos, "hora": hora, "notificacoes": lista}, **kw)


def cel_chat(contato, msgs, pos="canto", **kw): return dict({"tipo": "celular", "tela": "chat", "pos": pos, "contato": contato, "mensagens": msgs}, **kw)


def cont(de, para, rotulo=None, **kw):
    o = {"tipo": "contador", "de": de, "para": para, "prefixo": "R$ ", "fundo": True, "em": .1, "conta_dur": 1.8}
    if rotulo: o["rotulo"] = rotulo
    o.update(kw); return o


def tt(txt, y=150, tam=76, em=0): return {"texto": txt, "y": y, "tam": tam, "em": em}


# ---------------- decupagem: (bloco, palavra-ancora, plano) ----------------
QN = lambda a="frente": C("quarto", a, "noite")  # noqa: E731
D = [
    # ===== BLOCO 1: gancho e promessa (planos curtos, 12 cortes em 30 s) =====
    (1, "Meia-noite", {"cenario": QN(), "entrada": "snap", "camera": push(1.0, 1.14, y=560, dy=40)}),
    (1, "Seu celular", {"cenario": QN("cama"), "camera": push(1.05, 1.3, y=560, dx=20, dy=60), "vfx": [{"tipo": "tremor", "forca": 6, "em": .5, "dur": .6}]}),
    (1, "Pix recebido", {"cenario": QN("cama"), "desfoque_fundo": 8, "transicao": "flash", "camera": push(1.3, 1.36, x=980, y=620),
                         "overlays": [cel_notif([dict(PIX, em=.15)], hora="00:00", data="domingo, 7 de dezembro")]}),
    (1, "Você nem conhece", {"cenario": QN(), "desfoque_fundo": 6, "camera": push(1.08, 1.16, y=560),
                             "overlays": [cel_notif([dict(PIX, em=0), {"app": "Meu Banco", "titulo": "Remetente", "texto": "*** desconhecido ***", "em": .9}],
                                                    pos="centro", hora="00:00", data="domingo, 7 de dezembro")]}),
    (1, "Um segundo depois", {"cenario": QN("cama"), "desfoque_fundo": 6, "transicao": "flash", "camera": push(1.2, 1.3, x=980, y=600, dy=20),
                              "overlays": [cel_notif([dict(PIX, em=0), dict(PIX, em=1.25), dict(PIX, em=2.75)], hora="00:00", data="domingo, 7 de dezembro")]}),
    (1, "E de novo", {"cenario": QN(), "desfoque_fundo": 8, "camera": push(1.1, 1.22, y=560),
                      "overlays": [cont(3, 6, "00:00:06", passo=1, casas=2, conta_dur=2.2)]}),
    (1, "Você desliga", {"cenario": QN("direita"), "camera": push(1.0, 1.1), "atores": [A(VCP, "direita:0", "dormindo", "normal")]}),
    (1, "De manhã", {"cenario": C("quarto", "frente", "dia"), "transicao": "viagem", "camera": push(1.0, 1.1),
                     "atores": [A(VCP, "frente:1", "chocado", "segura", expr_em=[[0, "neutro"], [1.2, "chocado"]])],
                     "overlays": [cel_saldo(0, 25200, x=1350, conta_dur=2.6, nome="Bom dia, Gui")]}),
    (1, "vinte e cinco mil", {"cenario": C("quarto", "frente", "dia"), "desfoque_fundo": 8, "transicao": "flash", "camera": push(1.15, 1.25),
                              "overlays": [cont(25200, 25204, "Saldo às 7h", passo=1, casas=2, conta_dur=3.0)], "vfx": [{"tipo": "linhas", "estilo": "impacto", "em": 0, "x": 960, "y": 540}]}),
    (1, "A regra é simples", {"cenario": COR((30, 20, 70)), "camera": push(1.0, 1.06), "texto_tela": tt("R$ 1 A CADA SEGUNDO", 470, 110)}),
    (1, "Pra sempre", {"cenario": COR((60, 25, 110)), "camera": push(1.0, 1.08), "texto_tela": tt("PRA SEMPRE", 470, 130)}),
    (1, "Dormindo", {"cenario": C("quarto", "esquerda", "noite"), "camera": push(1.0, 1.12), "atores": [A(VCP, "esquerda:0", "dormindo")]}),
    (1, "comendo", {"cenario": C("padaria", "frente", "dia"), "camera": push(1.0, 1.1), "atores": [A(VC, "frente:0", "feliz", "segura")]}),
    (1, "no banho", {"cenario": COR((40, 120, 160)), "camera": push(1.0, 1.1), "overlays": [cel_notif([dict(PIX, em=0), dict(PIX, em=.5), dict(PIX, em=1.0)], pos="centro", hora="07:41")]}),
    (1, "Não para nunca", {"cenario": COR((20, 15, 50)), "camera": push(1.0, 1.15), "overlays": [cont(86397, 86400, "a cada 24 horas", passo=1, conta_dur=1.4)]}),
    (1, "Parece o melhor", {"cenario": C("quarto", "frente", "dia"), "camera": busto(0), "atores": [A(VCP, "frente:0", "sorriso_largo", "comemora")]}),
    (1, "Mas fica até", {"cenario": C("quarto", "frente", "noite"), "look": "noite", "camera": push(1.05, 1.2), "atores": [A(VC, "frente:0", "pensando", "cruzado")]}),
    (1, "porque em um ano", {"cenario": COR((15, 10, 25)), "camera": push(1.0, 1.1), "texto_tela": tt("EM UM ANO…", 150, 96),
                             "overlays": [cont(0, 31536000, "em 1 ano", conta_dur=2.4, y=330)]}),
    (1, "ninguém deveria", {"cenario": C("quarto", "cama", "noite"), "camera": push(1.2, 1.4), "vfx": [{"tipo": "tremor", "forca": 4, "em": 0, "dur": 2}]}),

    # ===== BLOCO 2: Cap. 1 o primeiro minuto =====
    (2, "Sessenta segundos", {"cenario": C("quarto", "frente", "dia"), "desfoque_fundo": 8, "camera": push(1.05, 1.15),
                              "overlays": [cel_saldo(0, 60, pos="close", passo=1, conta_dur=2.6)]}),
    (2, "Um minuto inteiro", {"cenario": C("quarto", "direita", "dia"), "camera": busto(0), "atores": [A(VCP, "direita:0", "chocado", "segura")]}),
    (2, "vendo o saldo", {"cenario": C("quarto", "direita", "dia"), "desfoque_fundo": 8, "camera": push(1.1, 1.2),
                          "overlays": [cel_saldo(60, 62, pos="close", passo=1, conta_dur=2)]}),
    (2, "É hipnótico", {"cenario": C("quarto", "frente", "dia"), "camera": rosto(0), "atores": [A(VCP, "frente:0", "sorriso_largo", "segura")]}),
    (2, "Sessenta e um", {"cenario": COR((25, 20, 60)), "camera": push(1.0, 1.1), "overlays": [cont(61, 62, passo=1, casas=2, conta_dur=1.2)]}),
    (2, "Você faz a conta", {"cenario": C("quarto", "esquerda", "dia"), "camera": busto(0), "atores": [A(VCP, "esquerda:0", "pensando", "explica")]}),
    (2, "uma hora tem", {"cenario": COR((30, 40, 90)), "camera": push(1.0, 1.08), "texto_tela": tt("1 HORA = 3.600 SEGUNDOS", 470, 96)}),
    (2, "Três mil e seiscentos reais", {"cenario": COR((20, 60, 40)), "camera": push(1.0, 1.1), "overlays": [cont(0, 3600, "por hora", conta_dur=1.6)]}),
    (2, "Mais do que muita", {"cenario": C("quarto", "frente", "dia"), "camera": push(1.0, 1.1), "atores": [A(VCP, "frente:0", "chocado", "maos_rosto")]}),
    (2, "E você ainda", {"cenario": C("quarto", "frente", "dia"), "camera": rosto(0, 1.5, 2.0), "atores": [A(VCP, "frente:0", "rindo", "cintura")]}),

    # ===== BLOCO 3: Cap. 2 a primeira hora =====
    (3, "Primeira coisa", {"cenario": C("quarto", "frente", "dia"), "camera": busto(0), "atores": [A(VC, "frente:0", "convencido", "dedo_riste")]}),
    (3, "Você vai até", {"cenario": C("padaria", "frente", "dia"), "transicao": "viagem", "camera": push(1.0, 1.12),
                         "atores": [A(VC, "frente:2", "feliz", "normal", andando=True, para_ancora="frente:0"), A(CAIXA, "frente:3", "feliz", "normal")]}),
    (3, "Pão na chapa", {"cenario": C("padaria", "direita", "dia"), "camera": push(1.05, 1.2), "atores": [A(VC, "direita:0", "sorriso_largo", "aponta")],
                         "texto_tela": tt("PÃO NA CHAPA · SUCO · BOLO DE POTE", 150, 64)}),
    (3, "Passa o cartão", {"cenario": C("padaria", "frente", "dia"), "camera": busto(1), "atores": [A(VC, "frente:0", "desconfiado", "segura"), A(CAIXA, "frente:1", "neutro", "segura")]}),
    (3, "Aprovado", {"cenario": COR((20, 120, 60)), "camera": push(1.0, 1.12), "texto_tela": tt("APROVADO", 470, 150), "vfx": [{"tipo": "brilho", "x": 960, "y": 470, "raio": 420, "cor": [120, 255, 160], "forca": 140}]}),
    (3, "Enquanto você mastiga", {"cenario": C("padaria", "esquerda", "dia"), "desfoque_fundo": 6, "camera": push(1.05, 1.15),
                                  "atores": [A(VC, "esquerda:0", "feliz", "segura")], "overlays": [cel_saldo(25920, 25950, x=1400)]}),
    (3, "Você ri sozinho", {"cenario": C("padaria", "frente", "dia"), "camera": rosto(0), "atores": [A(VC, "frente:0", "rindo", "cintura"), A(CAIXA, "frente:1", "desconfiado", "cruzado")]}),
    (3, "A moça do caixa", {"cenario": C("padaria", "frente", "dia"), "camera": rosto(1), "atores": [A(VC, "frente:0", "rindo", "cintura"), A(CAIXA, "frente:1", "desconfiado", "cruzado")]}),
    (3, "Mas tem um detalhe", {"cenario": C("padaria", "direita", "dia"), "camera": push(1.1, 1.25), "atores": [A(VC, "direita:0", "pensando", "normal")]}),
    (3, "cada Pix chega", {"cenario": COR((30, 25, 70)), "camera": push(1.0, 1.1),
                           "overlays": [cel_notif([dict(PIX, em=k * .35) for k in range(8)], pos="centro", hora="09:58")]}),
    (3, "São três mil", {"cenario": COR((60, 20, 30)), "camera": push(1.0, 1.15), "overlays": [cont(0, 3600, "notificações por hora", prefixo="", conta_dur=1.6)]}),
    (3, "O celular esquenta", {"cenario": C("padaria", "frente", "dia"), "desfoque_fundo": 8, "camera": push(1.15, 1.3),
                               "overlays": [cel_notif([dict(PIX, em=k * .2) for k in range(10)], pos="close", hora="09:59")], "vfx": [{"tipo": "tremor", "forca": 8, "em": 0, "dur": 2.5}]}),
    (3, "e às dez da manhã", {"cenario": COR((10, 10, 12)), "camera": push(1.0, 1.05), "texto_tela": tt("10:00 · TRAVOU", 470, 110), "transicao": "flash"}),

    # ===== BLOCO 4: Cap. 3 dia 1 =====
    (4, "Fim do primeiro dia", {"cenario": C("quarto", "frente", "noite"), "camera": push(1.0, 1.12), "texto_tela": tt("DIA 1", 150, 90),
                                "atores": [A(VC, "frente:0", "chocado", "segura")]}),
    (4, "Oitenta e seis mil", {"cenario": COR((20, 15, 50)), "camera": push(1.0, 1.1), "overlays": [cont(0, 86400, "dia 1", conta_dur=2.2)]}),
    (4, "Num dia só", {"cenario": COR((30, 40, 90)), "camera": push(1.0, 1.08), "texto_tela": tt("1 DIA > 4 ANOS DE SALÁRIO MÍNIMO", 470, 80)}),
    (4, "E aí o telefone", {"cenario": C("sala_mae", "frente", "noite"), "camera": push(1.0, 1.2, dx=-200), "atores": [A(VC, "frente:1", "assustado", "normal")],
                            "vfx": [{"tipo": "tremor", "forca": 3, "em": .3, "dur": 1.5}]}),
    (4, "Ninguém liga mais", {"cenario": C("sala_mae", "esquerda", "noite"), "camera": busto(0), "atores": [A(VC, "esquerda:0", "desconfiado", "segura")]}),
    (4, "É o gerente", {"cenario": C("agencia", "esquerda", "dia"), "transicao": "viagem", "camera": busto(0), "atores": [A(GER, "esquerda:0", "neutro", "segura", fala=True)]}),
    (4, "Ele quer saber", {"cenario": C("agencia", "esquerda", "dia"), "camera": rosto(0), "atores": [A(GER, "esquerda:0", "desconfiado", "explica", fala=True)]}),
    (4, "por que a sua conta", {"cenario": COR((30, 25, 70)), "camera": push(1.0, 1.1), "overlays": [cont(0, 86400, "transferências de R$ 1", prefixo="", conta_dur=2.0)]}),
    (4, "em vinte e quatro", {"cenario": C("agencia", "frente", "dia"), "camera": push(1.0, 1.1), "atores": [A(GER, "frente:0", "chocado", "maos_rosto")]}),
    (4, "Você responde", {"cenario": C("sala_mae", "frente", "noite"), "camera": rosto(0), "atores": [A(VC, "frente:0", "triste", "segura", fala=True)]}),
    (4, "Do outro lado", {"cenario": C("agencia", "direita", "dia"), "camera": push(1.05, 1.2), "atores": [A(GER, "direita:0", "pensando", "cruzado")]}),
    (4, "Mas, por enquanto", {"cenario": COR((15, 40, 30)), "camera": push(1.0, 1.1), "overlays": [cont(86400, 86460, "e continua caindo", passo=1, conta_dur=3.0)]}),

    # ===== BLOCO 5: Cap. 4 dia 3 =====
    (5, "Terceiro dia", {"cenario": COR((20, 15, 50)), "camera": push(1.0, 1.1), "texto_tela": tt("DIA 3", 150, 90), "overlays": [cont(86400, 259200, "dia 3", conta_dur=2.0)]}),
    (5, "A primeira coisa", {"cenario": C("quarto", "frente", "dia"), "camera": busto(0), "atores": [A(VC, "frente:0", "pensando", "segura")]}),
    (5, "Você abre o aplicativo", {"cenario": C("quarto", "direita", "dia"), "desfoque_fundo": 8, "camera": push(1.05, 1.15),
                                   "overlays": [cel_notif([{"app": "Meu Banco", "titulo": "Fatura paga", "texto": "Cartão de crédito: R$ 4.870,00", "em": .3}], pos="centro", hora="09:12")]}),
    (5, "Depois o cheque", {"cenario": C("quarto", "direita", "dia"), "desfoque_fundo": 8, "camera": push(1.1, 1.2),
                            "overlays": [cel_notif([{"app": "Meu Banco", "titulo": "Cheque especial", "texto": "Quitado: R$ 2.310,00", "em": .2},
                                                    {"app": "Meu Banco", "titulo": "Empréstimo", "texto": "Quitado: R$ 11.500,00", "em": 1.4}], pos="centro", hora="09:20")]}),
    (5, "Leva menos", {"cenario": C("quarto", "frente", "dia"), "camera": rosto(0), "atores": [A(VC, "frente:0", "sorriso_largo", "comemora")]}),
    (5, "Aí você liga", {"cenario": C("quarto", "esquerda", "dia"), "camera": busto(0), "atores": [A(VC, "esquerda:0", "feliz", "segura", fala=True)]}),
    (5, "Ela está devendo", {"cenario": C("sala_mae", "frente", "dia"), "transicao": "viagem", "camera": busto(0), "atores": [A(MAE, "frente:0", "triste", "segura")]}),
    (5, "Você paga", {"cenario": C("sala_mae", "direita", "dia"), "camera": push(1.0, 1.12), "atores": [A(MAE, "direita:0", "chocado", "maos_rosto")],
                      "overlays": [cel_notif([{"app": "Meu Banco", "titulo": "Pix enviado", "texto": "Aluguel 12 meses: R$ 14.400,00", "em": .3}], pos="canto")]}),
    (5, "e ela chora", {"cenario": C("sala_mae", "frente", "dia"), "camera": rosto(0), "atores": [A(MAE, "frente:0", "triste", "maos_rosto")]}),
    (5, "Ela pergunta", {"cenario": C("sala_mae", "esquerda", "dia"), "camera": busto(0), "atores": [A(MAE, "esquerda:0", "desconfiado", "explica", fala=True)]}),
    (5, "Você diz que", {"cenario": C("quarto", "frente", "dia"), "camera": rosto(0), "atores": [A(VC, "frente:0", "convencido", "segura", fala=True)]}),
    (5, "É a primeira mentira", {"cenario": COR((50, 15, 20)), "camera": push(1.0, 1.1), "texto_tela": tt("1ª MENTIRA", 470, 120)}),
    (5, "Porque já dá", {"cenario": C("quarto", "frente", "noite"), "camera": push(1.05, 1.2), "atores": [A(VC, "frente:0", "pensando", "cruzado")]}),

    # ===== BLOCO 6: Cap. 5 dia 7 =====
    (6, "Sete dias", {"cenario": COR((20, 15, 50)), "camera": push(1.0, 1.1), "texto_tela": tt("DIA 7", 150, 90), "overlays": [cont(259200, 604800, "dia 7", conta_dur=2.0)]}),
    (6, "Você pediu demissão", {"cenario": COR((40, 40, 50)), "camera": push(1.0, 1.08),
                                "overlays": [cel_chat("Chefe", [{"de": "eu", "texto": "Peço demissão. Obrigado por tudo!", "em": .4}, {"de": "outro", "texto": "Como assim??", "em": 1.8}], pos="centro")]}),
    (6, "No quinto", {"cenario": C("concessionaria", "frente", "dia"), "transicao": "viagem", "camera": push(1.0, 1.12),
                      "atores": [A(VC, "frente:0", "feliz", "aponta"), A(VEND, "frente:1", "neutro", "segura")]}),
    (6, "enquanto o vendedor", {"cenario": C("concessionaria", "esquerda", "dia"), "camera": busto(0), "atores": [A(VEND, "esquerda:0", "pensando", "segura")],
                                "overlays": [cel_saldo(345600, 346020, x=1450, passo=1)]}),
    (6, "E aí começa", {"cenario": C("concessionaria", "direita", "dia"), "camera": busto(0), "atores": [A(VC, "direita:0", "convencido", "cintura")]}),
    (6, "Um tênis", {"cenario": COR((30, 30, 40)), "camera": push(1.0, 1.1), "texto_tela": tt("TÊNIS R$ 2.000 = 34 MIN", 470, 96)}),
    (6, "Uma viagem", {"cenario": {"tipo": "mar"}, "camera": push(1.0, 1.15), "texto_tela": tt("NORONHA = 1 TARDE", 470, 96)}),
    (6, "Tudo vira tempo", {"cenario": C("quarto", "frente", "dia"), "camera": rosto(0), "atores": [A(VC, "frente:0", "pensando", "explica")]}),
    (6, "E as pessoas", {"cenario": COR((30, 20, 60)), "camera": push(1.0, 1.1),
                         "overlays": [cel_notif([{"app": "WhatsApp", "titulo": "Primo Juninho", "texto": "Bom diaaa primão!! 🙏", "em": .2},
                                                 {"app": "WhatsApp", "titulo": "Tia Cida", "texto": "Saudades, querido", "em": .8},
                                                 {"app": "WhatsApp", "titulo": "Desconhecido", "texto": "Oi, lembra de mim?", "em": 1.4}], pos="centro", hora="08:00")]}),
    (6, "O primo", {"cenario": C("predio_rua", "frente", "dia"), "camera": busto(0), "atores": [A(PRIMO, "frente:0", "sorriso_largo", "acena")]}),
    (6, "O Bené", {"cenario": C("sala_mae", "frente", "dia"), "camera": busto(0), "atores": [A(BENE, "frente:0", "feliz", "acena")],
                   "overlays": [cel_chat("Bené", [{"de": "outro", "texto": "Mano, empresta 50?", "em": .6}], pos="canto")]}),
    (6, "Você manda", {"cenario": COR((25, 20, 60)), "camera": push(1.0, 1.08),
                       "overlays": [cel_chat("Bené", [{"de": "outro", "texto": "Mano, empresta 50?", "em": 0}, {"de": "eu", "texto": "Mandei 5 mil. Fica com Deus 🙏", "em": .3},
                                                      {"de": "outro", "texto": "CINCO MIL??", "em": 1.4}], pos="centro")]}),
    (6, "Leva menos", {"cenario": COR((15, 40, 30)), "camera": push(1.0, 1.1), "overlays": [cont(0, 5000, "recupera em 1h23", conta_dur=1.8)]}),

    # ===== BLOCO 7: Cap. 6 dia 15 =====
    (7, "Quinze dias", {"cenario": COR((20, 15, 50)), "camera": push(1.0, 1.1), "texto_tela": tt("DIA 15", 150, 90), "overlays": [cont(604800, 1296000, "dia 15", conta_dur=2.0)]}),
    (7, "Você já é milionário", {"cenario": C("quarto", "frente", "dia"), "camera": busto(0), "atores": [A(VC, "frente:0", "sorriso_largo", "bracos_cima")]}),
    (7, "Agora a brincadeira", {"cenario": C("quarto", "esquerda", "dia"), "camera": rosto(0), "atores": [A(VC, "esquerda:0", "convencido", "explica")]}),
    (7, "Um apartamento", {"cenario": C("apto_novo", "frente", "dia"), "camera": push(1.0, 1.12), "texto_tela": tt("APÊ 2 QUARTOS = 4 DIAS", 150, 80)}),
    (7, "Uma casa na praia", {"cenario": {"tipo": "mar"}, "camera": push(1.0, 1.12), "texto_tela": tt("CASA NA PRAIA = 2 SEMANAS", 150, 80)}),
    (7, "O salário", {"cenario": C("agencia", "frente", "dia"), "camera": push(1.0, 1.12), "texto_tela": tt("1 ANO DE MÉDICO < 4 DIAS", 150, 80)}),
    (7, "Você entra", {"cenario": C("concessionaria", "frente", "dia"), "transicao": "viagem", "camera": push(1.0, 1.12),
                       "atores": [A(dict(VC, roupa=[230, 180, 60], detalhe=None), "frente:2", "feliz", "normal", andando=True, para_ancora="frente:0"),
                                  A(VEND, "frente:1", "desconfiado", "cruzado")]}),
    (7, "e o vendedor nem", {"cenario": C("concessionaria", "direita", "dia"), "camera": busto(0), "atores": [A(VEND, "direita:0", "convencido", "cruzado")]}),
    (7, "Você paga o carro", {"cenario": C("concessionaria", "frente", "dia"), "camera": push(1.05, 1.15),
                              "atores": [A(dict(VC, roupa=[230, 180, 60], detalhe=None), "frente:0", "convencido", "segura"), A(VEND, "frente:1", "chocado", "normal")]}),
    (7, "Ele levanta", {"cenario": C("concessionaria", "direita", "dia"), "camera": rosto(0), "atores": [A(VEND, "direita:0", "sorriso_largo", "bracos_cima")]}),
    (7, "É engraçado", {"cenario": C("concessionaria", "esquerda", "dia"), "camera": busto(0), "atores": [A(dict(VC, roupa=[230, 180, 60], detalhe=None), "esquerda:0", "pensando", "cintura")]}),
    (7, "Mas repara", {"cenario": C("quarto", "frente", "noite"), "camera": push(1.05, 1.2), "atores": [A(VC, "frente:0", "desconfiado", "segura")]}),
    (7, "E, pior", {"cenario": COR((10, 10, 15)), "camera": push(1.0, 1.15), "texto_tela": tt("O QUE VÃO QUERER EM TROCA?", 470, 90)}),

    # ===== BLOCO 8: Cap. 7 dia 30 =====
    (8, "Um mês", {"cenario": COR((20, 15, 50)), "camera": push(1.0, 1.1), "texto_tela": tt("DIA 30", 150, 90), "overlays": [cont(1296000, 2592000, "dia 30", conta_dur=2.0)]}),
    (8, "Você é milionário", {"cenario": C("quarto", "frente", "dia"), "camera": busto(0), "atores": [A(VC, "frente:0", "rindo", "comemora")]}),
    (8, "E aqui vale", {"cenario": COR((30, 40, 90)), "camera": push(1.0, 1.06), "texto_tela": tt("1 MILHÃO DE SEGUNDOS = 11,5 DIAS", 470, 84)}),
    (8, "Mas um bilhão", {"cenario": COR((90, 30, 40)), "camera": push(1.0, 1.12), "texto_tela": tt("1 BILHÃO = 31 ANOS E 8 MESES", 470, 88)}),
    (8, "Ou seja", {"cenario": COR((25, 60, 40)), "camera": push(1.0, 1.08), "overlays": [cont(0, 1000000, "1º milhão: menos de 2 semanas", conta_dur=2.2)]}),
    (8, "Pra chegar ao primeiro bilhão", {"cenario": COR((60, 20, 30)), "camera": push(1.0, 1.08), "overlays": [cont(0, 1000000000, "1º bilhão: 31 anos", conta_dur=2.6)]}),
    (8, "O seu dinheiro", {"cenario": C("quarto", "esquerda", "dia"), "camera": rosto(0), "atores": [A(VC, "esquerda:0", "pensando", "explica")]}),
    (8, "Nesse mês", {"cenario": C("apto_novo", "frente", "dia"), "transicao": "viagem", "camera": push(1.0, 1.15),
                      "atores": [A(VC, "frente:2", "sorriso_largo", "normal", andando=True, para_ancora="frente:0")]}),
    (8, "Três quartos", {"cenario": C("apto_novo", "esquerda", "dia"), "camera": push(1.0, 1.12), "texto_tela": tt("3 QUARTOS · VARANDA · VISTA PRO MAR", 150, 64)}),
    (8, "O corretor", {"cenario": C("apto_novo", "direita", "dia"), "camera": busto(0), "atores": [A(CORR, "direita:0", "feliz", "explica", fala=True), A(VC, "direita:1", "neutro")]}),
    (8, "Você ri", {"cenario": C("apto_novo", "frente", "dia"), "camera": rosto(0), "atores": [A(VC, "frente:0", "rindo", "cintura")]}),
    (8, "Na primeira noite", {"cenario": C("apto_novo", "frente", "noite"), "transicao": "viagem", "camera": push(1.0, 1.15), "atores": [A(VCP, "frente:0", "neutro", "normal")]}),
    (8, "olha pro teto", {"cenario": C("apto_novo", "esquerda", "noite"), "camera": push(1.1, 1.3), "atores": [A(VCP, "esquerda:0", "pensando", "cruzado")]}),
    (8, "Bzz", {"cenario": COR((10, 10, 20)), "camera": push(1.0, 1.05), "texto_tela": tt("BZZ. BZZ. BZZ.", 470, 120), "vfx": [{"tipo": "tremor", "forca": 10, "em": 0, "dur": 2.5}]}),
    (8, "O celular vibra no bolso", {"cenario": C("apto_novo", "frente", "noite"), "camera": rosto(0), "atores": [A(VCP, "frente:0", "triste", "segura")],
                                     "vfx": [{"tipo": "tremor", "forca": 3, "em": 0, "dur": 3}]}),
    (8, "E é aqui", {"cenario": COR((15, 25, 50)), "camera": push(1.0, 1.15), "texto_tela": tt("UM FATO REAL", 470, 120)}),

    # ===== BLOCO 9: Cap. 8 o fato real =====
    (9, "Em janeiro", {"cenario": COR((20, 40, 80)), "camera": push(1.0, 1.06), "texto_tela": tt("JANEIRO DE 2025", 150, 90)}),
    (9, "a Receita Federal", {"cenario": C("agencia", "frente", "dia"), "camera": push(1.0, 1.12), "texto_tela": tt("RECEITA FEDERAL", 150, 84)}),
    (9, "acima de cinco mil", {"cenario": COR((20, 40, 80)), "camera": push(1.0, 1.1), "texto_tela": tt("PIX ACIMA DE R$ 5 MIL/MÊS", 470, 96)}),
    (9, "Não era um imposto", {"cenario": COR((30, 30, 40)), "camera": push(1.0, 1.08), "texto_tela": tt("NÃO ERA IMPOSTO NOVO", 470, 96)}),
    (9, "Era só um aviso", {"cenario": C("agencia", "direita", "dia"), "camera": push(1.05, 1.15), "atores": [A(GER, "direita:0", "desconfiado", "segura")]}),
    (9, "Mesmo assim", {"cenario": COR((40, 40, 50)), "camera": push(1.0, 1.08),
                        "overlays": [cel_notif([{"app": "Notícias", "titulo": "URGENTE", "texto": "Governo vai taxar o Pix?", "em": .2},
                                                {"app": "Grupo da Família", "titulo": "Tio Zé", "texto": "VÃO TAXAR O PIX!!! compartilhem", "em": .9},
                                                {"app": "Notícias", "titulo": "Agora", "texto": "Receita revoga a norma", "em": 2.2}], pos="centro", hora="15/01")]}),
    (9, "Agora pensa", {"cenario": C("apto_novo", "frente", "dia"), "camera": busto(0), "atores": [A(VC, "frente:0", "pensando", "segura")]}),
    (9, "Cinco mil reais por mês", {"cenario": COR((90, 70, 10)), "camera": push(1.0, 1.1), "texto_tela": tt("ALERTA: R$ 5.000/MÊS", 470, 100)}),
    (9, "Você recebe", {"cenario": COR((20, 60, 40)), "camera": push(1.0, 1.1), "overlays": [cont(0, 5000, "a cada 1h23min", conta_dur=1.6)]}),
    (9, "Dois milhões e meio", {"cenario": COR((30, 25, 70)), "camera": push(1.0, 1.12),
                                "overlays": [cel_notif([dict(PIX, em=k * .15) for k in range(14)], pos="centro", hora="23:59")]}),
    (9, "Para qualquer", {"cenario": C("agencia", "esquerda", "dia"), "camera": push(1.05, 1.2), "atores": [A(GER, "esquerda:0", "desconfiado", "cruzado")]}),
    (9, "Parece lavagem", {"cenario": COR((110, 15, 20)), "camera": push(1.0, 1.15), "transicao": "flash", "texto_tela": tt("LAVAGEM DE DINHEIRO?", 470, 110),
                           "vfx": [{"tipo": "linhas", "estilo": "impacto", "em": 0, "x": 960, "y": 540}]}),

    # ===== BLOCO 10: VIRADA cap. 9 dia 90 =====
    (10, "Noventa dias", {"cenario": COR((20, 15, 50)), "camera": push(1.0, 1.1), "texto_tela": tt("DIA 90", 150, 90), "overlays": [cont(2592000, 7776000, "dia 90", conta_dur=2.0)]}),
    (10, "Segunda-feira", {"cenario": C("apto_novo", "direita", "dia"), "camera": push(1.0, 1.15, dx=200), "texto_tela": tt("SEGUNDA · 8:00", 150, 72)}),
    (10, "Não é o Bené", {"cenario": C("predio_rua", "frente", "dia"), "transicao": "viagem", "camera": push(1.0, 1.12),
                          "atores": [A(TERNO, "frente:0", "bravo", "segura"), A(dict(TERNO, seed=62, chapeu="cabelo", cor_chapeu=[30, 30, 30]), "frente:1", "neutro", "cruzado")]}),
    (10, "Eles têm", {"cenario": C("predio_rua", "esquerda", "dia"), "camera": rosto(0), "atores": [A(TERNO, "esquerda:0", "bravo", "dedo_riste", fala=True)]}),
    (10, "de onde vem", {"cenario": COR((60, 10, 15)), "camera": push(1.0, 1.15), "texto_tela": tt("DE ONDE VEM ESSE DINHEIRO?", 470, 96)}),
    (10, "E você não tem", {"cenario": C("apto_novo", "frente", "dia"), "camera": rosto(0), "atores": [A(VC, "frente:0", "assustado", "maos_rosto")]}),
    (10, "Não tem empresa", {"cenario": COR((30, 30, 40)), "camera": push(1.0, 1.08), "texto_tela": tt("SEM EMPRESA · SEM HERANÇA · SEM PRÊMIO", 470, 70)}),
    (10, "Só tem um celular", {"cenario": C("apto_novo", "frente", "dia"), "desfoque_fundo": 8, "camera": push(1.1, 1.22),
                               "overlays": [cel_notif([dict(PIX, em=k * .3) for k in range(8)], pos="close", hora="08:03")], "vfx": [{"tipo": "tremor", "forca": 6, "em": 0, "dur": 2.5}]}),
    (10, "No mesmo dia", {"cenario": COR((80, 10, 15)), "camera": push(1.0, 1.1), "transicao": "flash",
                          "overlays": [cel_notif([{"app": "Meu Banco", "titulo": "CONTA BLOQUEADA", "texto": "Movimentação suspensa por análise", "em": .3}], pos="centro", hora="17:40", cor=[140, 30, 40])]}),
    (10, "E aqui está", {"cenario": C("apto_novo", "esquerda", "noite"), "camera": push(1.05, 1.2), "atores": [A(VC, "esquerda:0", "triste", "cruzado")]}),
    (10, "Um real por segundo", {"cenario": COR((25, 20, 40)), "camera": push(1.0, 1.1),
                                 "overlays": [cel_saldo(7776000, 7776040, pos="centro", passo=1, rotulo="Saldo bloqueado", conta_dur=3)]}),
    (10, "Você está ficando", {"cenario": C("padaria", "frente", "dia"), "camera": busto(0), "atores": [A(VC, "frente:0", "triste", "segura"), A(CAIXA, "frente:1", "desconfiado", "cruzado")],
                               "texto_tela": tt("CARTÃO RECUSADO", 150, 80)}),

    # ===== BLOCO 11: cap. 10 dia 120 =====
    (11, "Quatro meses", {"cenario": COR((20, 15, 50)), "camera": push(1.0, 1.1), "texto_tela": tt("DIA 120", 150, 90), "overlays": [cont(7776000, 10368000, "dia 120", conta_dur=2.0)]}),
    (11, "A história vaza", {"cenario": C("agencia", "direita", "dia"), "camera": push(1.05, 1.2), "atores": [A(GER, "direita:0", "convencido", "explica", fala=True), A(dict(CAIXA, seed=44), "direita:1", "chocado")]}),
    (11, "e de repente", {"cenario": C("predio_rua", "frente", "dia"), "transicao": "viagem", "camera": push(1.0, 1.12),
                          "atores": [A(REP, "frente:0", "feliz", "segura", fala=True)], "texto_tela": tt("AO VIVO", 120, 60)}),
    (11, "O homem que ganha", {"cenario": C("predio_rua", "esquerda", "dia"), "camera": busto(0), "atores": [A(REP, "esquerda:0", "convencido", "aponta", fala=True)],
                               "texto_tela": tt("O HOMEM DO R$ 1 POR SEGUNDO", 150, 64)}),
    (11, "Seu nome vira", {"cenario": COR((30, 30, 40)), "camera": push(1.0, 1.08),
                           "overlays": [cel_notif([{"app": "X", "titulo": "Em alta", "texto": "#1RealPorSegundo", "em": .2}, {"app": "Notícias", "titulo": "Brasil", "texto": "Quem é o homem do Pix infinito?", "em": .9}], pos="centro")]}),
    (11, "Tem gente dizendo que é golpe", {"cenario": C("predio_rua", "direita", "dia"), "camera": push(1.0, 1.1), "atores": [A(POVO[0], "direita:0", "bravo", "aponta"), A(POVO[1], "direita:1", "desconfiado", "cruzado")]}),
    (11, "Tem gente dizendo que é milagre", {"cenario": C("predio_rua", "direita", "dia"), "camera": push(1.1, 1.2), "atores": [A(POVO[2], "direita:0", "sorriso_largo", "bracos_cima")]}),
    (11, "Tem um coach", {"cenario": COR((240, 200, 60)), "camera": push(1.0, 1.1), "atores": [{**COACH, "x": 960, "y": 900, "escala": 1.0, "expr": "sorriso_largo", "pose": "explica", "fala": True}],
                          "texto_tela": tt("CURSO: DINHEIRO QUE CAI SOZINHO", 150, 64)}),
    (11, "E tem uma fila", {"cenario": C("predio_rua", "frente", "dia"), "camera": push(1.0, 1.12),
                            "atores": [A(POVO[k], f"frente:{k}", "triste", "segura") for k in range(4)]}),
    (11, "remédio", {"cenario": COR((60, 50, 70)), "camera": push(1.0, 1.1), "texto_tela": tt("REMÉDIO · CIRURGIA · DÍVIDA · FACULDADE", 470, 70)}),
    (11, "Você quer ajudar", {"cenario": C("apto_novo", "frente", "dia"), "camera": busto(0), "atores": [A(VC, "frente:0", "triste", "mao_cabeca")]}),
    (11, "Pela primeira vez", {"cenario": C("apto_novo", "frente", "noite"), "camera": rosto(0, 1.5, 2.0), "atores": [A(VC, "frente:0", "triste", "cruzado")]}),

    # ===== BLOCO 12: cap. 11 dia 180 =====
    (12, "Seis meses", {"cenario": COR((20, 15, 50)), "camera": push(1.0, 1.1), "texto_tela": tt("DIA 180", 150, 90),
                        "overlays": [cont(10368000, 15552000, "congelados", conta_dur=2.0, cor_final=[120, 200, 255])]}),
    (12, "O advogado custa", {"cenario": C("agencia", "esquerda", "dia"), "camera": busto(0), "atores": [A(ADV, "esquerda:0", "convencido", "explica", fala=True)]}),
    (12, "Você descobre", {"cenario": COR((60, 15, 20)), "camera": push(1.0, 1.1), "texto_tela": tt("ATÉ 27,5% + MULTA", 470, 110)}),
    (12, "O carro foi", {"cenario": C("predio_rua", "esquerda", "dia"), "camera": push(1.0, 1.12), "texto_tela": tt("APREENDIDO", 150, 90)}),
    (12, "Os amigos novos", {"cenario": C("apto_novo", "frente", "dia"), "camera": push(1.0, 1.12), "atores": [A(VC, "frente:0", "triste", "normal")]}),
    (12, "O primo parou", {"cenario": COR((30, 30, 40)), "camera": push(1.0, 1.06), "overlays": [cel_chat("Primo Juninho", [{"de": "eu", "texto": "Bom dia, primo", "em": .3}], pos="centro")]}),
    (12, "Sua mãe", {"cenario": C("sala_mae", "frente", "noite"), "camera": busto(0), "atores": [A(MAE, "frente:0", "triste", "maos_rosto")]}),
    (12, "E o Bené", {"cenario": C("apto_novo", "direita", "dia"), "transicao": "viagem", "camera": busto(0), "atores": [A(BENE, "direita:0", "feliz", "segura")]}),
    (12, "Arroz, feijão", {"cenario": COR((200, 120, 50)), "camera": push(1.0, 1.1), "texto_tela": tt("ARROZ · FEIJÃO · OVO · BANANA", 470, 80)}),
    (12, "Do jeito que", {"cenario": C("apto_novo", "frente", "dia"), "camera": push(1.05, 1.15), "atores": [A(BENE, "frente:0", "sorriso_largo", "explica", fala=True), A(VC, "frente:1", "feliz")]}),
    (12, "Ele foi o único", {"cenario": C("apto_novo", "frente", "dia"), "camera": rosto(1), "atores": [A(BENE, "frente:0", "feliz", "normal"), A(VC, "frente:1", "triste", "normal")]}),
    (12, "Vocês comeram", {"cenario": C("apto_novo", "esquerda", "entardecer" if False else "noite"), "camera": push(1.0, 1.15),
                           "atores": [A(BENE, "esquerda:0", "rindo", "segura"), A(VC, "esquerda:1", "rindo", "segura")]}),

    # ===== BLOCO 13: cap. 12 dia 270 =====
    (13, "Nove meses", {"cenario": COR((20, 15, 50)), "camera": push(1.0, 1.1), "texto_tela": tt("DIA 270", 150, 90), "overlays": [cont(15552000, 23328000, "dia 270", conta_dur=2.0)]}),
    (13, "O processo anda", {"cenario": C("tribunal", "frente", "dia"), "camera": push(1.0, 1.1)}),
    (13, "Seu advogado tem", {"cenario": C("agencia", "esquerda", "dia"), "camera": rosto(0), "atores": [A(ADV, "esquerda:0", "convencido", "dedo_riste", fala=True)]}),
    (13, "Vocês levam", {"cenario": C("agencia", "frente", "dia"), "transicao": "viagem", "camera": push(1.0, 1.12),
                         "atores": [A(PERITO, "frente:0", "neutro", "segura"), A(VC, "frente:1", "neutro", "normal")]}),
    (13, "Ele fica oito horas", {"cenario": C("agencia", "direita", "dia"), "camera": busto(0), "atores": [A(PERITO, "direita:0", "pensando", "segura")], "texto_tela": tt("8 HORAS", 150, 80)}),
    (13, "Vinte e oito mil", {"cenario": COR((25, 20, 60)), "camera": push(1.0, 1.1), "overlays": [cont(0, 28800, "Pix em 8 horas", prefixo="", conta_dur=2.2)]}),
    (13, "O relatório", {"cenario": C("agencia", "direita", "dia"), "camera": rosto(0), "atores": [A(PERITO, "direita:0", "chocado", "explica", fala=True)]}),
    (13, "Não explica", {"cenario": COR((20, 60, 40)), "camera": push(1.0, 1.08), "texto_tela": tt("FORA DA LISTA DE SUSPEITOS", 470, 90)}),
    (13, "E o juiz", {"cenario": C("tribunal", "frente", "dia"), "camera": push(1.0, 1.15), "atores": [A(JUIZ, "frente:0", "neutro", "segura", fala=True)]}),

    # ===== BLOCO 14: cap. 13 dia 365 =====
    (14, "Um ano", {"cenario": COR((20, 15, 50)), "camera": push(1.0, 1.1), "texto_tela": tt("DIA 365", 150, 90), "overlays": [cont(23328000, 31536000, "1 ano", conta_dur=2.2)]}),
    (14, "A conta foi liberada", {"cenario": COR((40, 40, 50)), "camera": push(1.0, 1.08), "texto_tela": tt("IMPOSTOS · MULTAS · HONORÁRIOS", 470, 80)}),
    (14, "Sobrou muito", {"cenario": C("apto_novo", "frente", "dia"), "camera": busto(0), "atores": [A(VC, "frente:0", "neutro", "segura")]}),
    (14, "Mas o celular", {"cenario": C("apto_novo", "frente", "noite"), "desfoque_fundo": 8, "camera": push(1.1, 1.25),
                           "overlays": [cel_notif([dict(PIX, em=k * .4) for k in range(6)], pos="close", hora="03:00")], "vfx": [{"tipo": "tremor", "forca": 5, "em": 0, "dur": 2}]}),
    (14, "No velório", {"cenario": COR((25, 25, 30)), "camera": push(1.0, 1.1), "texto_tela": tt("NO VELÓRIO", 470, 100), "vfx": [{"tipo": "tremor", "forca": 4, "em": .3, "dur": 1}]}),
    (14, "No meio do seu casamento", {"cenario": COR((235, 225, 215)), "camera": push(1.0, 1.1), "texto_tela": tt("NO CASAMENTO", 470, 100), "vfx": [{"tipo": "tremor", "forca": 4, "em": .3, "dur": 1}]}),
    (14, "Um real", {"cenario": COR((10, 10, 15)), "camera": push(1.0, 1.15), "overlays": [cel_notif([dict(PIX, em=k * .5) for k in range(5)], pos="centro", hora="23:59")]}),
    (14, "Você não consegue", {"cenario": C("apto_novo", "esquerda", "noite"), "camera": rosto(0), "atores": [A(VC, "esquerda:0", "triste", "mao_cabeca")]}),
    (14, "E quando você", {"cenario": C("apto_novo", "frente", "noite"), "camera": push(1.0, 1.2), "atores": [A(VC, "frente:0", "triste", "cruzado")]}),

    # ===== BLOCO 15: desfecho =====
    (15, "O dinheiro resolveu", {"cenario": C("sala_mae", "frente", "dia"), "camera": push(1.0, 1.1), "atores": [A(MAE, "frente:0", "feliz", "normal"), A(VC, "frente:1", "feliz", "normal")]}),
    (15, "Você nunca mais", {"cenario": C("padaria", "frente", "dia"), "camera": push(1.0, 1.1), "atores": [A(VC, "frente:0", "feliz", "segura"), A(CAIXA, "frente:1", "feliz", "acena")]}),
    (15, "Mas ele trouxe", {"cenario": C("apto_novo", "direita", "noite"), "camera": push(1.05, 1.2, dx=200), "texto_tela": tt("DE ONDE VEM?", 150, 90)}),
    (15, "E trouxe uma coisa", {"cenario": C("apto_novo", "frente", "noite"), "camera": rosto(0, 1.4, 1.9), "atores": [A(VC, "frente:0", "triste", "normal")]}),
    (15, "No fim", {"cenario": C("apto_novo", "esquerda", "noite"), "camera": push(1.0, 1.15), "atores": [A(BENE, "esquerda:0", "feliz", "normal"), A(MAE, "esquerda:1", "feliz", "normal")]}),
    (15, "Dinheiro demais", {"cenario": COR((20, 20, 30)), "camera": push(1.0, 1.08), "texto_tela": tt("DINHEIRO DEMAIS, RÁPIDO DEMAIS", 470, 84)}),
    (15, "Muda quem fica", {"cenario": C("apto_novo", "frente", "noite"), "camera": push(1.0, 1.15), "atores": [A(BENE, "frente:0", "rindo", "segura"), A(VC, "frente:1", "rindo", "segura")]}),

    # ===== BLOCO 16: fecho (dilema + inscricao) =====
    (16, "Agora me diz", {"cenario": C("quarto", "frente", "dia"), "camera": busto(0), "atores": [A(VC, "frente:0", "convencido", "aponta", fala=True)]}),
    (16, "Você aceitaria", {"cenario": COR((30, 20, 70)), "camera": push(1.0, 1.08), "texto_tela": tt("R$ 1 POR SEGUNDO, PRA SEMPRE?", 470, 90)}),
    (16, "Ou preferia", {"cenario": COR((20, 70, 40)), "camera": push(1.0, 1.08), "texto_tela": tt("OU R$ 10 MILHÕES AGORA?", 470, 96)}),
    (16, "Escreve aí", {"cenario": COR((15, 15, 25)), "camera": push(1.0, 1.1), "texto_tela": tt("SEGUNDO  ou  DEZ MILHÕES", 470, 100)}),
    (16, "E se inscreve", {"cenario": C("quarto", "frente", "noite"), "camera": push(1.0, 1.12), "atores": [A(VC, "frente:0", "sorriso_largo", "acena")]}),
]

# ---------------- monta os planos ----------------
ANG_OUTRO = {"frente": "direita", "direita": "esquerda", "esquerda": "frente", "cama": "frente"}
shots = []
for b, ancora, sh in D:
    sh = copy.deepcopy(sh); sh["inicio"] = T(b, ancora); shots.append(sh)
shots.sort(key=lambda s: s["inicio"]); shots[0]["inicio"] = 0


def _adianta(o, dt):
    """sobreposicao ja completa no sub-plano: tempos recuados em dt e sem SFX (o som tocou no 1o trecho)."""
    o = copy.deepcopy(o); o["som"] = False
    for ch in ("em", "conta_em"):
        if ch in o: o[ch] = round(o[ch] - dt, 2)
    if "em" not in o: o["em"] = -dt
    for lista in ("notificacoes", "mensagens", "extrato"):
        for it in o.get(lista, []): it["em"] = round(it.get("em", 0) - dt, 2)
    return o


def variante(sh, k, t=None):
    """sub-plano do mesmo lugar: troca o enquadramento (e o angulo, em fundo 3D com atores ancorados);
    contador, celular e texto na tela continuam visiveis, ja no estado final."""
    v = {kk: copy.deepcopy(vv) for kk, vv in sh.items() if kk not in ("overlays", "texto_tela", "transicao", "vfx", "entrada")}
    if t is not None:
        dt = t - sh["inicio"]
        if sh.get("overlays"): v["overlays"] = [_adianta(o, dt) for o in sh["overlays"]]
        if sh.get("texto_tela"): v["texto_tela"] = dict(sh["texto_tela"], em=0)
    cen = v.get("cenario", {})
    if cen.get("tipo") == "placa3d" and k % 2 == 1 and cen.get("angulo") in ANG_OUTRO and v.get("atores"):
        a0 = cen["angulo"]; a1 = ANG_OUTRO[a0] if a0 != "cama" else "frente"; cen["angulo"] = a1
        for at in v["atores"]:
            if isinstance(at.get("ancora"), str): at["ancora"] = at["ancora"].replace(a0 + ":", a1 + ":")
            at.pop("para_ancora", None); at.pop("andando", None)
        v["camera"] = busto(0, 1.2, 1.35)
    elif v.get("atores"):
        for at in v["atores"]: at.pop("para_ancora", None); at.pop("andando", None)
        v["camera"] = rosto(0, 1.55, 1.8) if k % 2 == 0 else busto(0, 1.15, 1.3)
    else:
        z = 1.12 + .06 * k; v["camera"] = push(z, z + .1, dx=(120 if k % 2 else -120))
    return v


final = []
for i, sh in enumerate(shots):
    fim = shots[i + 1]["inicio"] if i + 1 < len(shots) else DUR
    dur = fim - sh["inicio"]; final.append(sh)
    lim = 4.6 if (sh.get("overlays") or sh.get("texto_tela")) else 3.5
    if dur > lim:
        ini = sh["inicio"]
        if sh.get("overlays") or sh.get("texto_tela"):   # o 1o trecho guarda a sobreposicao inteira (2,6 s ou mais)
            ini += min(dur - 1.2, max(2.6, dur * .55))
        resto = sh["inicio"] + dur - ini; n = max(1, round(resto / 2.6)) if ini > sh["inicio"] else int(dur // 2.7)
        passo = resto / n if ini > sh["inicio"] else dur / (n + 1)
        for k in range(n):
            t = ini + passo * k if ini > sh["inicio"] else sh["inicio"] + passo * (k + 1)
            vv = variante(sh, k + 1, t); vv["inicio"] = round(t, 2); final.append(vv)

caps = [(2, "Sessenta", "O primeiro minuto"), (4, "Fim do primeiro", "Dia 1"), (6, "Sete dias", "Dia 7"), (8, "Um mês", "Dia 30"),
        (9, "Em janeiro", "O fato real"), (10, "Noventa dias", "Dia 90: a campainha"), (12, "Seis meses", "Dia 180"), (14, "Um ano", "Dia 365"),
        (15, "O dinheiro resolveu", "Desfecho")]
_cursor.clear()
capitulos = [{"t": T(b, a), "titulo": tit} for b, a, tit in caps]   # sem cartela no gancho; "00:00 Introducao" entra na descricao
# 06/12/2026 (pedido do usuario): nos angulos laterais destes cenarios o fundo e so parede (sem cama, carros, mesa) e o
# personagem "se perde". Planos com personagem nesses angulos passam para "frente"; se o plano anterior ja e o mesmo
# lugar/angulo, o enquadramento alterna (aberto x rosto) para nao virar corte pulado.
FRACOS = {"quarto": ("direita", "esquerda"), "concessionaria": ("direita", "esquerda"), "agencia": ("direita", "esquerda"),
          "apto_novo": ("direita", "esquerda"), "sala_mae": ("direita",)}


def _zoom(c):
    d = (c or {}).get("para") or (c or {}).get("de") or [0, 0, 1]
    return d.get("zoom", 1) if isinstance(d, dict) else (d[2] if len(d) > 2 else 1)


for i, s in enumerate(final):
    cen = s.get("cenario", {})
    if not (s.get("atores") and cen.get("tipo") == "placa3d" and cen.get("angulo") in FRACOS.get(cen.get("nome"), ())):
        continue
    a0 = cen["angulo"]; s["cenario"] = dict(cen, angulo="frente")
    for at in s["atores"]:
        for kk in ("ancora", "para_ancora"):
            if isinstance(at.get(kk), str): at[kk] = at[kk].replace(a0 + ":", "frente:")
    ant = final[i - 1] if i else {}
    if ant.get("cenario", {}).get("nome") == cen.get("nome") and ant.get("cenario", {}).get("angulo") == "frente":
        s["camera"] = push(1.0, 1.08) if _zoom(ant.get("camera")) >= 1.4 else rosto(0, 1.6, 1.85)

cfg = {"audio": "voz.wav", "palavras": "voz_palavras.json", "extras": "../../motor/extras_placas_3d.py", "volume_sfx": .22, "v4": True,
       "duracao": round(DUR, 2), "capitulos": capitulos, "shots": final}
json.dump(cfg, open("projeto_full.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
durs = [(final[i + 1]["inicio"] if i + 1 < len(final) else DUR) - s["inicio"] for i, s in enumerate(final)]
print(f"projeto_full.json: {len(final)} planos, {DUR / 60:.1f} min, {len(final) / (DUR / 60):.1f} cortes/min, plano maior {max(durs):.1f}s, menor {min(durs):.2f}s")
