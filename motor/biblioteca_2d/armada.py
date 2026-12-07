"""extras do video "O pirata que queimou o proprio navio" (brulotes ingleses contra a Armada em Calais, 1588).
Carregado por extras_placas_3d.py (EXTRAS_BASE). Os lugares sao fundos 3D do catalogo; aqui so entram objetos e efeitos por cima.
CENARIOS (mundo 1620x2880):
  frota  {"nome": "navio", "angulo": "direita", "hora", "navios": [{"x", "y", "esc", "tipo": esp|fogo|ing, "vx", "vy", "vesc",
          "t0", "gira"}], "meialua": {"cx", "y", "n", "larg", "esc", "dispersa": t0}, "pedras": t0, "corte_y"}
          -> fundo 3D + galeoes desenhados no horizonte (atras da amurada: tudo abaixo de corte_y some). tipo "fogo" = brulote
             em chamas; "meialua" = frota espanhola em meia-lua (dispersa em t0: cada navio foge para um lado);
             "pedras" = rochedos no horizonte e navios batendo (a partir de t0).
  mapa   {"nome": "tribunal", "angulo": "close_mesa", "hora", "modo": meialua|batalha|ancora|brulotes|bagunca|ataque|deriva,
          "t0", "rotulo"} -> pergaminho sobre a mesa: Inglaterra, Franca, CALAIS, a meia-lua de navios e o que acontece com ela.
  corda  {"nome": "navio", "angulo": "close_chao", "hora", "corte": t} -> cabo grosso da ancora e um machado que corta em t.
PROPS: canhao (canhao de bronze na carreta; "esc"), barril_piche ("esc").
"""
import os, math, random
from PIL import Image, ImageDraw, ImageFilter

FUNDOS = os.environ.get("FUNDOS_DIR", "fundos")
WW, WH = 1620, 2880
PRETO = (22, 22, 26)
_C = {}
try:
    LON = BIB["londres"]
except NameError:   # carregado como biblioteca_2d/armada.py: importa a irma londres.py
    import importlib.util as _ilu
    _sp = _ilu.spec_from_file_location("bib2d_londres_armada", os.path.join(os.path.dirname(os.path.abspath(__file__)), "londres.py"))
    LON = _ilu.module_from_spec(_sp); LON.M = M; _sp.loader.exec_module(LON)
_fogo = LON._fogo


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
        if os.path.exists(p): return ImageFont.truetype(p, int(t))
    return ImageFont.load_default()


def _brilho(fr, x, y, r, cor, forca=160):
    if r < 4 or x + 2 * r < 0 or y + 2 * r < 0 or x - 2 * r > fr.width or y - 2 * r > fr.height: return
    try: M.brilho(fr, x, y, r, cor, forca)
    except ValueError: pass


def _compor(fr, w2s, fator, img, ox, oy):
    x0, y0 = -w2s(0, 0)[0] / fator, -w2s(0, 0)[1] / fator; vw, vh = fr.width / fator, fr.height / fator
    a = max(ox, x0); b = max(oy, y0); c = min(ox + img.width, x0 + vw); d = min(oy + img.height, y0 + vh)
    if c <= a or d <= b: return
    pc = img.crop((int(a - ox), int(b - oy), int(math.ceil(c - ox)), int(math.ceil(d - oy))))
    sw, sh = max(1, int(round(pc.width * fator))), max(1, int(round(pc.height * fator)))
    fr.alpha_composite(pc.resize((sw, sh), Image.BILINEAR), (int(round((a - x0) * fator)), int(round((b - y0) * fator))))


# ---------------- galeao (sprite) ----------------
def _galeao_base(tipo):
    """galeao de lado, 900 px de largura, linha d'agua embaixo; tipo esp (casco vermelho/amarelo, cruz vermelha na vela),
    ing (casco verde/branco), fogo (velho, casco escuro, velas encardidas)."""
    W, H = 900, 1000; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    if tipo == "esp": casco, faixa, vela, cruz = (150, 52, 40), (235, 190, 60), (245, 236, 210), (200, 40, 40)
    elif tipo == "ing": casco, faixa, vela, cruz = (62, 92, 60), (238, 232, 215), (240, 236, 222), (200, 40, 40)
    else: casco, faixa, vela, cruz = (70, 52, 40), (110, 85, 60), (196, 182, 150), None
    yb = H - 10
    hull = [(40, yb - 170), (140, yb - 150), (760, yb - 150), (880, yb - 260), (860, yb - 140), (770, yb), (150, yb), (60, yb - 90)]
    d.polygon(hull, fill=casco + (255,), outline=PRETO + (255,))
    d.rectangle((40, yb - 330, 230, yb - 160), fill=casco + (255,), outline=PRETO + (255,), width=10)   # castelo de popa
    d.rectangle((680, yb - 270, 820, yb - 150), fill=casco + (255,), outline=PRETO + (255,), width=10)  # castelo de proa
    d.line([(60, yb - 95), (850, yb - 95)], fill=faixa + (255,), width=22)
    for k in range(6): d.rectangle((250 + k * 75, yb - 82, 280 + k * 75, yb - 58), fill=PRETO + (255,))  # portinholas
    d.line(hull + [hull[0]], fill=PRETO + (255,), width=12)
    for mx, mh, vw in ((330, 760, 300), (560, 840, 340), (150, 560, 190)):   # mastros e velas
        d.line([(mx, yb - 160), (mx, yb - 160 - mh)], fill=(80, 55, 35, 255), width=16)
        for j, (yy, hh) in enumerate(((yb - 160 - mh * .92, mh * .38), (yb - 160 - mh * .5, mh * .42))):
            w = vw * (.78 if j == 0 else 1.0)
            pts = [(mx - w / 2, yy), (mx + w / 2, yy), (mx + w / 2 + 18, yy + hh), (mx - w / 2 - 18, yy + hh)]
            d.polygon(pts, fill=vela + (255,), outline=PRETO + (255,)); d.line(pts + [pts[0]], fill=PRETO + (255,), width=9)
            if cruz and j == 1:
                cx, cy = mx, yy + hh / 2
                d.line([(cx - w * .28, cy - hh * .32), (cx + w * .28, cy + hh * .32)], fill=cruz + (255,), width=20)
                d.line([(cx - w * .28, cy + hh * .32), (cx + w * .28, cy - hh * .32)], fill=cruz + (255,), width=20)
        d.polygon([(mx, yb - 160 - mh), (mx + 70, yb - 160 - mh + 18), (mx, yb - 160 - mh + 36)], fill=(cruz or (120, 100, 80)) + (255,))
    d.line([(820, yb - 220), (900, yb - 330)], fill=(80, 55, 35, 255), width=12)   # gurupes
    return im


def _galeao(tipo, esc, escuro):
    k = (tipo, round(esc, 2), escuro)
    if k not in _C:
        b = _C.get(("base", tipo)) or _galeao_base(tipo); _C[("base", tipo)] = b
        im = b.resize((max(8, int(b.width * esc)), max(8, int(b.height * esc))), Image.LANCZOS)
        if escuro < 1:
            r, g, bl, a = im.split(); f = lambda v: int(v * escuro)
            im = Image.merge("RGBA", (r.point(f), g.point(f), bl.point(lambda v: int(min(255, v * escuro * 1.15))), a))
        _C[k] = im
    return _C[k]


def _navio(fr, w2s, fator, t, lt, nv, escuro, corte_y, i):
    tl = max(0.0, lt - nv.get("t0", 0)); esc = max(.05, nv["esc"] + nv.get("vesc", 0) * tl)
    x = nv["x"] + nv.get("vx", 0) * tl; y = nv["y"] + nv.get("vy", 0) * tl
    im = _galeao(nv.get("tipo", "esp"), esc, escuro)
    if nv.get("esp"): im = im.transpose(Image.FLIP_LEFT_RIGHT)
    ang = math.sin(t * 1.7 + i) * 2.2 + nv.get("gira", 0) * min(1.0, tl)
    if abs(ang) > .3: im = im.rotate(ang, resample=Image.BICUBIC, expand=True)
    ox, oy = x - im.width / 2, y - im.height + 10 * esc + math.sin(t * 2.1 + i * 1.3) * 6 * esc
    if corte_y and oy + im.height > corte_y:
        h = int(corte_y - oy)
        if h <= 2: return
        im = im.crop((0, 0, im.width, h))
    _compor(fr, w2s, fator, im, ox, oy)
    if nv.get("tipo") == "fogo":
        _fogo(fr, w2s, fator, tl + 1, t, x - 60 * esc, min(y - 170 * esc, (corte_y or 9e9) - 10), 520 * esc, 600 * esc, 7 + i, 1.0, cresce=.3, glow=False)
        b = w2s(x, y - 420 * esc); _brilho(fr, int(b[0]), int(b[1]), int(520 * esc * fator), (255, 140, 50), 170)


def cen_frota(p):
    nome, ang, hora = p.get("nome", "navio"), p.get("angulo", "direita"), p.get("hora", "dia")
    im = _placa(nome, ang, hora)
    escuro = {"noite": .55, "tempestade": .6}.get(hora, 1.0) * p.get("escuro", 1.0)
    corte_y = p.get("corte_y", 1612)
    navios = list(p.get("navios", []))
    ml = p.get("meialua")
    if ml:   # meia-lua: n galeoes num arco (pontas mais perto do horizonte, centro mais alto/longe)
        n = ml.get("n", 11); rnd = random.Random(3)
        for k in range(n):
            q = k / (n - 1) - .5; dist = 1 - abs(q) * .6
            nv = {"x": ml["cx"] + q * ml["larg"], "y": ml["y"] - 8 * (1 - abs(q) * 2), "esc": ml["esc"] * (.75 + .35 * abs(q) * 2) * (.9 + .2 * rnd.random()),
                  "tipo": "esp", "esp": q > 0}
            if ml.get("dispersa") is not None:
                s = 1 if q >= 0 else -1
                nv.update({"t0": ml["dispersa"] + rnd.random() * .25, "vx": s * (120 + 260 * abs(q)) + (rnd.random() - .5) * 120, "vesc": (rnd.random() - .3) * .12, "gira": s * (4 + rnd.random() * 6)})
            navios.append(nv)
    pedras = p.get("pedras")
    rochas = None
    if pedras is not None:
        rochas = Image.new("RGBA", (WW, 700)); dr = ImageDraw.Draw(rochas); rnd = random.Random(9)
        for k in range(7):
            x = 80 + k * 240 + rnd.random() * 60; h = 220 + rnd.random() * 380; w = 150 + rnd.random() * 140
            pts = [(x - w, 700), (x - w * .35, 700 - h * .7), (x - w * .1, 700 - h), (x + w * .3, 700 - h * .8), (x + w, 700)]
            dr.polygon(pts, fill=(48, 46, 52, 255)); dr.line(pts, fill=PRETO + (255,), width=10)
    navios.sort(key=lambda n_: n_["esc"])
    def dyn(fr, t, w2s, fator, lt=0):
        if rochas is not None: _compor(fr, w2s, fator, rochas, 0, corte_y - 690)
        for i, nv in enumerate(navios): _navio(fr, w2s, fator, t, lt, nv, escuro, corte_y, i)
        if pedras is not None and lt >= pedras:   # batida: espuma e lascas na base dos rochedos
            d = ImageDraw.Draw(fr, "RGBA"); rnd = random.Random(int(t * 7))
            for k in range(26):
                x = rnd.random() * WW; y = corte_y - rnd.random() * 220; s = w2s(x, y); r = (8 + rnd.random() * 22) * fator
                d.ellipse((s[0] - r, s[1] - r, s[0] + r, s[1] + r), fill=(235, 240, 245, 200))
    return im, dyn


# ---------------- mapa (pergaminho sobre a mesa) ----------------
OX, OY, PW, PH = 140, 560, 1340, 1560
TINTA = (70, 45, 30, 255)


def _icone(tipo, esc=.17):
    k = ("ic", tipo, esc)
    if k not in _C: _C[k] = _galeao(tipo, esc, 1.0).copy()
    return _C[k]


def cen_mapa(p):
    nome, ang, hora = p.get("nome", "tribunal"), p.get("angulo", "close_mesa"), p.get("hora", "noite")
    bg = _placa(nome, ang, hora).filter(ImageFilter.GaussianBlur(7))
    d = ImageDraw.Draw(bg, "RGBA")
    d.rounded_rectangle((OX + 24, OY + 34, OX + PW + 24, OY + PH + 34), 30, fill=(0, 0, 0, 100))
    d.rounded_rectangle((OX, OY, OX + PW, OY + PH), 30, fill=(236, 216, 168, 255), outline=PRETO + (255,), width=10)
    for yy in (OY, OY + PH): d.rounded_rectangle((OX - 30, yy - 40, OX + PW + 30, yy + 40), 40, fill=(200, 168, 110, 255), outline=PRETO + (255,), width=9)
    for k in range(9):   # ondinhas do mar
        y = OY + 180 + k * 150
        for j in range(4):
            x = OX + 120 + j * 300 + (k % 2) * 140
            d.arc((x, y, x + 90, y + 40), 200, 340, fill=(120, 140, 160, 160), width=6)
    ing = [(OX, OY + 120), (OX + 300, OY + 90), (OX + 520, OY + 210), (OX + 640, OY + 420), (OX + 720, OY + 600), (OX + 600, OY + 720), (OX + 300, OY + 760), (OX, OY + 800)]
    fra = [(OX + PW, OY + 900), (OX + 980, OY + 1060), (OX + 820, OY + 1190), (OX + 560, OY + 1270), (OX + 300, OY + 1330), (OX, OY + 1360), (OX, OY + PH), (OX + PW, OY + PH)]
    irl = [(OX, OY + 300), (OX + 60, OY + 280), (OX + 90, OY + 420), (OX + 40, OY + 520), (OX, OY + 540)]
    for poly, cor in ((ing, (150, 170, 100, 255)), (fra, (170, 160, 100, 255))):
        d.polygon(poly, fill=cor); d.line(poly, fill=TINTA, width=10)
    modo = p.get("modo", "meialua"); t0 = p.get("t0", .1)
    if modo == "deriva":
        d.polygon(irl, fill=(150, 170, 100, 255)); d.line(irl, fill=TINTA, width=10)
    fnt = _fonte(70); fnt2 = _fonte(54)
    d.text((OX + 320, OY + 430), "INGLATERRA", font=fnt2, fill=TINTA, anchor="mm")
    cal = (OX + 900, OY + 1080)
    d.ellipse((cal[0] - 16, cal[1] - 16, cal[0] + 16, cal[1] + 16), fill=TINTA)
    d.text((cal[0] + 30, cal[1] + 60), "CALAIS", font=fnt2, fill=TINTA, anchor="lm")
    # meia-lua: centro em (cx, cy), abertura para a esquerda
    cx, cy, R = OX + 820, OY + 860, 330
    n = 15; rnd = random.Random(5); pos = []
    for k in range(n):
        a = math.radians(-70 + 140 * k / (n - 1)); pos.append((cx + R * math.cos(a) * .55, cy + R * math.sin(a), rnd.random() * 6.28))
    rot = p.get("rotulo")
    def dyn(fr, t, w2s, fator, lt=0):
        dd = ImageDraw.Draw(fr, "RGBA"); tl = lt - t0
        ic = _icone("esp")
        for k, (x, y, ph) in enumerate(pos):
            dx = dy = 0.0; gira = 0
            if modo in ("bagunca", "ataque", "deriva"):
                rr = random.Random(k * 7 + 1); ang_ = rr.random() * 6.28; vel = 140 + rr.random() * 220
                kk = 1.0 if modo != "bagunca" else min(1.0, max(0.0, tl) / 1.1)
                dx = math.cos(ang_) * vel * kk; dy = math.sin(ang_) * vel * kk * .8; gira = (rr.random() - .5) * 60 * kk
            if modo == "deriva":
                kk = min(1.0, max(0.0, tl) / 1.3); tx = OX + 140 + (k % 5) * 50; ty = OY + 250 + (k * 37) % 340
                dx = dx * (1 - kk) + (tx - x) * kk; dy = dy * (1 - kk) + (ty - y) * kk; gira += 40 * kk
            if modo == "ancora" and tl > 0:
                dy += 0
            bob = math.sin(t * 2.2 + ph) * 6
            im = ic.rotate(gira + math.sin(t * 1.8 + ph) * 4, resample=Image.BICUBIC, expand=True)
            _compor(fr, w2s, fator, im, x + dx - im.width / 2, y + dy + bob - im.height + 20)
            if modo == "deriva" and tl > 1.0 + (k % 5) * .06:   # bateu na costa
                s = w2s(x + dx, y + dy); r = 34 * fator
                dd.line([(s[0] - r, s[1] - r), (s[0] + r, s[1] + r)], fill=(190, 40, 30, 255), width=int(10 * fator))
                dd.line([(s[0] - r, s[1] + r), (s[0] + r, s[1] - r)], fill=(190, 40, 30, 255), width=int(10 * fator))
            if modo == "ancora" and tl > k * .04:   # ancorinha embaixo de cada navio
                s = w2s(x, y + 40); r = 16 * fator
                dd.line([(s[0], s[1] - r), (s[0], s[1] + r)], fill=TINTA, width=int(6 * fator)); dd.arc((s[0] - r, s[1], s[0] + r, s[1] + 2 * r), 0, 180, fill=TINTA, width=int(6 * fator))
        if modo in ("batalha", "ataque"):   # navios ingleses atirando: fumacinhas
            ii = _icone("ing", .14)
            for j in range(4 if modo == "batalha" else 7):
                rr = random.Random(j + 40)
                if modo == "batalha": x = OX + 230 + j * 40 + math.sin(t * 2 + j) * 60; y = OY + 640 + j * 120
                else: x = OX + 400 + rr.random() * 800; y = OY + 500 + rr.random() * 700
                _compor(fr, w2s, fator, ii, x - ii.width / 2, y - ii.height + 18)
                q = ((t * 1.6 + j * .37) % 1); s = w2s(x + 120 + q * 200, y - 40); r = (20 + 40 * q) * fator
                dd.ellipse((s[0] - r, s[1] - r, s[0] + r, s[1] + r), fill=(250, 250, 250, int(220 * (1 - q))), outline=(90, 90, 90, int(200 * (1 - q))), width=max(1, int(4 * fator)))
        if modo == "brulotes":
            for j in range(8):
                kk = min(1.0, max(0.0, tl) / 1.8); y = OY + 560 + j * 80
                x = OX + 120 + kk * (cx - R * .45 - OX - 180) + (j % 2) * 70
                ib = _icone("fogo", .15); _compor(fr, w2s, fator, ib, x - ib.width / 2, y - ib.height + 18)
                _fogo(fr, w2s, fator, lt + 1, t, x, y - 40, 120, 170, 20 + j, 1.0, cresce=.2, glow=False)
                if j % 2 == 0: b = w2s(x, y - 60); _brilho(fr, int(b[0]), int(b[1]), int(110 * fator), (255, 140, 50), 120)
        if modo == "deriva":   # chuva e vento de giz
            for j in range(40):
                rr = random.Random(j); x = OX + rr.random() * PW; y = OY + ((rr.random() * PH + t * 900) % PH)
                a = w2s(x, y); b = w2s(x - 40, y + 90); dd.line([a, b], fill=(80, 90, 110, 170), width=max(1, int(5 * fator)))
        if rot and lt >= p.get("rotulo_t", .3):
            s = w2s(cx - R * .7, OY + 230); dd.text(s, rot, font=_fonte(80 * fator), fill=(190, 40, 30, 255), anchor="mm")
    return bg, dyn


# ---------------- corda da ancora e machado ----------------
def cen_corda(p):
    im = _placa(p.get("nome", "navio"), p.get("angulo", "close_chao"), p.get("hora", "noite"))
    tc = p.get("corte", .6); A, B = (1500, 1250), (200, 2500); C = (.5 * (A[0] + B[0]), .5 * (A[1] + B[1]))
    def corda(d, w2s, f, p0, p1, w):
        a, b = w2s(*p0), w2s(*p1)
        d.line([a, b], fill=PRETO + (255,), width=int((w + 16) * f)); d.line([a, b], fill=(186, 150, 96, 255), width=int(w * f))
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1]); n = int(L / 70)
        for k in range(n):   # trancado
            q = (k + .5) / n; x = p0[0] + (p1[0] - p0[0]) * q; y = p0[1] + (p1[1] - p0[1]) * q; s = w2s(x, y)
            d.line([(s[0] - 40 * f, s[1] - 30 * f), (s[0] + 40 * f, s[1] + 30 * f)], fill=(130, 100, 60, 255), width=int(10 * f))
    def dyn(fr, t, w2s, f, lt=0):
        d = ImageDraw.Draw(fr, "RGBA")
        if lt < tc: corda(d, w2s, f, A, B, 170)
        else:
            k = min(1.0, (lt - tc) / .5)
            corda(d, w2s, f, A, (C[0] + 60 - 500 * k, C[1] - 60 - 700 * k), 170)    # ponta de cima chicoteia
            corda(d, w2s, f, (C[0] - 60 + 200 * k, C[1] + 60 + 900 * k), B, 170)
        # machado: sobe e desce ate bater na corda em tc
        q = min(1.0, max(0.0, lt / max(.1, tc))); ang = math.radians(-120 + 115 * q ** 2) if lt < tc else math.radians(-5 + 8 * math.sin(lt * 30) * max(0, 1 - (lt - tc) * 3))
        px, py = C[0] + 520, C[1] + 330; L = 760
        hx, hy = px + L * math.cos(ang + math.pi), py + L * math.sin(ang + math.pi)
        d.line([w2s(px, py), w2s(hx, hy)], fill=PRETO + (255,), width=int(58 * f)); d.line([w2s(px, py), w2s(hx, hy)], fill=(140, 92, 50, 255), width=int(40 * f))
        nx, ny = -math.sin(ang + math.pi), math.cos(ang + math.pi)
        lam = [(hx + nx * 30, hy + ny * 30), (hx - nx * 230 + (hx - px) / L * 60, hy - ny * 230 + (hy - py) / L * 60), (hx - nx * 230 - (hx - px) / L * 140, hy - ny * 230 - (hy - py) / L * 140), (hx + nx * 30 - (hx - px) / L * 90, hy + ny * 30 - (hy - py) / L * 90)]
        d.polygon([w2s(*q_) for q_ in lam], fill=(170, 175, 185, 255), outline=PRETO + (255,)); d.line([w2s(*q_) for q_ in lam + [lam[0]]], fill=PRETO + (255,), width=int(12 * f))
        if tc <= lt < tc + .35:   # lascas
            rr = random.Random(3)
            for j in range(14):
                a_ = rr.random() * 6.28; v = (lt - tc) * (600 + rr.random() * 900); s = w2s(C[0] + math.cos(a_) * v, C[1] + math.sin(a_) * v)
                d.ellipse((s[0] - 10 * f, s[1] - 10 * f, s[0] + 10 * f, s[1] + 10 * f), fill=(200, 160, 100, 255))
    return im, dyn


# ---------------- props ----------------
def prop_canhao(p):
    e = p.get("esc", 1.0); W, H = int(760 * e), int(420 * e); im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    ow = max(3, int(9 * e))
    d.polygon([(40 * e, 300 * e), (700 * e, 160 * e), (720 * e, 230 * e), (60 * e, 370 * e)], fill=(170, 120, 50, 255), outline=PRETO + (255,))
    d.line([(40 * e, 300 * e), (700 * e, 160 * e), (720 * e, 230 * e), (60 * e, 370 * e), (40 * e, 300 * e)], fill=PRETO + (255,), width=ow)
    d.ellipse((690 * e, 150 * e, 740 * e, 240 * e), fill=(30, 30, 30, 255), outline=PRETO + (255,), width=ow)
    d.rectangle((120 * e, 320 * e, 520 * e, 380 * e), fill=(120, 80, 45, 255), outline=PRETO + (255,), width=ow)
    for x in (170, 450):
        d.ellipse(((x - 50) * e, 320 * e, (x + 50) * e, 418 * e), fill=(95, 62, 36, 255), outline=PRETO + (255,), width=ow)
    return im


def prop_barril_piche(p):
    e = p.get("esc", 1.0); W, H = int(300 * e), int(380 * e); im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); ow = max(3, int(8 * e))
    d.rounded_rectangle((20 * e, 40 * e, 280 * e, 370 * e), int(60 * e), fill=(120, 78, 42, 255), outline=PRETO + (255,), width=ow)
    for y in (110, 300): d.line([(24 * e, y * e), (276 * e, y * e)], fill=(60, 60, 66, 255), width=int(16 * e))
    d.ellipse((30 * e, 10 * e, 270 * e, 80 * e), fill=(20, 18, 18, 255), outline=PRETO + (255,), width=ow)   # piche
    d.polygon([(150 * e, 60 * e), (170 * e, 160 * e), (140 * e, 150 * e)], fill=(20, 18, 18, 255))
    return im


CENARIOS = {"frota": cen_frota, "mapa": cen_mapa, "corda": cen_corda}
PROPS = {"canhao": prop_canhao, "barril_piche": prop_barril_piche}
