"""extras do video "O mineiro que explodia o gas de proposito" (o 'fireman'/'penitent' das minas de carvao, grisu).
Carregado por extras_placas_3d.py (EXTRAS_BASE). Todos os lugares sao fundos 3D do catalogo; aqui so entram objetos e
efeitos POR CIMA (o lugar continua sendo o fundo 3D).
CENARIOS (mundo 1620x2880):
  mina    {"nome": "mina", "angulo", "hora", "gas": h | [[t, h]], "gas_y": y do teto, "gas_x": [x0, x1],
           "vara": [x0, y0, x1, y1] (cabo -> vela), "vara_mov": [[t, dx, dy]], "fogo": {"t": [t0, t1], "x": [xa, xb], "y", "h",
           "some": t}, "puff": {"t", "x", "y", "tam"}, "bolhas": {"x": [x0, x1], "y", "taxa"}}
           -> fundo 3D + camada de grisu no teto (faixa esverdeada ondulando), vara com vela acesa, chama no teto
              (rio de fogo que corre de xa a xb entre t0 e t1), estouro pequeno (puff), bolhas de gas saindo do chao.
  quadro  {"nome": "sala_aula", "angulo": "close_mesa", "hora", "modo": rocha|sobe|teto|dia|noite, "t0", "rotulo"}
           -> lousinha de giz sobre a mesa: galeria em corte com o gas subindo, faixa no teto, mineiros indo e vindo, lua.
  jarro   {"nome": "laboratorio", "angulo": "close_mesa", "hora", "modo": vazio|chama, "chama": [[t, 0..1]], "rotulo"}
           -> redoma de vidro "GRISU" sobre a bancada (gas invisivel tremulando) e chaminha azul/laranja na boca.
PROPS: saco (saco de estopa encharcado pingando), vela (vela acesa na mao).
"""
import os, math, random
from PIL import Image, ImageDraw, ImageFilter

FUNDOS = os.environ.get("FUNDOS_DIR", "fundos")
WW, WH = 1620, 2880
PRETO = (22, 22, 26)
_C = {}

def _placa(nome, ang, hora):
    k = (nome, ang, hora)
    if k not in _C:
        im = Image.open(os.path.join(FUNDOS, nome, f"{nome}_{ang}_{hora}.jpg")).convert("RGBA")
        if im.size != (WW, WH): im = im.resize((WW, WH), Image.LANCZOS)
        _C[k] = im
    return _C[k].copy()

def _fonte(t):
    from PIL import ImageFont
    for p in ("/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(p): return ImageFont.truetype(p, max(8, int(t)))
    return ImageFont.load_default()

def _interp(lista, t, padrao=0.0):
    if lista is None: return padrao
    if isinstance(lista, (int, float)): return float(lista)
    if not lista: return padrao
    if t <= lista[0][0]: return lista[0][1]
    for (t0, v0), (t1, v1) in zip(lista, lista[1:]):
        if t0 <= t <= t1: return v0 + (v1 - v0) * (t - t0) / max(1e-6, t1 - t0)
    return lista[-1][1]

def _brilho(fr, x, y, r, cor, forca=160):
    if r < 4 or x + 2 * r < 0 or y + 2 * r < 0 or x - 2 * r > fr.width or y - 2 * r > fr.height: return
    try: M.brilho(fr, int(x), int(y), int(r), cor, int(forca))
    except ValueError: pass

def _ease(q): q = max(0.0, min(1.0, q)); return q * q * (3 - 2 * q)

# ---------------- gas (grisu) ----------------
def _gas(fr, w2s, f, x0, x1, ytop, h, lt, seed=3):
    if h <= 4: return
    lay = Image.new("RGBA", fr.size); d = ImageDraw.Draw(lay); r = random.Random(seed)
    pts = [w2s(x0 - 200, ytop - 400)]
    n = 28
    for i in range(n + 1):
        x = x0 - 200 + (x1 - x0 + 400) * i / n
        y = ytop + h * (.75 + .25 * math.sin(i * 1.7 + lt * 1.6) + .12 * math.sin(i * .6 - lt * 2.3))
        pts.append(w2s(x, y))
    pts.append(w2s(x1 + 200, ytop - 400))
    d.polygon(pts, fill=(175, 215, 120, 92))
    for j in range(16):                                              # fiapos ondulando
        x = x0 + r.random() * (x1 - x0) + math.sin(lt * .8 + j) * 60; y = ytop + r.random() * h * .8
        rr = (60 + r.random() * 120) * f; p = w2s(x, y)
        d.ellipse((p[0] - rr * 1.8, p[1] - rr * .5, p[0] + rr * 1.8, p[1] + rr * .5), fill=(210, 240, 160, 40))
    lay = lay.filter(ImageFilter.GaussianBlur(max(2, 14 * f)))
    fr.alpha_composite(lay)

def _bolhas(fr, w2s, f, x0, x1, ybase, ytop, lt, taxa=10, seed=5):
    d = ImageDraw.Draw(fr); r = random.Random(seed)
    for i in range(int(taxa)):
        ph = r.random(); per = r.uniform(1.4, 2.2); q = ((lt / per) + ph) % 1
        x = x0 + r.random() * (x1 - x0) + math.sin(lt * 3 + i) * 25; y = ybase - q * (ybase - ytop)
        rr = (14 + 18 * q) * f; p = w2s(x, y); a = int(150 * math.sin(q * math.pi))
        d.ellipse((p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr), outline=(200, 240, 150, a), width=max(2, int(5 * f)))

# ---------------- fogo no teto ----------------
def _teto_fogo(fr, w2s, f, xa, xfrente, ytop, h, lt, alpha=1.0, seed=9):
    if alpha <= .02 or abs(xfrente - xa) < 10: return
    lo, hi = min(xa, xfrente), max(xa, xfrente)
    lay = Image.new("RGBA", fr.size); d = ImageDraw.Draw(lay); r = random.Random(seed)
    camadas = [((150, 30, 15), 1.0, 200), ((235, 90, 20), .78, 230), ((255, 170, 40), .55, 240), ((255, 235, 140), .3, 250)]
    passo = 55
    for cor, k, a in camadas:
        pts = [w2s(lo - 40, ytop - 300)]
        x = lo - 40; i = 0
        while x <= hi + 40:
            nx = math.sin(x * .013 + lt * 7.0 + i) * .22 + math.sin(x * .031 - lt * 11) * .14
            fim = 1 - _ease((x - hi + 260) / 300) if x > hi - 260 and xfrente >= xa else 1
            fim = min(fim, 1 - _ease((lo + 260 - x) / 300)) if x < lo + 260 and xfrente < xa else fim
            y = ytop + h * k * (.8 + nx) * max(.15, fim) * alpha
            pts.append(w2s(x, y)); x += passo; i += 1
        pts.append(w2s(hi + 40, ytop - 300))
        d.polygon(pts, fill=cor + (int(a * min(1, alpha * 1.4)),))
    for j in range(int((hi - lo) / 90) + 1):                         # linguas de fogo descendo
        x = lo + r.random() * (hi - lo); q = (lt * 2.2 + r.random()) % 1
        y = ytop + h * (.7 + .5 * q) * alpha; p = w2s(x, y); rr = (40 + 50 * (1 - q)) * f
        d.ellipse((p[0] - rr * .6, p[1] - rr, p[0] + rr * .6, p[1] + rr), fill=(255, 140 + int(90 * (1 - q)), 40, int(200 * (1 - q) * alpha)))
    glow = lay.filter(ImageFilter.GaussianBlur(max(3, 26 * f)))
    fr.alpha_composite(glow); fr.alpha_composite(lay.filter(ImageFilter.GaussianBlur(max(1, 3 * f))))
    for j in range(5):
        x = lo + (hi - lo) * (j + .5) / 5; p = w2s(x, ytop + h * .4)
        _brilho(fr, p[0], p[1], 320 * f, (255, 170, 70), int(170 * alpha))

# ---------------- vara com vela ----------------
def _vela_chama(fr, w2s, f, x, y, lt, k=1.0):
    d = ImageDraw.Draw(fr); p = w2s(x, y)
    cw, ch = 26 * f, 70 * f                                          # vela
    d.rectangle((p[0] - cw / 2, p[1] - ch, p[0] + cw / 2, p[1]), fill=(245, 238, 215, 255), outline=PRETO + (255,), width=max(1, int(4 * f)))
    fl = (1 + .18 * math.sin(lt * 23) + .1 * math.sin(lt * 37)) * k
    top = (p[0] + 6 * f * math.sin(lt * 17), p[1] - ch - 95 * f * fl); base = p[1] - ch - 6 * f
    for cor, s in (((255, 140, 30), 1.0), ((255, 220, 90), .66), ((255, 255, 220), .35)):
        w_ = 28 * f * s * k
        d.polygon([(top[0], base - (base - top[1]) * s), (p[0] + w_, base - 18 * f * s), (p[0], base + 6 * f * s), (p[0] - w_, base - 18 * f * s)], fill=cor + (255,))
    _brilho(fr, p[0], base - 30 * f, 150 * f * k, (255, 200, 110), 170)

def _vara(fr, w2s, f, x0, y0, x1, y1, lt):
    d = ImageDraw.Draw(fr); a, b = w2s(x0, y0), w2s(x1, y1)
    d.line([a, b], fill=PRETO + (255,), width=max(3, int(22 * f)))
    d.line([a, b], fill=(120, 78, 40, 255), width=max(2, int(13 * f)))
    _vela_chama(fr, w2s, f, x1, y1, lt)

# ---------------- mineiro deitado de barriga (boneco do motor girado, desenhado no dyn) ----------------
def _deitado_geo(dt, lt):
    """posicao (mundo) do pe, comprimento do corpo H, direcao do corpo, mao e ponta da vara."""
    s = dt["s"]; H = 538 * s; dx = _interp(dt.get("mov"), lt, 0.0)
    ang = math.radians(dt.get("ang", -86)); ux, uy = math.sin(-ang), -math.cos(-ang)   # direcao pe -> cabeca
    px, py = dt["x"] + dx, dt["y"] - .12 * H
    mao = (px + ux * H * 1.02, py + uy * H * 1.02 + .05 * H)
    va = math.radians(_interp(dt.get("vara_ang"), lt, 35)); L = dt.get("vara_len", .9) * H
    ponta = (mao[0] + L * math.cos(va), mao[1] - L * math.sin(va))
    return px, py, H, (ux, uy), mao, ponta

def _deitado(fr, w2s, f, t, lt, dt):
    px, py, H, (ux, uy), mao, ponta = _deitado_geo(dt, lt)
    oo = dict(dt["ator"]); oo["escala"] = dt["s"]
    for chave in ("expr", "pose"):
        for t_, v_ in sorted(dt.get(chave + "_em", [])):
            if lt >= t_: oo[chave] = v_
    e = f * 1.5 * .5
    img, (ax, ay) = M.desenhar_boneco(oo, t, e)
    R = int(math.hypot(max(ax, img.width - ax), max(ay, img.height - ay))) + 4
    can = Image.new("RGBA", (2 * R, 2 * R)); can.alpha_composite(img, (int(R - ax), int(R - ay)))
    can = can.rotate(dt.get("ang", -86) + 2 * math.sin(lt * 6), resample=Image.BILINEAR, center=(R, R))
    sx, sy = w2s(px, py)
    sh = Image.new("RGBA", fr.size); ImageDraw.Draw(sh).ellipse(_bb(w2s, px - .05 * H, py + .02 * H, px + 1.05 * H, py + .16 * H), fill=(0, 0, 0, 90))
    fr.alpha_composite(sh.filter(ImageFilter.GaussianBlur(max(2, 10 * f))))
    if dt.get("vara", True): _vara(fr, w2s, f, mao[0], mao[1], ponta[0], ponta[1], lt)
    fr.alpha_composite(can, (int(sx - R), int(sy - R)))
    try:   # registra a cabeca para a legenda desviar (como os bonecos do motor)
        hc = w2s(px + ux * H * .82, py + uy * H * .82 - .05 * H); rr = 122 * e * dt["s"]
        M.CABECAS.append((hc[0] - rr * 1.5, hc[1] - rr * 1.5, hc[0] + rr * 1.5, hc[1] + rr * 1.5))
    except Exception: pass
    m = w2s(*mao); ImageDraw.Draw(fr).ellipse((m[0] - 16 * f * dt["s"], m[1] - 16 * f * dt["s"], m[0] + 16 * f * dt["s"], m[1] + 16 * f * dt["s"]), fill=(250, 250, 248, 255), outline=PRETO + (255,), width=max(2, int(6 * f)))

def _bb(w2s, x0, y0, x1, y1):
    a, b = w2s(x0, y0), w2s(x1, y1); return (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))

def cen_mina(p):
    im = _placa(p.get("nome", "mina"), p.get("angulo", "frente"), p.get("hora", "noite"))
    gas, vara, fogo, puff, bol, dt = p.get("gas"), p.get("vara"), p.get("fogo"), p.get("puff"), p.get("bolhas"), p.get("deitado")
    gy = p.get("gas_y", 380); gx = p.get("gas_x", [0, WW])
    if puff and puff.get("x") == "vara": puff = dict(puff, x=_deitado_geo(dt, puff["t"])[5][0])
    def dyn(fr, t, w2s, f, lt=0):
        if bol: _bolhas(fr, w2s, f, bol["x"][0], bol["x"][1], bol["y"], gy, lt, bol.get("taxa", 10))
        hg = _interp(gas, lt)
        if fogo:
            t0, t1 = fogo["t"]; q = _ease((lt - t0) / max(.05, t1 - t0))
            if fogo.get("some") is not None and lt > fogo["some"]: hg *= max(0, 1 - (lt - fogo["some"]) / .3)
            elif lt >= t0: hg *= (1 - q * .8)
        _gas(fr, w2s, f, gx[0], gx[1], gy, hg, lt)
        if vara:
            dx, dy = (_interp([[a, b] for a, b, _ in p["vara_mov"]], lt), _interp([[a, c] for a, _, c in p["vara_mov"]], lt)) if p.get("vara_mov") else (0, 0)
            _vara(fr, w2s, f, vara[0] + dx, vara[1] + dy, vara[2] + dx, vara[3] + dy, lt)
        if dt: _deitado(fr, w2s, f, t, lt, dt)
        if puff and lt >= puff["t"]:
            q = (lt - puff["t"]) / .7
            if q < 1:
                tam = puff.get("tam", 260)
                _teto_fogo(fr, w2s, f, puff["x"] - tam * (.3 + q), puff["x"] + tam * (.3 + q), puff["y"], tam * .7, lt, alpha=math.sin(min(1, q * 1.4) * math.pi) + .05)
        if fogo and lt >= fogo["t"][0]:
            t0, t1 = fogo["t"]; q = _ease((lt - t0) / max(.05, t1 - t0)); xa, xb = fogo["x"]
            al = 1.0 if fogo.get("some") is None else max(0, 1 - (lt - fogo["some"]) / .5)
            _teto_fogo(fr, w2s, f, xa, xa + (xb - xa) * q, fogo.get("y", gy), fogo.get("h", 420), lt, alpha=al)
    return im, dyn

# ---------------- lousinha (explicacao) ----------------
LX0, LX1, LY0, LY1 = 300, 1320, 1060, 2200
GIZ = (238, 240, 230)
GT = dict(x0=380, x1=1240, yt=1330, yb=2010)                       # galeria em corte (mundo)

def _lousa_base(p):
    im = _placa(p.get("nome", "sala_aula"), p.get("angulo", "close_mesa"), p.get("hora", "dia"))
    d = ImageDraw.Draw(im)
    d.polygon([(LX0 + 60, LY1), (LX0 - 30, LY1 + 60), (LX1 + 30, LY1 + 60), (LX1 - 60, LY1)], fill=(0, 0, 0, 90))
    d.rectangle((LX0 - 40, LY0 - 40, LX1 + 40, LY1 + 40), fill=(120, 72, 38, 255), outline=PRETO + (255,), width=10)
    d.rectangle((LX0, LY0, LX1, LY1), fill=(38, 70, 52, 255), outline=(80, 45, 22, 255), width=6)
    r = random.Random(5)
    for _ in range(60):
        x, y = r.uniform(LX0, LX1), r.uniform(LY0, LY1); rr = r.uniform(30, 90)
        d.ellipse((x - rr, y - rr * .4, x + rr, y + rr * .4), fill=(60, 95, 75, 60))
    return im

def _giz(d, pts, w=10, cor=GIZ, a=235):
    d.line(pts, fill=cor + (a,), width=max(2, int(w)), joint="curve")

def _galeria(d, w2s, f):
    x0, x1, yt, yb = GT["x0"], GT["x1"], GT["yt"], GT["yb"]
    for y in (yt - 150, yt - 90):                                    # camadas de rocha acima
        _giz(d, [w2s(x0 - 60, y), w2s(x1 + 60, y + 20)], 6 * f, a=120)
    _giz(d, [w2s(x0, yb), w2s(x0, yt), w2s(x1, yt), w2s(x1, yb)], 12 * f)
    _giz(d, [w2s(x0 - 60, yb), w2s(x1 + 60, yb)], 12 * f)
    for i in range(4):                                               # escoras
        x = x0 + 120 + i * (x1 - x0 - 240) / 3
        _giz(d, [w2s(x, yb), w2s(x, yt + 20)], 7 * f, a=150)

def _boneco_giz(d, w2s, f, x, yb, s=1.0, fase=0.0, vela=True):
    h = 300 * s; cab = w2s(x, yb - h); rr = 34 * s * f
    d.ellipse((cab[0] - rr, cab[1] - rr, cab[0] + rr, cab[1] + rr), outline=GIZ + (235,), width=max(2, int(8 * f)))
    _giz(d, [w2s(x, yb - h + 34 * s), w2s(x, yb - 110 * s)], 8 * f)
    sw = math.sin(fase) * 40 * s
    _giz(d, [w2s(x - sw, yb), w2s(x, yb - 110 * s), w2s(x + sw, yb)], 8 * f)
    _giz(d, [w2s(x - 60 * s, yb - 170 * s), w2s(x, yb - h + 80 * s), w2s(x + 70 * s, yb - 200 * s)], 8 * f)

def _texto(d, w2s, f, s, x, y, tam=110, cor=(255, 225, 110), a=255):
    ft = _fonte(tam * f); p_ = w2s(x, y); bb = d.textbbox((0, 0), s, font=ft)
    d.text((p_[0] - (bb[2] - bb[0]) / 2, p_[1] - (bb[3] - bb[1]) / 2), s, font=ft, fill=cor + (a,))

def _faixa(d, w2s, f, h, lt, a=170):
    x0, x1, yt = GT["x0"], GT["x1"], GT["yt"]
    if h < 4: return
    pts = [w2s(x0 + 8, yt + 8)]
    for i in range(21):
        x = x0 + 8 + (x1 - x0 - 16) * i / 20
        pts.append(w2s(x, yt + 8 + h * (.85 + .15 * math.sin(i * 1.3 + lt * 2))))
    pts.append(w2s(x1 - 8, yt + 8))
    d.polygon(pts, fill=(190, 235, 130, a))

def cen_quadro(p):
    im = _lousa_base(p); modo = p.get("modo", "sobe"); t0 = p.get("t0", 0.0); rot = p.get("rotulo")
    def dyn(fr, t, w2s, f, lt=0):
        d = ImageDraw.Draw(fr); e = lt - t0; r = random.Random(4)
        x0, x1, yt, yb = GT["x0"], GT["x1"], GT["yt"], GT["yb"]
        if modo == "rocha":                                          # veio de carvao soltando gas
            for j in range(5):
                y = 1240 + j * 170
                _giz(d, [w2s(LX0 + 40, y), w2s(LX1 - 40, y + 30 * math.sin(j))], 8 * f, a=150)
            d.polygon([w2s(LX0 + 40, 1750), w2s(LX1 - 40, 1780), w2s(LX1 - 40, 1930), w2s(LX0 + 40, 1900)], fill=(20, 20, 24, 255))
            for i in range(16):
                ph = r.random(); q = ((lt / 1.5) + ph) % 1; x = LX0 + 120 + r.random() * (LX1 - LX0 - 240)
                y = 1760 - q * 560; rr = (14 + 16 * q) * f; pp = w2s(x + math.sin(lt * 3 + i) * 20, y)
                d.ellipse((pp[0] - rr, pp[1] - rr, pp[0] + rr, pp[1] + rr), outline=(200, 240, 150, int(230 * math.sin(q * math.pi))), width=max(2, int(6 * f)))
            if rot and lt >= p.get("rotulo_t", 0):
                k = min(1, (lt - p.get("rotulo_t", 0)) / .25); _texto(d, w2s, f, rot, 810, 1140, 150 * (.6 + .4 * k))
            return
        _galeria(d, w2s, f)
        if modo == "sobe":
            k = min(1, max(0, e) / 1.6)
            for i in range(18):
                ph = r.random(); q = ((lt / 1.3) + ph) % 1; x = x0 + 60 + r.random() * (x1 - x0 - 120)
                y = yb - 30 - q * (yb - yt - 60 - 90 * k); rr = (14 + 14 * q) * f; pp = w2s(x + math.sin(lt * 3 + i) * 18, y)
                d.ellipse((pp[0] - rr, pp[1] - rr, pp[0] + rr, pp[1] + rr), outline=(200, 240, 150, int(230 * math.sin(q * math.pi))), width=max(2, int(6 * f)))
            _faixa(d, w2s, f, 120 * k, lt)
            for xx in (560, 1060):                                   # setas para cima
                a_ = w2s(xx, 1880 - 60 * math.sin(lt * 4)); b_ = w2s(xx, 1560 - 60 * math.sin(lt * 4))
                _giz(d, [a_, b_], 12 * f, cor=(255, 225, 110)); _giz(d, [w2s(xx - 50, 1620 - 60 * math.sin(lt * 4)), b_, w2s(xx + 50, 1620 - 60 * math.sin(lt * 4))], 12 * f, cor=(255, 225, 110))
            _boneco_giz(d, w2s, f, 810, yb - 6, .9)
        elif modo == "teto":
            k = min(1, max(0, e) / .8)
            _faixa(d, w2s, f, 120 + 70 * k, lt, a=200)
            _boneco_giz(d, w2s, f, 810, yb - 6, .9)
            if rot: _texto(d, w2s, f, rot, 810, yt + 95 + 35 * k, 120 * (.6 + .4 * k), cor=(30, 50, 30))
        elif modo == "dia":
            for i in range(3):
                xb = x0 + 200 + ((lt * 260 + i * 290) % (x1 - x0 - 400)); ida = int((lt * 260 + i * 290) // (x1 - x0 - 400)) % 2
                xx = xb if not ida else x1 - 200 - (xb - x0 - 200)
                _boneco_giz(d, w2s, f, xx, yb - 6, .85, lt * 9 + i)
            for j in range(4):                                       # redemoinhos de ar
                cx, cy = x0 + 180 + j * 220, yt + 160 + 40 * math.sin(j); pts = []
                for a in range(28):
                    ang = a / 27 * 5.5 + lt * 4 + j; rr = 18 + a * 2.6
                    pts.append(w2s(cx + rr * math.cos(ang), cy + rr * .6 * math.sin(ang)))
                _giz(d, pts, 7 * f, a=200)
            _faixa(d, w2s, f, 26 + 8 * math.sin(lt * 3), lt, a=110)
            sol = w2s(LX1 - 110, LY0 + 110); rr = 55 * f
            d.ellipse((sol[0] - rr, sol[1] - rr, sol[0] + rr, sol[1] + rr), outline=(255, 225, 110, 255), width=max(2, int(8 * f)))
            for a in range(8):
                ang = a * math.pi / 4; _giz(d, [w2s(LX1 - 110 + 80 * math.cos(ang), LY0 + 110 + 80 * math.sin(ang)), w2s(LX1 - 110 + 115 * math.cos(ang), LY0 + 110 + 115 * math.sin(ang))], 7 * f, cor=(255, 225, 110))
        elif modo == "noite":
            k = min(1, max(0, e) / 1.6)
            _faixa(d, w2s, f, 40 + 300 * _ease(k), lt, a=150 + int(60 * k))
            lua = w2s(LX1 - 110, LY0 + 110); rr = 60 * f
            d.ellipse((lua[0] - rr, lua[1] - rr, lua[0] + rr, lua[1] + rr), fill=(255, 240, 170, 255))
            d.ellipse((lua[0] - rr + 30 * f, lua[1] - rr - 10 * f, lua[0] + rr + 30 * f, lua[1] + rr - 10 * f), fill=(38, 70, 52, 255))
            for i in range(10):
                ph = r.random(); q = ((lt / 1.1) + ph) % 1; x = x0 + 60 + r.random() * (x1 - x0 - 120)
                y = yb - 30 - q * (yb - yt - 300 * k - 60); rr2 = (12 + 12 * q) * f; pp = w2s(x, y)
                d.ellipse((pp[0] - rr2, pp[1] - rr2, pp[0] + rr2, pp[1] + rr2), outline=(200, 240, 150, int(220 * math.sin(q * math.pi))), width=max(2, int(5 * f)))
    return im, dyn

# ---------------- redoma GRISU (laboratorio close_mesa) ----------------
def cen_jarro(p):
    im = _placa(p.get("nome", "laboratorio"), p.get("angulo", "close_mesa"), p.get("hora", "noite"))
    d = ImageDraw.Draw(im); cx, base = 810, 2240; w, h = 560, 880
    d.ellipse((cx - w / 2 - 60, base - 40, cx + w / 2 + 60, base + 40), fill=(0, 0, 0, 90))
    d.rectangle((cx - w / 2 - 50, base - 60, cx + w / 2 + 50, base), fill=(90, 60, 40, 255), outline=PRETO + (255,), width=8)
    vid = Image.new("RGBA", im.size); dv = ImageDraw.Draw(vid)
    corpo = [(cx - w / 2, base - 60), (cx - w / 2, base - h * .55)]
    for a in range(0, 181, 10):
        ang = math.radians(180 + a); corpo.append((cx + w / 2 * math.cos(ang), base - h * .55 + h * .45 * math.sin(ang)))
    corpo += [(cx + w / 2, base - h * .55), (cx + w / 2, base - 60)]
    dv.polygon(corpo, fill=(190, 225, 240, 70)); dv.line(corpo, fill=PRETO + (255,), width=9)
    dv.rectangle((cx - 50, base - h - 70, cx + 50, base - h + 6), fill=(150, 200, 220, 150), outline=PRETO + (255,), width=8)
    dv.line([(cx - w / 2 + 50, base - 120), (cx - w / 2 + 50, base - h * .55)], fill=(255, 255, 255, 170), width=16)
    im.alpha_composite(vid)
    ft = _fonte(96); s = p.get("rotulo", "GRISU"); bb = d.textbbox((0, 0), s, font=ft)
    lw, lh = bb[2] - bb[0] + 70, bb[3] - bb[1] + 50; ly = base - h * .38
    d.rectangle((cx - lw / 2, ly - lh / 2, cx + lw / 2, ly + lh / 2), fill=(240, 225, 185, 255), outline=PRETO + (255,), width=7)
    d.text((cx - (bb[2] - bb[0]) / 2, ly - lh / 2 + 18), s, font=ft, fill=(120, 30, 25, 255))
    chama = p.get("chama"); boca = (cx, base - h - 70)
    def dyn(fr, t, w2s, f, lt=0):
        lay = Image.new("RGBA", fr.size); dl = ImageDraw.Draw(lay)
        for j in range(7):                                           # gas tremulando dentro
            x = cx - w / 3 + (j % 4) * w / 4.5 + 30 * math.sin(lt * 1.5 + j); y = base - 200 - (j * 97 % 420) - 40 * math.sin(lt * 1.2 + j)
            pp = w2s(x, y); rr = 90 * f
            dl.ellipse((pp[0] - rr * 1.5, pp[1] - rr * .6, pp[0] + rr * 1.5, pp[1] + rr * .6), fill=(200, 240, 160, 46))
        fr.alpha_composite(lay.filter(ImageFilter.GaussianBlur(max(2, 16 * f))))
        k = _interp(chama, lt)
        if k > .02:
            dd = ImageDraw.Draw(fr); pp = w2s(*boca); fl = (1 + .15 * math.sin(lt * 21)) * k
            for cor, s_ in (((70, 120, 255), 1.0), ((255, 150, 40), .7), ((255, 235, 150), .38)):
                ww = 55 * f * s_ * k; hh = 230 * f * s_ * fl
                dd.ellipse((pp[0] - ww, pp[1] - hh, pp[0] + ww, pp[1] + 10 * f), fill=cor + (235,))
            _brilho(fr, pp[0], pp[1] - 80 * f, 260 * f * k, (255, 190, 110), 170)
    return im, dyn

# ---------------- props ----------------
def prop_saco(p):
    w = p.get("w", 340); h = int(w * .9); el = p.get("elev", 0); im = Image.new("RGBA", (w + 40, h + 120)); d = ImageDraw.Draw(im)
    pts = [(20, 40), (w * .5, 10), (w + 20, 50), (w + 5, h * .7), (w * .8, h + 10), (w * .45, h - 10), (w * .2, h + 15), (8, h * .65)]
    d.polygon(pts, fill=(118, 92, 58, 255))
    for i in range(9):
        x = 30 + i * w / 9; d.line([(x, 40 + 10 * math.sin(i)), (x + 10, h - 10)], fill=(90, 68, 40, 255), width=3)
    for j in range(7):
        y = 50 + j * h / 8; d.line([(20, y), (w + 10, y + 8)], fill=(95, 72, 44, 255), width=3)
    d.polygon([(w * .2, h * .15), (w * .55, h * .1), (w * .5, h * .45), (w * .25, h * .5)], fill=(85, 66, 42, 255))
    for x in (w * .25, w * .52, w * .8):                              # pingos
        d.ellipse((x - 9, h + 40, x + 9, h + 66), fill=(120, 190, 240, 255), outline=PRETO + (255,), width=3)
    im = M.contorno(im, 5)
    if el: im2 = Image.new("RGBA", (im.width, im.height + el)); im2.alpha_composite(im, (0, 0)); im = im2
    return im

def prop_vela(p):
    w = 60; im = Image.new("RGBA", (w * 3, 300)); d = ImageDraw.Draw(im); cx = w * 1.5
    d.rectangle((cx - 24, 150, cx + 24, 290), fill=(245, 238, 215, 255), outline=PRETO + (255,), width=5)
    d.polygon([(cx, 40), (cx + 26, 120), (cx, 148), (cx - 26, 120)], fill=(255, 150, 40, 255))
    d.polygon([(cx, 75), (cx + 13, 122), (cx, 140), (cx - 13, 122)], fill=(255, 240, 160, 255))
    el = p.get("elev", 0)
    if el: im2 = Image.new("RGBA", (im.width, im.height + el)); im2.alpha_composite(im, (0, 0)); im = im2
    return im

CENARIOS = {"mina": cen_mina, "quadro": cen_quadro, "jarro": cen_jarro}
PROPS = {"saco": prop_saco, "vela": prop_vela}
