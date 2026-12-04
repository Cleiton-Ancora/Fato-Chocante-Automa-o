"""extras do video "O almirante que explodiu Londres" (Grande Incendio de Londres, 1666). Carregado por extras_placas_3d.py (EXTRAS_BASE).
Tudo desenhado por codigo (Pillow), mundo 1620x2880. Usa funcoes auxiliares da colecao para_raios (ceu, brilho, compor).
CENARIOS:
  londres  {"ceu", "fogo": [x0, x1] (mundo), "fogo_t": [t0, t1] (o fogo avanca de x0 ate x1), "brecha": [g0, g1],
            "explode": t (casas da brecha somem em t), "morre": t (chamas apagam a partir de t), "ruinas": bool, "barcos": bool, "vento": px}
           vista do rio Tamisa: fileira de casas de madeira (enxaimel), torre de igreja, barcos; parede de fogo animada
  telhados {"ceu", "fogo": [[i, t0], ...] (casa i pega fogo em t0), "barris": bool, "explode": [i, t], "vento": px}
           rua com 4 sobrados de enxaimel de perto (bonecos na calcada, y 1650-1850 do projeto)
  diagrama {"modo": come|buraco|para, "t0", "rotulo": bool}   pergaminho: fileira de casinhas, fogo comendo casa por casa, brecha (ACEIRO)
  quintal  {"t0"}                                               close do chao de terra a noite: cova, pa, queijo descendo na cova
PROPS:
  queijo   {"w"}   roda de queijo parmesao
"""
import os, math, random
from PIL import Image, ImageDraw, ImageFilter

FUNDOS = os.environ.get("FUNDOS_DIR", "fundos")
WW, WH = 1620, 2880
PRETO = (22, 22, 26)
S = 1.5
try:
    PR = BIB["para_raios"]
except NameError:   # carregado como biblioteca_2d/londres.py: importa a irma para_raios.py
    import importlib.util as _ilu
    _sp = _ilu.spec_from_file_location("bib2d_para_raios_londres", os.path.join(os.path.dirname(os.path.abspath(__file__)), "para_raios.py"))
    PR = _ilu.module_from_spec(_sp); PR.M = M; _sp.loader.exec_module(PR)
_ceu, _compor, _brilho = PR._ceu, PR._compor, PR._brilho
ESCURO = ("noite", "tempestade", "fogo")


def _fogo(fr, w2s, fator, lt, t, xw, yw, larg, alt, seed, inten=1.0, cresce=.45, glow=True):
    """chamas em camadas (mesmo desenho do vfx_fogo do motor) em coordenadas do mundo; glow=False tira o brilho
    (paredao com muitas chamas: o brilho somado lavava o quadro de laranja)."""
    if inten <= .02: return
    sx, sy = w2s(xw, yw); e = fator; larg = larg * e; alt = alt * e
    k = min(1.0, max(0.0, lt / max(.01, cresce))); cr = (1 - (1 - k) ** 2) * inten
    if cr <= .01: return
    if glow: _brilho(fr, int(sx), int(sy - alt * .35), int(max(larg, alt) * .75), (255, 130, 40), int(150 * min(1, cr)))
    d = ImageDraw.Draw(fr, "RGBA"); rnd = random.Random(seed); n = max(4, int(larg / (60 * e * S)))
    linguas = []
    for i in range(n):
        ph = rnd.random() * 6.28; xb = sx - larg / 2 + (i + .5) * larg / n + (rnd.random() - .5) * larg / n * .5
        borda = 1 - abs((i + .5) / n - .5) * 1.3
        h = alt * cr * (.45 + .55 * borda) * (.78 + .14 * math.sin(t * 11 + ph) + .08 * math.sin(t * 23 + ph * 2))
        linguas.append((xb, h, larg / n * 1.55, ph))
    for camada, corc, kw in ((0, (215, 45, 20, 235), 1.0), (1, (255, 140, 25, 240), .68), (2, (255, 230, 110, 245), .36)):
        for xb, h, wb, ph in linguas:
            hh, ww = h * (1 - camada * .22), wb * kw
            sway = math.sin(t * 4.3 + ph) * ww * .45; esq, dir_ = [], []
            for j in range(9):
                q = j / 8; wq = ww * .5 * (1 - q) ** .75 * (1 + .3 * math.sin(q * 3.1))
                cxq = xb + sway * q ** 1.6 + math.sin(t * 9 + q * 6 + ph) * ww * .1 * q; yq = sy - hh * q
                esq.append((cxq - wq, yq)); dir_.append((cxq + wq, yq))
            base = [(xb + ww * .5 * math.cos(math.pi * q / 6), sy + ww * .18 * math.sin(math.pi * q / 6)) for q in range(7)]
            d.polygon(esq + dir_[::-1] + base, fill=corc)
    for j in range(int(10 * min(1, cr))):   # brasas subindo
        q = (t * .8 + j / 10) % 1; x = sx + (rnd.random() - .5) * larg + math.sin(t * 3 + j) * 20 * e
        y = sy - alt * (.3 + q * 1.1); rr = (4 + rnd.random() * 5) * e
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 210, 90, int(230 * (1 - q))))


def _fumaca_dyn(fr, w2s, fator, t, x0, x1, yb, vento, escura=True, seed=5, n=26, forca=1.0):
    d = ImageDraw.Draw(fr, "RGBA"); r = random.Random(seed)
    c0 = (45, 40, 45) if escura else (150, 145, 150)
    for i in range(n):
        q = (t * .18 + i / n) % 1; x = r.uniform(x0, x1) + q * q * vento + math.sin(t + i) * 20; y = yb - q * 1300
        rr = (60 + q * 260) * fator; a = int(170 * (1 - q) * min(1, q * 5) * forca)
        if a < 6: continue
        sx, sy = w2s(x, y); d.ellipse((sx - rr, sy - rr * .8, sx + rr, sy + rr * .8), fill=c0 + (a,))


# ---------------- casa de enxaimel (Tudor): reboco claro, vigas pretas, andar de cima saliente ----------------
def _casa_tudor(d, x, yb, w, h, ceu, seed, queimada=False):
    r = random.Random(seed)
    esc = ceu in ESCURO
    reboco = r.choice([(232, 220, 190), (225, 205, 165), (240, 230, 205), (215, 195, 160)])
    viga = (70, 45, 30)
    if esc: reboco = tuple(int(v * .62) for v in reboco)
    if queimada: reboco, viga = (55, 45, 42), (25, 20, 20)
    h1 = h * .45; sal = w * .06   # terreo / saliencia do andar de cima
    d.rectangle((x + sal, yb - h1, x + w - sal, yb), fill=reboco + (255,), outline=PRETO + (255,), width=7)
    d.rectangle((x, yb - h, x + w, yb - h1), fill=reboco + (255,), outline=PRETO + (255,), width=7)
    for k in range(1, 4):   # vigas verticais e diagonais
        xx = x + w * k / 4; d.line([(xx, yb - h), (xx, yb - h1)], fill=viga + (255,), width=10)
    d.line([(x + 6, yb - h1 - 6), (x + w / 4, yb - h + 6)], fill=viga + (255,), width=9)
    d.line([(x + w - 6, yb - h1 - 6), (x + w * .75, yb - h + 6)], fill=viga + (255,), width=9)
    d.line([(x, yb - h1), (x + w, yb - h1)], fill=viga + (255,), width=14)
    for xx in (x + sal + 8, x + w - sal - 8): d.line([(xx, yb - h1), (xx, yb)], fill=viga + (255,), width=10)
    tc = (120, 80, 55) if not queimada else (30, 25, 25)
    if esc and not queimada: tc = (70, 50, 40)
    topo = yb - h - r.uniform(150, 230)
    d.polygon([(x - 22, yb - h), (x + w / 2, topo), (x + w + 22, yb - h)], fill=tc + (255,), outline=PRETO + (255,))
    d.line([(x - 22, yb - h), (x + w / 2, topo), (x + w + 22, yb - h)], fill=PRETO + (255,), width=7)
    for k in range(1, 6): yy = yb - h - (yb - h - topo) * k / 6; d.line([(x + w / 2 - (w / 2 + 22) * (1 - k / 6), yy), (x + w / 2 + (w / 2 + 22) * (1 - k / 6), yy)], fill=PRETO + (70,), width=3)
    if not queimada:
        jc = (255, 205, 110) if esc else (80, 105, 140)
        for jx in (x + w * .12, x + w * .62):
            d.rectangle((jx, yb - h + h * .12, jx + w * .24, yb - h + h * .3), fill=jc + (255,), outline=PRETO + (255,), width=6)
            d.line([(jx + w * .12, yb - h + h * .12), (jx + w * .12, yb - h + h * .3)], fill=PRETO + (255,), width=4)
        d.rectangle((x + w * .4, yb - h1 * .75, x + w * .6, yb), fill=(95, 60, 35, 255), outline=PRETO + (255,), width=6)
    return topo


def _fileira(d, x0, x1, yb, seed, ceu, alt=(330, 560), larg=(210, 300), pular=None, queimada=None):
    r = random.Random(seed); x = x0; casas = []
    while x < x1:
        w = r.uniform(*larg); h = r.uniform(*alt); s = r.randint(0, 999)
        casas.append((x, w, h, s)); x += w + r.uniform(-8, 12)
    for (cx, w, h, s) in casas:
        mid = cx + w / 2
        if pular and pular[0] <= mid <= pular[1]: continue
        q = queimada and queimada[0] <= mid <= queimada[1]
        _casa_tudor(d, cx, yb, w, h, ceu, s, queimada=q)
    return casas


def _torre_igreja(d, x, yb, ceu):
    c = (175, 165, 150) if ceu not in ESCURO else (90, 82, 78)
    d.rectangle((x - 110, yb - 900, x + 110, yb), fill=c + (255,), outline=PRETO + (255,), width=9)
    for yy in range(int(yb - 860), int(yb), 90): d.line([(x - 106, yy), (x + 106, yy)], fill=PRETO + (60,), width=3)
    d.polygon([(x - 130, yb - 900), (x, yb - 1500), (x + 130, yb - 900)], fill=(70, 75, 85, 255), outline=PRETO + (255,))
    d.line([(x - 130, yb - 900), (x, yb - 1500), (x + 130, yb - 900)], fill=PRETO + (255,), width=8)
    d.rounded_rectangle((x - 40, yb - 760, x + 40, yb - 620), 30, fill=(40, 35, 40, 255), outline=PRETO + (255,), width=6)
    d.line([(x, yb - 1500), (x, yb - 1580)], fill=PRETO + (255,), width=8); d.line([(x - 30, yb - 1550), (x + 30, yb - 1550)], fill=PRETO + (255,), width=8)


def _barco(d, x, y, esc, ceu):
    c = (120, 80, 50) if ceu not in ESCURO else (70, 48, 35)
    d.polygon([(x - 150 * esc, y - 40 * esc), (x + 150 * esc, y - 40 * esc), (x + 110 * esc, y + 30 * esc), (x - 110 * esc, y + 30 * esc)], fill=c + (255,), outline=PRETO + (255,))
    d.line([(x - 150 * esc, y - 40 * esc), (x + 150 * esc, y - 40 * esc)], fill=PRETO + (255,), width=int(7 * esc))
    for k in (-1, 1): d.line([(x + 40 * k * esc, y - 20 * esc), (x + 150 * k * esc, y + 60 * esc)], fill=(90, 60, 35, 255), width=int(8 * esc))
    for k, cor in ((-60, (200, 60, 50)), (40, (60, 90, 160))):   # passageiros fugindo com trouxas
        d.ellipse((x + (k - 22) * esc, y - 120 * esc, x + (k + 22) * esc, y - 76 * esc), fill=(240, 235, 225, 255), outline=PRETO + (255,), width=int(5 * esc))
        d.rounded_rectangle((x + (k - 24) * esc, y - 78 * esc, x + (k + 24) * esc, y - 38 * esc), int(10 * esc), fill=cor + (255,), outline=PRETO + (255,), width=int(5 * esc))
    d.rounded_rectangle((x + 70 * esc, y - 90 * esc, x + 125 * esc, y - 42 * esc), int(8 * esc), fill=(210, 190, 150, 255), outline=PRETO + (255,), width=int(5 * esc))


# ---------------- londres (vista do rio) ----------------
YB_L = 1900
def cen_londres(p):
    ceu = p.get("ceu", "fogo"); im = Image.new("RGBA", (WW, WH)); _ceu(im, ceu, seed=9); d = ImageDraw.Draw(im, "RGBA")
    brecha = p.get("brecha"); ruinas = p.get("ruinas"); fogo = p.get("fogo")
    # fileira de tras (mais escura) + torre da igreja
    _fileira(d, -40, WW + 40, 1640, 4, "noite" if ceu in ESCURO else "entardecer", alt=(250, 420), larg=(170, 240))
    _torre_igreja(d, 1180, 1660, ceu)
    d.rectangle((0, 1600, WW, 1660), fill=(0, 0, 0, 40))
    queim = (fogo[0], fogo[1]) if ruinas and fogo else None
    casas = _fileira(d, -40, WW + 40, YB_L, 12, ceu, pular=brecha, queimada=queim)
    if brecha:   # entulho da brecha (aceiro)
        g0, g1 = brecha
        d.polygon([(g0, YB_L), (g0 + 60, YB_L - 70), ((g0 + g1) / 2, YB_L - 120), (g1 - 60, YB_L - 60), (g1, YB_L)], fill=(95, 85, 80, 255), outline=PRETO + (255,))
        rr = random.Random(3)
        for _ in range(14):
            bx, by = rr.uniform(g0 + 30, g1 - 30), rr.uniform(YB_L - 90, YB_L - 10)
            d.line([(bx - 40, by), (bx + 40, by - rr.uniform(-30, 30))], fill=(60, 40, 30, 255), width=12)
    # cais e rio
    d.rectangle((0, YB_L, WW, YB_L + 70), fill=(110, 100, 95, 255) if ceu not in ESCURO else (60, 55, 55, 255), outline=PRETO + (255,), width=6)
    for x in range(0, WW, 120): d.line([(x, YB_L + 8), (x, YB_L + 66)], fill=PRETO + (90,), width=4)
    ac = {"dia": (70, 120, 160), "entardecer": (80, 80, 130), "noite": (20, 30, 60), "fogo": (70, 35, 40), "tempestade": (50, 60, 75)}.get(ceu, (70, 120, 160))
    d.rectangle((0, YB_L + 70, WW, WH), fill=ac + (255,))
    rr = random.Random(7)
    for _ in range(90):
        y = rr.uniform(YB_L + 90, WH); x = rr.uniform(-50, WW); L = rr.uniform(60, 180) * (.6 + (y - YB_L) / 1000)
        d.arc((x, y - 12, x + L, y + 12), 200, 340, fill=(255, 190, 120, 120) if ceu in ("fogo",) else (230, 240, 255, 110), width=5)
    if p.get("barcos", True):
        for bx, by, be in ((330, 2350, 1.0), (1180, 2550, 1.25), (800, 2150, .7)): _barco(d, bx, by, be, ceu)
    # casas da brecha que ainda vao explodir (desenhadas por quadro)
    alvo = None; exp = p.get("explode")
    if brecha and exp is not None:
        alvo = Image.new("RGBA", (WW, WH)); da = ImageDraw.Draw(alvo, "RGBA")
        for (cx, w, h, s) in casas:
            if brecha[0] <= cx + w / 2 <= brecha[1]: _casa_tudor(da, cx, YB_L, w, h, ceu, s)
        alvo = alvo.crop((0, 900, WW, YB_L + 5))
    fogo_t = p.get("fogo_t"); morre = p.get("morre"); vento = p.get("vento", 160)
    def dyn(fr, t, w2s, fator, lt):
        if alvo is not None and lt < exp: _compor(fr, w2s, fator, alvo, 0, 900)
        if not fogo: return
        x0, x1 = fogo
        xa = x1 if not fogo_t else x0 + (x1 - x0) * max(0, min(1, (lt - fogo_t[0]) / max(.01, fogo_t[1] - fogo_t[0])))
        inten = 1.0 if morre is None else max(0.0, 1 - (lt - morre) / .7)
        _fumaca_dyn(fr, w2s, fator, t, x0, max(x0 + 1, xa), YB_L - 500, vento, n=30, forca=.6 + .4 * inten)
        if inten > 0 and xa > x0:   # reflexo do fogo no rio (brilho suave)
            for xx in range(int(x0) + 120, int(xa), 360):
                sx, sy = w2s(xx, YB_L + 300); _brilho(fr, int(sx), int(sy), int(260 * fator), (255, 120, 40), int(90 * inten))
        k = 0; x = x0
        while x <= xa:
            if not (brecha and brecha[0] - 40 <= x <= brecha[1] + 40):
                _fogo(fr, w2s, fator, lt, t, x, YB_L - 300, 300, 420 + 220 * math.sin(k * 1.7) ** 2, 40 + k, inten, glow=(k % 4 == 0))
            x += 200; k += 1
    return im, dyn


# ---------------- telhados (rua de perto) ----------------
YB_T = 2250
def cen_telhados(p):
    ceu = p.get("ceu", "noite"); im = Image.new("RGBA", (WW, WH)); _ceu(im, ceu, seed=21); d = ImageDraw.Draw(im, "RGBA")
    _fileira(d, -60, WW + 60, 1500, 31, "noite" if ceu in ESCURO else ceu, alt=(250, 380), larg=(200, 260))
    xs = [(-30, 420), (395, 400), (800, 430), (1235, 420)]; alts = [880, 960, 820, 930]
    exp = p.get("explode")
    base_casas = {}
    for i, (x, w) in enumerate(xs):
        if exp and exp[0] == i:
            lay = Image.new("RGBA", (WW, WH)); _casa_tudor(ImageDraw.Draw(lay, "RGBA"), x, YB_T, w, alts[i], ceu, 50 + i)
            base_casas[i] = lay.crop((0, 0, WW, YB_T + 5)); continue
        _casa_tudor(d, x, YB_T, w, alts[i], ceu, 50 + i)
    # rua de pedra
    d.rectangle((0, YB_T, WW, WH), fill=(120, 110, 100, 255) if ceu not in ESCURO else (65, 60, 60, 255))
    for j in range(10):
        y = YB_T + (j / 10) ** 1.5 * (WH - YB_T); d.line([(0, y), (WW, y)], fill=PRETO + (110,), width=5)
        for x in range(-40 + (j % 2) * 60, WW, 120): d.line([(x, y), (x - 10, y + 30 + j * 6)], fill=PRETO + (70,), width=4)
    if exp:
        x, w = xs[exp[0]]
        d.polygon([(x, YB_T), (x + 60, YB_T - 110), (x + w / 2, YB_T - 170), (x + w - 50, YB_T - 90), (x + w, YB_T)], fill=(90, 80, 75, 255), outline=PRETO + (255,))
    if p.get("barris"):
        for bx in (150, 600, 1000, 1430):
            d.rounded_rectangle((bx - 70, YB_T - 150, bx + 70, YB_T + 10), 30, fill=(140, 88, 48, 255), outline=PRETO + (255,), width=7)
            for yy in (YB_T - 110, YB_T - 30): d.line([(bx - 68, yy), (bx + 68, yy)], fill=(60, 60, 65, 255), width=9)
            d.text((bx - 18, YB_T - 92), "P", fill=PRETO + (255,))
    fogo = p.get("fogo", []); vento = p.get("vento", 140)
    def dyn(fr, t, w2s, fator, lt):
        for i, lay in base_casas.items():
            if lt < exp[1]: _compor(fr, w2s, fator, lay, 0, 0)
        for (i, t0) in fogo:
            if lt < t0: continue
            x, w = xs[i]; topo = YB_T - alts[i] - 120
            _fumaca_dyn(fr, w2s, fator, t, x + 40, x + w - 40, topo, vento, seed=60 + i, n=14)
            _fogo(fr, w2s, fator, lt - t0, t, x + w / 2, topo + 160, w * 1.05, 700, 70 + i)
    return im, dyn


# ---------------- diagrama (pergaminho sobre a mesa do palacio) ----------------
def cen_diagrama(p):
    arq = os.path.join(FUNDOS, "palacio", "palacio_close_mesa_noite.jpg")
    bg = Image.open(arq).convert("RGBA").resize((WW, WH)).filter(ImageFilter.GaussianBlur(8)) if os.path.exists(arq) else Image.new("RGBA", (WW, WH), (90, 60, 45, 255))
    d = ImageDraw.Draw(bg, "RGBA"); OX, OY, PW, PH = 150, 560, 1320, 1500
    d.rounded_rectangle((OX + 20, OY + 30, OX + PW + 20, OY + PH + 30), 30, fill=(0, 0, 0, 90))
    d.rounded_rectangle((OX, OY, OX + PW, OY + PH), 30, fill=(238, 220, 175, 255), outline=PRETO + (255,), width=10)
    for yy in (OY, OY + PH): d.rounded_rectangle((OX - 30, yy - 40, OX + PW + 30, yy + 40), 40, fill=(205, 175, 120, 255), outline=PRETO + (255,), width=9)
    T = (70, 45, 30, 255); modo = p.get("modo", "come"); t0 = p.get("t0", .1)
    ychao = OY + PH - 380; n = 8; cw = (PW - 140) / n; xs = [OX + 70 + i * cw for i in range(n)]
    gap = (5, 6) if modo in ("buraco", "para") else ()
    d.line([(OX + 50, ychao), (OX + PW - 50, ychao)], fill=T, width=10)
    try: fnt = M.fonte(96)
    except Exception: fnt = None
    def casa(dd, x, cor, f=lambda a, b: (a, b)):
        pts = [(x + 12, ychao), (x + 12, ychao - 190), (x + cw / 2, ychao - 300), (x + cw - 12, ychao - 190), (x + cw - 12, ychao)]
        dd.polygon([f(*q) for q in pts], fill=cor, outline=T); dd.line([f(*q) for q in pts + [pts[0]]], fill=T, width=max(2, int(9)))
    vivas = Image.new("RGBA", (WW, WH)); dv = ImageDraw.Draw(vivas, "RGBA")
    for i, x in enumerate(xs):
        if i in gap:   # brecha: so o contorno tracejado no chao
            for k in range(6): d.line([(x + 14 + k * (cw - 28) / 6, ychao - 8), (x + 14 + (k + .5) * (cw - 28) / 6, ychao - 8)], fill=(200, 60, 40, 255), width=8)
            continue
        casa(dv, x, (215, 175, 120, 255))
    if modo in ("buraco", "para") and p.get("rotulo", modo == "para"):
        gx = (xs[5] + xs[6] + cw) / 2
        if fnt: d.text((gx, OY + 200), "ACEIRO", font=fnt, fill=(200, 60, 40, 255), anchor="mm")
        d.line([(gx, OY + 270), (gx, ychao - 60)], fill=(200, 60, 40, 255), width=10)
        d.polygon([(gx - 30, ychao - 100), (gx, ychao - 50), (gx + 30, ychao - 100)], fill=(200, 60, 40, 255))
    dt = .3
    def dyn(fr, t, w2s, fator, lt):
        # b = casa onde o fogo esta (as anteriores viram cinza); o fogo corre da esquerda para a direita
        if modo == "come": b = min(n - 1, max(0, (lt - t0) / dt))
        elif modo == "buraco": b = min(4, 2 + max(0, lt - t0) / .5)
        else: b = 4
        inten = 1.0 if modo != "para" else max(0.0, 1 - max(0, lt - t0 - .5) / 1.2)
        dd = ImageDraw.Draw(fr, "RGBA")
        _compor(fr, w2s, fator, vivas, 0, 0)
        for i, x in enumerate(xs):
            if i in gap or i >= int(b): continue
            pts = [(x + 12, ychao), (x + 12, ychao - 190), (x + cw / 2, ychao - 300), (x + cw - 12, ychao - 190), (x + cw - 12, ychao)]
            dd.polygon([w2s(*q_) for q_ in pts], fill=(45, 38, 35, 255))
        x = xs[int(b)]
        _fogo(fr, w2s, fator, lt + 1, t, x + cw / 2, ychao - 10, cw * 1.15, 440, 9, inten, cresce=.2)
    return bg, dyn


# ---------------- quintal (cova com o queijo) ----------------
def cen_quintal(p):
    arq = os.path.join(FUNDOS, "fazenda", "fazenda_close_chao_noite.jpg")
    bg = Image.open(arq).convert("RGBA").resize((WW, WH)) if os.path.exists(arq) else Image.new("RGBA", (WW, WH), (60, 45, 35, 255))
    d = ImageDraw.Draw(bg, "RGBA")
    d.rectangle((0, 0, WW, 1300), fill=(255, 110, 40, 70))   # clarao do incendio no ceu
    cx, cy = 810, 2050
    d.ellipse((cx - 420, cy - 150, cx + 420, cy + 150), fill=(35, 25, 20, 255), outline=PRETO + (255,), width=10)   # a cova
    d.ellipse((cx - 360, cy - 110, cx + 360, cy + 120), fill=(15, 10, 10, 255))
    d.polygon([(1180, 2180), (1300, 1900), (1440, 1880), (1560, 2050), (1600, 2250)], fill=(110, 80, 55, 255), outline=PRETO + (255,))   # monte de terra
    d.line([(1330, 1950), (1500, 1450)], fill=(120, 85, 50, 255), width=22)   # pa
    d.polygon([(1290, 1930), (1380, 1960), (1370, 2080), (1270, 2050)], fill=(150, 150, 160, 255), outline=PRETO + (255,))
    for gx, gy in ((300, 1950), (420, 2000)):   # garrafas de vinho ja na cova (Pepys enterrou vinho tambem)
        d.rounded_rectangle((gx - 26, gy - 150, gx + 26, gy), 14, fill=(40, 90, 50, 255), outline=PRETO + (255,), width=6)
    qj = prop_queijo({"w": 520}); t0 = p.get("t0", .3)
    def dyn(fr, t, w2s, fator, lt):
        k = max(0, min(1, (lt - t0) / .7)); k = k * k
        y = 1700 + (cy + 40 - 1700) * k
        _compor(fr, w2s, fator, qj, cx - qj.width // 2, int(y - qj.height))
        if k >= 1:
            dd = ImageDraw.Draw(fr, "RGBA"); rr = random.Random(int(t * 10))
            for _ in range(10):
                px, py = rr.uniform(cx - 300, cx + 300), rr.uniform(cy - 200, cy + 40)
                sx, sy = w2s(px, py); s_ = 14 * fator; dd.ellipse((sx - s_, sy - s_, sx + s_, sy + s_), fill=(110, 80, 55, 230))
    return bg, dyn


def prop_queijo(p):
    w = int(p.get("w", 300)); h = int(w * .55); elev = int(p.get("elev", 0)); im = Image.new("RGBA", (w + 20, h + 20 + elev)); d = ImageDraw.Draw(im)
    lw = max(4, w // 45)
    d.rectangle((10, h * .3 + 10, w + 10, h * .72 + 10), fill=(225, 175, 70, 255))
    d.ellipse((10, h * .45, w + 10, h + 10), fill=(205, 150, 55, 255), outline=PRETO + (255,), width=lw)
    d.rectangle((10 + lw // 2, h * .3 + 10, w + 10 - lw // 2, h * .72 + 10), fill=(220, 165, 60, 255))
    d.line([(10, h * .3 + 10), (10, h * .72 + 10)], fill=PRETO + (255,), width=lw); d.line([(w + 10, h * .3 + 10), (w + 10, h * .72 + 10)], fill=PRETO + (255,), width=lw)
    d.ellipse((10, 10, w + 10, h * .6 + 10), fill=(245, 215, 120, 255), outline=PRETO + (255,), width=lw)
    d.pieslice((10, 10, w + 10, h * .6 + 10), -30, 10, fill=(250, 235, 160, 255), outline=PRETO + (255,), width=lw)   # fatia cortada
    for k in range(6):
        a = k * 1.1; x = w / 2 + 10 + math.cos(a) * w * .3; y = h * .3 + 10 + math.sin(a) * h * .16
        d.ellipse((x - w * .02, y - w * .012, x + w * .02, y + w * .012), fill=(215, 175, 80, 255))
    return im


CENARIOS = {"londres": cen_londres, "telhados": cen_telhados, "diagrama": cen_diagrama, "quintal": cen_quintal}
PROPS = {"queijo": prop_queijo}
