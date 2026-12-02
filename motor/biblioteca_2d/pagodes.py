# Biblioteca 2D (colecao "pagodes"): copia sem alteracao de exemplos/2026-11-29-v4-teste-pagodes/extras.py. Cenarios no projeto: "tipo": "pagodes.<nome>".
"""extras do video "Por que os pagodes do Japao nao caem" (Bloco 6). Carregado por extras_placas_3d.py (EXTRAS_BASE).
CENARIOS:
  asakusa_anim {"modo": parado|tremor|queda, "amp": px do balanco do pagode, "rachar": [ini, fim] (s do plano),
                "queda": {"em", "dur", "th0", "th1", "dy0", "dy1", "dx1"}} -> camadas 3D do angulo 'alto' (Blender) animadas:
                pagode fatiado por andar (cada andar balanca para o lado contrario do vizinho), torre rigida tremendo,
                rachaduras e o topo da torre caindo atras dos telhados (camada 'frente' por cima).
  diagrama {"modo": solto|monta|balanca|pilar} -> pergaminho pendurado com o corte do pagode (sobre o close da mesa oriental).
PROPS: tronco (tora de madeira em pe).
"""
import os, json, math
from PIL import Image, ImageDraw, ImageFilter

FUNDOS = os.environ.get("FUNDOS_DIR", "fundos")
CAM_DIR = os.environ.get("CAMADAS_DIR", os.path.join(FUNDOS, "asakusa", "camadas"))
_C = {}

def _img(nome):
    if nome not in _C:
        arq = os.path.join(CAM_DIR, f"asakusa_alto_dia_{nome}.png")
        if not os.path.exists(arq): arq = arq[:-4] + ".jpg"
        _C[nome] = Image.open(arq).convert("RGBA")
    return _C[nome]

def _cal():
    if "cal" not in _C: _C["cal"] = json.load(open(os.path.join(FUNDOS, "asakusa", "calibracao.json")))["camadas"]["alto"]
    return _C["cal"]

def _compor(fr, w2s, fator, img, ox, oy):
    """cola uma imagem do mundo (px 1620x2880, canto em ox, oy) no quadro, recortando so o que a camera ve."""
    x0, y0 = -w2s(0, 0)[0] / fator, -w2s(0, 0)[1] / fator; vw, vh = fr.width / fator, fr.height / fator
    a = max(ox, x0); b = max(oy, y0); c = min(ox + img.width, x0 + vw); d = min(oy + img.height, y0 + vh)
    if c <= a or d <= b: return
    pc = img.crop((int(a - ox), int(b - oy), int(math.ceil(c - ox)), int(math.ceil(d - oy))))
    sw, sh = max(1, int(round(pc.width * fator))), max(1, int(round(pc.height * fator)))
    fr.alpha_composite(pc.resize((sw, sh), Image.BILINEAR), (int(round((a - x0) * fator)), int(round((b - y0) * fator))))

def _fatias_pagode():
    if "fat" in _C: return _C["fat"]
    im = _img("pagode"); ys = [int(y) for y in _cal()["pagode"]["andares_y"]]; bb = im.getbbox()
    cortes = [bb[3] + 2] + ys            # base | andar0 | ... | andar4 | (ponta)
    fat = []
    for k in range(len(cortes)):
        y1 = cortes[k]; y0 = cortes[k + 1] if k + 1 < len(cortes) else bb[1] - 2
        fat.append((im.crop((bb[0], y0, bb[2], y1)), bb[0], y0))
    _C["fat"] = fat; return fat

def _rachaduras(d, cx, cy, larg, k, seed=4):
    import random
    r = random.Random(seed); n = 7; pts = []
    for i in range(n + 1):
        x = cx - larg / 2 + larg * i / n; pts.append((x, cy + r.uniform(-26, 26)))
    m = max(2, int(len(pts) * min(1, k)))
    d.line(pts[:m], fill=(25, 18, 15, 255), width=9, joint="curve")
    for i in range(1, m - 1, 2):
        x, y = pts[i]; L = 60 + 80 * k; d.line([(x, y), (x + r.uniform(-30, 30), y - L * .6), (x + r.uniform(-40, 40), y - L)], fill=(25, 18, 15, 255), width=6)
        d.line([(x, y), (x + r.uniform(-30, 30), y + L * .5)], fill=(25, 18, 15, 255), width=5)

def cen_asakusa_anim(p):
    modo = p.get("modo", "parado")
    if modo == "parado":
        return Image.open(os.path.join(FUNDOS, "asakusa", "asakusa_alto_dia.jpg")).convert("RGBA").resize((1620, 2880)), None
    base = _img("base").copy(); cal = _cal(); fat = _fatias_pagode(); torre = _img("torre"); frente = _img("frente")
    tb = torre.getbbox(); qx, qy = cal["torre"]["quebra"]
    amp = p.get("amp", 26); ampt = p.get("amp_torre", 5); rach = p.get("rachar"); q = p.get("queda")
    def dyn(fr, t, w2s, fator, lt):
        w = 1.0 if modo != "queda" else 1.0
        # pagode: cada andar balanca para o lado contrario do vizinho (cobra), a ponta segue o ultimo andar
        for k, (im, ox, oy) in enumerate(fat):
            if k == 0: dx = 0
            else:
                kk = min(k, len(fat) - 2); dx = amp * (.45 + .55 * kk / (len(fat) - 2)) * math.sin(lt * 7.0 + kk * math.pi) * w
            _compor(fr, w2s, fator, im, ox + dx, oy)
        # torre: rigida, tremor curto; rachaduras; topo caindo
        dxt = ampt * math.sin(lt * 23) + ampt * .6 * math.sin(lt * 37)
        if q and lt >= q.get("em", 0):
            kq = min(1, (lt - q["em"]) / q.get("dur", 1.5)); kq2 = kq * kq
            th = q.get("th0", 0) + (q.get("th1", 50) - q.get("th0", 0)) * kq2
            dy = q.get("dy0", 0) + (q.get("dy1", 900) - q.get("dy0", 0)) * kq2; dxq = q.get("dx1", 0) * kq
        elif q:
            th, dy, dxq = q.get("th0", 0), q.get("dy0", 0), 0
        if q:
            baixo = torre.crop((tb[0], int(qy), tb[2], tb[3])); _compor(fr, w2s, fator, baixo, tb[0] + dxt, int(qy))
            topo = torre.crop((tb[0], tb[1], tb[2], int(qy) + 6)); pad = 700
            tela = Image.new("RGBA", (topo.width + 2 * pad, topo.height + 2 * pad)); tela.alpha_composite(topo, (pad, pad))
            piv = (pad + (qx - tb[0]) + 90, pad + topo.height)
            tela = tela.rotate(-th, resample=Image.BICUBIC, center=piv)
            _compor(fr, w2s, fator, tela, tb[0] - pad + dxt + dxq, tb[1] - pad + dy)
        else:
            _compor(fr, w2s, fator, torre, dxt, 0)
        if rach:
            k = min(1, max(0, (lt - rach[0]) / max(.1, rach[1] - rach[0])))
            if k > 0 or q:
                cam = Image.new("RGBA", (500, 400)); _rachaduras(ImageDraw.Draw(cam), 250, 200, 230, 1 if q else k)
                _compor(fr, w2s, fator, cam, qx - 250 + dxt, qy - 200)
        _compor(fr, w2s, fator, frente, 0, 0)
    return base, dyn

# ---------------- diagrama (pergaminho com o corte do pagode) ----------------
def cen_diagrama(p):
    bg = Image.open(os.path.join(FUNDOS, "oriente", "oriente_close_mesa_dia.jpg")).convert("RGBA").resize((1620, 2880))
    bg = bg.filter(ImageFilter.GaussianBlur(10)); modo = p.get("modo", "solto")
    PW, PH, OX, OY = 1180, 1560, 220, 380
    papel = Image.new("RGBA", (PW, PH)); d = ImageDraw.Draw(papel)
    d.rectangle((0, 40, PW - 1, PH - 1), fill=(244, 232, 200, 255), outline=(30, 25, 20, 255), width=12)
    for i in range(1, 12): d.line([(30, 40 + i * 125), (PW - 30, 40 + i * 125)], fill=(225, 210, 175, 255), width=3)
    d.rounded_rectangle((-20 + 20, 0, PW - 20, 64), 30, fill=(120, 70, 40, 255), outline=(25, 20, 15, 255), width=10)
    d.rectangle((40, PH - 120, PW - 40, PH - 70), fill=(150, 145, 138, 255), outline=(25, 25, 25, 255), width=9)  # base de pedra
    bg.alpha_composite(papel, (OX, OY))
    N, H0, WB = 5, 205, 560; yb = OY + PH - 120
    def desenha(fr, w2s, fator, lt):
        im = Image.new("RGBA", (PW, PH)); d = ImageDraw.Draw(im); cx = PW / 2; base = PH - 120
        dxs = []
        for k in range(N):
            if modo in ("balanca", "pilar"):
                amp = 46 if modo == "balanca" else 30
                dxs.append(amp * (.45 + .55 * k / (N - 1)) * math.sin(lt * 5.5 + k * math.pi))
            else: dxs.append(0)
        # pilar central (shinbashira): passa pelo meio de todos os andares
        topo_y = base - N * (H0 + 42) - 40
        if modo == "solto": pts = [(cx + math.sin(lt * 3.2) * 34 * (1 - (base - y) / (base - topo_y + 1)), y) for y in range(int(base - 10), int(topo_y) - 1, -40)]
        else: pts = [(cx, base - 10)] + [(cx + dxs[k] * .55, base - (k + .5) * (H0 + 42)) for k in range(N)] + [(cx + dxs[-1] * .6, topo_y)]
        if modo == "pilar": d.line(pts, fill=(255, 215, 60, 255), width=64, joint="curve")
        d.line(pts, fill=(25, 18, 15, 255), width=42, joint="curve"); d.line(pts, fill=(110, 65, 35, 255), width=28, joint="curve")
        tx, ty = pts[-1]
        for j in range(6): d.ellipse((tx - 30 + j, ty - 30 - j * 34, tx + 30 - j, ty - 6 - j * 34), fill=(200, 160, 70, 255), outline=(25, 20, 15, 255), width=6)
        for k in range(N):
            w = WB - k * 62; y1 = base - k * (H0 + 42); y0 = y1 - H0; dx = dxs[k]
            if modo == "monta":
                tk = .15 + k * .32; kk = min(1, max(0, (lt - tk) / .28))
                if kk <= 0: continue
                y0 -= (1 - kk) ** 2 * 260; y1 -= (1 - kk) ** 2 * 260
            x0, x1 = cx - w / 2 + dx, cx + w / 2 + dx
            d.rectangle((x0, y1 - 26, x1, y1), fill=(150, 95, 55, 255), outline=(25, 20, 15, 255), width=8)       # piso
            for xa in (x0, x1 - 34): d.rectangle((xa, y0, xa + 34, y1 - 26), fill=(200, 50, 45, 255), outline=(25, 20, 15, 255), width=7)  # paredes
            rw = w + 190; d.polygon([(cx + dx - rw / 2 - 30, y0 + 8), (cx + dx - rw / 2 + 60, y0 - 42), (cx + dx + rw / 2 - 60, y0 - 42), (cx + dx + rw / 2 + 30, y0 + 8),
                                     (cx + dx + rw / 2 - 40, y0 - 4), (cx + dx - rw / 2 + 40, y0 - 4)], fill=(70, 85, 105, 255), outline=(25, 20, 15, 255))
            d.line([(cx + dx - rw / 2 - 30, y0 + 8), (cx + dx - rw / 2 + 60, y0 - 42), (cx + dx + rw / 2 - 60, y0 - 42), (cx + dx + rw / 2 + 30, y0 + 8)], fill=(25, 20, 15, 255), width=8)
            if modo == "balanca" and k > 0:
                v = math.cos(lt * 5.5 + k * math.pi); s = 1 if v > 0 else -1; ax = x1 + 70 if s > 0 else x0 - 70; ay = (y0 + y1) / 2
                d.polygon([(ax - s * 40, ay - 18), (ax + s * 10, ay - 18), (ax + s * 10, ay - 38), (ax + s * 50, ay), (ax + s * 10, ay + 38), (ax + s * 10, ay + 18), (ax - s * 40, ay + 18)],
                          fill=(230, 60, 40, 255), outline=(25, 20, 15, 255))
        _compor(fr, w2s, fator, im, OX, OY)
    return bg, (lambda fr, t, w2s, fator, lt=0: desenha(fr, w2s, fator, lt))

def prop_tronco(p):
    h, w = p.get("h", 760), p.get("w", 120); im = Image.new("RGBA", (w + 40, h + 40)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 30, w + 20, h + 20), 26, fill=(140, 90, 50, 255), outline=(22, 18, 15, 255), width=9)
    for i in range(6): x = 34 + i * (w - 20) / 5; d.line([(x, 60), (x + 6, h)], fill=(105, 65, 35, 255), width=6)
    d.ellipse((20, 14, w + 20, 54), fill=(205, 160, 105, 255), outline=(22, 18, 15, 255), width=8)
    d.ellipse((w / 2, 26, w / 2 + 40, 42), outline=(150, 105, 60, 255), width=4)
    return im

CENARIOS = {"asakusa_anim": cen_asakusa_anim, "diagrama": cen_diagrama}
PROPS = {"tronco": prop_tronco}
