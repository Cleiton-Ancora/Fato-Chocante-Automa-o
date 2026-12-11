"""Capa de alto CTR (16:9, 1280x720), so por codigo. Padrao: 2 ou 3 PAINEIS do mesmo personagem em close (antes/depois ou escada),
rosto grande e expressivo, 1-3 palavras por painel em fonte condensada (branco, contorno preto) com o NUMERO em amarelo,
cores saturadas e contraste frio x quente entre paineis, brilho atras do rosto. Sem celular/UI como protagonista.
Uso:  from capa_ctr import montar ; montar(paineis, saida, ...)   (docs/padrao-capas.md)
paineis = [{"rotulo": "1x", "destaque": True, "fundo": [20,60,150] | {"tipo":"placa3d","nome":..,"angulo":"frente","hora":"dia"},
            "ator": {...campos do ator do motor... expr, pose, roupa...}, "brilho": [255,200,60], "zoom": 2.0, "dy": -190}, ...]
Pode ser usada no vertical tambem (lado=\"v\") para capas de Shorts quando houver."""
import os, json, importlib.util, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
AQUI = os.path.dirname(os.path.abspath(__file__))
AMARELO, BRANCO, PRETO = (255, 214, 40), (255, 255, 255), (10, 10, 20)
FONTES = ["/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf", "/usr/share/fonts/truetype/google-fonts/Poppins-Black.ttf"]

def _fonte(t): return next(ImageFont.truetype(p, t) for p in FONTES if os.path.exists(p))

def _painel(p, tmp, i):
    fundo = p.get("fundo", [20, 60, 150]); cen = {"tipo": "cor", "cor": fundo} if isinstance(fundo, list) else fundo
    ator = dict({"x": 960, "y": 1500, "escala": 1.4}, **p["ator"])
    cfg = {"sem_audio": True, "duracao": 4, "roteiro": "capa", "legenda": "nenhuma", "v4": True,
           "extras": os.path.join(AQUI, "extras_placas_3d.py"),
           "shots": [{"inicio": 0, "cenario": cen, "camera": {"de": {"ator": 0, "parte": "rosto", "zoom": p.get("zoom", 2.4)},
                                                              "para": {"ator": 0, "parte": "rosto", "zoom": p.get("zoom", 2.4)}}, "atores": [ator]}]}
    arq = os.path.join(tmp, f"p{i}.json"); json.dump(cfg, open(arq, "w", encoding="utf-8"), ensure_ascii=False)
    spec = importlib.util.spec_from_file_location("m16", os.path.join(AQUI, "motor_16x9.py")); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    c, dur, leg, shots, *_ = m.preparar(arq)
    return m.quadro(c, leg, shots, 3.0).convert("RGB")

def _brilho(im, cor, cx, cy, raio):
    g = Image.new("L", im.size, 0); ImageDraw.Draw(g).ellipse((cx - raio, cy - raio, cx + raio, cy + raio), fill=95)
    g = g.filter(ImageFilter.GaussianBlur(raio * .45)); return Image.composite(Image.new("RGB", im.size, tuple(cor)), im, g)

def _texto(d, xy, txt, tam, cor, anchor="ma", contorno=None):
    f = _fonte(tam); d.text(xy, txt, font=f, fill=cor, anchor=anchor, stroke_width=contorno or max(8, tam // 11), stroke_fill=PRETO)

def montar(paineis, saida, W=1280, H=720, sat=1.18, con=1.08, tmp="_capa"):
    saida, tmp = os.path.abspath(saida), os.path.abspath(tmp); cwd = os.getcwd(); os.makedirs(tmp, exist_ok=True); n = len(paineis); out = Image.new("RGB", (W, H)); lw = W // n
    for i, p in enumerate(paineis):
        fr = _painel(p, tmp, i); os.chdir(cwd); fr = fr.resize((int(fr.width * H / fr.height), H), Image.LANCZOS)
        if p.get("brilho"): fr = _brilho(fr, p["brilho"], fr.width // 2, int(H * .52), int(H * .55))
        x0 = fr.width // 2 - lw // 2; faixa = fr.crop((x0, 0, x0 + lw, H)); ds = p.get("desce", int(H * .17))  # abre espaco p/ o titulo sobre a cabeca
        if ds: topo = faixa.crop((0, 0, lw, 6)).resize((lw, ds)); nova = Image.new("RGB", (lw, H)); nova.paste(topo, (0, 0)); nova.paste(faixa.crop((0, 0, lw, H - ds)), (0, ds)); faixa = nova
        out.paste(faixa, (i * lw, 0))
    d = ImageDraw.Draw(out)
    for i in range(1, n): d.rectangle((i * lw - 4, 0, i * lw + 4, H), fill=PRETO)  # divisorias
    for i, p in enumerate(paineis):  # rotulo grande no topo de cada painel
        txt = p["rotulo"]; tam = p.get("tam", 130 if n == 2 else 112)
        while _fonte(tam).getlength(txt) > lw - 24 and tam > 50: tam -= 6
        _texto(d, (i * lw + lw // 2, 16), txt, tam, AMARELO if p.get("destaque") else BRANCO)
    out = ImageEnhance.Color(out).enhance(sat); out = ImageEnhance.Contrast(out).enhance(con)
    os.chdir(cwd); out.save(saida, quality=90); return saida
