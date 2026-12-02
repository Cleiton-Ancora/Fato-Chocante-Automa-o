# Biblioteca 2D (colecao "para_raios"): copia sem alteracao de exemplos/2026-12-02-para-raios/extras.py. Cenarios no projeto: "tipo": "para_raios.<nome>".
"""extras do video "O inventor que chamou o raio pro telhado" (para-raios). Carregado por extras_placas_3d.py (EXTRAS_BASE).
Tudo desenhado por codigo (Pillow), mundo 1620x2880. Raios (relampagos) desenhados por quadro em vetor (dyn).
Parametro comum "raios": [[t, x0, y0, x1, y1, seed, dur], ...] (s do plano, px do mundo) -> relampago + clarao.
CENARIOS:
  telhado  {"ceu", "vara": true, "corrente": [t0, t1]}         telhado de casa com a vara de ferro e o fio descendo
  torre    {"ceu", "listrada", "vara", "balanca", "corrente", "chao_brilho", "multi"}  torre de igreja com sino
  sino     {"ceu", "balanca", "choque": t, "mao": [x, y]}        sala do sino (interior da torre), corda ate o sineiro
  diagrama {"modo": caminho|ponta|fio|sino}                       quadro-negro com o desenho do para-raios (giz)
  paiol    {}                                                     porao de pedra cheio de barris de polvora
  brescia  {"ceu", "explode": t}                                  cidade italiana com o bastiao/torre (climax)
  placa_raio {"nome", "angulo", "hora", "raios"}                  fundo 3D (placa) + relampagos por cima
"""
import os, math, random
from PIL import Image, ImageDraw, ImageFilter

FUNDOS = os.environ.get("FUNDOS_DIR", "fundos")
WW, WH = 1620, 2880
PRETO = (22, 22, 26)
CEUS = {"dia": ((95, 160, 235), (200, 225, 250)), "entardecer": ((60, 55, 130), (255, 150, 90)),
        "tempestade": ((28, 32, 50), (85, 92, 115)), "noite": ((8, 12, 40), (40, 50, 100)), "fogo": ((35, 8, 14), (210, 85, 35))}

def _grad(w, h, c1, c2):
    g = Image.new("RGB", (1, 256))
    for y in range(256): g.putpixel((0, y), tuple(int(a + (b - a) * y / 255) for a, b in zip(c1, c2)))
    return g.resize((w, h), Image.BILINEAR).convert("RGBA")

def _ceu(im, ceu, h=WH, seed=1):
    c1, c2 = CEUS.get(ceu, CEUS["dia"]); im.alpha_composite(_grad(WW, h, c1, c2), (0, 0))
    d = ImageDraw.Draw(im, "RGBA"); r = random.Random(seed)
    if ceu == "noite":
        for _ in range(90): x, y = r.random() * WW, r.random() * h * .6; d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(255, 255, 230, 200))
    nc = {"dia": (250, 250, 255), "entardecer": (255, 190, 160), "tempestade": (60, 64, 82), "noite": (45, 55, 95), "fogo": (90, 35, 30)}.get(ceu, (240, 240, 250))
    n = 14 if ceu == "tempestade" else 6
    for i in range(n):
        cx, cy = r.uniform(-100, WW + 100), r.uniform(80, h * (.55 if ceu == "tempestade" else .35)); s = r.uniform(.8, 1.6)
        for j in range(5):
            ex, ey, rr = cx + (j - 2) * 110 * s, cy + r.uniform(-30, 30), r.uniform(90, 150) * s
            d.ellipse((ex - rr, ey - rr * .6, ex + rr, ey + rr * .6), fill=nc + (235,))
        if ceu == "tempestade":
            d.ellipse((cx - 300 * s, cy + 20, cx + 300 * s, cy + 120 * s), fill=tuple(max(0, v - 18) for v in nc) + (230,))

def _casas(d, yb, seed, ceu, alt=(380, 700), cores=None, janelas=True):
    """fileira de sobrados ao fundo (telhado de duas aguas, janelas; acesas a noite/tempestade)."""
    r = random.Random(seed); x = -60
    cores = cores or [(205, 160, 110), (180, 120, 90), (225, 200, 150), (160, 150, 140), (200, 140, 100)]
    acesas = ceu in ("noite", "tempestade", "fogo")
    while x < WW + 60:
        w = r.uniform(220, 330); h = r.uniform(*alt); c = r.choice(cores)
        if acesas: c = tuple(int(v * .55) for v in c)
        d.rectangle((x, yb - h, x + w, yb), fill=c + (255,), outline=PRETO + (255,), width=7)
        tc = (150, 60, 45) if not acesas else (80, 35, 35)
        d.polygon([(x - 18, yb - h), (x + w / 2, yb - h - r.uniform(110, 170)), (x + w + 18, yb - h)], fill=tc + (255,), outline=PRETO + (255,))
        d.line([(x - 18, yb - h), (x + w / 2, yb - h - 140), (x + w + 18, yb - h)], fill=PRETO + (255,), width=6)
        if janelas:
            for jy in range(int(yb - h + 50), int(yb - 90), 130):
                for jx in (x + w * .22, x + w * .62):
                    jc = (255, 205, 110) if acesas and r.random() < .6 else (70, 95, 130)
                    d.rectangle((jx, jy, jx + w * .18, jy + 70), fill=jc + (255,), outline=PRETO + (255,), width=5)
        x += w + r.uniform(-10, 20)

def _brilho(fr, x, y, r, cor, forca=160):
    if x + 2 * r < 0 or y + 2 * r < 0 or x - 2 * r > fr.width or y - 2 * r > fr.height: return
    try: M.brilho(fr, x, y, r, cor, forca)
    except ValueError: pass

# ---------------- relampago (vetor, por quadro) ----------------
def _caminho(x0, y0, x1, y1, seed, n=11):
    r = random.Random(seed); pts = [(x0, y0)]
    for i in range(1, n):
        k = i / n; pts.append((x0 + (x1 - x0) * k + r.uniform(-90, 90) * (1 - abs(.5 - k)), y0 + (y1 - y0) * k + r.uniform(-25, 25)))
    pts.append((x1, y1)); ramos = []
    for i in range(2, n - 2, 3):
        bx, by = pts[i]; L = r.uniform(140, 260); a = r.choice((-1, 1)) * r.uniform(.5, 1.1)
        ramos.append([(bx, by), (bx + math.sin(a) * L * .5, by + L * .45), (bx + math.sin(a) * L, by + L)])
    return pts, ramos

def relampago(fr, w2s, fator, x0, y0, x1, y1, seed, k=1.0, flash=True):
    """k = intensidade 0..1 (pisca). Glow azul + nucleo branco + galhos; clarao na tela inteira."""
    if k <= 0: return
    pts, ramos = _caminho(x0, y0, x1, y1, seed); d = ImageDraw.Draw(fr, "RGBA")
    sp = [w2s(*p) for p in pts]; f = max(.35, fator)
    if flash: fr.alpha_composite(Image.new("RGBA", fr.size, (225, 232, 255, int(120 * k))))
    for wd, c in ((46, (120, 150, 255, int(70 * k))), (22, (175, 200, 255, int(160 * k))), (9, (255, 255, 255, int(255 * k)))):
        d.line(sp, fill=c, width=max(2, int(wd * f)), joint="curve")
        for rm in ramos: d.line([w2s(*p) for p in rm], fill=c, width=max(1, int(wd * .45 * f)), joint="curve")

def _raios_dyn(lista, fr, w2s, fator, lt):
    for it in lista or []:
        t, x0, y0, x1, y1 = it[:5]; seed = it[5] if len(it) > 5 else 3; dur = it[6] if len(it) > 6 else .45
        if t <= lt < t + dur:
            q = (lt - t) / dur; k = (1 - q) * (.55 + .45 * abs(math.sin(q * 31)))
            relampago(fr, w2s, fator, x0, y0, x1, y1, seed, k)

def _corrente(fr, w2s, fator, pts, q, cor=(255, 245, 160)):
    """bolha de luz correndo por uma polilinha (q = 0..1 do caminho) + rastro."""
    d = ImageDraw.Draw(fr, "RGBA"); L = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]; tot = sum(L)
    def ponto(s):
        s = max(0, min(tot, s))
        for i, l in enumerate(L):
            if s <= l: k = s / max(1, l); return (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k)
            s -= l
        return pts[-1]
    s0 = q * tot; rast = [w2s(*ponto(s0 - tot * .25 * j / 8)) for j in range(9)]
    d.line(rast, fill=cor + (170,), width=max(3, int(22 * fator)))
    x, y = w2s(*ponto(s0)); rr = 34 * fator
    d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 255, 255, 255))
    _brilho(fr, int(x), int(y), int(170 * fator), cor, 220)

def _vara(d, x, y_base, y_topo, larg=22):
    d.polygon([(x - larg / 2, y_base), (x - larg / 2, y_topo + 60), (x, y_topo), (x + larg / 2, y_topo + 60), (x + larg / 2, y_base)],
              fill=(95, 100, 110, 255), outline=PRETO + (255,))
    d.line([(x - larg / 2, y_base), (x - larg / 2, y_topo + 60), (x, y_topo), (x + larg / 2, y_topo + 60), (x + larg / 2, y_base)], fill=PRETO + (255,), width=6)
    d.line([(x - 3, y_base - 10), (x - 3, y_topo + 70)], fill=(185, 190, 200, 255), width=5)

# ---------------- telhado ----------------
TEL_VARA = (870, 1700, 470)          # x, base, ponta
TEL_FIO = [(870, 1700), (1180, 1700), (1180, 1760), (1500, 2880)]
def cen_telhado(p):
    ceu = p.get("ceu", "dia"); im = Image.new("RGBA", (WW, WH)); _ceu(im, ceu, seed=4)
    d = ImageDraw.Draw(im, "RGBA"); _casas(d, 2000, 7, ceu, alt=(300, 600))
    # telhado da casa do inventor (cumeeira em y=1700, telhas em perspectiva ate o pe do quadro)
    tc = (190, 85, 55) if ceu not in ("noite", "tempestade") else (120, 55, 45)
    d.polygon([(-40, 1700), (WW + 40, 1700), (WW + 40, WH), (-40, WH)], fill=tc + (255,))
    for j in range(18):
        y = 1700 + (j / 18) ** 1.6 * (WH - 1700); d.line([(-40, y), (WW + 40, y)], fill=PRETO + (200,), width=int(4 + j * .5))
    for i in range(-14, 15):
        d.line([(810 + i * 60, 1700), (810 + i * 190, WH)], fill=tuple(int(v * .78) for v in tc) + (255,), width=6)
    d.rectangle((-40, 1660, WW + 40, 1712), fill=(150, 65, 45, 255), outline=PRETO + (255,), width=8)   # cumeeira
    # chamine
    d.rectangle((1260, 1330, 1430, 1690), fill=(170, 80, 60, 255), outline=PRETO + (255,), width=9)
    for yy in range(1360, 1690, 55): d.line([(1262, yy), (1428, yy)], fill=PRETO + (160,), width=4)
    d.rectangle((1240, 1300, 1450, 1350), fill=(120, 60, 50, 255), outline=PRETO + (255,), width=9)
    if p.get("vara", True):
        x, yb, yt = TEL_VARA
        d.rectangle((x - 60, yb - 40, x + 60, yb + 10), fill=(80, 80, 90, 255), outline=PRETO + (255,), width=7)   # suporte
        _vara(d, x, yb - 30, yt)
        d.line(TEL_FIO, fill=PRETO + (255,), width=16); d.line(TEL_FIO, fill=(150, 110, 70, 255), width=8)
    raios = p.get("raios"); cor_ = p.get("corrente")
    def dyn(fr, t, w2s, fator, lt):
        _raios_dyn(raios, fr, w2s, fator, lt)
        if cor_ and cor_[0] <= lt <= cor_[1]: _corrente(fr, w2s, fator, [(TEL_VARA[0], TEL_VARA[2])] + TEL_FIO, (lt - cor_[0]) / (cor_[1] - cor_[0]))
    return im, (dyn if (raios or cor_) else None)

# ---------------- torre de igreja ----------------
TX0, TX1, TOPO_TORRE, CHAO = 600, 1020, 900, 2480
def _torre(d, x0, x1, ytop, ychao, listrada, ceu, esc=1.0):
    escuro = ceu in ("noite", "tempestade", "fogo")
    base = (200, 190, 170) if not escuro else (120, 118, 125)
    d.rectangle((x0, ytop, x1, ychao), fill=base + (255,), outline=PRETO + (255,), width=int(10 * esc))
    if listrada:
        for y in range(int(ytop), int(ychao), int(70 * esc)):
            if (y // int(70 * esc)) % 2: d.rectangle((x0 + 5, y, x1 - 5, y + 35 * esc), fill=(45, 45, 52, 255) if not escuro else (30, 30, 38, 255))
    else:
        for y in range(int(ytop) + 40, int(ychao), int(80 * esc)): d.line([(x0, y), (x1, y)], fill=PRETO + (90,), width=4)
    w = x1 - x0; ax0, ax1, ay0, ay1 = x0 + w * .2, x1 - w * .2, ytop + 90 * esc, ytop + 380 * esc   # janela do sino (arco)
    d.rectangle((ax0, ay0 + (ax1 - ax0) / 2, ax1, ay1), fill=(25, 20, 30, 255), outline=PRETO + (255,), width=int(8 * esc))
    d.pieslice((ax0, ay0, ax1, ay0 + (ax1 - ax0)), 180, 360, fill=(25, 20, 30, 255), outline=PRETO + (255,), width=int(8 * esc))
    for wy in (ytop + 600 * esc, ytop + 950 * esc):   # janelinhas
        if wy + 120 * esc < ychao - 300 * esc:
            d.rounded_rectangle((x0 + w * .4, wy, x1 - w * .4, wy + 120 * esc), int(30 * esc), fill=(255, 200, 110, 255) if escuro else (60, 80, 110, 255), outline=PRETO + (255,), width=int(6 * esc))
    d.rounded_rectangle((x0 + w * .3, ychao - 300 * esc, x1 - w * .3, ychao), int(60 * esc), fill=(110, 70, 40, 255), outline=PRETO + (255,), width=int(8 * esc))  # porta
    tp = (150, 60, 45) if not escuro else (90, 40, 40)   # telhado piramidal
    d.polygon([(x0 - 40 * esc, ytop), (x0 + w / 2, ytop - 450 * esc), (x1 + 40 * esc, ytop)], fill=tp + (255,), outline=PRETO + (255,))
    d.line([(x0 - 40 * esc, ytop), (x0 + w / 2, ytop - 450 * esc), (x1 + 40 * esc, ytop), (x0 - 40 * esc, ytop)], fill=PRETO + (255,), width=int(9 * esc))
    return (ax0 + ax1) / 2, ay0 + (ax1 - ax0) / 2 - 10 * esc, (ax1 - ax0)   # centro do sino

def _sino_desenho(d, cx, cy, larg, ang, w2s=None, f=1.0):
    """sino de bronze pendurado em (cx, cy) girando ang (rad). w2s: desenha direto no quadro."""
    h = larg * 1.05
    pts = [(-larg * .22, 0), (-larg * .3, h * .25), (-larg * .34, h * .62), (-larg * .5, h * .92), (larg * .5, h * .92), (larg * .34, h * .62), (larg * .3, h * .25), (larg * .22, 0)]
    rot = lambda x, y: (cx + x * math.cos(ang) - y * math.sin(ang), cy + x * math.sin(ang) + y * math.cos(ang))
    tr = (lambda q: w2s(*q)) if w2s else (lambda q: q)
    pol = [tr(rot(x, y)) for x, y in pts]
    d.polygon(pol, fill=(205, 150, 55, 255), outline=PRETO + (255,)); d.line(pol + [pol[0]], fill=PRETO + (255,), width=max(2, int(9 * f)))
    hl = [tr(rot(x, y)) for x, y in [(-larg * .12, h * .1), (-larg * .2, h * .6), (-larg * .3, h * .85), (-larg * .18, h * .85), (-larg * .06, h * .1)]]
    d.polygon(hl, fill=(250, 210, 120, 255))
    bx, by = tr(rot(0, h * 1.02)); rr = larg * .1 * (f if w2s else 1)
    d.ellipse((bx - rr, by - rr, bx + rr, by + rr), fill=(120, 80, 30, 255), outline=PRETO + (255,), width=max(2, int(5 * f)))
    return tr(rot(larg * .3, h * .1))

def cen_torre(p):
    ceu = p.get("ceu", "tempestade"); im = Image.new("RGBA", (WW, WH)); _ceu(im, ceu, seed=9); d = ImageDraw.Draw(im, "RGBA")
    if p.get("multi"):   # skyline com tres torres (raios caindo em cada uma)
        _casas(d, 2300, 21, ceu, alt=(250, 500))
        for x0, top, e in ((80, 1250, .75), (620, 1000, 1.0), (1180, 1300, .7)): _torre(d, x0, x0 + 400 * e, top, 2350, False, ceu, e)
    else:
        _casas(d, 2050, 3, ceu, alt=(350, 650))
        _torre(d, TX0, TX1, TOPO_TORRE, CHAO, p.get("listrada"), ceu)
    piso = (150, 140, 130) if ceu not in ("noite", "tempestade") else (75, 75, 88)
    d.rectangle((0, CHAO, WW, WH), fill=piso + (255,))
    for j in range(8): y = CHAO + (j / 8) ** 1.5 * (WH - CHAO); d.line([(0, y), (WW, y)], fill=PRETO + (110,), width=5)
    for i in range(-10, 11): d.line([(810 + i * 70, CHAO), (810 + i * 200, WH)], fill=PRETO + (80,), width=4)
    fio = None
    if p.get("vara") and not p.get("multi"):
        xc = (TX0 + TX1) / 2; ponta = TOPO_TORRE - 450 - 380
        _vara(d, xc, TOPO_TORRE - 440, ponta, 26)
        fio = [(xc, ponta), (xc, TOPO_TORRE - 300), (TX1 + 30, TOPO_TORRE - 10), (TX1 + 30, CHAO + 40)]
        d.line(fio[1:], fill=PRETO + (255,), width=18); d.line(fio[1:], fill=(160, 115, 70, 255), width=9)
        d.rectangle((TX1 - 10, CHAO + 30, TX1 + 70, CHAO + 70), fill=(90, 90, 100, 255), outline=PRETO + (255,), width=6)
    raios = p.get("raios"); bal = p.get("balanca", 0); cor_ = p.get("corrente"); cb = p.get("chao_brilho")
    sx, sy, sl = (TX0 + TX1) / 2, TOPO_TORRE + 90 + (TX1 - TX0) * .3 - 10, (TX1 - TX0) * .6
    def dyn(fr, t, w2s, fator, lt):
        if not p.get("multi"):
            dd = ImageDraw.Draw(fr, "RGBA"); _sino_desenho(dd, sx, sy, sl * .62, bal * math.sin(lt * 7.5), w2s, fator)
        _raios_dyn(raios, fr, w2s, fator, lt)
        if cor_ and fio and cor_[0] <= lt <= cor_[1]: _corrente(fr, w2s, fator, fio, (lt - cor_[0]) / (cor_[1] - cor_[0]))
        if cb is not None and lt >= cb:
            q = min(1, (lt - cb) / .9)
            x, y = w2s(TX1 + 30, CHAO + 60); _brilho(fr, int(x), int(y), int((150 + 380 * q) * fator), (255, 235, 150), int(230 * (1 - q)))
            dd = ImageDraw.Draw(fr, "RGBA"); r = random.Random(int(lt * 30))
            for _ in range(14):
                a = r.uniform(-math.pi, 0); L = (80 + 260 * q) * fator; x2, y2 = x + math.cos(a) * L, y + math.sin(a) * L * .6
                dd.line([(x, y), (x2, y2)], fill=(255, 240, 170, int(255 * (1 - q))), width=max(2, int(6 * fator)))
    return im, dyn

# ---------------- sala do sino (interior) ----------------
SINO_PIVO = (900, 700)
def cen_sino(p):
    ceu = p.get("ceu", "tempestade"); im = Image.new("RGBA", (WW, WH)); d = ImageDraw.Draw(im, "RGBA")
    d.rectangle((0, 0, WW, WH), fill=(95, 88, 92, 255))
    r = random.Random(2)
    for y in range(0, WH, 120):          # parede de pedra
        off = 0 if (y // 120) % 2 else 110
        for x in range(-off, WW, 220):
            c = r.randint(80, 112); d.rectangle((x + 4, y + 4, x + 216, y + 116), fill=(c, c - 6, c - 2, 255), outline=(45, 40, 45, 255), width=6)
    # janela em arco com o ceu de tempestade
    jan = Image.new("RGBA", (WW, WH)); _ceu(jan, ceu, seed=12)
    m = Image.new("L", (WW, WH), 0); dm = ImageDraw.Draw(m); jx0, jx1, jy0, jy1 = 120, 560, 900, 1900
    dm.rectangle((jx0, jy0 + (jx1 - jx0) / 2, jx1, jy1), fill=255); dm.pieslice((jx0, jy0, jx1, jy0 + (jx1 - jx0)), 180, 360, fill=255)
    im.paste(jan, (0, 0), m); d = ImageDraw.Draw(im, "RGBA")
    d.rectangle((jx0, jy0 + (jx1 - jx0) / 2, jx1, jy1), outline=PRETO + (255,), width=14); d.arc((jx0, jy0, jx1, jy0 + (jx1 - jx0)), 180, 360, fill=PRETO + (255,), width=14)
    d.line([((jx0 + jx1) / 2, jy0), ((jx0 + jx1) / 2, jy1)], fill=PRETO + (255,), width=14)
    # vigas de madeira
    for (a, b) in (((0, 560), (WW, 560)),):
        d.rectangle((a[0], a[1], b[0], a[1] + 110), fill=(120, 78, 45, 255), outline=PRETO + (255,), width=10)
    d.polygon([(640, 670), (700, 670), (560, 2300), (500, 2300)], fill=(110, 70, 40, 255), outline=PRETO + (255,))
    d.polygon([(1100, 670), (1160, 670), (1300, 2300), (1240, 2300)], fill=(110, 70, 40, 255), outline=PRETO + (255,))
    d.rectangle((0, 2300, WW, WH), fill=(120, 80, 48, 255))   # assoalho
    for j in range(9): y = 2300 + (j / 9) ** 1.5 * (WH - 2300); d.line([(0, y), (WW, y)], fill=PRETO + (150,), width=6)
    d.rectangle((0, 2290, WW, 2312), fill=PRETO + (255,))
    d.rectangle((840, 640, 960, 720), fill=(70, 70, 80, 255), outline=PRETO + (255,), width=8)   # mancal
    raios = p.get("raios"); bal = p.get("balanca", .35); choque = p.get("choque"); mao = p.get("mao", (700, 2050))
    def dyn(fr, t, w2s, fator, lt):
        _raios_dyn(raios, fr, w2s, fator, lt)
        dd = ImageDraw.Draw(fr, "RGBA"); ang = bal * math.sin(lt * 5.2)
        alav = _sino_desenho(dd, SINO_PIVO[0], SINO_PIVO[1] + 20, 620, ang, w2s, fator)
        pts = [alav, w2s(*mao)]
        if choque is not None and lt >= choque:
            q = min(1, (lt - choque) / .55)
            dd.line(pts, fill=(140, 170, 255, 120), width=max(3, int(40 * fator)))
            dd.line(pts, fill=(255, 255, 255, 255), width=max(2, int(14 * fator)))
            x, y = pts[1]; _brilho(fr, int(x), int(y), int(320 * fator), (200, 220, 255), int(240 * (1 - q * .5)))
            if q < .5: fr.alpha_composite(Image.new("RGBA", fr.size, (230, 235, 255, int(150 * (1 - q * 2)))))
        else:
            dd.line(pts, fill=PRETO + (255,), width=max(3, int(22 * fator))); dd.line(pts, fill=(200, 170, 110, 255), width=max(2, int(12 * fator)))
            for i in range(1, 6):   # gotas (corda molhada)
                k = i / 6; x, y = pts[0][0] + (pts[1][0] - pts[0][0]) * k, pts[0][1] + (pts[1][1] - pts[0][1]) * k + ((lt * 400 + i * 90) % 160) * fator
                dd.ellipse((x - 7 * fator, y - 9 * fator, x + 7 * fator, y + 9 * fator), fill=(150, 200, 255, 220))
    return im, dyn

# ---------------- diagrama (quadro-negro, giz) ----------------
def cen_diagrama(p):
    arq = os.path.join(FUNDOS, "laboratorio", "laboratorio_close_mesa_noite.jpg")
    bg = Image.open(arq).convert("RGBA").resize((WW, WH)).filter(ImageFilter.GaussianBlur(10)) if os.path.exists(arq) else Image.new("RGBA", (WW, WH), (60, 50, 45, 255))
    d = ImageDraw.Draw(bg, "RGBA"); OX, OY, PW, PH = 170, 330, 1280, 1700
    d.rectangle((OX - 40, OY - 40, OX + PW + 40, OY + PH + 40), fill=(125, 80, 45, 255), outline=PRETO + (255,), width=12)
    d.rectangle((OX, OY, OX + PW, OY + PH), fill=(32, 62, 48, 255), outline=PRETO + (255,), width=10)
    r = random.Random(5)
    for _ in range(40): x, y = OX + r.random() * PW, OY + r.random() * PH; d.line([(x, y), (x + r.uniform(40, 160), y + r.uniform(-10, 10))], fill=(255, 255, 255, 18), width=8)
    modo = p.get("modo", "caminho"); G = (235, 240, 230, 255)
    try:
        fnt = M.fonte(78)
    except Exception: fnt = None
    yterra = OY + PH - 260
    d.line([(OX + 40, yterra), (OX + PW - 40, yterra)], fill=G, width=10)
    for i in range(14): x = OX + 70 + i * 85; d.line([(x, yterra), (x - 40, yterra + 45)], fill=(235, 240, 230, 150), width=5)
    if fnt: d.text((OX + PW / 2, yterra + 140), "TERRA", font=fnt, fill=(255, 230, 120, 255), anchor="mm")
    for cx in (OX + 330, OX + 520, OX + 420):   # nuvem de giz
        d.ellipse((cx - 150, OY + 90, cx + 150, OY + 300), outline=G, width=9)
    if modo == "sino":
        tx0, tx1, ty = OX + 600, OX + 940, OY + 620
        d.rectangle((tx0, ty, tx1, yterra), outline=G, width=10); d.polygon([(tx0 - 30, ty), ((tx0 + tx1) / 2, ty - 260), (tx1 + 30, ty)], outline=G, width=10)
        d.line([(tx0 - 30, ty), ((tx0 + tx1) / 2, ty - 260), (tx1 + 30, ty)], fill=G, width=10)
        sx, sy = (tx0 + tx1) / 2, ty + 60
        d.polygon([(sx - 50, sy), (sx - 70, sy + 110), (sx - 105, sy + 170), (sx + 105, sy + 170), (sx + 70, sy + 110), (sx + 50, sy)], outline=G, width=9)
        corda = [(sx + 60, sy + 120), (sx + 60, yterra - 330)]
        hx, hy = sx + 60, yterra - 300   # bonequinho de giz (sineiro) segurando a corda
        d.ellipse((hx - 60, hy - 140, hx + 40, hy - 40), outline=G, width=8); d.line([(hx - 10, hy - 40), (hx - 10, hy + 120)], fill=G, width=8)
        d.line([(hx - 10, hy + 120), (hx - 60, yterra - 10)], fill=G, width=8); d.line([(hx - 10, hy + 120), (hx + 40, yterra - 10)], fill=G, width=8)
        d.line([(hx - 10, hy - 10), (hx, hy - 30)], fill=G, width=8)
        cam = [(OX + 420, OY + 300), (sx, ty - 40), (sx, sy + 40)] + corda + [(hx - 10, hy + 120), (hx - 10, yterra)]
    else:
        hx0, hx1, hy0 = OX + 720, OX + 1120, OY + 1000   # casinha com a vara e o fio
        d.rectangle((hx0, hy0, hx1, yterra), outline=G, width=10)
        d.line([(hx0 - 40, hy0), ((hx0 + hx1) / 2, hy0 - 230), (hx1 + 40, hy0)], fill=G, width=10)
        d.rectangle((hx0 + 150, yterra - 200, hx0 + 250, yterra), outline=G, width=8)
        vx = (hx0 + hx1) / 2; vt = hy0 - 600
        d.line([(vx, hy0 - 230), (vx, vt)], fill=G, width=12); d.polygon([(vx - 22, vt + 30), (vx, vt - 30), (vx + 22, vt + 30)], fill=G)
        fio = [(vx, hy0 - 200), (hx1 + 60, hy0 + 20), (hx1 + 60, yterra), (hx1 + 60, yterra + 150)]
        d.line(fio, fill=(255, 200, 120, 255), width=9)
        cam = [(OX + 420, OY + 300), (vx, vt)] + fio
    def dyn(fr, t, w2s, fator, lt):
        dd = ImageDraw.Draw(fr, "RGBA")
        if modo in ("caminho", "sino"):   # raio de giz descendo da nuvem e o caminho acendendo
            q = min(1, lt / .9); n = max(2, int(2 + q * (len(cam) - 2)))
            seg = cam[:2] if modo == "caminho" else cam[:3]
            pts, _ = _caminho(seg[0][0], seg[0][1], seg[-1][0], seg[-1][1], 8, 7); m = max(2, int(len(pts) * min(1, lt / .45)))
            dd.line([w2s(*pp) for pp in pts[:m]], fill=(255, 235, 120, 255), width=max(3, int(16 * fator)), joint="curve")
            if lt > .5:
                qq = ((lt - .5) % 1.6) / 1.6; _corrente(fr, w2s, fator, cam[1:] if modo == "caminho" else cam[2:], qq,
                                                         (255, 235, 140) if modo != "sino" else (255, 120, 90))
        if modo == "ponta":
            x, y = w2s(*cam[1])
            _brilho(fr, int(x), int(y), int((220 + 60 * math.sin(lt * 9)) * fator), (255, 230, 120), 230)
            for i in range(8):
                a = i * math.pi / 4 + lt; L1, L2 = 70 * fator, (140 + 30 * math.sin(lt * 9)) * fator
                dd.line([(x + math.cos(a) * L1, y + math.sin(a) * L1), (x + math.cos(a) * L2, y + math.sin(a) * L2)], fill=(255, 235, 120, 255), width=max(2, int(9 * fator)))
        if modo == "fio":
            for j in range(3): _corrente(fr, w2s, fator, cam[1:], ((lt * .8 + j / 3) % 1.0))
            x, y = w2s(*cam[-1])
            _brilho(fr, int(x), int(y), int(260 * fator), (255, 220, 120), 200)
    return bg, dyn

# ---------------- paiol (porao com barris de polvora) ----------------
def _barril(d, x, y, w, h, c=(140, 88, 48)):
    d.rounded_rectangle((x, y, x + w, y + h), int(w * .18), fill=c + (255,), outline=PRETO + (255,), width=8)
    for k in (.18, .82): d.line([(x + 4, y + h * k), (x + w - 4, y + h * k)], fill=(70, 70, 78, 255), width=12)
    d.line([(x + w * .3, y + 10), (x + w * .3, y + h - 10)], fill=(110, 68, 38, 255), width=5)
    d.line([(x + w * .66, y + 10), (x + w * .66, y + h - 10)], fill=(110, 68, 38, 255), width=5)
    d.ellipse((x + w * .38, y + h * .42, x + w * .62, y + h * .58), fill=(30, 30, 30, 255))

def cen_paiol(p):
    im = Image.new("RGBA", (WW, WH), (60, 50, 50, 255)); d = ImageDraw.Draw(im, "RGBA"); r = random.Random(6)
    for y in range(0, 2200, 110):
        off = 0 if (y // 110) % 2 else 100
        for x in range(-off, WW, 200):
            c = r.randint(70, 98); d.rectangle((x + 4, y + 4, x + 196, y + 106), fill=(c + 10, c, c - 8, 255), outline=(40, 34, 34, 255), width=5)
    for ax in (-200, 620, 1440):   # arcos da abobada
        d.arc((ax - 100, 200, ax + 700, 1500), 180, 360, fill=PRETO + (255,), width=26)
        d.arc((ax - 100, 200, ax + 700, 1500), 180, 360, fill=(150, 130, 115, 255), width=14)
    d.rectangle((0, 2050, WW, WH), fill=(95, 80, 70, 255))
    for j in range(8): y = 2050 + (j / 8) ** 1.5 * (WH - 2050); d.line([(0, y), (WW, y)], fill=PRETO + (120,), width=5)
    for fila, (yb, w, h, n, dx) in enumerate(((1560, 150, 200, 11, 140), (1760, 175, 235, 10, 160), (2000, 210, 280, 8, 200))):
        for i in range(n):
            x = -60 + i * dx + (fila % 2) * 70
            for andar in range(3 - fila):
                _barril(d, x, yb - h - andar * (h - 12), w, h, (150 - fila * 6, 92, 50))
    for lx in (330, 1290):   # lampioes com brilho
        d.rectangle((lx - 40, 760, lx + 40, 880), fill=(255, 205, 110, 255), outline=PRETO + (255,), width=8)
        d.polygon([(lx - 55, 760), (lx, 700), (lx + 55, 760)], fill=(60, 60, 70, 255), outline=PRETO + (255,))
    for lx in (330, 1290): M.brilho(im, lx, 820, 380, (255, 190, 100), 150)
    return im, None

# ---------------- Brescia (cidade + bastiao com a torre) ----------------
def cen_brescia(p):
    ceu = p.get("ceu", "tempestade"); im = Image.new("RGBA", (WW, WH)); _ceu(im, ceu, seed=17); d = ImageDraw.Draw(im, "RGBA")
    d.polygon([(0, 1500), (300, 1250), (650, 1420), (1000, 1180), (1350, 1380), (WW, 1260), (WW, 2000), (0, 2000)], fill=(40, 50, 60, 255) if ceu != "dia" else (90, 120, 90, 255), outline=PRETO + (255,))
    # bastiao (muralha inclinada) no centro + torre
    d.polygon([(420, 2150), (520, 1700), (1100, 1700), (1200, 2150)], fill=(150, 125, 95, 255), outline=PRETO + (255,))
    d.line([(420, 2150), (520, 1700), (1100, 1700), (1200, 2150)], fill=PRETO + (255,), width=10)
    for y in range(1760, 2150, 70): d.line([(520 - (y - 1700) * .22, y), (1100 + (y - 1700) * .22, y)], fill=PRETO + (90,), width=4)
    for x in range(530, 1100, 90): d.rectangle((x, 1650, x + 55, 1700), fill=(150, 125, 95, 255), outline=PRETO + (255,), width=6)
    cores = [(205, 140, 80), (220, 170, 100), (190, 110, 70), (230, 190, 130)]
    _casas(d, 2400, 31, ceu, alt=(320, 620), cores=cores)
    d.rectangle((0, 2400, WW, WH), fill=(70, 62, 60, 255) if ceu != "dia" else (150, 135, 120, 255))
    for j in range(8): y = 2400 + (j / 8) ** 1.5 * (WH - 2400); d.line([(0, y), (WW, y)], fill=PRETO + (110,), width=5)
    raios = p.get("raios"); exp = p.get("explode")
    tor = Image.new("RGBA", (WW, WH)); dt = ImageDraw.Draw(tor, "RGBA"); _torre(dt, 700, 920, 1050, 1700, False, ceu, .55)
    if exp is None: im.alpha_composite(tor); tor = None
    else:
        base = tor.crop((0, 1380, WW, 1700)); im.alpha_composite(base, (0, 1380)); tor = tor.crop((0, 0, WW, 1380))
    def dyn(fr, t, w2s, fator, lt):
        if tor is not None:
            if lt < exp: _compor(fr, w2s, fator, tor, 0, 0)
        _raios_dyn(raios, fr, w2s, fator, lt)
    return im, (dyn if (raios or tor is not None) else None)

def _compor(fr, w2s, fator, img, ox, oy):
    """cola uma imagem do mundo (canto em ox, oy) no quadro, recortando so o que a camera ve."""
    x0, y0 = -w2s(0, 0)[0] / fator, -w2s(0, 0)[1] / fator; vw, vh = fr.width / fator, fr.height / fator
    a = max(ox, x0); b = max(oy, y0); c = min(ox + img.width, x0 + vw); d = min(oy + img.height, y0 + vh)
    if c <= a or d <= b: return
    pc = img.crop((int(a - ox), int(b - oy), int(math.ceil(c - ox)), int(math.ceil(d - oy))))
    sw, sh = max(1, int(round(pc.width * fator))), max(1, int(round(pc.height * fator)))
    fr.alpha_composite(pc.resize((sw, sh), Image.BILINEAR), (int(round((a - x0) * fator)), int(round((b - y0) * fator))))

# ---------------- fundo 3D + relampagos ----------------
def cen_placa_raio(p):
    nome, ang, hora = p["nome"], p.get("angulo", "frente"), p.get("hora", "noite")
    arq = os.path.join(FUNDOS, nome, f"{nome}_{ang}_{hora}.jpg")
    im = Image.open(arq).convert("RGBA")
    if im.size != (WW, WH): im = im.resize((WW, WH), Image.LANCZOS)
    raios = p.get("raios")
    return im, ((lambda fr, t, w2s, fator, lt=0: _raios_dyn(raios, fr, w2s, fator, lt)) if raios else None)

CENARIOS = {"telhado": cen_telhado, "torre": cen_torre, "sino": cen_sino, "diagrama": cen_diagrama, "paiol": cen_paiol,
            "brescia": cen_brescia, "placa_raio": cen_placa_raio}
PROPS = {}
