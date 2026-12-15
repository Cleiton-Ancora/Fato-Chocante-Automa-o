"""extras do video "O cara que beijou a caixa de pizza" (humor, Modelo Virada V4). Carregado por extras_placas_3d.py (EXTRAS_BASE).
Todos os lugares sao fundos 3D do catalogo (cidade_noite, escritorio, taverna_cozinha, sala_aula); aqui so entram objetos e efeitos
POR CIMA (o lugar continua sendo o fundo 3D). Tudo desenhado por codigo (Pillow), mundo 1620x2880.
CENARIOS:
  mesa   {"nome", "angulo": "close_mesa", "hora", "modo": fechada|beijo|pizza|abre|vazia|foge, "t0", "t1", "cx", "by", "W"}
         -> caixa de pizza sobre a superficie do close: fechada (logo PIZZA), beijo (marca de batom + coracoes em t0),
            pizza (aberta, pizza inteira de calabresa com azeitona e vapor), abre (tampa abrindo de t0 a t1, brilho de dentro),
            vazia (1 azeitona, 3 migalhas, manchas e uma mosca voando), foge (a mosca pega a azeitona em t0 e sai voando).
  fx     {"nome", "angulo", "hora", "janela": [x, y, w, h], "luz", "notas", "vapor", "escurece": [[t, a]], "explode": t,
          "mosca": {"t0", "de", "para", "dur", "tam0", "tam1"}, "relogio": [x, y, r], "gira": voltas/s,
          "racha": {"t0", "rect": [x, y, w, h]}, "caixa_mov": {"de", "para", "em", "dur", "w"}, "coracoes": {"x", "y", "t0"}}
         -> fundo 3D + efeitos: janela acesa com notas musicais e vapor, vidro explodindo para fora (estilhacos), mosca com a
            azeitona, ponteiros do relogio da parede girando, vidro rachando, caixa de pizza indo junto com quem corre, coracoes.
  lousa  {"modo": comeu|dobra|firme|cheia, "t0", "rotulo"}  -> lousinha de giz sobre a mesa da sala_aula (close_mesa):
            pizza vista de cima sumindo fatia por fatia, tampa dobrando para dentro (corte), caixa firme com a dobra por dentro x
            caixa afundando, caixa fechada "PARECE CHEIA".
PROPS: caixa (caixa de pizza fechada; w, elev), bolo, cafe, salgadinho, sofa (w), calendario (w), queijo (w).
"""
import os, math, random
from PIL import Image, ImageDraw, ImageFilter

WW, WH = 1620, 2880
PRETO = (22, 22, 26)
try:
    G = BIB["grisu"]
except NameError:   # carregado como biblioteca_2d/caixa_vazia.py: importa a irma grisu.py
    import importlib.util as _ilu
    _sp = _ilu.spec_from_file_location("bib2d_grisu_caixa", os.path.join(os.path.dirname(os.path.abspath(__file__)), "grisu.py"))
    G = _ilu.module_from_spec(_sp); G.M = M; _sp.loader.exec_module(G)
_placa, _brilho, _interp, _ease, _fonte = G._placa, G._brilho, G._interp, G._ease, G._fonte

PAPELAO, PAPELAO2, PAPELAO_IN = (214, 168, 110), (176, 128, 78), (236, 208, 160)
VERM, VERDE = (205, 40, 35), (40, 140, 60)


def _pt(w2s, x, y): return tuple(w2s(x, y))


def _poly(d, w2s, pts, fill, lw=0, f=1.0, cor=PRETO):
    sp = [_pt(w2s, x, y) for x, y in pts]
    d.polygon(sp, fill=fill)
    if lw: d.line(sp + [sp[0]], fill=cor + (255,), width=max(2, int(lw * f)), joint="curve")


def _elipse(d, w2s, x, y, rx, ry, fill, lw=0, f=1.0, cor=PRETO):
    a, b = w2s(x - rx, y - ry), w2s(x + rx, y + ry)
    d.ellipse((min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])), fill=fill,
              outline=(cor + (255,)) if lw else None, width=max(1, int(lw * f)) if lw else 1)


def _texto_persp(fr, w2s, f, s, cx, cy, larg, squash, cor):
    """texto achatado (tampa vista de cima) centrado em (cx, cy) do mundo, largura larg do mundo."""
    ft = _fonte(200); tmp = Image.new("RGBA", (10, 10)); bb = ImageDraw.Draw(tmp).textbbox((0, 0), s, font=ft)
    im = Image.new("RGBA", (bb[2] - bb[0] + 40, bb[3] - bb[1] + 40)); dd = ImageDraw.Draw(im)
    for ox, oy in ((-6, 0), (6, 0), (0, -6), (0, 6)): dd.text((20 - bb[0] + ox, 20 - bb[1] + oy), s, font=ft, fill=(255, 245, 225, 255))
    dd.text((20 - bb[0], 20 - bb[1]), s, font=ft, fill=cor + (255,))
    w = max(2, int(larg * f)); h = max(2, int(im.height * w / im.width * squash))
    im = im.resize((w, h), Image.LANCZOS); px, py = w2s(cx, cy)
    fr.alpha_composite(im, (int(px - w / 2), int(py - h / 2)))


def _coracao(d, w2s, f, x, y, s, a=255, cor=(235, 50, 80)):
    r = s * .32
    _elipse(d, w2s, x - r * .95, y - r * .4, r, r, cor + (a,))
    _elipse(d, w2s, x + r * .95, y - r * .4, r, r, cor + (a,))
    _poly(d, w2s, [(x - s * .6, y - r * .1), (x + s * .6, y - r * .1), (x, y + s * .55)], cor + (a,))


def _mosca(fr, w2s, f, x, y, tam, lt, azeitona=False, ang=0.0):
    d = ImageDraw.Draw(fr, "RGBA"); ab = .55 + .45 * abs(math.sin(lt * 70))
    for sx in (-1, 1):   # asas batendo
        _elipse(d, w2s, x + sx * tam * .55, y - tam * .35 * ab, tam * .55, tam * .32 * ab + 2, (200, 230, 255, 150), 3, f, (90, 110, 140))
    _elipse(d, w2s, x, y, tam * .42, tam * .55, (35, 38, 45, 255), 4, f)
    _elipse(d, w2s, x, y - tam * .55, tam * .3, tam * .26, (35, 38, 45, 255), 4, f)
    for sx in (-1, 1): _elipse(d, w2s, x + sx * tam * .17, y - tam * .6, tam * .13, tam * .13, (200, 30, 30, 255))
    for sx in (-1, 1):
        for k in range(3):
            a, b = w2s(x + sx * tam * .3, y - tam * .1 + k * tam * .2), w2s(x + sx * tam * .62, y + tam * .1 + k * tam * .25)
            d.line([a, b], fill=PRETO + (255,), width=max(2, int(4 * f)))
    if azeitona:
        a, b = w2s(x, y + tam * .5), w2s(x, y + tam * 1.0); d.line([a, b], fill=PRETO + (255,), width=max(2, int(4 * f)))
        _azeitona(d, w2s, f, x, y + tam * 1.35, tam * .5)


def _azeitona(d, w2s, f, x, y, r):
    _elipse(d, w2s, x, y, r, r * .82, (40, 45, 38, 255), 5, f)
    _elipse(d, w2s, x - r * .25, y - r * .25, r * .25, r * .18, (120, 130, 110, 200))
    _elipse(d, w2s, x + r * .05, y + r * .05, r * .28, r * .24, (150, 40, 40, 255))


def _geo(cx, by, W):
    Hf, D = W * .085, W * .46
    return dict(FL=(cx - W / 2, by), FR=(cx + W / 2, by), TFL=(cx - W / 2, by - Hf), TFR=(cx + W / 2, by - Hf),
                TBL=(cx - W * .41, by - Hf - D), TBR=(cx + W * .41, by - Hf - D), Hf=Hf, D=D, mid=(cx, by - Hf - D / 2))


def _tampa(fr, d, w2s, f, g, q, W, logo=True, beijo=0.0):
    """tampa articulada na borda de tras; q 0 = fechada, 1 = em pe (um pouco inclinada para tras)."""
    th = q * math.radians(102); c, s = math.cos(th), math.sin(th); up = W * .5
    TBL, TBR, TFL, TFR = g["TBL"], g["TBR"], g["TFL"], g["TFR"]
    L = (TBL[0] + (TFL[0] - TBL[0]) * c, TBL[1] + (TFL[1] - TBL[1]) * c - up * s)
    R = (TBR[0] + (TFR[0] - TBR[0]) * c, TBR[1] + (TFR[1] - TBR[1]) * c - up * s)
    fora = q < .42
    _poly(d, w2s, [TBL, TBR, R, L], (PAPELAO if fora else PAPELAO_IN) + (255,), 9, f)
    if fora and logo:
        cx, cy = (TBL[0] + TBR[0] + L[0] + R[0]) / 4, (TBL[1] + TBR[1] + L[1] + R[1]) / 4
        sq = max(.05, abs(L[1] - TBL[1]) / (W * .8))
        _elipse(d, w2s, cx, cy, W * .3, W * .3 * sq * 1.3, (245, 232, 205, 255), 5, f)
        _texto_persp(fr, w2s, f, "PIZZA", cx, cy - W * .02 * sq, W * .42, sq * 1.5, VERM)
        d2 = ImageDraw.Draw(fr, "RGBA")
        _elipse(d2, w2s, cx, cy + W * .12 * sq, W * .025, W * .025 * sq * 1.6, VERM + (255,))
        if beijo > 0:   # marca de batom
            a = int(255 * min(1, beijo)); bx, byy = cx + W * .2, cy + W * .1 * sq
            _elipse(d2, w2s, bx - W * .035, byy - W * .012, W * .04, W * .022, (210, 20, 60, a))
            _elipse(d2, w2s, bx + W * .035, byy - W * .012, W * .04, W * .022, (210, 20, 60, a))
            _elipse(d2, w2s, bx, byy + W * .016, W * .07, W * .026, (190, 15, 50, a))
    elif not fora:
        for k in range(3):   # mancha de gordura do lado de dentro
            r = random.Random(k + 7); u, v = r.uniform(.25, .75), r.uniform(.3, .8)
            x = TBL[0] + (TBR[0] - TBL[0]) * u; y = TBL[1] + (L[1] - TBL[1]) * v
            _elipse(d, w2s, x, y, W * .06, W * .04, (205, 165, 105, 160))
    return L, R


def _base(d, w2s, f, g, aberta):
    _poly(d, w2s, [g["FL"], g["FR"], g["TFR"], g["TFL"]], PAPELAO2 + (255,), 9, f)
    if aberta:
        _poly(d, w2s, [g["TFL"], g["TFR"], g["TBR"], g["TBL"]], PAPELAO_IN + (255,), 9, f)
        k = .06   # parede interna
        a = [(g["TFL"][0] + (g["TBL"][0] - g["TFL"][0]) * k, g["TFL"][1] + (g["TBL"][1] - g["TFL"][1]) * k),
             (g["TFR"][0] + (g["TBR"][0] - g["TFR"][0]) * k, g["TFR"][1] + (g["TBR"][1] - g["TFR"][1]) * k)]
        d.line([_pt(w2s, *a[0]), _pt(w2s, *a[1])], fill=(185, 140, 90, 255), width=max(2, int(6 * f)))


def _pizza(d, w2s, f, g, W, lt):
    cx, cy = g["mid"]; rx, ry = W * .37, g["D"] * .43
    _elipse(d, w2s, cx, cy + 8, rx, ry, (200, 120, 50, 255), 8, f)
    _elipse(d, w2s, cx, cy + 4, rx * .9, ry * .88, (252, 205, 80, 255))
    for i in range(8):   # fatias
        a = i * math.pi / 4; d.line([_pt(w2s, cx, cy + 4), _pt(w2s, cx + rx * .9 * math.cos(a), cy + 4 + ry * .88 * math.sin(a))], fill=(220, 160, 60, 255), width=max(2, int(5 * f)))
    r = random.Random(3)
    for i in range(11):   # calabresa
        a, rr = r.uniform(0, 6.28), r.uniform(.15, .8)
        x, y = cx + rx * .85 * rr * math.cos(a), cy + ry * .85 * rr * math.sin(a)
        _elipse(d, w2s, x, y, W * .045, W * .045 * ry / rx * 1.2, (190, 50, 40, 255), 4, f, (120, 30, 25))
        _elipse(d, w2s, x - W * .01, y - 3, W * .008, W * .006, (240, 200, 180, 255))
    for i in range(7):    # azeitonas
        a, rr = r.uniform(0, 6.28), r.uniform(.2, .85)
        _azeitona(d, w2s, f, cx + rx * .85 * rr * math.cos(a), cy + ry * .85 * rr * math.sin(a), W * .022)
    for k in range(3):    # vapor
        x0 = cx + (k - 1) * W * .18; pts = []
        for j in range(12):
            q = j / 11; y = cy - ry * .3 - q * W * .45 - (lt * 120 % 60)
            pts.append(_pt(w2s, x0 + math.sin(q * 7 + lt * 4 + k) * W * .03, y))
        d.line(pts, fill=(255, 255, 255, 140), width=max(2, int(12 * f)), joint="curve")


def cen_mesa(p):
    im = _placa(p.get("nome", "taverna_cozinha"), p.get("angulo", "close_mesa"), p.get("hora", "noite"))
    modo = p.get("modo", "fechada"); t0, t1 = p.get("t0", .2), p.get("t1", 1.2)
    cx, by, W = p.get("cx", 810), p.get("by", 2330), p.get("W", 1150)
    g = _geo(cx, by, W); rnd = random.Random(11)
    migalhas = [(cx - W * .05, g["mid"][1] + 40), (cx + W * .2, g["mid"][1] - 30), (cx + W * .08, g["mid"][1] + 70)]
    def dyn(fr, t, w2s, f, lt=0):
        d = ImageDraw.Draw(fr, "RGBA")
        _elipse(d, w2s, cx, by + 10, W * .56, W * .05, (0, 0, 0, 90))   # sombra
        if modo in ("fechada", "beijo"):
            _base(d, w2s, f, g, False); _tampa(fr, d, w2s, f, g, 0, W, beijo=(lt - t0) / .25 if modo == "beijo" and lt >= t0 else 0)
            if modo == "beijo" and lt >= t0:
                for k in range(5):
                    q = (lt - t0 - k * .12) / 1.1
                    if 0 < q < 1:
                        _coracao(d, w2s, f, cx + (k - 2) * W * .17 + math.sin(q * 6 + k) * 30, g["mid"][1] - 120 - q * 700, 110 + 40 * (k % 2), int(255 * (1 - q * q)))
            return
        q = 1.0 if modo != "abre" else _ease((lt - t0) / max(.05, t1 - t0))
        if q > .5: _tampa(fr, d, w2s, f, g, q, W)
        _base(d, w2s, f, g, True)
        if modo == "pizza": _pizza(d, w2s, f, g, W, lt)
        elif modo == "abre":
            if q > .05: _brilho(fr, *w2s(cx, g["mid"][1]), int(W * .45 * f * q), (255, 230, 160), int(170 * q))
        else:
            for k in range(4):
                r = random.Random(k + 21); x, y = cx + r.uniform(-.3, .3) * W, g["mid"][1] + r.uniform(-.3, .3) * g["D"]
                _elipse(d, w2s, x, y, W * r.uniform(.05, .1), W * r.uniform(.02, .04), (210, 168, 108, 150))
            for x, y in migalhas:
                _poly(d, w2s, [(x - 14, y), (x - 4, y - 14), (x + 15, y - 6), (x + 10, y + 9)], (235, 175, 85, 255), 3, f)
            if modo == "vazia" or lt < t0:
                _azeitona(d, w2s, f, cx - W * .12, g["mid"][1] + 10, W * .03)
                xm = cx + W * .12 + math.sin(lt * 3.1) * W * .16; ym = g["mid"][1] - 140 + math.sin(lt * 5.3) * 90
                _mosca(fr, w2s, f, xm, ym, W * .045, lt)
            else:
                qq = _ease((lt - t0) / 1.2); x = cx - W * .12 + qq * W * .5; y = g["mid"][1] + 10 - 60 - qq * 1300
                _mosca(fr, w2s, f, x, y - W * .06, W * .045, lt, azeitona=True)
        if q <= .5: _tampa(fr, d, w2s, f, g, q, W)
    return im, dyn


# ---------------- fx por cima do fundo 3D ----------------
def _nota(d, w2s, f, x, y, s, a):
    _elipse(d, w2s, x, y, s * .42, s * .3, (255, 245, 200, a), 4, f)
    d.line([_pt(w2s, x + s * .38, y), _pt(w2s, x + s * .38, y - s * 1.3)], fill=(255, 245, 200, a), width=max(2, int(7 * f)))
    d.line([_pt(w2s, x + s * .38, y - s * 1.3), _pt(w2s, x + s * .85, y - s * .9)], fill=(255, 245, 200, a), width=max(2, int(7 * f)))


def cen_fx(p):
    im = _placa(p["nome"], p.get("angulo", "frente"), p.get("hora", "noite"))
    jan = p.get("janela"); ex = p.get("explode"); mo = p.get("mosca"); rel = p.get("relogio"); ra = p.get("racha")
    cm = p.get("caixa_mov"); co = p.get("coracoes")
    if jan and p.get("luz", True):
        d0 = ImageDraw.Draw(im, "RGBA"); x, y, w, h = jan
        d0.rectangle((x, y, x + w, y + h), fill=(255, 214, 120, 255), outline=PRETO + (255,), width=6)
        d0.line([(x + w / 2, y), (x + w / 2, y + h)], fill=PRETO + (255,), width=5)
    rnd = random.Random(4)
    cacos = [(rnd.uniform(-1, 1), rnd.uniform(-1.2, .6), rnd.uniform(30, 75), rnd.uniform(0, 6.28), rnd.uniform(-9, 9)) for _ in range(26)]
    def dyn(fr, t, w2s, f, lt=0):
        d = ImageDraw.Draw(fr, "RGBA")
        if p.get("escurece"):
            a = int(_interp(p["escurece"], lt))
            if a > 0:
                ov = Image.new("RGBA", fr.size, (8, 10, 30, a)); fr.alpha_composite(ov); d = ImageDraw.Draw(fr, "RGBA")
                if jan:
                    x, y, w, h = jan; a1, b1 = w2s(x, y), w2s(x + w, y + h)
                    d.rectangle((a1[0], a1[1], b1[0], b1[1]), fill=(255, 214, 120, 255), outline=PRETO + (255,), width=max(2, int(6 * f)))
        if jan:
            x, y, w, h = jan; cxj, cyj = x + w / 2, y + h / 2
            if not (ex is not None and lt >= ex):
                _brilho(fr, *w2s(cxj, cyj), int(max(w, h) * 1.3 * f), (255, 200, 110), 120 + int(30 * math.sin(lt * 6)))
            if p.get("vapor"):
                for k in range(5):
                    q = (lt * .5 + k / 5) % 1
                    _elipse(d, w2s, cxj + math.sin(q * 5 + k) * w * .5, y - q * h * 2.2, w * (.35 + q * .5), w * (.25 + q * .35), (235, 240, 245, int(150 * (1 - q))))
            if p.get("notas"):
                for k in range(4):
                    q = (lt * .55 + k / 4) % 1
                    _nota(d, w2s, f, cxj + w * .7 + math.sin(q * 6 + k) * w * .6 + k * 8, y - q * h * 2.6, w * .45, int(255 * min(1, (1 - q) * 2)))
            if ex is not None and lt >= ex:
                q = lt - ex
                if q < .35: _brilho(fr, *w2s(cxj, cyj), int((w + 400 * q) * 2 * f), (255, 240, 200), int(230 * (1 - q / .35)))
                if q < .6:
                    rr = (q / .6) * w * 3.2; a1, b1 = w2s(cxj - rr, cyj - rr), w2s(cxj + rr, cyj + rr)
                    d.ellipse((a1[0], a1[1], b1[0], b1[1]), outline=(255, 255, 255, int(200 * (1 - q / .6))), width=max(2, int(10 * f)))
                a1, b1 = w2s(x, y), w2s(x + w, y + h)
                d.rectangle((a1[0], a1[1], b1[0], b1[1]), fill=(40, 30, 30, 255), outline=PRETO + (255,), width=max(2, int(6 * f)))
                for vx, vy, tam, a0, vr in cacos:
                    px = cxj + vx * 900 * q * (1 + vy * 0); py = cyj + vy * 700 * q + 1400 * q * q
                    ang = a0 + vr * q; s = tam * (1 + q * 1.4)
                    pts = [(px + s * math.cos(ang + k * 2.2), py + s * .8 * math.sin(ang + k * 2.2)) for k in range(3)]
                    _poly(d, w2s, pts, (190, 230, 255, 220), 3, f, (60, 90, 120))
        if rel:
            x, y, r = rel; sp = p.get("gira", 1.5)
            for comp, vel, lw in ((r * .55, sp / 12, 9), (r * .8, sp, 6)):
                a = lt * vel * 6.283 - math.pi / 2
                d.line([_pt(w2s, x, y), _pt(w2s, x + comp * math.cos(a), y + comp * math.sin(a))], fill=PRETO + (255,), width=max(2, int(lw * f)))
            _elipse(d, w2s, x, y, 7, 7, VERM + (255,))
        if ra and lt >= ra["t0"]:
            x, y, w, h = ra["rect"]; q = min(1, (lt - ra["t0"]) / .5); r = random.Random(2)
            cxr, cyr = x + w * .55, y + h * .45
            for k in range(9):
                a = k * .7 + r.uniform(-.2, .2); L = (w * .7) * q * r.uniform(.5, 1); pts = [(cxr, cyr)]
                for j in range(1, 5):
                    pts.append((cxr + L * j / 4 * math.cos(a) + r.uniform(-15, 15), cyr + L * j / 4 * math.sin(a) + r.uniform(-15, 15)))
                d.line([_pt(w2s, *pp) for pp in pts], fill=(235, 245, 255, 235), width=max(2, int(5 * f)))
        if co and lt >= co.get("t0", 0):
            for k in range(6):
                q = (lt - co["t0"] - k * .1) / 1.0
                if 0 < q < 1:
                    _coracao(d, w2s, f, co["x"] + (k - 2.5) * 70 + math.sin(q * 6 + k) * 25, co["y"] - q * 600, 70 + 25 * (k % 2), int(255 * (1 - q * q)))
        if cm and lt >= cm.get("em", 0):
            q = _ease((lt - cm.get("em", 0)) / cm["dur"]); x = cm["de"][0] + (cm["para"][0] - cm["de"][0]) * q; y = cm["de"][1] + (cm["para"][1] - cm["de"][1]) * q
            w = cm.get("w", 260); y += math.sin(lt * 14) * 8
            _poly(d, w2s, [(x - w / 2, y), (x + w / 2, y), (x + w / 2, y - w * .14), (x - w / 2, y - w * .14)], PAPELAO2 + (255,), 6, f)
            _poly(d, w2s, [(x - w / 2, y - w * .14), (x + w / 2, y - w * .14), (x + w * .4, y - w * .3), (x - w * .4, y - w * .3)], PAPELAO + (255,), 6, f)
        if mo and lt >= mo.get("t0", 0):
            q = _ease((lt - mo["t0"]) / mo.get("dur", 1.5)); x = mo["de"][0] + (mo["para"][0] - mo["de"][0]) * q
            y = mo["de"][1] + (mo["para"][1] - mo["de"][1]) * q + math.sin(lt * 9) * 25
            _mosca(fr, w2s, f, x, y, mo.get("tam0", 40) + (mo.get("tam1", 120) - mo.get("tam0", 40)) * q, lt, azeitona=True)
    return im, dyn


# ---------------- lousinha (explicacao) ----------------
GIZ = (238, 240, 230); AM = (255, 225, 110)


def _giz(d, w2s, f, pts, w=10, cor=GIZ, a=235): d.line([_pt(w2s, *pp) for pp in pts], fill=cor + (a,), width=max(2, int(w * f)), joint="curve")


def _txt(d, w2s, f, s, x, y, tam=110, cor=AM, a=255):
    ft = _fonte(tam * f); px, py = w2s(x, y); bb = d.textbbox((0, 0), s, font=ft)
    d.text((px - (bb[2] - bb[0]) / 2, py - (bb[3] - bb[1]) / 2), s, font=ft, fill=cor + (a,))


def _caixa_lado(d, w2s, f, x0, x1, yb, h, afunda=0.0, suporte=0.0, cor_sup=AM):
    """caixa fechada vista de lado (corte): fundo, paredes e tampa; afunda = quanto o meio da tampa cede (px);
    suporte 0..1 = tampa dobrada por dentro (zigue-zague) aparecendo."""
    _giz(d, w2s, f, [(x0, yb - h), (x0, yb), (x1, yb), (x1, yb - h)], 14)
    xm = (x0 + x1) / 2; _giz(d, w2s, f, [(x0, yb - h), (xm, yb - h + afunda), (x1, yb - h)], 14)
    if suporte > 0:
        n = 6; L = (x1 - x0) * .7; xs = xm - L / 2; pts = [(xs, yb - 6)]
        for k in range(1, n + 1):
            pts.append((xs + L * k / n, (yb - h + 12) if k % 2 else (yb - 6)))
        m = max(2, int(len(pts) * min(1, suporte) + .5)); _giz(d, w2s, f, pts[:m], 12, cor_sup)


def _x(d, w2s, f, x, y, r, cor=(255, 120, 120)):
    _giz(d, w2s, f, [(x - r, y - r), (x + r, y + r)], 16, cor); _giz(d, w2s, f, [(x + r, y - r), (x - r, y + r)], 16, cor)


def cen_lousa(p):
    im = G._lousa_base(dict(p, nome=p.get("nome", "sala_aula"), angulo="close_mesa", hora=p.get("hora", "dia")))
    modo = p.get("modo", "comeu"); t0 = p.get("t0", .1); rot = p.get("rotulo", True)
    X0, X1, Y0, Y1 = 300, 1320, 1060, 2200; cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    def dyn(fr, t, w2s, f, lt=0):
        d = ImageDraw.Draw(fr, "RGBA"); q = max(0.0, lt - t0)
        if modo == "comeu":
            _giz(d, w2s, f, [(cx - 380, cy - 380), (cx + 380, cy - 380), (cx + 380, cy + 380), (cx - 380, cy + 380), (cx - 380, cy - 380)], 12)
            n = 8 - min(8, int(q / .11))
            for i in range(n):
                a0, a1 = i * math.pi / 4, (i + 1) * math.pi / 4; r = 320
                pts = [(cx, cy)] + [(cx + r * math.cos(a0 + (a1 - a0) * k / 6), cy + r * math.sin(a0 + (a1 - a0) * k / 6)) for k in range(7)] + [(cx, cy)]
                _giz(d, w2s, f, pts, 9, AM)
                for k in range(2): _elipse(d, w2s, cx + r * .6 * math.cos(a0 + .4 + k * .3), cy + r * .6 * math.sin(a0 + .4 + k * .3), 22, 22, None, 6, f, (230, 120, 110))
            if n < 8 and q < 1.4: _txt(d, w2s, f, "NHAC!", cx + 200, cy - 470, 120, (255, 150, 150), int(255 * max(0, 1 - q / 1.4)))
            if n == 0: _elipse(d, w2s, cx - 90, cy + 40, 26, 22, None, 7, f, GIZ)
        elif modo == "dobra":
            _caixa_lado(d, w2s, f, 400, 1220, 1960, 330, suporte=_ease(q / 1.1))
            _giz(d, w2s, f, [(1150, 1420), (1050, 1560), (1010, 1700)], 10, (255, 150, 150))
            _giz(d, w2s, f, [(980, 1650), (1010, 1710), (1060, 1665)], 10, (255, 150, 150))
            if rot and q > .7: _txt(d, w2s, f, "TAMPA DOBRADA", cx, 1300, 90, AM, int(255 * min(1, (q - .7) / .3)))
        elif modo == "firme":
            ap = _ease(q / .6)                                  # dedo apertando as duas tampas
            _caixa_lado(d, w2s, f, 440, 1180, 1480, 220, afunda=ap * 120, suporte=0)
            _caixa_lado(d, w2s, f, 440, 1180, 2080, 220, suporte=1.0)
            for yb, h, dd in ((1480, 220, ap * 120), (2080, 220, ap * 12)):
                y = yb - h - 150 + dd; _giz(d, w2s, f, [(810, y), (810, y + 120)], 14, (255, 150, 150)); _giz(d, w2s, f, [(765, y + 70), (810, y + 125), (855, y + 70)], 14, (255, 150, 150))
            if q > .7:
                _x(d, w2s, f, 1240, 1320, 50); _giz(d, w2s, f, [(1190, 1900), (1240, 1960), (1300, 1840)], 16, (140, 240, 140))
                _txt(d, w2s, f, "FIRME", cx, 1680, 80, AM, int(255 * min(1, (q - .7) / .3)))
        else:   # cheia
            _caixa_lado(d, w2s, f, 400, 1220, 1960, 330, suporte=1.0, cor_sup=(200, 200, 190))
            for k in range(16):   # pizza fantasma tracejada
                a0 = k * 2 * math.pi / 16
                _giz(d, w2s, f, [(810 + 340 * math.cos(a0), 1830 + 60 * math.sin(a0)), (810 + 340 * math.cos(a0 + .2), 1830 + 60 * math.sin(a0 + .2))], 9, GIZ, 170)
            _txt(d, w2s, f, "?", 1150, 1440, 240, (255, 150, 150), int(255 * min(1, q / .3)))
            if rot and q > .2: _txt(d, w2s, f, "PARECE CHEIA", cx, 1300, 90, AM, int(255 * min(1, (q - .2) / .3)))
    return im, dyn


# ---------------- props ----------------
def _fecha(im, el):
    im = M.contorno(im, 5)
    if el: im2 = Image.new("RGBA", (im.width, im.height + el)); im2.alpha_composite(im, (0, 0)); im = im2
    return im


def prop_caixa(p):
    w = p.get("w", 220); h = int(w * .42); im = Image.new("RGBA", (w + 20, h + 20)); d = ImageDraw.Draw(im)
    d.polygon([(10, h * .45), (w * .12 + 10, 10), (w * .88 + 10, 10), (w + 10, h * .45)], fill=PAPELAO + (255,), outline=PRETO + (255,))
    d.rectangle((10, h * .45, w + 10, h + 10), fill=PAPELAO2 + (255,), outline=PRETO + (255,), width=3)
    ft = _fonte(h * .38); bb = d.textbbox((0, 0), "PIZZA", font=ft)
    d.text((w / 2 + 10 - (bb[2] - bb[0]) / 2, h * .5 + 8), "PIZZA", font=ft, fill=VERM + (255,))
    return _fecha(im, p.get("elev", 0))


def prop_bolo(p):
    w = p.get("w", 160); im = Image.new("RGBA", (w, int(w * .8))); d = ImageDraw.Draw(im)
    d.ellipse((0, w * .55, w, w * .78), fill=(245, 245, 250, 255), outline=PRETO + (255,), width=3)
    d.polygon([(w * .2, w * .62), (w * .8, w * .62), (w * .7, w * .3), (w * .3, w * .3)], fill=(120, 70, 40, 255), outline=PRETO + (255,))
    d.polygon([(w * .28, w * .33), (w * .72, w * .33), (w * .68, w * .22), (w * .32, w * .22)], fill=(250, 170, 200, 255), outline=PRETO + (255,))
    d.ellipse((w * .44, w * .08, w * .56, w * .2), fill=VERM + (255,), outline=PRETO + (255,))
    return _fecha(im, p.get("elev", 0))


def prop_cafe(p):
    w = p.get("w", 120); im = Image.new("RGBA", (int(w * 1.4), int(w * 1.6))); d = ImageDraw.Draw(im)
    d.rectangle((w * .1, w * .55, w * .95, w * 1.5), fill=(250, 250, 250, 255), outline=PRETO + (255,), width=4)
    d.arc((w * .8, w * .75, w * 1.3, w * 1.25), -90, 90, fill=PRETO + (255,), width=10)
    d.ellipse((w * .1, w * .45, w * .95, w * .65), fill=(90, 55, 30, 255), outline=PRETO + (255,), width=3)
    for k in range(2):
        d.line([(w * (.35 + k * .2), w * .4), (w * (.3 + k * .2), w * .2), (w * (.38 + k * .2), w * .02)], fill=(255, 255, 255, 200), width=5)
    return _fecha(im, p.get("elev", 0))


def prop_salgadinho(p):
    w = p.get("w", 200); im = Image.new("RGBA", (w, int(w * .6))); d = ImageDraw.Draw(im)
    d.ellipse((0, w * .35, w, w * .58), fill=(245, 245, 250, 255), outline=PRETO + (255,), width=3)
    for k in range(4):
        x = w * (.2 + k * .2); y = w * .42
        d.polygon([(x - w * .07, y), (x + w * .07, y), (x, y - w * .2)], fill=(220, 150, 60, 255), outline=PRETO + (255,))
        d.ellipse((x - w * .075, y - w * .08, x + w * .075, y + w * .03), fill=(225, 155, 65, 255), outline=PRETO + (255,))
    return _fecha(im, p.get("elev", 0))


def prop_sofa(p):
    w = p.get("w", 620); h = int(w * .5); im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im); c, c2 = (150, 60, 70), (120, 45, 55)
    d.rounded_rectangle((w * .05, 0, w * .95, h * .65), 30, fill=c2 + (255,), outline=PRETO + (255,), width=5)
    d.rounded_rectangle((0, h * .3, w * .14, h * .95), 25, fill=c + (255,), outline=PRETO + (255,), width=5)
    d.rounded_rectangle((w * .86, h * .3, w, h * .95), 25, fill=c + (255,), outline=PRETO + (255,), width=5)
    d.rounded_rectangle((w * .12, h * .5, w * .88, h * .92), 20, fill=c + (255,), outline=PRETO + (255,), width=5)
    d.line([(w * .5, h * .52), (w * .5, h * .9)], fill=PRETO + (255,), width=4)
    return _fecha(im, p.get("elev", 0))


def prop_calendario(p):
    w = p.get("w", 420); h = int(w * 1.05); im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, h), fill=(250, 250, 245, 255), outline=PRETO + (255,), width=5)
    d.rectangle((0, 0, w, h * .2), fill=VERM + (255,), outline=PRETO + (255,), width=5)
    ft = _fonte(h * .12); bb = d.textbbox((0, 0), "SEXTA", font=ft)
    d.text((w / 2 - (bb[2] - bb[0]) / 2, h * .04), "SEXTA", font=ft, fill=(255, 255, 255, 255))
    for i in range(5):
        for j in range(4):
            x, y = w * (.1 + i * .17), h * (.28 + j * .17); d.rectangle((x, y, x + w * .12, y + h * .11), outline=(170, 170, 170, 255), width=2)
    x, y = w * (.1 + 4 * .17) + w * .06, h * (.28 + 2 * .17) + h * .055
    d.ellipse((x - w * .14, y - h * .12, x + w * .14, y + h * .12), outline=VERM + (255,), width=8)
    d.pieslice((x - w * .08, y - h * .07, x + w * .08, y + h * .09), 240, 300, fill=(250, 200, 80, 255), outline=PRETO + (255,))
    for k in range(3):   # coracoes desenhados
        hx, hy = w * (.15 + k * .3), h * .92
        d.ellipse((hx - 14, hy - 12, hx, hy + 2), fill=(235, 50, 80, 255)); d.ellipse((hx, hy - 12, hx + 14, hy + 2), fill=(235, 50, 80, 255))
        d.polygon([(hx - 14, hy - 4), (hx + 14, hy - 4), (hx, hy + 14)], fill=(235, 50, 80, 255))
    return _fecha(im, p.get("elev", 0))


def prop_queijo(p):
    w = p.get("w", 60); im = Image.new("RGBA", (w, int(w * 1.2))); d = ImageDraw.Draw(im); c = (255, 205, 60, 255)
    d.rounded_rectangle((0, 0, w, w * .3), 8, fill=c, outline=PRETO + (255,), width=3)
    for k, comp in ((.2, .9), (.55, .6), (.85, 1.1)):
        d.rounded_rectangle((w * k - 5, w * .2, w * k + 5, w * comp), 5, fill=c, outline=PRETO + (255,), width=2)
    el = p.get("elev", 0)
    if el: im2 = Image.new("RGBA", (im.width, im.height + el)); im2.alpha_composite(im, (0, 0)); im = im2
    return im


CENARIOS = {"mesa": cen_mesa, "fx": cen_fx, "lousa": cen_lousa}
PROPS = {"caixa": prop_caixa, "bolo": prop_bolo, "cafe": prop_cafe, "salgadinho": prop_salgadinho, "sofa": prop_sofa,
         "calendario": prop_calendario, "queijo": prop_queijo}
