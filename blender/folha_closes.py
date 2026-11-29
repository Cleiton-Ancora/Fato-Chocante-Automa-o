"""folha de conferencia dos closes: 1 linha por cenario (close_mesa dia/noite, close_chao dia/noite) com o ponto do objeto marcado.
Uso: python3 folha_closes.py <pasta_closes|fundos> <saida.jpg> [largura]"""
import sys, os, glob, json
from PIL import Image, ImageDraw
pasta, saida = sys.argv[1], sys.argv[2]; larg = int(sys.argv[3]) if len(sys.argv) > 3 else 160
cens = sorted(d for d in os.listdir(pasta) if glob.glob(f"{pasta}/{d}/{d}_close_*"))
H = int(larg * 16 / 9); per = 2 if len(cens) > 8 else 1; rows = (len(cens) + per - 1) // per
F = Image.new("RGB", (per * (larg * 4 + 50) + 10, (H + 22) * rows + 10), "white"); d = ImageDraw.Draw(F)
for i, c in enumerate(cens):
    cal = {}
    for nm in ("closes.json", "calibracao.json"):
        if os.path.exists(f"{pasta}/{c}/{nm}"): cal.update(json.load(open(f"{pasta}/{c}/{nm}")))
    ox = (i % per) * (larg * 4 + 50); oy = (i // per) * (H + 22)
    for j, (k, h) in enumerate((("close_mesa", 0), ("close_mesa", 1), ("close_chao", 0), ("close_chao", 1))):
        fs = sorted(glob.glob(f"{pasta}/{c}/{c}_{k}_*"))
        fs = [f for f in fs if f.endswith((".png", ".jpg"))]
        hs = ["dia", "noite"] if any("_dia." in f for f in fs) else ["entardecer", "noite"]
        p = [f for f in fs if f"_{hs[h]}." in f]
        if not p: continue
        im = Image.open(p[0]).convert("RGB").resize((larg, H)); di = ImageDraw.Draw(im)
        if k in cal:
            x, y = cal[k][0]["pe"]; s = larg / 1620; di.ellipse((x * s - 4, y * s - 4, x * s + 4, y * s + 4), outline=(0, 255, 0), width=2)
        F.paste(im, (10 + ox + j * (larg + 10), 20 + oy))
    d.text((10 + ox, 5 + oy), c, fill="black")
F.save(saida, quality=88)
