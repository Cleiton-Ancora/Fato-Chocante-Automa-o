"""extras do video "O inventor que esquentou ferro com ar frio" (conversor de Bessemer, 1856). Carregado por
extras_placas_3d.py (EXTRAS_BASE). Todos os lugares sao fundos 3D do catalogo; aqui so entram objetos e efeitos por cima.
CENARIOS (mundo 1620x2880):
  fx      {"nome", "angulo", "hora", "conv": {"x", "y", "h", "esp"}, "taxa": [[t, faiscas/s], ...], "chama": [[t, 0..1], ...],
           "erupcao": t0, "bolhas": [[t, v]], "jatos": [{"x", "y", "taxa", "t0", "vel"}], "forno": {"x", "y", "h"}, "barra": [x0, y0, x1, y1]}
           -> fundo 3D + conversor (cilindro de chapa rebitada com cano de ar e volante), faiscas balisticas, chama branca,
              erupcao (ferro em brasa voando + clarões). "jatos" = faiscas saindo de qualquer ponto (chamine, janela).
  lousa   {"nome": "sala_aula", "angulo": "close_mesa", "hora", "modo": corte|esfria|carbono|queima|calor|vento, "t0"}
           -> lousinha de giz em pe sobre a mesa do close, desenho animado do porque.
  casca   {"nome": "fabrica", "angulo": "close_mesa", "hora", "modo": vento|casca, "t0"} -> pedacos de ferro no caminho do vento
           (riscos de ar) e a casca brilhante de aco.
  trilho  {"nome": "estacao_trem", "angulo": "close_chao", "hora", "racha": [t0, t1]} -> trilho de ferro gasto rachando.
PROPS: forno (forno de pudlagem de tijolo com a porta em brasa), barra (barra de ferro comprida).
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
        if os.path.exists(p): return ImageFont.truetype(p, int(t))
    return ImageFont.load_default()

def _interp(lista, t, padrao=0.0):
    if not lista: return padrao
    if isinstance(lista, (int, float)): return float(lista)
    if t <= lista[0][0]: return lista[0][1]
    for (t0, v0), (t1, v1) in zip(lista, lista[1:]):
        if t0 <= t <= t1: return v0 + (v1 - v0) * (t - t0) / max(1e-6, t1 - t0)
    return lista[-1][1]

def _brilho(fr, x, y, r, cor, forca=160):
    if r < 4 or x + 2 * r < 0 or y + 2 * r < 0 or x - 2 * r > fr.width or y - 2 * r > fr.height: return
    try: M.brilho(fr, x, y, r, cor, forca)
    except ValueError: pass

# ---------------- conversor ----------------
def _conversor(h, esp=False):
    """imagem RGBA do conversor (altura h px do mundo); retorna (img, (boca_x, boca_y) relativo ao centro-base)."""
    w = int(h * .56); W_, H_ = int(w * 1.9), int(h * 1.08)
    im = Image.new("RGBA", (W_, H_)); d = ImageDraw.Draw(im)
    cx = W_ // 2 + (int(w * .2) if not esp else -int(w * .2)); base = H_ - 4
    pl = int(h * .12)                                               # pedestal de tijolo
    d.rectangle((cx - w * .62, base - pl, cx + w * .62, base), fill=(150, 62, 45, 255))
    for j in range(3):
        y = base - pl + j * pl / 3
        d.line([(cx - w * .62, y), (cx + w * .62, y)], fill=(95, 38, 30, 255), width=5)
        for i in range(7):
            x = cx - w * .62 + (i + (j % 2) * .5) * w * 1.24 / 6.5
            d.line([(x, y), (x, y + pl / 3)], fill=(95, 38, 30, 255), width=4)
    y0, y1 = base - pl, base - h * .78                             # corpo cilindrico
    d.rectangle((cx - w / 2, y1, cx + w / 2, y0), fill=(70, 72, 82, 255))
    for k in range(14):                                             # volume (sombra/brilho)
        q = k / 13; c = int(70 + 55 * math.sin(q * math.pi) ** 2 - 25 * q)
        d.rectangle((cx - w / 2 + q * w, y1, cx - w / 2 + (q + 1 / 13) * w, y0), fill=(c, c + 2, c + 12, 255))
    for yy in (y1 + 30, (y1 + y0) / 2, y0 - 30):                    # cintas rebitadas
        d.rectangle((cx - w / 2 - 8, yy - 16, cx + w / 2 + 8, yy + 16), fill=(48, 48, 56, 255))
        for i in range(9): x = cx - w / 2 + (i + .5) * w / 9; d.ellipse((x - 6, yy - 6, x + 6, yy + 6), fill=(140, 140, 150, 255))
    top = y1 - h * .2                                               # cone e boca
    d.polygon([(cx - w / 2, y1), (cx + w / 2, y1), (cx + w * .22, top), (cx - w * .22, top)], fill=(62, 64, 74, 255))
    d.polygon([(cx - w * .1, y1), (cx + w * .18, y1), (cx + w * .08, top), (cx - w * .02, top)], fill=(105, 106, 118, 255))
    d.ellipse((cx - w * .24, top - 22, cx + w * .24, top + 22), fill=(40, 40, 46, 255))
    d.ellipse((cx - w * .19, top - 14, cx + w * .19, top + 14), fill=(255, 170, 60, 255))
    sx = -1 if not esp else 1                                       # cano de ar + volante
    py = y0 - h * .1; ax = cx + sx * w / 2
    d.rectangle((min(ax, ax + sx * w * .75), py - 22, max(ax, ax + sx * w * .75), py + 22), fill=(60, 60, 66, 255))
    d.rectangle((min(ax + sx * w * .7, ax + sx * w * .78), py - 22, max(ax + sx * w * .7, ax + sx * w * .78), base - pl), fill=(60, 60, 66, 255))
    vx, vy, vr = ax + sx * w * .32, py - 60, 46
    d.line([(vx, vy), (vx, py)], fill=(40, 40, 44, 255), width=12)
    d.ellipse((vx - vr, vy - vr, vx + vr, vy + vr), outline=(200, 40, 40, 255), width=12)
    for a in range(0, 360, 60): d.line([(vx, vy), (vx + vr * math.cos(math.radians(a)), vy + vr * math.sin(math.radians(a)))], fill=(200, 40, 40, 255), width=7)
    im = M.contorno(im, 6)
    return im, (cx - W_ // 2, top - H_)

def _faiscas(fr, w2s, fator, mx, my, taxa, lt, seed, vel=1.0, larg=60, tmax=1.4):
    if taxa <= 0: return
    d = ImageDraw.Draw(fr, "RGBA"); n = int(taxa * tmax) + 1
    for i in range(n):
        r = random.Random(seed * 1000 + i); ph = r.random()
        per = max(.15, tmax * r.uniform(.6, 1.0)); a = ((lt / per) + ph) % 1.0 * per
        if i > taxa * tmax: continue
        vx = r.uniform(-1, 1) * 520 * vel; vy = -r.uniform(700, 1500) * vel
        x = mx + r.uniform(-larg, larg) + vx * a; y = my + vy * a + 1300 * a * a
        x2 = x - vx * .03; y2 = y - (vy + 2600 * a) * .03
        p, q = w2s(x, y), w2s(x2, y2); k = 1 - a / per
        cor = (255, 250, 200) if r.random() < .5 else (255, 200, 80)
        d.line([p, q], fill=cor + (int(255 * k),), width=max(2, int(6 * fator)))

def _bolhas_brasa(fr, w2s, fator, mx, my, lt, t0, seed=7):
    """erupcao: bolas de ferro em brasa (grandes) jogadas pro alto, com clarões."""
    if t0 is None or lt < t0: return
    d = ImageDraw.Draw(fr, "RGBA"); e = lt - t0
    for i in range(26):
        r = random.Random(seed + i); tb = r.uniform(0, 2.4) + (i // 13) * .1; a = e - tb
        if a < 0 or a > 1.6: continue
        vx = r.uniform(-1, 1) * 650; vy = -r.uniform(1200, 2300)
        x = mx + vx * a; y = my + vy * a + 1500 * a * a; rr = r.uniform(14, 34) * fator
        p = w2s(x, y); k = max(0, 1 - a / 1.6)
        _brilho(fr, int(p[0]), int(p[1]), int(rr * 3), (255, 140, 40), int(120 * k))
        d.ellipse((p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr), fill=(255, 190, 70, int(255 * k)), outline=(150, 40, 10, int(255 * k)), width=max(2, int(4 * fator)))
    for j, tt in enumerate((0, .55, 1.05, 1.5, 2.0, 2.45)):          # clarões das explosoes
        q = (e - tt) / .35
        if 0 <= q < 1:
            p = w2s(mx, my - 80); _brilho(fr, int(p[0]), int(p[1]), int((380 + 300 * q) * fator), (255, 230, 170), int(230 * (1 - q)))

def _chama(fr, w2s, fator, mx, my, nivel, lt, h):
    if nivel <= .02: return
    p = w2s(mx, my); H = h * 1.15 * nivel * fator; Wd = h * .2 * fator * (.6 + .4 * nivel)
    _brilho(fr, int(p[0]), int(p[1] - H * .4), int(max(H, Wd) * .9), (255, 225, 160), int(200 * min(1, nivel * 1.3)))
    d = ImageDraw.Draw(fr, "RGBA")
    for camada, cor, kw, kh in ((0, (255, 150, 60, 200), 1.0, 1.0), (1, (255, 235, 150, 235), .7, .86), (2, (255, 255, 245, 250), .42, .7)):
        esq, dir_ = [], []
        for j in range(11):
            q = j / 10; wq = Wd * kw * .5 * (1 - q) ** .6 * (1 + .25 * math.sin(q * 7 + lt * 17 + camada))
            cx = p[0] + math.sin(lt * 9 + q * 5 + camada) * Wd * .25 * q
            y = p[1] - H * kh * q * (.9 + .1 * math.sin(lt * 23 + camada))
            esq.append((cx - wq, y)); dir_.append((cx + wq, y))
        d.polygon(esq + dir_[::-1], fill=cor)

def cen_fx(p):
    im = _placa(p["nome"], p.get("angulo", "frente"), p.get("hora", "dia"))
    cv = p.get("conv"); boca = None; hconv = 0
    if p.get("forno"):
        f = p["forno"]; fi = prop_forno({"h": f.get("h", 760)}); im.alpha_composite(fi, (int(f["x"] - fi.width / 2), int(f["y"] - fi.height)))
    if p.get("barra"):
        bi = ImageDraw.Draw(im); x0, y0, x1, y1 = p["barra"]
        bi.line([(x0, y0), (x1, y1)], fill=PRETO + (255,), width=26); bi.line([(x0, y0), (x1, y1)], fill=(95, 95, 105, 255), width=14)
        bi.line([(x1, y1), (x1 + (x1 - x0) * .08, y1 + (y1 - y0) * .08)], fill=(255, 150, 50, 255), width=14)
    if cv:
        hconv = cv.get("h", 880); ci, (bx, by) = _conversor(hconv, cv.get("esp", False))
        ox, oy = int(cv["x"] - ci.width / 2), int(cv["y"] - ci.height)
        sh = Image.new("RGBA", (ci.width, 80)); ImageDraw.Draw(sh).ellipse((40, 10, ci.width - 40, 70), fill=(0, 0, 0, 110))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)), (ox, int(cv["y"] - 50)))
        im.alpha_composite(ci, (ox, oy)); boca = (cv["x"] + bx, cv["y"] + by)
    taxa, chama, er, jatos = p.get("taxa"), p.get("chama"), p.get("erupcao"), p.get("jatos") or []
    def dyn(fr, t, w2s, fator, lt=0):
        if boca:
            b = w2s(*boca); niv = _interp(chama, lt)
            _brilho(fr, int(b[0]), int(b[1]), int(hconv * .35 * fator), (255, 160, 60), int(110 + 90 * niv))
            _chama(fr, w2s, fator, boca[0], boca[1], niv, lt, hconv)
            _faiscas(fr, w2s, fator, boca[0], boca[1], _interp(taxa, lt), lt, 3, 1.0 + .5 * niv, hconv * .08)
            _bolhas_brasa(fr, w2s, fator, boca[0], boca[1], lt, er)
        for j, jt in enumerate(jatos):
            if lt >= jt.get("t0", 0):
                b = w2s(jt["x"], jt["y"]); _brilho(fr, int(b[0]), int(b[1]), int(160 * fator), (255, 150, 50), 150)
                _faiscas(fr, w2s, fator, jt["x"], jt["y"], jt.get("taxa", 60), lt - jt.get("t0", 0), 11 + j, jt.get("vel", 1.0), jt.get("larg", 50))
    return im, (dyn if (boca or jatos) else None)

# ---------------- lousinha de giz (explicacao) ----------------
LX0, LX1, LY0, LY1 = 300, 1320, 1060, 2200
GIZ = (238, 240, 230)

def _lousa_base(p):
    im = _placa(p.get("nome", "sala_aula"), p.get("angulo", "close_mesa"), p.get("hora", "dia"))
    d = ImageDraw.Draw(im)
    d.polygon([(LX0 + 60, LY1), (LX0 - 30, LY1 + 60), (LX1 + 30, LY1 + 60), (LX1 - 60, LY1)], fill=(0, 0, 0, 90))
    d.rectangle((LX0 - 40, LY0 - 40, LX1 + 40, LY1 + 40), fill=(120, 72, 38, 255), outline=PRETO + (255,), width=10)
    d.rectangle((LX0, LY0, LX1, LY1), fill=(38, 70, 52, 255), outline=(80, 45, 22, 255), width=6)
    r = random.Random(5)
    for _ in range(60):                                             # manchas de giz apagado
        x, y = r.uniform(LX0, LX1), r.uniform(LY0, LY1); rr = r.uniform(30, 90)
        d.ellipse((x - rr, y - rr * .4, x + rr, y + rr * .4), fill=(60, 95, 75, 60))
    return im

def _giz(d, pts, w=10, fechar=False, cor=GIZ, a=235):
    if fechar: pts = list(pts) + [pts[0]]
    d.line(pts, fill=cor + (a,), width=w, joint="curve")

CV = dict(cx=810, y0=1350, y1=2060, w=420)                         # conversor em corte (mundo)

def _desenha_corte(d, w2s, f, nivel=.62, cor_banho=(255, 140, 40)):
    cx, y0, y1, w = CV["cx"], CV["y0"], CV["y1"], CV["w"]
    P = lambda x, y: w2s(x, y)
    corpo = [P(cx - w * .22, y0 - 120), P(cx - w / 2, y0), P(cx - w / 2, y1), P(cx + w / 2, y1), P(cx + w / 2, y0), P(cx + w * .22, y0 - 120)]
    yb = y1 - (y1 - y0) * nivel
    d.polygon([P(cx - w / 2 + 10, yb), P(cx + w / 2 - 10, yb), P(cx + w / 2 - 10, y1 - 8), P(cx - w / 2 + 10, y1 - 8)], fill=cor_banho + (230,))
    _giz(d, corpo, max(3, int(12 * f)))
    _giz(d, [P(cx - w / 2 - 260, y1 - 40), P(cx - w / 2, y1 - 40)], max(3, int(12 * f)))
    _giz(d, [P(cx - w / 2 - 260, y1 - 90), P(cx - w / 2, y1 - 90)], max(3, int(12 * f)))
    return yb

def _bolhas(d, w2s, f, lt, yb, n=14, vel=1.0, seed=2):
    cx, y1, w = CV["cx"], CV["y1"], CV["w"]; r = random.Random(seed); out = []
    for i in range(n):
        ph = r.random(); per = r.uniform(.9, 1.4) / vel; q = ((lt / per) + ph) % 1
        x = cx - w / 2 + 40 + r.random() * (w - 80) + math.sin(lt * 4 + i) * 12; y = y1 - 30 - q * (y1 - 30 - yb)
        rr = (10 + 14 * q) * f; p = w2s(x, y)
        d.ellipse((p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr), outline=GIZ + (240,), width=max(2, int(5 * f)))
        out.append((x, y, q))
    return out

def _carbonos(r_seed=4, n=9):
    r = random.Random(r_seed); cx, y0, y1, w = CV["cx"], CV["y0"], CV["y1"], CV["w"]
    return [(cx - w / 2 + 60 + r.random() * (w - 120), y1 - 60 - r.random() * (y1 - y0) * .5) for _ in range(n)]

def _termometro(d, w2s, f, x, nivel):
    P = lambda a, b: w2s(a, b); y0, y1 = 1250, 1990
    _giz(d, [P(x - 30, y0), P(x + 30, y0), P(x + 30, y1), P(x - 30, y1)], max(3, int(10 * f)), True)
    b = w2s(x, y1 + 50); rr = 60 * f
    d.ellipse((b[0] - rr, b[1] - rr, b[0] + rr, b[1] + rr), fill=(230, 50, 40, 255), outline=GIZ + (235,), width=max(2, int(8 * f)))
    yt = y1 - (y1 - y0) * max(0, min(1, nivel))
    d.rectangle((P(x - 14, yt)[0], P(x - 14, yt)[1], P(x + 14, y1 + 20)[0], P(x + 14, y1 + 20)[1]), fill=(230, 50, 40, 255))

def cen_lousa(p):
    im = _lousa_base(p); modo = p.get("modo", "corte"); t0 = p.get("t0", 0)
    fnt = _fonte(110)
    def dyn(fr, t, w2s, f, lt=0):
        d = ImageDraw.Draw(fr, "RGBA"); e = max(0, lt - t0)
        def texto(s, x, y, tam=110):
            ft = _fonte(tam * f); p_ = w2s(x, y); bb = d.textbbox((0, 0), s, font=ft)
            d.text((p_[0] - (bb[2] - bb[0]) / 2, p_[1]), s, font=ft, fill=GIZ + (240,))
        if modo == "corte":
            k = min(1, e / .5); yb = _desenha_corte(d, w2s, f)
            _bolhas(d, w2s, f, lt, yb, n=int(14 * k) + 1)
            for i in range(3):                                      # setas do ar entrando
                q = (lt * 1.6 + i / 3) % 1; x = CV["cx"] - CV["w"] / 2 - 260 + q * 250
                a_, b_ = w2s(x, CV["y1"] - 65), w2s(x + 50, CV["y1"] - 65)
                d.line([a_, b_], fill=(140, 200, 255, 240), width=max(3, int(12 * f)))
            texto("AR", CV["cx"] - CV["w"] / 2 - 150, CV["y1"] - 220, 90)
        elif modo == "esfria":
            k = min(1, e / 1.1); c0, c1 = (255, 140, 40), (110, 110, 118)
            cor_ = tuple(int(a + (b - a) * k) for a, b in zip(c0, c1))
            cx, cy = 700, 1700; pts = []
            for i in range(24):
                a = i / 24 * 2 * math.pi; rr = (260 + 40 * math.sin(a * 3)) * (1 - .12 * k)
                pts.append(w2s(cx + rr * math.cos(a), cy + rr * .62 * math.sin(a)))
            d.polygon(pts, fill=cor_ + (240,)); _giz(d, pts, max(3, int(10 * f)), True)
            if k > .6:
                for i in range(4): a_ = w2s(cx - 150 + i * 90, cy - 80); b_ = w2s(cx - 110 + i * 90, cy + 60); d.line([a_, b_], fill=(60, 60, 66, 255), width=max(2, int(7 * f)))
            _termometro(d, w2s, f, 1130, .85 - .7 * k)
            if k < .95:
                for i in range(3):
                    q = (lt * 1.2 + i / 3) % 1; x = cx - 140 + i * 140; y = cy - 260 - q * 260
                    d.line([w2s(x, y), w2s(x + 20, y - 50)], fill=GIZ + (int(200 * (1 - q)),), width=max(2, int(8 * f)))
        elif modo in ("carbono", "queima", "calor", "vento"):
            quente = {"carbono": .55, "queima": .65, "calor": .8, "vento": .8}[modo]
            if modo in ("calor", "vento"): quente = min(1, .6 + .4 * min(1, e / 1.4))
            c = (255, int(110 + 110 * quente), int(30 + 150 * max(0, quente - .6)))
            yb = _desenha_corte(d, w2s, f, cor_banho=c)
            cs = _carbonos(); some = (lambda i: e > .25 + i * .12) if modo in ("queima", "calor", "vento") else (lambda i: False)
            if modo != "carbono":
                _bolhas(d, w2s, f, lt, yb, n=22 if modo == "vento" else 14, vel=2.0 if modo == "vento" else 1.0)
            ft = _fonte(56 * f)
            for i, (x, y) in enumerate(cs):
                p_ = w2s(x, y); rr = 34 * f
                if some(i):
                    q = min(1, (e - .25 - i * .12) / .35)
                    if q < 1:
                        _brilho(fr, int(p_[0]), int(p_[1]), int(90 * f), (255, 230, 120), int(220 * (1 - q)))
                        for k_ in range(8):
                            a = k_ / 8 * 2 * math.pi; L = (40 + 80 * q) * f
                            d.line([p_, (p_[0] + math.cos(a) * L, p_[1] + math.sin(a) * L)], fill=(255, 240, 150, int(255 * (1 - q))), width=max(2, int(6 * f)))
                    continue
                pulse = 1 + .12 * math.sin(lt * 6 + i)
                d.ellipse((p_[0] - rr * pulse, p_[1] - rr * pulse, p_[0] + rr * pulse, p_[1] + rr * pulse), fill=(35, 35, 40, 255), outline=GIZ + (230,), width=max(2, int(4 * f)))
                bb = d.textbbox((0, 0), "C", font=ft); d.text((p_[0] - (bb[2] - bb[0]) / 2, p_[1] - (bb[3] - bb[1]) * .8), "C", font=ft, fill=GIZ + (240,))
            if modo == "carbono": texto("CARBONO", 810, 1140, 100)
            if modo in ("calor", "vento"):
                _termometro(d, w2s, f, 1180, quente)
                for i in range(4):
                    q = (lt * 1.4 + i / 4) % 1; x = CV["cx"] - 150 + i * 100
                    pts = [w2s(x + math.sin(q * 6 + j) * 18, CV["y0"] - 160 - q * 180 - j * 30) for j in range(5)]
                    d.line(pts, fill=(255, 200, 120, int(230 * (1 - q))), width=max(2, int(7 * f)))
    return im, dyn

# ---------------- pedacos de ferro no vento -> casca de aco ----------------
def cen_casca(p):
    im = _placa(p.get("nome", "fabrica"), p.get("angulo", "close_mesa"), p.get("hora", "dia"))
    modo, t0 = p.get("modo", "vento"), p.get("t0", 0)
    pecas = [(520, 2190, 270, 170), (840, 2220, 320, 200), (1150, 2180, 250, 160)]
    def dyn(fr, t, w2s, f, lt=0):
        d = ImageDraw.Draw(fr, "RGBA"); e = max(0, lt - t0)
        for i in range(9):                                          # riscos de vento
            q = (lt * 1.3 + i / 9) % 1; y = 1940 + (i % 5) * 60; x = 120 + q * 1400
            a_, b_ = w2s(x, y), w2s(x + 220, y - 6); d.line([a_, b_], fill=(210, 235, 255, int(200 * math.sin(q * math.pi))), width=max(3, int(9 * f)))
        k = min(1, e / .9) if modo == "casca" else 0
        for j, (x, y, w, h) in enumerate(pecas):
            r = random.Random(j); pts = []
            for i in range(10):
                a = i / 10 * 2 * math.pi; rr = 1 + .18 * math.sin(a * 3 + j)
                pts.append(w2s(x + w / 2 * rr * math.cos(a), y - h / 2 + h / 2 * rr * math.sin(a)))
            base_c = (125, 70, 55)
            d.polygon(pts, fill=base_c + (255,), outline=PRETO + (255,))
            d.line(pts + [pts[0]], fill=PRETO + (255,), width=max(3, int(9 * f)))
            if k > 0:
                cor_ = (int(125 + 110 * k), int(70 + 160 * k), int(55 + 190 * k))
                d.line(pts + [pts[0]], fill=cor_ + (255,), width=max(3, int(26 * f * k)))
                c = w2s(x - w * .2, y - h * .7); _brilho(fr, int(c[0]), int(c[1]), int(110 * f), (230, 240, 255), int(200 * k))
                if j == 1:
                    s = w2s(x - w * .15, y - h * .8); L = 70 * f * (1 + .3 * math.sin(lt * 9))
                    d.line([(s[0] - L, s[1]), (s[0] + L, s[1])], fill=(255, 255, 255, 230), width=max(2, int(6 * f)))
                    d.line([(s[0], s[1] - L), (s[0], s[1] + L)], fill=(255, 255, 255, 230), width=max(2, int(6 * f)))
    return im, dyn

# ---------------- trilho rachando ----------------
def cen_trilho(p):
    im = _placa(p.get("nome", "estacao_trem"), p.get("angulo", "close_chao"), p.get("hora", "dia"))
    d = ImageDraw.Draw(im)
    for yy in (1960, 2260, 2620):                                    # dormentes
        d.polygon([(150, yy), (1470, yy), (1560, yy + 140), (60, yy + 140)], fill=(92, 62, 40, 255), outline=PRETO + (255,))
    trilho = [(640, 1700), (980, 1700), (1260, 2880), (360, 2880)]
    d.polygon(trilho, fill=(95, 92, 98, 255), outline=PRETO + (255,))
    d.polygon([(700, 1700), (920, 1700), (1060, 2880), (560, 2880)], fill=(165, 160, 168, 255))
    for i in range(40):                                              # ferrugem e desgaste
        r = random.Random(i); y = r.uniform(1750, 2850); x = 810 + (r.random() - .5) * (300 + (y - 1700) * .5)
        d.ellipse((x - 18, y - 8, x + 18, y + 8), fill=(140, 80, 50, 160))
    rc = p.get("racha", [0.3, 1.2])
    def dyn(fr, t, w2s, f, lt=0):
        q = max(0, min(1, (lt - rc[0]) / max(.1, rc[1] - rc[0])))
        if q <= 0: return
        dd = ImageDraw.Draw(fr, "RGBA"); r = random.Random(9); pts = [(810, 2280)]
        for i in range(12):
            x, y = pts[-1]; pts.append((x + r.uniform(-90, 90), y - 140 if i % 2 else y + 150))
        n = max(2, int(len(pts) * q)); sp = [w2s(*pt) for pt in pts[:n]]
        dd.line(sp, fill=PRETO + (255,), width=max(4, int(26 * f)))
        if q < .5:
            c = w2s(810, 2280); _brilho(fr, int(c[0]), int(c[1]), int(140 * f), (255, 240, 200), int(200 * (1 - 2 * q)))
    return im, dyn

# ---------------- props ----------------
def prop_forno(p):
    h = p.get("h", 760); w = int(h * 1.05); im = Image.new("RGBA", (w + 20, h + 20)); d = ImageDraw.Draw(im)
    d.rectangle((10, 60, w + 10, h + 10), fill=(160, 70, 48, 255))
    for j in range(16):
        y = 60 + j * (h - 50) / 16
        d.line([(10, y), (w + 10, y)], fill=(100, 42, 30, 255), width=4)
        for i in range(9): x = 10 + (i + (j % 2) * .5) * w / 8.5; d.line([(x, y), (x, y + (h - 50) / 16)], fill=(100, 42, 30, 255), width=3)
    d.rectangle((0, 40, w + 20, 80), fill=(70, 70, 78, 255))
    dx0, dx1, dy0, dy1 = w * .3, w * .72, h * .42, h * .82
    d.rectangle((dx0, dy0, dx1, dy1), fill=(255, 150, 40, 255))
    d.rectangle((dx0 + 20, dy0 + 20, dx1 - 20, dy1 - 20), fill=(255, 225, 120, 255))
    d.rectangle((w * .55, -400, w * .8, 60), fill=(130, 55, 40, 255))
    im2 = Image.new("RGBA", (w + 20, h + 440)); im2.alpha_composite(im, (0, 420))
    d2 = ImageDraw.Draw(im2); d2.rectangle((w * .55, 0, w * .8, 470), fill=(130, 55, 40, 255))
    return M.contorno(im2, 6)

def prop_barra(p):
    L = p.get("comp", 700); ang = math.radians(p.get("ang", 20)); w = int(abs(L * math.cos(ang))) + 40; h = int(abs(L * math.sin(ang))) + 40
    im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im)
    d.line([(20, h - 20), (w - 20, 20)], fill=(95, 95, 105, 255), width=16)
    d.line([(w - 80, 20 + 60 * math.tan(ang)), (w - 20, 20)], fill=(255, 150, 50, 255), width=16)
    return M.contorno(im, 5)

CENARIOS = {"fx": cen_fx, "lousa": cen_lousa, "casca": cen_casca, "trilho": cen_trilho}
PROPS = {"forno": prop_forno, "barra": prop_barra}
