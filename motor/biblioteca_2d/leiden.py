# Biblioteca 2D (colecao "leiden"): copia sem alteracao de exemplos/2026-12-03-diques-leiden/extras.py. Cenarios no projeto: "tipo": "leiden.<nome>".
"""extras do video "O principe que afogou o proprio pais" (cerco de Leiden, 1574). Carregado por extras_placas_3d.py (EXTRAS_BASE).
Tudo desenhado por codigo (Pillow), mundo 1620x2880. Usa as funcoes auxiliares da colecao para_raios (BIB["para_raios"]).
CENARIOS:
  dique    {"ceu", "rachado", "quebra", "jorro": t0, "inunda": [t0, t1, n0, n1]}   dique entre o mar e o polder (moinho, casa)
  campo    {"ceu", "agua", "sobe": [t0, t1, a0, a1], "barcos": [[x, y, esc], ...], "navega": px/s, "encalhado", "forte"}
           campo alagado com a frota de barcos de fundo chato, forte espanhol e Leiden no horizonte
  forte    {"ceu", "agua"}                                                           close do forte espanhol (bonecos no topo)
  muralha  {"ceu", "desaba": t}                                                      muralha de Leiden a noite + acampamento espanhol
  diagrama {"modo": barco|exercito, "sobe": [t0, t1]}                               pergaminho com o corte da agua (fundo chato x exercito)
"""
import os, math, random
from PIL import Image, ImageDraw, ImageFilter

FUNDOS = os.environ.get("FUNDOS_DIR", "fundos")
WW, WH = 1620, 2880
PRETO = (22, 22, 26)
try:
    PR = BIB["para_raios"]
except NameError:   # carregado como biblioteca_2d/leiden.py (o carregador da biblioteca so injeta M): importa a irma para_raios.py
    import importlib.util as _ilu
    _sp = _ilu.spec_from_file_location("bib2d_para_raios_leiden", os.path.join(os.path.dirname(os.path.abspath(__file__)), "para_raios.py"))
    PR = _ilu.module_from_spec(_sp); PR.M = M; _sp.loader.exec_module(PR)
_ceu, _casas, _compor, _brilho = PR._ceu, PR._casas, PR._compor, PR._brilho
ESCURO = ("noite", "tempestade", "fogo")

def _agua_cor(ceu):
    return {"dia": (70, 140, 190), "entardecer": (90, 100, 150), "tempestade": (55, 75, 95), "noite": (25, 40, 80), "fogo": (90, 50, 50)}.get(ceu, (70, 140, 190))

def _moinho(d, x, yb, esc=1.0, ceu="dia", ang=0.3):
    c = (150, 110, 80) if ceu not in ESCURO else (80, 62, 55)
    w0, w1, h = 210 * esc, 120 * esc, 560 * esc
    d.polygon([(x - w0, yb), (x - w1, yb - h), (x + w1, yb - h), (x + w0, yb)], fill=c + (255,), outline=PRETO + (255,))
    d.line([(x - w0, yb), (x - w1, yb - h), (x + w1, yb - h), (x + w0, yb), (x - w0, yb)], fill=PRETO + (255,), width=int(8 * esc))
    d.polygon([(x - w1 - 30 * esc, yb - h), (x, yb - h - 170 * esc), (x + w1 + 30 * esc, yb - h)], fill=(90, 60, 50, 255), outline=PRETO + (255,))
    d.rounded_rectangle((x - 45 * esc, yb - 170 * esc, x + 45 * esc, yb), int(20 * esc), fill=(90, 60, 40, 255), outline=PRETO + (255,), width=int(6 * esc))
    hx, hy = x, yb - h - 40 * esc
    for k in range(4):
        a = ang + k * math.pi / 2; L = 470 * esc
        ex, ey = hx + math.cos(a) * L, hy + math.sin(a) * L
        nx, ny = -math.sin(a) * 55 * esc, math.cos(a) * 55 * esc
        d.line([(hx, hy), (ex, ey)], fill=PRETO + (255,), width=int(16 * esc))
        d.polygon([(hx + math.cos(a) * 110 * esc, hy + math.sin(a) * 110 * esc), (ex, ey), (ex + nx, ey + ny),
                   (hx + math.cos(a) * 110 * esc + nx, hy + math.sin(a) * 110 * esc + ny)], fill=(235, 225, 205, 255), outline=PRETO + (255,))
    d.ellipse((hx - 26 * esc, hy - 26 * esc, hx + 26 * esc, hy + 26 * esc), fill=PRETO + (255,))

def _casa(d, x, yb, w=340, h=260, ceu="dia"):
    c = (180, 70, 55) if ceu not in ESCURO else (100, 45, 40)
    d.rectangle((x, yb - h, x + w, yb), fill=c + (255,), outline=PRETO + (255,), width=8)
    for yy in range(int(yb - h + 30), int(yb), 34): d.line([(x + 4, yy), (x + w - 4, yy)], fill=PRETO + (60,), width=3)
    d.polygon([(x - 25, yb - h), (x + w / 2, yb - h - 210), (x + w + 25, yb - h)], fill=(60, 60, 70, 255), outline=PRETO + (255,))
    d.line([(x - 25, yb - h), (x + w / 2, yb - h - 210), (x + w + 25, yb - h)], fill=PRETO + (255,), width=8)
    jc = (255, 205, 110) if ceu in ESCURO else (70, 95, 130)
    for jx in (x + w * .15, x + w * .62):
        d.rectangle((jx, yb - h + 60, jx + w * .22, yb - h + 150), fill=jc + (255,), outline=PRETO + (255,), width=6)
    d.rectangle((x + w * .4, yb - 130, x + w * .58, yb), fill=(90, 55, 35, 255), outline=PRETO + (255,), width=6)

def _arvore(d, x, yb, esc=1.0, ceu="dia"):
    d.rectangle((x - 18 * esc, yb - 180 * esc, x + 18 * esc, yb), fill=(90, 60, 40, 255), outline=PRETO + (255,), width=5)
    g = (70, 130, 60) if ceu not in ESCURO else (35, 65, 45)
    for dx, dy, r in ((0, -260, 120), (-80, -200, 95), (80, -200, 95)):
        d.ellipse((x + (dx - r) * esc, yb + (dy - r) * esc, x + (dx + r) * esc, yb + (dy + r) * esc), fill=g + (255,), outline=PRETO + (255,), width=6)

def _ondas(d, y0, y1, seed, cor, n=60, larg=(60, 160)):
    r = random.Random(seed)
    for _ in range(n):
        y = r.uniform(y0, y1); x = r.uniform(-50, WW); L = r.uniform(*larg) * (.5 + (y - y0) / max(1, y1 - y0))
        d.arc((x, y - 14, x + L, y + 14), 200, 340, fill=cor, width=5)

# ---------------- dique ----------------
CRISTA, PE_DIQUE = 1480, 1760
NOTCH = (690, 930)
def cen_dique(p):
    ceu = p.get("ceu", "dia"); im = Image.new("RGBA", (WW, WH)); _ceu(im, ceu, seed=3); d = ImageDraw.Draw(im, "RGBA")
    ac = _agua_cor(ceu)
    d.rectangle((0, 1150, WW, CRISTA + 20), fill=ac + (255,))                                   # mar atras do dique (mais alto que o campo)
    _ondas(d, 1160, CRISTA, 2, (235, 245, 255, 150), 70)
    # campo (polder) abaixo do nivel do mar
    gc = (110, 165, 70) if ceu not in ESCURO else (50, 80, 50)
    d.rectangle((0, PE_DIQUE - 20, WW, WH), fill=gc + (255,))
    for i in range(-12, 13): d.line([(810 + i * 40, PE_DIQUE), (810 + i * 260, WH)], fill=(60, 110, 150, 200), width=8)   # valas
    for j in range(9): y = PE_DIQUE + (j / 9) ** 1.6 * (WH - PE_DIQUE); d.line([(0, y), (WW, y)], fill=PRETO + (60,), width=4)
    _casa(d, 120, 2050, 360, 280, ceu); _moinho(d, 1270, 2080, 1.0, ceu); _arvore(d, 600, 1990, .9, ceu)
    for fx in range(80, WW, 140): d.line([(fx, 2330), (fx, 2420)], fill=(110, 75, 45, 255), width=12)        # cerca
    d.line([(0, 2350), (WW, 2350)], fill=(110, 75, 45, 255), width=10)
    for fx, fy in ((520, 2600), (1050, 2650)):   # fardos de feno
        d.ellipse((fx - 110, fy - 110, fx + 110, fy + 60), fill=(225, 185, 90, 255), outline=PRETO + (255,), width=8)
    # o dique: crista em CRISTA, talude ate PE_DIQUE
    dc = (95, 150, 75) if ceu not in ESCURO else (45, 75, 50)
    quebra = p.get("quebra") or p.get("jorro") is not None
    a0, a1 = NOTCH
    pts = [(-20, CRISTA), (WW + 20, CRISTA), (WW + 20, PE_DIQUE), (-20, PE_DIQUE)]
    d.polygon(pts, fill=dc + (255,))
    for y in range(CRISTA + 30, PE_DIQUE, 45): d.line([(0, y), (WW, y)], fill=(70, 115, 55, 120) if ceu not in ESCURO else (30, 50, 35, 120), width=4)
    d.rectangle((-20, CRISTA - 30, WW + 20, CRISTA + 6), fill=(150, 130, 100, 255), outline=PRETO + (255,), width=8)       # caminho de terra na crista
    d.line([(-20, PE_DIQUE), (WW + 20, PE_DIQUE)], fill=PRETO + (255,), width=8)
    if quebra:
        d.polygon([(a0, CRISTA - 30), (a1, CRISTA - 30), (a1 - 60, PE_DIQUE), (a0 + 60, PE_DIQUE)], fill=ac + (255,))
        for side in ((a0, a0 + 60), (a1, a1 - 60)):
            d.line([(side[0], CRISTA - 30), (side[1], PE_DIQUE)], fill=PRETO + (255,), width=10)
        for k in range(14):   # torroes soltos
            r = random.Random(k); x = r.uniform(a0 - 60, a1 + 60); y = r.uniform(CRISTA, PE_DIQUE + 80); s = r.uniform(25, 55)
            d.ellipse((x - s, y - s * .7, x + s, y + s * .7), fill=(120, 90, 60, 255), outline=PRETO + (255,), width=5)
    elif p.get("rachado"):
        cx = (a0 + a1) / 2
        for k, (dx, dy) in enumerate(((-90, 160), (60, 220), (-20, 260), (110, 120))):
            d.line([(cx, CRISTA - 10), (cx + dx * .5, CRISTA + dy * .5), (cx + dx, CRISTA + dy)], fill=PRETO + (255,), width=9)
    jorro = p.get("jorro"); inunda = p.get("inunda"); rachado = p.get("rachado") and not quebra
    def dyn(fr, t, w2s, fator, lt):
        dd = ImageDraw.Draw(fr, "RGBA")
        if inunda:
            t0, t1, n0, n1 = (list(inunda) + [0, 1])[:4]; q = max(0, min(1, (lt - t0) / max(.01, t1 - t0))); q = 1 - (1 - q) ** 2
            nv = n0 + (n1 - n0) * q
            if nv > 0:
                yb = PE_DIQUE + nv * (WH - PE_DIQUE)
                poly = [w2s(0, PE_DIQUE - 10), w2s(WW, PE_DIQUE - 10), w2s(WW, yb), w2s(0, yb)]
                dd.polygon(poly, fill=ac + (215,))
                r = random.Random(9)
                for _ in range(40):
                    x = r.uniform(0, WW) + math.sin(lt * 3 + r.random() * 6) * 30; y = r.uniform(PE_DIQUE, yb)
                    L = r.uniform(70, 170); a, b = w2s(x, y), w2s(x + L, y)
                    dd.line([a, b], fill=(235, 245, 255, 150), width=max(2, int(6 * fator)))
                fx = [w2s(x, yb + 10 * math.sin(x / 60 + lt * 6)) for x in range(0, WW + 1, 60)]
                dd.line(fx, fill=(255, 255, 255, 230), width=max(3, int(16 * fator)))
        if jorro is not None and lt >= jorro:
            k = min(1, (lt - jorro) / .35)
            top = CRISTA - 30; bot = PE_DIQUE + 260 * k + 120
            for j in range(3):
                w0 = (a1 - a0 - 40) * (1 - j * .25); w1 = w0 * (1.6 + .4 * j)
                cx = (a0 + a1) / 2
                pol = [w2s(cx - w0 / 2, top), w2s(cx + w0 / 2, top), w2s(cx + w1 / 2, bot), w2s(cx - w1 / 2, bot)]
                dd.polygon(pol, fill=(tuple(min(255, v + 40 * j) for v in ac) + (235,)))
            r = random.Random(int(lt * 15))
            for _ in range(26):   # espuma
                x = r.uniform(a0 + 10, a1 - 10); y = top + ((r.random() + lt * 2.2) % 1) * (bot - top)
                s = r.uniform(14, 34); c = w2s(x + (x - (a0 + a1) / 2) * (y - top) / 600, y)
                dd.ellipse((c[0] - s * fator, c[1] - s * fator, c[0] + s * fator, c[1] + s * fator), fill=(255, 255, 255, 220))
            for _ in range(18):   # respingos na base
                a = r.uniform(math.pi, 2 * math.pi); L = r.uniform(60, 220); x = (a0 + a1) / 2 + math.cos(a) * L * 1.8; y = bot + math.sin(a) * L * .5
                c = w2s(x, y); s = r.uniform(10, 26) * fator
                dd.ellipse((c[0] - s, c[1] - s, c[0] + s, c[1] + s), fill=(240, 250, 255, 200))
        if rachado:
            r = random.Random(int(lt * 12)); cx = (a0 + a1) / 2
            for _ in range(8):   # esguichos pela rachadura
                x = cx + r.uniform(-110, 110); y = CRISTA + r.uniform(40, 220); c = w2s(x, y); c2 = w2s(x + r.uniform(-60, 60), y + r.uniform(40, 120))
                dd.line([c, c2], fill=(225, 240, 255, 230), width=max(2, int(9 * fator)))
    return im, (dyn if (jorro is not None or inunda or rachado) else None)

# ---------------- barco de fundo chato (sprite) ----------------
_BARCO = {}
def _barco_img(esc=1.0, ceu="dia"):
    key = (round(esc, 2), ceu in ESCURO)
    if key in _BARCO: return _BARCO[key]
    W, H = int(560 * esc), int(620 * esc); im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im, "RGBA"); s = esc
    yb = H - 30 * s
    casco = [(20 * s, yb - 120 * s), (W - 20 * s, yb - 120 * s), (W - 70 * s, yb), (70 * s, yb)]   # fundo chato
    d.polygon(casco, fill=(120, 78, 45, 255) if not key[1] else (75, 50, 35, 255), outline=PRETO + (255,))
    d.line(casco + [casco[0]], fill=PRETO + (255,), width=max(3, int(9 * s)))
    d.line([(30 * s, yb - 80 * s), (W - 30 * s, yb - 80 * s)], fill=PRETO + (150,), width=max(2, int(5 * s)))
    mx = W / 2; d.line([(mx, yb - 120 * s), (mx, 40 * s)], fill=PRETO + (255,), width=max(3, int(14 * s)))
    vela = [(mx + 8 * s, 60 * s), (W - 70 * s, 110 * s), (W - 90 * s, yb - 160 * s), (mx + 8 * s, yb - 150 * s)]
    d.polygon(vela, fill=(240, 232, 210, 255) if not key[1] else (170, 165, 160, 255), outline=PRETO + (255,))
    d.line(vela + [vela[0]], fill=PRETO + (255,), width=max(3, int(8 * s)))
    fy = 40 * s   # bandeira do principe: laranja, branco, azul
    for i, c in enumerate(((235, 120, 30), (245, 245, 245), (40, 80, 170))):
        d.rectangle((mx - 150 * s, fy + i * 26 * s, mx - 4 * s, fy + (i + 1) * 26 * s), fill=c + (255,))
    d.rectangle((mx - 150 * s, fy, mx - 4 * s, fy + 78 * s), outline=PRETO + (255,), width=max(2, int(6 * s)))
    for k in range(3):   # remadores (cabecinhas)
        hx = 110 * s + k * 120 * s; d.ellipse((hx - 26 * s, yb - 175 * s, hx + 26 * s, yb - 123 * s), fill=(245, 245, 245, 255), outline=PRETO + (255,), width=max(2, int(6 * s)))
    _BARCO[key] = im; return im

# ---------------- campo alagado + frota ----------------
HOR = 1300
def _leiden(d, ceu, x0=980, yb=HOR + 10, esc=1.0):
    c = (95, 85, 95) if ceu not in ESCURO else (35, 35, 55)
    d.rectangle((x0, yb - 120 * esc, x0 + 640 * esc, yb), fill=c + (255,), outline=PRETO + (255,), width=6)        # muralha
    for x in range(int(x0), int(x0 + 640 * esc), int(50 * esc)): d.rectangle((x, yb - 150 * esc, x + 28 * esc, yb - 120 * esc), fill=c + (255,), outline=PRETO + (255,), width=4)
    for tx, th in ((x0 + 120 * esc, 380), (x0 + 360 * esc, 270), (x0 + 520 * esc, 320)):
        d.rectangle((tx - 40 * esc, yb - th * esc, tx + 40 * esc, yb - 120 * esc), fill=c + (255,), outline=PRETO + (255,), width=5)
        d.polygon([(tx - 55 * esc, yb - th * esc), (tx, yb - (th + 150) * esc), (tx + 55 * esc, yb - th * esc)], fill=(70, 70, 85, 255), outline=PRETO + (255,))
    _moinho(d, x0 + 600 * esc, yb - 110 * esc, .35 * esc, ceu, .9)

def _forte(d, x0, yb, ceu, esc=1.0, bandeira=True):
    c = (125, 110, 75) if ceu not in ESCURO else (60, 55, 45)
    w = 620 * esc
    d.polygon([(x0, yb), (x0 + 90 * esc, yb - 200 * esc), (x0 + w - 90 * esc, yb - 200 * esc), (x0 + w, yb)], fill=c + (255,), outline=PRETO + (255,))
    d.line([(x0, yb), (x0 + 90 * esc, yb - 200 * esc), (x0 + w - 90 * esc, yb - 200 * esc), (x0 + w, yb)], fill=PRETO + (255,), width=int(8 * esc))
    for x in range(int(x0 + 100 * esc), int(x0 + w - 90 * esc), int(34 * esc)):   # palicada
        d.polygon([(x, yb - 200 * esc), (x + 12 * esc, yb - 260 * esc), (x + 24 * esc, yb - 200 * esc)], fill=(130, 90, 55, 255), outline=PRETO + (255,))
    for tx in (x0 + 170 * esc, x0 + 380 * esc):   # tendas
        d.polygon([(tx - 70 * esc, yb - 200 * esc), (tx, yb - 330 * esc), (tx + 70 * esc, yb - 200 * esc)], fill=(225, 210, 180, 255), outline=PRETO + (255,))
        d.line([(tx - 70 * esc, yb - 200 * esc), (tx, yb - 330 * esc), (tx + 70 * esc, yb - 200 * esc)], fill=PRETO + (255,), width=int(6 * esc))
    if bandeira:   # cruz vermelha em X sobre branco (Espanha da epoca)
        px = x0 + w - 150 * esc; d.line([(px, yb - 200 * esc), (px, yb - 520 * esc)], fill=PRETO + (255,), width=int(10 * esc))
        bx0, by0, bx1, by1 = px, yb - 520 * esc, px + 190 * esc, yb - 400 * esc
        d.rectangle((bx0, by0, bx1, by1), fill=(245, 240, 230, 255), outline=PRETO + (255,), width=int(6 * esc))
        d.line([(bx0 + 10 * esc, by0 + 10 * esc), (bx1 - 10 * esc, by1 - 10 * esc)], fill=(200, 30, 40, 255), width=int(16 * esc))
        d.line([(bx0 + 10 * esc, by1 - 10 * esc), (bx1 - 10 * esc, by0 + 10 * esc)], fill=(200, 30, 40, 255), width=int(16 * esc))
    d.rectangle((x0 + w * .45, yb - 230 * esc, x0 + w * .45 + 120 * esc, yb - 190 * esc), fill=(60, 60, 65, 255), outline=PRETO + (255,), width=int(5 * esc))   # canhao

def cen_campo(p):
    ceu = p.get("ceu", "dia"); agua = p.get("agua", .5); im = Image.new("RGBA", (WW, WH)); _ceu(im, ceu, seed=11, h=HOR + 50); d = ImageDraw.Draw(im, "RGBA")
    _leiden(d, ceu)
    gc = (105, 150, 70) if ceu not in ESCURO else (45, 70, 45)
    d.rectangle((0, HOR, WW, WH), fill=gc + (255,))
    for i in range(-12, 13): d.line([(810 + i * 30, HOR), (810 + i * 280, WH)], fill=(70, 110, 55, 255) if ceu not in ESCURO else (30, 50, 35, 255), width=6)
    if p.get("forte", True): _forte(d, 60, HOR + 210, ceu, .9)
    for x, y, e in ((1300, 1700, .8), (420, 1880, 1.0), (1450, 2150, 1.2)): _arvore(d, x, y, e, ceu)
    _casa(d, 900, 1650, 260, 200, ceu); _moinho(d, 640, 1560, .45, ceu, .2)
    ac = _agua_cor(ceu); sobe = p.get("sobe")
    def nivel(lt):
        if not sobe: return agua
        t0, t1, a0, a1 = sobe; q = max(0, min(1, (lt - t0) / max(.01, t1 - t0))); return a0 + (a1 - a0) * (1 - (1 - q) ** 2)
    if not sobe:   # agua estatica: poças (pouca) ou lago (muita)
        if agua < .5:
            r = random.Random(4)
            for _ in range(int(30 * (agua + .2))):
                x, y = r.uniform(0, WW), r.uniform(HOR + 80, WH); w = r.uniform(120, 380) * (.5 + (y - HOR) / 1500)
                d.ellipse((x - w, y - w * .18, x + w, y + w * .18), fill=ac + (235,), outline=(30, 50, 60, 255), width=5)
            d.rectangle((0, HOR, WW, WH), fill=(120, 95, 60, 60))   # lama
        else:
            d.rectangle((0, HOR + 5, WW, WH), fill=ac + (225,))
            _ondas(d, HOR + 20, WH, 6, (235, 245, 255, 140), 120)
            for x, y, e in ((1300, 1700, .8), (420, 1880, 1.0)):   # copas saindo da agua
                g = (70, 130, 60) if ceu not in ESCURO else (35, 65, 45)
                d.ellipse((x - 100 * e, y - 260 * e, x + 100 * e, y - 120 * e), fill=g + (255,), outline=PRETO + (255,), width=6)
            for fx in range(100, WW, 160): d.line([(fx, 2420), (fx, 2470)], fill=(110, 75, 45, 255), width=12)
    barcos = p.get("barcos", []); vel = p.get("navega", 0); enc = p.get("encalhado")
    def dyn(fr, t, w2s, fator, lt):
        dd = ImageDraw.Draw(fr, "RGBA")
        if sobe:
            nv = nivel(lt)
            if nv > 0:
                ytop = WH - nv * (WH - HOR)
                dd.polygon([w2s(0, ytop), w2s(WW, ytop), w2s(WW, WH), w2s(0, WH)], fill=ac + (220,))
                r = random.Random(3)
                for _ in range(50):
                    x = r.uniform(0, WW) + math.sin(lt * 2.5 + r.random() * 6) * 40; y = r.uniform(ytop, WH)
                    dd.line([w2s(x, y), w2s(x + r.uniform(60, 160), y)], fill=(235, 245, 255, 140), width=max(2, int(5 * fator)))
                dd.line([w2s(x, ytop + 8 * math.sin(x / 70 + lt * 5)) for x in range(0, WW + 1, 60)], fill=(255, 255, 255, 220), width=max(2, int(12 * fator)))
        for i, b in enumerate(barcos):
            bx, by, e = b[:3]; img = _barco_img(e, ceu)
            x = bx + vel * lt * (.8 + .1 * i); bob = 0 if enc else math.sin(lt * 3 + i) * 8 * e
            if enc: img = img.rotate((7 if i % 2 else -6), resample=Image.BICUBIC, expand=True)
            _compor(fr, w2s, fator, img, x - img.width / 2, by - img.height + bob)
            if not enc:   # esteira
                for k in range(3):
                    xx = x - img.width * .45 - k * 70 * e; dd.line([w2s(xx, by - 10), w2s(xx - 90 * e, by - 10)], fill=(255, 255, 255, 170 - k * 40), width=max(2, int(7 * fator)))
            else:          # lama em volta do casco
                dd.ellipse(tuple(w2s(x - img.width * .55, by - 50 * e)) + tuple(w2s(x + img.width * .55, by + 30 * e)), fill=(95, 75, 50, 200))
    return im, (dyn if (barcos or sobe) else None)

def cen_forte(p):
    """close do forte espanhol: muralha de terra ocupando o quadro, bonecos ficam no topo (y do projeto ~1300)."""
    ceu = p.get("ceu", "dia"); agua = p.get("agua", .2); im = Image.new("RGBA", (WW, WH)); _ceu(im, ceu, seed=23, h=1500); d = ImageDraw.Draw(im, "RGBA")
    _leiden(d, ceu, x0=1050, yb=1420, esc=.8)
    gc = (105, 150, 70) if ceu not in ESCURO else (45, 70, 45)
    d.rectangle((0, 1400, WW, WH), fill=gc + (255,))
    ac = _agua_cor(ceu)
    if agua > .3:
        d.rectangle((0, 2250, WW, WH), fill=ac + (230,)); _ondas(d, 2260, WH, 8, (235, 245, 255, 140), 50)
    else:
        for x in (200, 900, 1400): d.ellipse((x - 260, 2500, x + 260, 2600), fill=ac + (230,), outline=(30, 50, 60, 255), width=5)
    _forte(d, -200, 2300, ceu, 2.4, bandeira=True)
    return im, None

# ---------------- muralha de Leiden (noite) + acampamento ----------------
SEG = (650, 1010); MTOP, MBASE = 1260, 1800
def _muro(d, x0, x1, ceu):
    c = (150, 80, 60) if ceu not in ESCURO else (90, 55, 50)
    d.rectangle((x0, MTOP, x1, MBASE), fill=c + (255,))
    r = random.Random(int(x0))
    for y in range(MTOP + 20, MBASE, 46):
        off = 0 if (y // 46) % 2 else 45
        for x in range(int(x0) - off, int(x1), 90): d.rectangle((max(x0, x), y, min(x1, x + 88), y + 44), outline=(40, 25, 25, 140), width=3)
    for x in range(int(x0), int(x1), 110): d.rectangle((x, MTOP - 70, x + 62, MTOP), fill=c + (255,), outline=PRETO + (255,), width=6)
    d.rectangle((x0, MTOP, x1, MBASE), outline=PRETO + (255,), width=9)

def cen_muralha(p):
    ceu = p.get("ceu", "noite"); im = Image.new("RGBA", (WW, WH)); _ceu(im, ceu, seed=31, h=1900); d = ImageDraw.Draw(im, "RGBA")
    _casas(d, MTOP + 60, 41, ceu, alt=(300, 560))
    _muro(d, -20, SEG[0], ceu); _muro(d, SEG[1], WW + 20, ceu)
    # torre redonda
    c = (140, 75, 58) if ceu not in ESCURO else (85, 52, 48)
    d.rectangle((150, MTOP - 260, 470, MBASE), fill=c + (255,), outline=PRETO + (255,), width=9)
    d.polygon([(120, MTOP - 260), (310, MTOP - 520), (500, MTOP - 260)], fill=(70, 60, 70, 255), outline=PRETO + (255,))
    d.rounded_rectangle((270, MTOP - 120, 350, MTOP - 10), 30, fill=(255, 200, 110, 255), outline=PRETO + (255,), width=6)
    ac = _agua_cor(ceu)
    d.rectangle((0, MBASE, WW, 2080), fill=ac + (255,)); _ondas(d, MBASE + 10, 2080, 12, (200, 215, 255, 120), 40)
    gc = (60, 70, 45) if ceu in ESCURO else (105, 150, 70)
    d.rectangle((0, 2080, WW, WH), fill=gc + (255,))
    for j in range(8): y = 2080 + (j / 8) ** 1.5 * (WH - 2080); d.line([(0, y), (WW, y)], fill=PRETO + (60,), width=4)
    for tx, ty, e in ((180, 2420, 1.2), (1420, 2480, 1.3), (560, 2700, 1.0)):   # tendas espanholas
        d.polygon([(tx - 190 * e, ty), (tx, ty - 330 * e), (tx + 190 * e, ty)], fill=(205, 190, 160, 255), outline=PRETO + (255,))
        d.line([(tx - 190 * e, ty), (tx, ty - 330 * e), (tx + 190 * e, ty), (tx - 190 * e, ty)], fill=PRETO + (255,), width=8)
        d.polygon([(tx - 40 * e, ty), (tx, ty - 200 * e), (tx + 40 * e, ty)], fill=(40, 30, 30, 255))
    d.rounded_rectangle((900, 2300, 1180, 2370), 30, fill=(55, 55, 60, 255), outline=PRETO + (255,), width=7)    # canhao
    for wx in (960, 1120): d.ellipse((wx - 50, 2330, wx + 50, 2430), fill=(110, 75, 45, 255), outline=PRETO + (255,), width=7)
    fx, fy = 1080, 2640   # fogueira
    for k in range(5): d.line([(fx - 90 + k * 45, fy + 30), (fx - 60 + k * 30, fy - 10)], fill=(90, 60, 40, 255), width=14)
    d.polygon([(fx - 70, fy), (fx - 20, fy - 160), (fx + 10, fy - 70), (fx + 40, fy - 190), (fx + 75, fy)], fill=(255, 170, 60, 255))
    d.polygon([(fx - 35, fy), (fx, fy - 90), (fx + 35, fy)], fill=(255, 240, 160, 255))
    M.brilho(im, fx, fy - 60, 420, (255, 160, 70), 170); M.brilho(im, 310, MTOP - 60, 240, (255, 190, 100), 140)
    seg = Image.new("RGBA", (SEG[1] - SEG[0] + 40, MBASE - MTOP + 90)); ds = ImageDraw.Draw(seg, "RGBA")
    tmp = Image.new("RGBA", (WW, WH)); _muro(ImageDraw.Draw(tmp, "RGBA"), SEG[0], SEG[1], ceu)
    seg = tmp.crop((SEG[0] - 20, MTOP - 70, SEG[1] + 20, MBASE + 20))
    des = p.get("desaba")
    if des is None: im.alpha_composite(seg, (SEG[0] - 20, MTOP - 70)); return im, None
    def dyn(fr, t, w2s, fator, lt):
        if lt < des:
            k = math.sin(lt * 40) * 4 if lt > des - .5 else 0
            _compor(fr, w2s, fator, seg, SEG[0] - 20 + k, MTOP - 70)
        else:
            q = min(1.0, (lt - des) / .7)
            if q < 1:
                pc = seg.rotate(-14 * q, resample=Image.BICUBIC, expand=True)
                a = pc.split()[3].point(lambda v: int(v * (1 - q)))
                pc.putalpha(a)
                _compor(fr, w2s, fator, pc, SEG[0] - 20 + 40 * q, MTOP - 70 + 520 * q * q)
            cx, cy = w2s((SEG[0] + SEG[1]) / 2, MBASE - 40)
            _brilho(fr, int(cx), int(cy), int(420 * fator), (180, 170, 160), int(150 * (1 - min(1, (lt - des) / 2.0))))
    return im, dyn

# ---------------- diagrama (pergaminho sobre a mesa do palacio) ----------------
def cen_diagrama(p):
    arq = os.path.join(FUNDOS, "palacio", "palacio_close_mesa_dia.jpg")
    bg = Image.open(arq).convert("RGBA").resize((WW, WH)).filter(ImageFilter.GaussianBlur(8)) if os.path.exists(arq) else Image.new("RGBA", (WW, WH), (90, 60, 45, 255))
    d = ImageDraw.Draw(bg, "RGBA"); OX, OY, PW, PH = 150, 520, 1320, 1600
    d.rounded_rectangle((OX + 20, OY + 30, OX + PW + 20, OY + PH + 30), 30, fill=(0, 0, 0, 90))
    d.rounded_rectangle((OX, OY, OX + PW, OY + PH), 30, fill=(238, 220, 175, 255), outline=PRETO + (255,), width=10)
    for yy in (OY, OY + PH): d.rounded_rectangle((OX - 30, yy - 40, OX + PW + 30, yy + 40), 40, fill=(205, 175, 120, 255), outline=PRETO + (255,), width=9)
    T = (70, 45, 30, 255); modo = p.get("modo", "barco")
    try: fnt = M.fonte(84)
    except Exception: fnt = None
    ychao = OY + PH - 330
    d.line([(OX + 60, ychao), (OX + PW - 60, ychao)], fill=T, width=10)
    for i in range(15): x = OX + 90 + i * 80; d.line([(x, ychao), (x - 40, ychao + 45)], fill=(70, 45, 30, 150), width=5)
    for cx in (OX + 300, OX + 1000): d.line([(cx, ychao), (cx, ychao - 40)], fill=(70, 120, 50, 255), width=8); d.line([(cx - 25, ychao - 30), (cx + 25, ychao - 30)], fill=(70, 120, 50, 255), width=8)
    if modo == "barco":
        bx = OX + PW / 2; yw = ychao - 140
        d.polygon([(bx - 380, yw - 110), (bx + 380, yw - 110), (bx + 330, yw + 10), (bx - 330, yw + 10)], outline=T, width=12)
        d.line([(bx, yw - 110), (bx, yw - 620)], fill=T, width=12); d.polygon([(bx + 10, yw - 600), (bx + 300, yw - 520), (bx + 280, yw - 160), (bx + 10, yw - 170)], outline=T, width=10)
        d.line([(bx - 330, yw + 10), (bx + 330, yw + 10)], fill=(200, 60, 40, 255), width=14)    # o fundo chato (destaque)
        if fnt: d.text((OX + PW / 2, OY + 170), "FUNDO CHATO", font=fnt, fill=(200, 60, 40, 255), anchor="mm")
        d.line([(OX + PW - 140, yw), (OX + PW - 140, ychao)], fill=T, width=6)
        d.polygon([(OX + PW - 160, yw + 30), (OX + PW - 140, yw), (OX + PW - 120, yw + 30)], fill=T)
        d.polygon([(OX + PW - 160, ychao - 30), (OX + PW - 140, ychao), (OX + PW - 120, ychao - 30)], fill=T)
    else:
        yw = ychao - 330
        sx = OX + 360   # soldado com agua no peito
        d.ellipse((sx - 60, ychao - 560, sx + 60, ychao - 440), outline=T, width=10); d.line([(sx, ychao - 440), (sx, ychao - 170)], fill=T, width=10)
        d.line([(sx, ychao - 170), (sx - 60, ychao)], fill=T, width=10); d.line([(sx, ychao - 170), (sx + 60, ychao)], fill=T, width=10)
        d.line([(sx, ychao - 380), (sx - 110, ychao - 470)], fill=T, width=10); d.line([(sx, ychao - 380), (sx + 110, ychao - 470)], fill=T, width=10)
        cx = OX + 900   # canhao afundando
        d.rounded_rectangle((cx - 200, ychao - 200, cx + 140, ychao - 120), 30, outline=T, width=10)
        for wx in (cx - 120, cx + 60): d.ellipse((wx - 70, ychao - 140, wx + 70, ychao), outline=T, width=10)
        if fnt: d.text((OX + PW / 2, OY + 170), "ATOLADO", font=fnt, fill=(200, 60, 40, 255), anchor="mm")
    sobe = p.get("sobe", [0.0, 1.0]); yfim = (ychao - 140) if modo == "barco" else (ychao - 330)
    def dyn(fr, t, w2s, fator, lt):
        q = max(0, min(1, (lt - sobe[0]) / max(.01, sobe[1] - sobe[0]))); q = 1 - (1 - q) ** 2
        y = ychao - (ychao - yfim) * q
        if q <= 0: return
        dd = ImageDraw.Draw(fr, "RGBA")
        dd.polygon([w2s(OX + 40, y), w2s(OX + PW - 40, y), w2s(OX + PW - 40, ychao), w2s(OX + 40, ychao)], fill=(60, 120, 190, 120))
        dd.line([w2s(x, y + 10 * math.sin(x / 50 + lt * 6)) for x in range(OX + 40, OX + PW - 39, 40)], fill=(40, 90, 170, 255), width=max(2, int(10 * fator)))
    return bg, dyn

CENARIOS = {"dique": cen_dique, "campo": cen_campo, "forte": cen_forte, "muralha": cen_muralha, "diagrama": cen_diagrama}
PROPS = {}
