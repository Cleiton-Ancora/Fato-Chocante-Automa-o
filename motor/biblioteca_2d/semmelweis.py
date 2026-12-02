# Biblioteca 2D (colecao "semmelweis"): copia sem alteracao de exemplos/2026-11-29-semmelweis/extras.py. Cenarios no projeto: "tipo": "semmelweis.<nome>".
# Cenarios e props da historia "O medico que mandou lavar as maos" (Viena, 1847)
# M = motor_cinematico (injetado pelo motor). Mundo: 1620x2880.
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

WW, WH = M.WW, M.WH
K = (22, 22, 26, 255)


def _piso(img, hor, c1, c2, tipo="ladrilho"):
    M._piso_perspectiva(img, hor, c1, c2, linhas=12, tipo=tipo)


def _janela(d, img, x, y, w, h, luz):
    d.rounded_rectangle((x, y, x + w, y + h), w // 2, fill=M.lerpc(luz, (255, 255, 255), .35) + (255,), outline=(70, 60, 50, 255), width=14)
    d.line([(x + w / 2, y + 10), (x + w / 2, y + h - 10)], fill=(70, 60, 50, 255), width=10)
    d.line([(x + 10, y + h * .55), (x + w - 10, y + h * .55)], fill=(70, 60, 50, 255), width=10)


def _cama(d, cx, cy, esc, lencol=(240, 240, 235), cabeca=False):
    w, h = 420 * esc, 150 * esc
    d.rectangle((cx - w / 2, cy, cx + w / 2, cy + h * .25), fill=(90, 90, 100, 255), outline=K, width=max(2, int(6 * esc)))
    d.line([(cx - w / 2, cy), (cx - w / 2, cy + h)], fill=K, width=max(2, int(10 * esc)))
    d.line([(cx + w / 2, cy), (cx + w / 2, cy + h)], fill=K, width=max(2, int(10 * esc)))
    d.rounded_rectangle((cx - w / 2 + 10 * esc, cy - h * .45, cx + w / 2 - 10 * esc, cy + 6 * esc), int(30 * esc), fill=lencol + (255,), outline=K, width=max(2, int(5 * esc)))
    d.ellipse((cx - w / 2 + 20 * esc, cy - h * .75, cx - w / 2 + 130 * esc, cy - h * .3), fill=(250, 250, 250, 255), outline=K, width=max(2, int(4 * esc)))
    if cabeca:
        r = 46 * esc; hx, hy = cx - w / 2 + 75 * esc, cy - h * .6
        d.ellipse((hx - r, hy - r, hx + r, hy + r), fill=(250, 250, 248, 255), outline=K, width=max(2, int(5 * esc)))
        d.line([(hx - r * .4, hy), (hx - r * .1, hy)], fill=K, width=max(2, int(4 * esc)))
        d.line([(hx + r * .1, hy), (hx + r * .4, hy)], fill=K, width=max(2, int(4 * esc)))


def cen_enfermaria(p):
    luz = p.get("luz", "dia")
    pal = {"dia": ((205, 215, 190), (255, 235, 190)), "fria": ((120, 140, 150), (170, 200, 230)),
           "noite": ((50, 60, 85), (120, 150, 220)), "quente": ((215, 195, 160), (255, 210, 150))}
    parede, cl = pal.get(luz, pal["dia"])
    hor = int(WH * .58)
    img = M.gradiente_v(WW, WH, M.lerpc(parede, (255, 255, 255), .1), M.lerpc(parede, (0, 0, 0), .25)); d = ImageDraw.Draw(img)
    d.rectangle((0, hor - 300, WW, hor), fill=M.lerpc(parede, (0, 0, 0), .2) + (255,))  # rodape alto
    for i, x in enumerate((140, 600, 1060)):
        _janela(d, img, x, 380, 420, 760, cl)
        M.brilho(img, x + 210, 760, 420, cl, 90 if luz != "noite" else 60)
    _piso(img, hor, M.lerpc((170, 150, 120), cl, .1), M.lerpc((90, 70, 55), (0, 0, 0), .2), "tabuas")
    d = ImageDraw.Draw(img)
    for j in range(4):  # camas em perspectiva dos dois lados
        k = j / 4; esc = .45 + k * .75; y = hor + 60 + (k ** 1.6) * 1150
        for s in (-1, 1):
            x = WW / 2 + s * (220 + k * 520)
            _cama(d, x, y, esc, cabeca=p.get("pacientes", True))
    if luz == "noite":
        for x in (380, 1240):
            d.ellipse((x - 26, 1260, x + 26, 1320), fill=(255, 210, 130, 255)); M.brilho(img, x, 1290, 300, (255, 190, 110), 170)
    return img, None


def cen_autopsia(p):
    img = M.gradiente_v(WW, WH, (70, 85, 100), (25, 30, 40)); d = ImageDraw.Draw(img); hor = int(WH * .6)
    for y in range(200, hor, 110):  # azulejos
        for x in range(0 if (y // 110) % 2 else 55, WW, 110):
            d.rectangle((x, y, x + 104, y + 104), outline=(55, 68, 82, 255), width=4)
    _piso(img, hor, (80, 90, 100), (30, 35, 45), "ladrilho"); d = ImageDraw.Draw(img)
    cx, ty = WW / 2, hor + 420
    d.polygon([(cx - 420, ty), (cx + 420, ty), (cx + 520, ty + 160), (cx - 520, ty + 160)], fill=(150, 150, 155, 255), outline=K)
    d.rectangle((cx - 520, ty + 160, cx + 520, ty + 230), fill=(110, 110, 115, 255), outline=K, width=6)
    for x in (cx - 380, cx + 380): d.rectangle((x - 30, ty + 230, x + 30, ty + 620), fill=(90, 90, 95, 255), outline=K, width=6)
    d.rounded_rectangle((cx - 380, ty - 120, cx + 380, ty + 60), 90, fill=(225, 228, 230, 255), outline=K, width=7)  # lencol sobre o corpo
    d.ellipse((cx - 400, ty - 150, cx - 210, ty + 20), fill=(225, 228, 230, 255), outline=K, width=7)
    d.line([(cx, 0), (cx, 520)], fill=K, width=8)
    d.polygon([(cx - 140, 520), (cx + 140, 520), (cx + 60, 450), (cx - 60, 450)], fill=(60, 70, 60, 255), outline=K)
    M.brilho(img, cx, 900, 900, (190, 230, 255), 110)
    return img, None


def cen_porta(p):
    parede = tuple(p.get("parede", (175, 150, 115)))
    img = M.gradiente_v(WW, WH, M.lerpc(parede, (255, 255, 255), .08), M.lerpc(parede, (0, 0, 0), .35)); d = ImageDraw.Draw(img)
    hor = int(WH * .63)
    cx = WW / 2
    d.rectangle((cx - 330, 1080, cx + 330, hor), fill=(95, 60, 35, 255), outline=K, width=12)
    d.rectangle((cx - 300, 1120, cx - 15, hor), fill=(120, 78, 45, 255), outline=K, width=8)
    d.rectangle((cx + 15, 1120, cx + 300, hor), fill=(120, 78, 45, 255), outline=K, width=8)
    for x in (cx - 60, cx + 60): d.ellipse((x - 20, 1440, x + 20, 1480), fill=(220, 180, 70, 255), outline=K, width=4)
    if p.get("placa"):
        f = M.fonte(64); t = p["placa"]; w = f.getlength(t) + 90
        d.rounded_rectangle((cx - w / 2, 900, cx + w / 2, 1030), 14, fill=(245, 235, 210, 255), outline=K, width=8)
        d.text((cx, 965), t, font=f, fill=(40, 30, 30, 255), anchor="mm")
    for x in (220, WW - 220):
        d.rectangle((x - 18, 1160, x + 18, 1260), fill=(60, 50, 40, 255)); d.ellipse((x - 40, 1080, x + 40, 1180), fill=(255, 215, 140, 255), outline=K, width=5)
        M.brilho(img, x, 1130, 280, (255, 200, 120), 160)
    _piso(img, hor, (150, 120, 90), (70, 50, 35), "tabuas")
    return img, None


def cen_viena(p):
    img, _ = M.cen_exterior({"luz": p.get("luz", "por_do_sol"), "horizonte": .5, "terra": (120, 110, 100)})
    d = ImageDraw.Draw(img); hor = int(WH * .62); rnd = random.Random(4)
    x = -40
    while x < WW:  # predios antigos
        w = rnd.randint(220, 340); h = rnd.randint(600, 1000); c = rnd.choice([(170, 140, 120), (150, 120, 110), (185, 160, 130), (140, 125, 120)])
        d.rectangle((x, hor - h, x + w, hor), fill=c + (255,), outline=K, width=6)
        d.polygon([(x - 10, hor - h), (x + w / 2, hor - h - 120), (x + w + 10, hor - h)], fill=(110, 60, 50, 255), outline=K)
        for wy in range(hor - h + 80, hor - 120, 150):
            for wx in range(int(x) + 40, int(x + w) - 60, 90):
                lit = rnd.random() < .5
                d.rectangle((wx, wy, wx + 46, wy + 80), fill=((255, 215, 130) if lit else (60, 70, 90)) + (255,), outline=K, width=3)
        x += w + 10
    cx = WW / 2  # cupula ao fundo
    d.chord((cx - 260, hor - 1450, cx + 260, hor - 950), 180, 360, fill=(90, 140, 120, 255), outline=K, width=8)
    d.rectangle((cx - 260, hor - 1200, cx + 260, hor - 950), fill=(200, 180, 150, 255), outline=K, width=6)
    d.line([(cx, hor - 1450), (cx, hor - 1560)], fill=K, width=8)
    _piso(img, hor, (150, 140, 130), (80, 70, 65), "ladrilho")
    return img, None


def cen_hospicio(p):
    img, _ = M.cen_exterior({"luz": "noite", "horizonte": .55, "terra": (40, 50, 60)})
    d = ImageDraw.Draw(img); hor = int(WH * .6); cx = WW / 2
    d.rectangle((cx - 600, hor - 1100, cx + 600, hor), fill=(55, 60, 75, 255), outline=K, width=8)
    d.polygon([(cx - 650, hor - 1100), (cx, hor - 1400), (cx + 650, hor - 1100)], fill=(40, 42, 55, 255), outline=K)
    for wy in range(hor - 1000, hor - 150, 220):
        for wx in range(int(cx - 520), int(cx + 520), 200):
            d.rectangle((wx, wy, wx + 90, wy + 140), fill=(30, 35, 50, 255), outline=K, width=4)
            for bx in range(wx + 18, wx + 90, 24): d.line([(bx, wy), (bx, wy + 140)], fill=(15, 15, 20, 255), width=5)
    d.rectangle((cx - 160, hor - 1000, cx - 70, hor - 860), fill=(255, 210, 120, 255)); M.brilho(img, cx - 115, hor - 930, 160, (255, 200, 110), 140)
    _piso(img, hor, (50, 60, 60), (15, 20, 25), "ladrilho"); d = ImageDraw.Draw(img)
    gy = hor + 520
    for x in range(0, WW, 70):  # grade de ferro
        d.line([(x, gy - 700), (x, gy + 200)], fill=(15, 15, 18, 255), width=14)
        d.polygon([(x - 16, gy - 700), (x + 16, gy - 700), (x, gy - 760)], fill=(15, 15, 18, 255))
    d.rectangle((0, gy - 620, WW, gy - 590), fill=(15, 15, 18, 255)); d.rectangle((0, gy + 60, WW, gy + 90), fill=(15, 15, 18, 255))
    return img, None


def cen_hospital(p):
    img = M.gradiente_v(WW, WH, (235, 245, 250), (170, 200, 215)); d = ImageDraw.Draw(img); hor = int(WH * .64)
    for y in range(900, hor, 90):
        for x in range(0, WW, 90): d.rectangle((x, y, x + 86, y + 86), fill=(215, 235, 240, 255), outline=(180, 205, 215, 255), width=3)
    cx = WW / 2
    d.rounded_rectangle((cx - 230, 420, cx + 230, 860), 30, fill=(200, 225, 235, 255), outline=K, width=8)  # espelho
    d.line([(cx - 150, 500), (cx - 60, 590)], fill=(255, 255, 255, 255), width=10)
    d.rounded_rectangle((cx - 360, 1180, cx + 360, 1330), 50, fill=(250, 250, 252, 255), outline=K, width=8)  # pia
    d.ellipse((cx - 230, 1190, cx + 230, 1280), fill=(205, 215, 225, 255), outline=K, width=5)
    d.rectangle((cx - 40, 1330, cx + 40, hor), fill=(235, 238, 240, 255), outline=K, width=6)
    d.line([(cx, 1050), (cx, 1180)], fill=(150, 155, 165, 255), width=24); d.line([(cx, 1060), (cx + 130, 1060)], fill=(150, 155, 165, 255), width=24)
    d.rounded_rectangle((cx + 420, 980, cx + 560, 1240), 20, fill=(120, 200, 240, 255), outline=K, width=6)  # alcool em gel
    f = M.fonte(50); t = "LAVE AS MÃOS"; w = f.getlength(t) + 70
    d.rounded_rectangle((cx - w / 2, 230, cx + w / 2, 330), 16, fill=(40, 140, 200, 255), outline=K, width=6)
    d.text((cx, 280), t, font=f, fill=(255, 255, 255, 255), anchor="mm")
    _piso(img, hor, (210, 225, 230), (150, 170, 180), "ladrilho")
    M.brilho(img, cx, 600, 900, (255, 255, 255), 90)
    return img, None


def _germe(d, x, y, r, ang, cor):
    dx, dy = math.cos(ang) * r, math.sin(ang) * r
    d.line([(x - dx, y - dy), (x + dx, y + dy)], fill=cor + (255,), width=int(r * .9))
    d.line([(x - dx, y - dy), (x + dx, y + dy)], fill=K, width=1)
    for s in (-1, 1): d.ellipse((x + s * dx - r * .45, y + s * dy - r * .45, x + s * dx + r * .45, y + s * dy + r * .45), fill=cor + (255,))
    d.ellipse((x - r * .25 + dx * .2, y - r * .25, x + r * .1 + dx * .2, y + r * .1), fill=(255, 255, 255, 200))


def cen_microscopio(p):
    img = Image.new("RGBA", (WW, WH), (8, 8, 12, 255)); cx, cy, R = WW / 2, WH * .42, 700
    d = ImageDraw.Draw(img); d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(235, 225, 190, 255))
    M.brilho(img, int(cx), int(cy), 600, (255, 250, 220), 150)
    d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=(40, 40, 45, 255), width=40)
    forte = p.get("forte", False)
    def dyn(fr, t, w2s, z, lt=0):
        dd = ImageDraw.Draw(fr, "RGBA"); rnd = random.Random(9)
        n = 26 if forte else 16
        for i in range(n):
            a0 = rnd.random() * 6.28; rr = rnd.random() * (R - 120); sp = .3 + rnd.random() * .5
            x = cx + math.cos(a0 + t * sp * .3) * rr; y = cy + math.sin(a0 + t * sp * .3) * rr
            px, py = w2s(x, y); r = (26 + rnd.random() * 26) * z * (1.4 if forte else 1)
            cor = (90, 170, 80) if i % 3 else (150, 80, 160)
            _germe(dd, px, py, r, a0 + t * (1 + rnd.random()), cor)
    return img, dyn


def cen_maos(p):
    sujas = p.get("sujas", False); fundo = tuple(p.get("fundo", (60, 70, 90)))
    img = M.gradiente_v(WW, WH, M.lerpc(fundo, (255, 255, 255), .1), M.lerpc(fundo, (0, 0, 0), .45)); d = ImageDraw.Draw(img)
    cx, by = WW / 2, WH * .62
    if not sujas:  # bacia com agua clorada
        d.chord((cx - 620, by - 240, cx + 620, by + 380), 0, 180, fill=(170, 170, 180, 255), outline=K, width=14)
        d.ellipse((cx - 620, by - 120, cx + 620, by + 120), fill=(150, 205, 190, 255), outline=K, width=14)
    def dyn(fr, t, w2s, z, lt=0):
        dd = ImageDraw.Draw(fr, "RGBA")
        esfrega = math.sin(t * 9) * 60
        for s in (-1, 1):
            hx, hy = cx + s * (170 + esfrega * s * .5), by - 330 + math.cos(t * 9) * 20
            for f in range(4):
                fx = hx - 120 + f * 66
                a, b = w2s(fx, hy - 330), w2s(fx + 58, hy - 60)
                dd.rounded_rectangle([a, b], int(28 * z), fill=(250, 250, 248, 255), outline=K, width=max(3, int(10 * z)))
            pts = [w2s(hx - 150, hy - 200), w2s(hx + 150, hy + 140)]
            dd.rounded_rectangle([pts[0], pts[1]], int(120 * z), fill=(250, 250, 248, 255), outline=K, width=max(3, int(12 * z)))
            cover = [w2s(hx - 135, hy - 215), w2s(hx + 135, hy - 150)]
            dd.rectangle(cover, fill=(250, 250, 248, 255))
            if sujas:
                rnd = random.Random(3 + s)
                for _ in range(14):
                    gx, gy = hx - 120 + rnd.random() * 240, hy - 300 + rnd.random() * 420
                    q = w2s(gx, gy); _germe(dd, q[0], q[1], 22 * z, rnd.random() * 6 + t * 2, (90, 170, 80))
        if not sujas:
            rnd = random.Random(1)
            for i in range(24):
                q = (t * .8 + i / 24) % 1; x = cx - 400 + rnd.random() * 800; y = by - 60 - q * 500
                a = w2s(x - 18, y - 18); b = w2s(x + 18, y + 18)
                dd.ellipse([a, b], outline=(255, 255, 255, int(220 * (1 - q))), width=max(2, int(5 * z)))
    return img, dyn


def cen_grafico(p):
    img = M.gradiente_v(WW, WH, (25, 35, 60), (10, 14, 25)); d = ImageDraw.Draw(img)
    base = WH * .66
    d.line([(260, base), (WW - 260, base)], fill=(220, 220, 230, 255), width=10)
    t2 = p.get("t2", 2.4)
    f = M.fonte(110); fl = M.fonte(64)
    def dyn(fr, t, w2s, z, lt=0):
        dd = ImageDraw.Draw(fr, "RGBA")
        for i, (x, val, alvo, cor, rot, em) in enumerate([(560, "18%", 1300, (210, 50, 55), "ANTES", .1), (1060, "1%", 80, (60, 180, 90), "DEPOIS", t2)]):
            k = M.ease((lt - em) / .7, "out")
            if lt < em: continue
            h = alvo * k
            a, b = w2s(x - 170, base - h), w2s(x + 170, base)
            dd.rectangle([a, b], fill=cor + (255,), outline=K, width=max(3, int(10 * z)))
            q = w2s(x, base - h - 110); dd.text(q, val, font=M.fonte(int(110 * z)), fill=(255, 255, 255, 255), anchor="mm", stroke_width=max(2, int(6 * z)), stroke_fill=(10, 10, 15))
            q = w2s(x, base + 90); dd.text(q, rot, font=M.fonte(int(60 * z)), fill=(220, 220, 230, 255), anchor="mm")
    return img, dyn


def prop_bacia(p):
    im = Image.new("RGBA", (420, 520)); d = ImageDraw.Draw(im)
    for x in (90, 330): d.line([(x, 180), (x + (-40 if x < 200 else 40), 510)], fill=(90, 60, 35, 255), width=18)
    d.chord((20, 40, 400, 330), 0, 180, fill=(175, 175, 185, 255), outline=K, width=10)
    d.ellipse((20, 120, 400, 220), fill=(150, 205, 190, 255), outline=K, width=10)
    return im


def prop_caixa_pertences(p):
    im = M.prop_caixa({"w": 260, "h": 170, "cor": (160, 115, 70)}); d = ImageDraw.Draw(im)
    d.rectangle((60, 0, 110, 40), fill=(240, 240, 230, 255), outline=K, width=4); d.rectangle((150, 4, 200, 40), fill=(90, 130, 170, 255), outline=K, width=4)
    return im


CENARIOS = {"enfermaria": cen_enfermaria, "autopsia": cen_autopsia, "porta": cen_porta, "viena": cen_viena,
            "hospicio": cen_hospicio, "hospital": cen_hospital, "microscopio": cen_microscopio, "maos": cen_maos, "grafico": cen_grafico}
PROPS = {"bacia": prop_bacia, "caixa_pertences": prop_caixa_pertences}
