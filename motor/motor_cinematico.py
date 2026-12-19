#!/usr/bin/env python3
"""Motor cinematico - Fato Chocante (modelo "historia com virada", engenharia reversa @RicksClips3000).
Tudo desenhado por codigo (Pillow) quadro a quadro. Camera virtual com push-in/pan/rotacao,
transicoes (corte, whip, dissolve, flash), bonecos "cabeca branca" com expressoes, VFX e legenda 1-2 palavras.

Uso: python3 motor_cinematico.py projeto.json saida.mp4
V2 (28/11/2026, comparacao com 5 videos do canal): legenda 66 px; saturacao/contraste; "expr_em"/"pose_em" por ator;
props com "frente": true (primeiro plano com paralaxe/desfoque); vfx "linhas" (impacto|velocidade); camera "parte": "busto";
camera parada vira push-in; utilitario contorno(im) para o extras.py.
V3 (28/11/2026, Bloco 5): boca sincronizada por silaba (palavras.json) quando "fala"/"fala_em" ativo; "olhar_em"
(virar a cabeca animado, com leve inclinacao) e "gira"/"gira_em" (inclinacao da cabeca em graus); poses novas
coca_cabeca, dedo_riste, maos_rosto, comemora; vfx de climax fogo, fumaca, onda, desabamento (+ SFX automaticos).
Planos que nao usam os recursos novos renderizam identicos ao V2 (teste de regressao no Semmelweis).
V3.1 (28/11/2026, Bloco 6): "ancora": "<angulo>:<i>" (ou "<i>", ou "close_mesa") em atores e props -> x/y/escala pela
calibracao do fundo 3D (o extras.py registra ANCORA(cenario, ancora) -> dict); x/y/escala explicitos no ator vencem;
"ancora_dx"/"ancora_dy" deslocam, "escala_k" multiplica, "para_ancora" da o destino de quem anda. Camera limitada as
bordas do fundo nos planos placa3d (sem faixa preta; "limitar_camera": false desliga; true liga em qualquer cenario).
V4 (29/11/2026, 2a comparacao com os 5 videos do canal): liga com "v4": true no projeto.json (sem ele = V3.1 identico).
Camera viva (dolly + deriva lateral quando o plano se move pouco, tremido de mao, "entrada": "snap"); transicoes sem
corte seco ("viagem" = zoom atravessando, "deslize" = pan lateral com borrao; auto pelo cenario); "look" por plano ou
"arco": [[t, "dia|entardecer|noite|tempestade|fogo|interior"], ...] (tom sombra/luz, bloom, raios de luz; fundo placa3d
vira noite sozinho); atuacao (balanco, cabeca balanca ao falar, "pop" na troca de expressao/pose, inclinacao nos gestos);
boneco integrado a luz da cena (tinta ambiente + luz de recorte); desfoque de fundo automatico pelo zoom; gestos de acao
martela, serra, ergue, empurra_forte, corre; -14 LUFS. Opcoes em "v4_cfg". Auditoria: motor/auditoria_v4.py.
Overlays (06/12/2026, opcional): "overlays": [...] no plano -> celular/app animado e contador grande (motor/overlays.py);
plano sem a chave renderiza identico.
Extensao por video: "extras": "extras.py" no projeto.json; o arquivo pode registrar
CENARIOS[nome] = func(p) -> (Image RGBA 1620x2880, dyn ou None) e PROPS[nome] = func(p) -> Image RGBA.
"""
import json, math, os, random, re, subprocess, sys, importlib.util
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops, ImageEnhance

W, H, FPS = 1080, 1920, 30
S = 1.5                      # escala do mundo (mundo = 1620x2880, coordenadas do projeto em 1080x1920)
WW, WH = int(W * S), int(H * S)
Y_LEGENDA = 1350             # ~70% da altura (medido na referencia: faixa 69-72%)
TRACO = 1.0                  # V6: multiplicador da espessura do traco do boneco (ficha/Gemini: traco grosso e uniforme)
LIMB = 1.0; OLHO = 1.0       # V6 estilo capsula: membros e olhos maiores (boneco 'fofinho' das referencias)
ALT_CORPO = 330; PERNA = 170   # V6: tronco mais curto e perna curta (cabeca ~30% da altura, boneco 'fofinho' das referencias)
LARG_CORPO = 210             # V6: corpo mais cheio (capsula gordinha)
SOMBRA_A = 90; SOMBRA_CONTATO = False   # V6: sombra de contato escura sob os pes
LEG_TAM_REF = 100   # largura por caractere medida nos modelos ~1,5x a da legenda padrao (66)
LEG_REF = False   # V6 opcional (legenda_estilo: "ref"): 1 palavra, branca, minuscula, sem destaque - medido em 2 modelos reais (19/12/2026)
LEG_CAIXA_ALTA = False; LEG_SEM_PONTUACAO = False; LEG_TAM_V6 = 94   # V6: legenda grande, caixa alta, sem pontuacao final
V6_LIMPO = False            # V6: visual limpo das referencias (personagem flat sem luz 3D, bloom/raios fracos, cena mais clara)
LUZ_FOGO = False             # V6: luz laranja oscilante do fogo tingindo cenario e personagens
TAM_LEGENDA = 66             # medido na referencia: altura do texto ~48 px em 1920 (V2, 28/11/2026)

# ---------------- utilidades ----------------
def fonte(t, peso="Bold"):
    for p in [f"/usr/share/fonts/truetype/google-fonts/Poppins-{peso}.ttf",
              "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, t)
    return ImageFont.load_default()

def lerp(a, b, k): return a + (b - a) * k
def lerpc(a, b, k): return tuple(int(lerp(x, y, k)) for x, y in zip(a, b))
def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def ease(k, tipo="inout"):
    k = clamp(k)
    if tipo == "linear": return k
    if tipo == "out": return 1 - (1 - k) ** 3
    if tipo == "in": return k ** 3
    if tipo == "out2": return 1 - (1 - k) ** 2   # V4: arranca rapido e assenta (camera da referencia)
    return 3 * k * k - 2 * k * k * k

def gradiente_v(w, h, c1, c2):
    g = Image.new("RGB", (1, 256))
    for y in range(256): g.putpixel((0, y), lerpc(c1, c2, y / 255))
    return g.resize((w, h), Image.BILINEAR).convert("RGBA")

def brilho(img, cx, cy, r, cor, forca=160):
    """luz suave (glow) somada - da o aspecto 'render 3D'"""
    r = max(4, int(r)); pad = r; sz = r * 2 + pad * 2
    m = Image.new("L", (sz // 4, sz // 4), 0)
    ImageDraw.Draw(m).ellipse((pad // 4, pad // 4, (pad + r * 2) // 4, (pad + r * 2) // 4), fill=forca)
    m = m.filter(ImageFilter.GaussianBlur(r / 10)).resize((sz, sz), Image.BILINEAR)
    lay = Image.new("RGBA", (sz, sz), tuple(cor) + (0,)); lay.putalpha(m)
    x0, y0 = int(cx - r - pad), int(cy - r - pad)
    bx = max(0, -x0); by = max(0, -y0)
    lay = lay.crop((bx, by, min(sz, img.width - x0), min(sz, img.height - y0)))
    if lay.width > 0 and lay.height > 0: img.alpha_composite(lay, (x0 + bx, y0 + by))

def sombra_chao(img, cx, cy, rx, ry, a=110):
    m = Image.new("L", (rx * 2 + 40, ry * 2 + 40), 0)
    ImageDraw.Draw(m).ellipse((20, 20, rx * 2 + 20, ry * 2 + 20), fill=a)
    m = m.filter(ImageFilter.GaussianBlur(12))
    lay = Image.new("RGBA", m.size, (0, 0, 0, 0)); lay.putalpha(m)
    img.alpha_composite(lay, (int(cx - rx - 20), int(cy - ry - 20)))

def vinheta(w, h, forca=150):
    m = Image.new("L", (w // 8, h // 8), 0); d = ImageDraw.Draw(m)
    d.ellipse((-w // 40, -h // 60, w // 8 + w // 40, h // 8 + h // 60), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(w // 50)).resize((w, h), Image.BILINEAR)
    m = m.point(lambda v: int((255 - v) * forca / 255))
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); lay.putalpha(m)
    return lay

def contorno(im, larg=6, cor_=(22, 22, 26)):
    """V2: contorno preto em volta de uma camada RGBA (estilo cel-shading da referencia). Usar em props/camadas do extras.py."""
    a = im.split()[3].point(lambda v: 255 if v > 40 else 0)
    borda = a.filter(ImageFilter.MaxFilter(larg * 2 + 1))
    out = Image.new("RGBA", im.size, cor_ + (0,)); out.putalpha(borda)
    out.alpha_composite(im); return out

def cor(c, padrao=(200, 200, 200)):
    if c is None: return padrao
    return tuple(c) if not isinstance(c, str) else PALETA.get(c, padrao)

PALETA = {"azul": (40, 70, 160), "azul_royal": (35, 80, 200), "vermelho": (190, 40, 45), "verde": (40, 130, 70),
          "amarelo": (235, 185, 40), "laranja": (230, 120, 40), "roxo": (110, 60, 150), "marrom": (110, 70, 40),
          "branco": (245, 245, 245), "preto": (30, 30, 35), "cinza": (120, 125, 135), "bege": (215, 190, 150),
          "dourado": (220, 170, 50), "teal": (30, 130, 130)}

# ---------------- cenarios (mundo 1620x2880) ----------------
LUZES = {"quente": ((255, 200, 140), (60, 30, 20)), "fria": ((150, 190, 255), (15, 20, 50)),
         "dia": ((255, 245, 225), (40, 40, 50)), "noite": ((110, 140, 230), (8, 10, 30)),
         "por_do_sol": ((255, 160, 90), (60, 25, 50))}

def _piso_perspectiva(img, y0, c1, c2, linhas=14, tipo="tabuas"):
    d = ImageDraw.Draw(img); h = WH - y0; vx = WW / 2
    img.alpha_composite(gradiente_v(WW, h, c1, c2), (0, y0))
    esc = lerpc(c2, (0, 0, 0), .35)
    if tipo in ("tabuas", "trilhos"):
        for i in range(-linhas, linhas + 1):
            x_base = vx + i * WW / linhas * 1.6
            d.line([(vx + i * 40, y0), (x_base, WH)], fill=esc + (120,), width=3)
    if tipo in ("ladrilho", "tabuas"):
        for j in range(1, 16):
            k = (j / 16) ** 2.2; y = y0 + k * h
            d.line([(0, y), (WW, y)], fill=esc + (90 if tipo == "ladrilho" else 50,), width=3)

def cen_interior(p):
    luz = LUZES.get(p.get("luz", "quente"), LUZES["quente"])
    parede = cor(p.get("parede"), (170, 60, 55)); piso = cor(p.get("piso"), (120, 80, 50))
    img = gradiente_v(WW, WH, lerpc(parede, luz[1], .45), lerpc(parede, (0, 0, 0), .15))
    d = ImageDraw.Draw(img); hor = int(WH * p.get("horizonte", .62))
    # paineis / colunas
    for i in range(5):
        x = 80 + i * 370
        d.rounded_rectangle((x, 300, x + 260, hor - 120), 24, fill=lerpc(parede, (255, 255, 255), .08) + (255,),
                            outline=lerpc(parede, (0, 0, 0), .35) + (255,), width=8)
    if p.get("janela", True):
        jx = WW // 2
        d.rounded_rectangle((jx - 230, 380, jx + 230, 1180), 230, fill=lerpc(luz[0], (255, 255, 255), .3) + (255,),
                            outline=(60, 40, 30, 255), width=16)
        d.line([(jx, 400), (jx, 1170)], fill=(60, 40, 30, 255), width=12)
        d.line([(jx - 220, 800), (jx + 220, 800)], fill=(60, 40, 30, 255), width=12)
        brilho(img, jx, 800, 650, luz[0], 120)
    if p.get("luminaria"):
        for x in (300, WW - 300):
            d.ellipse((x - 30, 900, x + 30, 960), fill=(255, 220, 150, 255)); brilho(img, x, 930, 260, (255, 200, 120), 200)
    _piso_perspectiva(img, hor, lerpc(piso, luz[0], .2), lerpc(piso, (0, 0, 0), .35), tipo=p.get("tipo_piso", "tabuas"))
    if p.get("tapete"):
        tc = cor(p.get("tapete"), (150, 30, 40))
        d.polygon([(WW / 2 - 140, hor), (WW / 2 + 140, hor), (WW / 2 + 520, WH), (WW / 2 - 520, WH)], fill=tc + (255,))
    return img, None

def cen_exterior(p):
    luz = p.get("luz", "dia")
    ceus = {"dia": ((95, 160, 235), (200, 225, 250)), "por_do_sol": ((90, 60, 140), (255, 170, 100)),
            "noite": ((10, 15, 45), (40, 60, 120)), "tempestade": ((30, 35, 60), (80, 90, 120))}
    c1, c2 = ceus.get(luz, ceus["dia"]); hor = int(WH * p.get("horizonte", .55))
    img = gradiente_v(WW, hor, c1, c2); base = Image.new("RGBA", (WW, WH)); base.alpha_composite(img); img = base
    d = ImageDraw.Draw(img)
    if luz == "noite":
        rnd = random.Random(3)
        for _ in range(120): x, y = rnd.randint(0, WW), rnd.randint(0, hor - 200); d.ellipse((x, y, x + 5, y + 5), fill=(255, 255, 230, 220))
        d.ellipse((1150, 260, 1330, 440), fill=(245, 245, 225, 255)); brilho(img, 1240, 350, 300, (200, 210, 255), 120)
    elif luz in ("dia", "por_do_sol"):
        sx, sy = (1200, 420) if luz == "dia" else (WW // 2, hor - 120)
        d.ellipse((sx - 110, sy - 110, sx + 110, sy + 110), fill=(255, 245, 200, 255)); brilho(img, sx, sy, 520, (255, 220, 150), 190)
        rnd = random.Random(7)
        for _ in range(6):
            x, y = rnd.randint(-100, WW), rnd.randint(150, hor - 350)
            for k in range(4): d.ellipse((x + k * 70, y - (k % 2) * 40, x + k * 70 + 170, y + 110), fill=(255, 255, 255, 200))
    # colinas em camadas (profundidade)
    terra = cor(p.get("terra"), (90, 150, 70))
    for i, (amp, off, dk) in enumerate([(90, 0, .45), (130, 140, .25), (0, 260, 0)]):
        cc = lerpc(terra, c2, dk) if luz != "noite" else lerpc(terra, (10, 15, 45), .6 + dk / 2)
        pts = [(0, WH)] + [(x, hor - 120 + off + amp * math.sin(x / 260 + i * 2)) for x in range(0, WW + 41, 40)] + [(WW, WH)]
        d.polygon(pts, fill=cc + (255,))
    if p.get("caminho"):
        d.polygon([(WW / 2 - 40, hor + 200), (WW / 2 + 40, hor + 200), (WW / 2 + 420, WH), (WW / 2 - 420, WH)],
                  fill=lerpc(cor(p.get("caminho"), (200, 170, 120)), c2, .1) + (255,))
    return img, None

def cen_spot(p):  # sala escura com lampada (V5): foco no personagem
    base = cor(p.get("parede"), (40, 45, 40))
    img = gradiente_v(WW, WH, lerpc(base, (0, 0, 0), .5), lerpc(base, (0, 0, 0), .2)); d = ImageDraw.Draw(img)
    hor = int(WH * .66)
    for r in range(9, 0, -1):  # alvo concentrico no chao
        cc = (200, 160, 110) if r % 2 else (60, 40, 30)
        d.ellipse((WW / 2 - r * 110, hor + 330 - r * 38, WW / 2 + r * 110, hor + 330 + r * 38), fill=cc + (255,))
    d.line([(WW / 2, 0), (WW / 2, 230)], fill=(20, 20, 20, 255), width=6)
    d.ellipse((WW / 2 - 35, 220, WW / 2 + 35, 300), fill=(255, 235, 170, 255))
    brilho(img, WW / 2, 260, 700, (255, 210, 140), 150)
    return img, None

def cen_mar(p):
    luz = p.get("luz", "dia"); hor = int(WH * p.get("horizonte", .45))
    img, _ = cen_exterior({"luz": luz, "horizonte": .45, "terra": (30, 80, 160)})
    agua = (25, 90, 190) if luz != "noite" and luz != "tempestade" else (15, 40, 110)
    ImageDraw.Draw(img).rectangle((0, hor, WW, WH), fill=agua + (255,))
    img.alpha_composite(gradiente_v(WW, WH - hor, lerpc(agua, (255, 255, 255), .25), lerpc(agua, (0, 0, 0), .4)), (0, hor))
    altura = p.get("ondas", 1.0)
    def dyn(fr, t, w2s, z, lt=0):
        d = ImageDraw.Draw(fr)
        for j in range(6):
            yb = hor + 120 + j * 260
            pts = []
            for x in range(-60, WW + 61, 60):
                y = yb + math.sin(x / (150 + j * 30) + t * (1.4 + j * .2) + j) * (18 + j * 9) * altura
                pts.append(w2s(x, y))
            c = lerpc(agua, (255, 255, 255), .15 + j * .05)
            d.line(pts, fill=c + (255,), width=max(2, int(6 * z)))
    return img, dyn

def cen_cor(p):
    c = cor(p.get("cor"), (60, 70, 90)); img = gradiente_v(WW, WH, lerpc(c, (255, 255, 255), .15), lerpc(c, (0, 0, 0), .4))
    return img, None

CENARIOS = {"interior": cen_interior, "exterior": cen_exterior, "spot": cen_spot, "mar": cen_mar, "cor": cen_cor}

# ---------------- props genericos ----------------
def prop_caixa(p):
    w, h = p.get("w", 300), p.get("h", 240); c = cor(p.get("cor"), (170, 120, 70))
    im = Image.new("RGBA", (w + 20, h + 20)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, w + 10, h + 10), 18, fill=c + (255,), outline=(25, 25, 25, 255), width=8)
    d.rectangle((10, h * .45, w + 10, h * .55), fill=lerpc(c, (0, 0, 0), .25) + (255,))
    return im

def prop_placa(p):  # placa/papel com texto (jornal, aviso) - texto curto em pt-BR
    f = fonte(p.get("tam", 56)); t = p.get("texto", "")
    linhas = t.split("\\n") if "\\n" in t else t.split("\n")
    w = max(int(f.getlength(l)) for l in linhas) + 80; h = len(linhas) * (f.size + 14) + 70
    im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 14, fill=cor(p.get("cor"), (245, 235, 210)) + (255,), outline=(30, 30, 30, 255), width=7)
    for i, l in enumerate(linhas):
        d.text((w / 2, 40 + i * (f.size + 14) + f.size / 2), l, font=f, fill=cor(p.get("cor_texto"), (30, 30, 30)), anchor="mm")
    return im.rotate(p.get("rot", 0), expand=True, resample=Image.BICUBIC)

def prop_imagem(p):
    im = Image.open(p["arquivo"]).convert("RGBA")
    if p.get("largura"): im = im.resize((p["largura"], int(im.height * p["largura"] / im.width)), Image.LANCZOS)
    return im

def prop_sprite(p):
    """sprite por codigo (overlays._spr_get): trem_lado | trem_frente | ave (2 quadros de asa); com sombreado vertical. Opt-in."""
    import importlib.util
    sp = importlib.util.spec_from_file_location("overlays", os.path.join(os.path.dirname(os.path.abspath(__file__)), "overlays.py"))
    ov_ = importlib.util.module_from_spec(sp); sp.loader.exec_module(ov_)
    def sombrear(im):
        im = im.copy(); w, h = im.size; g = Image.linear_gradient("L").resize((w, h)).point(lambda v: int(255 - v * .30))
        rgb = Image.merge("RGB", [ImageChops.multiply(c, g) for c in im.convert("RGB").split()]); rgb.putalpha(im.split()[3]); return rgb
    if p["obj"] == "ave":
        p["_img2"] = sombrear(ov_._spr_get("ave_baixo")); return sombrear(ov_._spr_get("ave_cima"))
    return sombrear(ov_._spr_get(p["obj"]))

PROPS = {"caixa": prop_caixa, "placa": prop_placa, "imagem": prop_imagem, "sprite": prop_sprite}

# ---------------- boneco "cabeca branca" ----------------
CHAPEUS = ("nenhum", "cabelo", "chef", "capitao", "coroa", "bone", "cartola", "coco", "capacete", "imperador", "bandana")

def _chapeu(d, img, tipo, cx, cy, r, c):
    k = (25, 25, 30, 255); lw = max(4, int(r * .06))
    if tipo == "cabelo":
        d.chord((cx - r * 1.04, cy - r * 1.06, cx + r * 1.04, cy + r * .5), 180, 360, fill=c + (255,), outline=k, width=lw)
        d.polygon([(cx - r, cy - r * .2), (cx - r * .3, cy - r * .55), (cx + r * .2, cy - r * .35), (cx + r, cy - r * .2),
                   (cx + r, cy - r * .5), (cx - r, cy - r * .5)], fill=c + (255,))
    elif tipo == "chef":
        d.rounded_rectangle((cx - r * .75, cy - r * 1.55, cx + r * .75, cy - r * .7), int(r * .15), fill=(250, 250, 250, 255), outline=k, width=lw)
        for dx in (-.5, 0, .5): d.ellipse((cx + dx * r - r * .5, cy - r * 2.1, cx + dx * r + r * .5, cy - r * 1.3), fill=(250, 250, 250, 255), outline=k, width=lw)
        d.rectangle((cx - r * .7, cy - r * 1.5, cx + r * .7, cy - r * .75), fill=(250, 250, 250, 255))
    elif tipo == "capitao":
        d.polygon([(cx - r * 1.3, cy - r * .55), (cx, cy - r * 1.55), (cx + r * 1.3, cy - r * .55)], fill=c + (255,), outline=k)
        d.line([(cx - r * 1.3, cy - r * .55), (cx + r * 1.3, cy - r * .55)], fill=(230, 190, 60, 255), width=lw * 2)
        d.ellipse((cx - r * .2, cy - r * 1.05, cx + r * .2, cy - r * .65), fill=(230, 50, 50, 255), outline=(255, 255, 255, 255), width=lw)
    elif tipo == "coroa":
        pts = [(cx - r * .8, cy - r * .7), (cx - r * .8, cy - r * 1.4), (cx - r * .4, cy - r * 1.0), (cx, cy - r * 1.5),
               (cx + r * .4, cy - r * 1.0), (cx + r * .8, cy - r * 1.4), (cx + r * .8, cy - r * .7)]
        d.polygon(pts, fill=(235, 185, 40, 255), outline=k)
    elif tipo in ("bone", "coco", "cartola", "capacete", "imperador", "bandana"):
        if tipo == "bone":
            d.chord((cx - r * 1.02, cy - r * 1.1, cx + r * 1.02, cy + r * .2), 180, 360, fill=c + (255,), outline=k, width=lw)
            d.ellipse((cx - r * .2, cy - r * .6, cx + r * 1.4, cy - r * .3), fill=lerpc(c, (0, 0, 0), .2) + (255,), outline=k, width=lw)
            for i in range(-3, 4): d.line([(cx + i * r * .25, cy - r * 1.0), (cx + i * r * .28, cy - r * .5)], fill=(255, 255, 255, 140), width=lw)
        elif tipo == "coco":
            d.ellipse((cx - r * 1.25, cy - r * .75, cx + r * 1.25, cy - r * .45), fill=c + (255,), outline=k, width=lw)
            d.chord((cx - r * .85, cy - r * 1.45, cx + r * .85, cy - r * .3), 180, 360, fill=c + (255,), outline=k, width=lw)
        elif tipo == "cartola":
            d.ellipse((cx - r * 1.2, cy - r * .8, cx + r * 1.2, cy - r * .5), fill=c + (255,), outline=k, width=lw)
            d.rectangle((cx - r * .7, cy - r * 1.9, cx + r * .7, cy - r * .65), fill=c + (255,), outline=k, width=lw)
            d.rectangle((cx - r * .7, cy - r * .95, cx + r * .7, cy - r * .75), fill=(170, 40, 40, 255))
        elif tipo == "capacete":
            d.chord((cx - r * 1.05, cy - r * 1.1, cx + r * 1.05, cy + r * .1), 180, 360, fill=(150, 155, 165, 255), outline=k, width=lw)
            d.line([(cx, cy - r * 1.1), (cx, cy - r * .5)], fill=(200, 60, 50, 255), width=lw * 3)
        elif tipo == "imperador":
            d.rectangle((cx - r * .9, cy - r * 1.05, cx + r * .9, cy - r * .55), fill=c + (255,), outline=k, width=lw)
            d.rectangle((cx - r * 1.3, cy - r * 1.25, cx + r * 1.3, cy - r * 1.05), fill=(25, 25, 30, 255))
            d.ellipse((cx - r * .15, cy - r * .95, cx + r * .15, cy - r * .65), fill=(235, 185, 40, 255))
        elif tipo == "bandana":
            d.chord((cx - r * 1.02, cy - r * 1.05, cx + r * 1.02, cy + r * .1), 180, 360, fill=c + (255,), outline=k, width=lw)
            for i in range(5): d.ellipse((cx - r * .7 + i * r * .35, cy - r * .8, cx - r * .6 + i * r * .35, cy - r * .7), fill=(255, 255, 255, 255))

EXPR = {  # sobrancelhas (angulo esq, angulo dir, altura), olhos, boca
    "neutro": (0, 0, 0, "ponto", "reta"), "desconfiado": (12, -12, -.03, "meio", "reta_lado"),
    "bravo": (28, -28, -.05, "ponto", "dentes"), "feliz": (-8, 8, .02, "arco", "sorriso"),
    "rindo": (-10, 10, .03, "fechado", "gargalhada"), "chocado": (-18, 18, .08, "grande", "o"),
    "assustado": (-25, 25, .06, "grande", "dentes"), "triste": (-22, 22, 0, "ponto", "triste"),
    "convencido": (6, -14, -.02, "meio", "sorriso_lado"), "dormindo": (0, 0, 0, "fechado", "reta"),
    "sorriso_largo": (-10, 10, .03, "arco", "dentes_sorriso"), "pensando": (-6, 14, .02, "ponto", "reta_lado")}

# sobrancelhas: ang>0 = bravo
def _sobrancelhas(d, hx, ey, r, ol, bl, br, k):
    for s, ang in ((-1, bl), (1, br)):
        ex = hx + s * r * .36 + ol; byy = ey - r * .34
        dy = math.tan(math.radians(ang)) * 28
        # ang>0 = bravo (ponta interna para baixo)
        inner = (ex - s * 30, byy + dy); outer = (ex + s * 30, byy - dy)
        d.line([outer, inner], fill=k, width=9)


class _PD:
    """ImageDraw com escala Q (supersampling): o boneco e desenhado na resolucao final, sem borrar no close."""
    def __init__(self, img, q): self.d = ImageDraw.Draw(img); self.q = q
    def _xy(self, xy):
        q = self.q
        if isinstance(xy, (list, tuple)) and xy and isinstance(xy[0], (list, tuple)): return [(x * q, y * q) for x, y in xy]
        return [v * q for v in xy]
    def _kw(self, kw):
        if "width" in kw and kw["width"]: kw["width"] = max(1, int(round(kw["width"] * self.q * TRACO)))
        return kw
    def line(self, xy, **kw): self.d.line(self._xy(xy), **self._kw(kw))
    def ellipse(self, xy, **kw): self.d.ellipse(self._xy(xy), **self._kw(kw))
    def rectangle(self, xy, **kw): self.d.rectangle(self._xy(xy), **self._kw(kw))
    def polygon(self, xy, **kw): self.d.polygon(self._xy(xy), **self._kw(kw))
    def arc(self, xy, a0, a1, **kw): self.d.arc(self._xy(xy), a0, a1, **self._kw(kw))
    def chord(self, xy, a0, a1, **kw): self.d.chord(self._xy(xy), a0, a1, **self._kw(kw))
    def rounded_rectangle(self, xy, r, **kw): self.d.rounded_rectangle(self._xy(xy), r * self.q, **self._kw(kw))


# ---------------- V3: boca sincronizada (visemas por silaba) ----------------
PALAVRAS = []      # [{"w","start","end"}] - preenchido no main (palavras.json ou estimadas)
BOCA_SYNC = True   # projeto.json "boca_sync": false volta a boca piscando do V2

def _silabas(w):
    """grupos ~silaba (consoantes + vogais) -> [(forma da vogal, comeca com bilabial)]"""
    import unicodedata
    s = "".join(c for c in unicodedata.normalize("NFD", w.lower()) if not unicodedata.combining(c))
    s = re.sub(r"[^a-z]", "", s)
    out = []
    for g in re.findall(r"[^aeiouy]*[aeiouy]+", s):
        v = re.sub(r"[^aeiouy]", "", g)
        forma = "aberta" if "a" in v else ("redonda" if v[0] in "ou" else "media")
        out.append((forma, g[0] in "mbp"))
    return out or [("fechada", False)]

_IDX = {"starts": None}
def visema(t):
    """forma da boca no tempo t (s, absoluto): fechada | media | aberta | redonda"""
    import bisect
    if not PALAVRAS: return "fechada"
    if _IDX["starts"] is None or len(_IDX["starts"]) != len(PALAVRAS): _IDX["starts"] = [p["start"] for p in PALAVRAS]
    i = bisect.bisect_right(_IDX["starts"], t) - 1
    if i < 0: return "fechada"
    p = PALAVRAS[i]
    if t >= p["end"]:  # entre palavras: emenda curta fica meio aberta
        nx = PALAVRAS[i + 1]["start"] if i + 1 < len(PALAVRAS) else 1e9
        return "media" if nx - p["end"] < .08 else "fechada"
    sl = _silabas(p["w"]); n = len(sl); q = (t - p["start"]) / max(.04, p["end"] - p["start"]) * n
    j = min(n - 1, int(q)); fr_ = q - j; forma, bil = sl[j]
    if fr_ < .22: return "fechada" if bil else ("media" if forma == "aberta" else forma)
    if j == n - 1 and fr_ > .85: return "media"
    return forma

def _boca_visema(d, hx, my, vis, boca, k):
    """V3: boca falando na forma da silaba, respeitando o tipo de boca da expressao"""
    esc = {"media": (26, 10, 16), "aberta": (31, 16, 36), "redonda": (17, 15, 23)}[vis]
    w, h0, h1 = esc; esc_ = (60, 20, 25, 255); lingua = (205, 85, 95, 255)
    if boca in ("dentes", "dentes_sorriso"):
        hh = {"media": 30, "aberta": 46, "redonda": 34}[vis]
        d.rounded_rectangle((hx - 46, my - 16, hx + 46, my - 16 + hh + 12), 12, fill=esc_, outline=k, width=6)
        d.rectangle((hx - 42, my - 12, hx + 42, my - 3), fill=(255, 255, 255, 255))
        d.rectangle((hx - 42, my - 16 + hh + 1, hx + 42, my - 16 + hh + 8), fill=(255, 255, 255, 255))
        return
    if boca in ("sorriso", "sorriso_lado", "dentes_sorriso"):  # sorrindo enquanto fala: meia-lua
        d.chord((hx - w - 8, my - h0 - h1 * .6, hx + w + 8, my + h1), 0, 180, fill=esc_, outline=k, width=5)
        if vis == "aberta": d.chord((hx - w * .55, my + h1 * .35, hx + w * .55, my + h1 * .95), 180, 360, fill=lingua)
        return
    if boca == "triste":
        d.chord((hx - w, my - h0 * .4, hx + w, my + h1 + h0), 180, 360, fill=esc_, outline=k, width=5)
        return
    d.ellipse((hx - w, my - h0, hx + w, my + h1), fill=esc_, outline=k, width=5)
    if vis == "aberta":
        d.chord((hx - w * .6, my + h1 * .25, hx + w * .6, my + h1 - 4), 0, 180, fill=lingua)
        d.rectangle((hx - w * .55, my - h0 + 5, hx + w * .55, my - h0 + 12), fill=(255, 255, 255, 255))

# ---------------- V3: gestos por alvo da mao (IK de 2 segmentos) ----------------
def _ik(ox, oy, tx, ty, s, L1=120, L2=110):
    dx, dy = tx - ox, ty - oy; D = max(abs(L1 - L2) + 1, min(L1 + L2 - .5, math.hypot(dx, dy)))
    a0 = math.atan2(dy, dx); b = math.acos(clamp((L1 * L1 + D * D - L2 * L2) / (2 * L1 * D), -1, 1))
    cands = [(ox + L1 * math.cos(a0 + sg * b), oy + L1 * math.sin(a0 + sg * b)) for sg in (1, -1)]
    cot = max(cands, key=lambda p: s * p[0] + .3 * p[1])   # cotovelo para fora do corpo
    return cot, (ox + D * math.cos(a0), oy + D * math.sin(a0))

def _gesto(nome, t, cx, ombro_y, bw, hx, hy, r):
    """-> {"maos": {lado: (x, y, extra)}, "base": pose dos lados livres, "salto": px} ou None"""
    if nome == "coca_cabeca":
        c = math.sin(t * 17) * 11
        return {"maos": {1: (hx + r * .98 + c * .3, hy - r * .42 + c, None)}, "base": "normal", "salto": 0}
    if nome == "dedo_riste":
        w = math.sin(t * 9) * 24
        return {"maos": {1: (cx + bw * .6 + w, ombro_y - 92, "dedo")}, "base": "cintura", "salto": 0}
    if nome == "maos_rosto":
        tr = math.sin(t * 31) * 3
        return {"maos": {s: (hx + s * r * .97, hy + r * .3 + tr, None) for s in (-1, 1)}, "base": "normal", "salto": 0}
    if nome == "comemora":
        pump = abs(math.sin(t * 6.5))
        return {"maos": {s: (cx + s * (bw * .42 + 62), ombro_y - 188 - pump * 34, "punho") for s in (-1, 1)},
                "base": "normal", "salto": pump * 30}
    # V4: gestos de ACAO (gancho e atuacao) - ciclos rapidos, com ferramenta na mao
    if nome == "martela":
        q = (t * 2.4) % 1; k = ease(q / .3, "in") if q < .3 else 1 - ease((q - .3) / .7)
        return {"maos": {1: (cx + bw * .5 + k * 70, ombro_y - 170 + k * 230, "martelo")}, "base": "normal", "salto": 0, "lean": 3 + k * 6}
    if nome == "serra":
        w = math.sin(t * 13) * 48
        return {"maos": {1: (cx + bw * .62 + w, ombro_y + 115, "serrote"), -1: (cx + bw * .1 + w, ombro_y + 125, None)}, "base": "normal", "salto": 0, "lean": 9}
    if nome == "ergue":
        tr = math.sin(t * 16) * 7
        return {"maos": {s: (cx + s * 72, ombro_y - 205 + tr, "punho") for s in (-1, 1)}, "base": "normal", "salto": abs(tr) * .6, "lean": math.sin(t * 5) * 2}
    if nome == "empurra_forte":
        tr = math.sin(t * 22) * 5
        return {"maos": {s: (cx + bw * .62 + 70 + tr, ombro_y + 10 + s * 28, "punho") for s in (-1, 1)}, "base": "normal", "salto": 0, "lean": 13}
    if nome == "corre":
        return {"maos": {s: (cx + s * bw * .3 + math.sin(t * 12 + (0 if s > 0 else math.pi)) * 60, ombro_y + 70 - abs(math.sin(t * 12 + (0 if s > 0 else math.pi))) * 40, "punho") for s in (-1, 1)},
                "base": "normal", "salto": abs(math.sin(t * 12)) * 14, "lean": 10}
    return None

GESTOS = ("coca_cabeca", "dedo_riste", "maos_rosto", "comemora", "martela", "serra", "ergue", "empurra_forte", "corre")
GESTOS_ACAO = ("martela", "serra", "ergue", "empurra_forte", "corre", "comemora", "maos_rosto")  # V4 (auditoria do gancho)

def _anim(keys, lt, v0, conv=float, trans=.25):
    """V3: [[t, valor], ...] com transicao suave (trans s) a partir de cada chave"""
    v = v0
    for t_, val in sorted(keys, key=lambda x: x[0]):
        if lt < t_: break
        v = lerp(v, conv(val), ease((lt - t_) / trans))
    return v

def _conv_olhar(v): return {"esq": -1.0, "dir": 1.0, "centro": 0.0, "frente": 0.0}.get(v, v) if isinstance(v, str) else float(v)


_LEAN = 0
def desenhar_boneco(a, t, alvo=1.0):
    """alvo = escala final na tela; o desenho e feito ja nessa resolucao (Q)."""
    Q = max(.5, alvo * a.get("escala", 1.0))
    """a: dict ator. Retorna (img RGBA, ponto de ancora = pes no centro inferior). Escala base: cabeca r=110."""
    esc = a.get("escala", 1.0); r = 122
    roupa = cor(a.get("roupa"), (40, 70, 160)); pele = cor(a.get("rosto"), (250, 250, 248))
    exprn = a.get("expr", "neutro"); bl, br, by, olho, boca = EXPR.get(exprn, EXPR["neutro"])
    k = (22, 22, 26, 255); lw = 8
    Wc, Hc = 780, 1100; im = Image.new("RGBA", (int(Wc * Q), int(Hc * Q))); d = _PD(im, Q)
    cx = Wc / 2; pe = Hc - 30
    if a.get("pose") == "corre": a = dict(a, andando=True, vel_anda=a.get("vel_anda", 5.5))  # V4
    fase = t * a.get("vel_anda", 3.2) * 2 * math.pi if a.get("andando") else 0
    resp = math.sin(t * 2.2 + a.get("seed", 0)) * 4  # respiracao
    corpo_alt = a.get("altura_corpo", ALT_CORPO); perna = a.get("perna", PERNA)
    topo_corpo = pe - perna - corpo_alt + resp
    # pernas
    for s in (-1, 1):
        sw = math.sin(fase + (0 if s < 0 else math.pi)) * 40 if a.get("andando") else 0
        d.line([(cx + s * 40, pe - perna), (cx + s * 45 + sw, pe)], fill=k, width=int(12 * LIMB))
        d.ellipse((cx + s * 45 + sw - 26 * LIMB + s * 10, pe - 16 * LIMB, cx + s * 45 + sw + 26 * LIMB + s * 10, pe + 8), fill=k)
    # corpo (capsula com sombreamento lateral = volume)
    bw = a.get("largura_corpo", LARG_CORPO)
    corpo = (cx - bw / 2, topo_corpo, cx + bw / 2, pe - perna + 30)
    d.rounded_rectangle(corpo, int(bw * .42), fill=roupa + (255,), outline=k, width=lw)
    sh = Image.new("L", im.size, 0); _PD(sh, Q).rounded_rectangle((corpo[0] + bw * .55, corpo[1] + 10, corpo[2] - 8, corpo[3] - 8), int(bw * .3), fill=(30 if V6_LIMPO else 70))
    sh = sh.filter(ImageFilter.GaussianBlur(18 * Q)); dark = Image.new("RGBA", im.size, (0, 0, 0, 0)); dark.putalpha(ImageChops.multiply(sh, im.split()[-1]))
    im.alpha_composite(dark); d = _PD(im, Q)
    if a.get("_v4") and not V6_LIMPO:  # V4: volume no corpo (base escurecida + brilho em cima/esquerda), mais perto do boneco 3D da referencia
        al = im.split()[-1]; g = Image.new("L", im.size, 0); gd = ImageDraw.Draw(g); y0_, y1_ = int(corpo[1] * Q), int(corpo[3] * Q); st_ = max(1, int(6 * Q))
        for yy in range(y0_, y1_, st_): gd.rectangle((0, yy, im.width, yy + st_), fill=int(95 * ((yy - y0_) / max(1, y1_ - y0_)) ** 1.6))
        dk = Image.new("RGBA", im.size, (10, 10, 30, 0)); dk.putalpha(ImageChops.multiply(g, al)); im.alpha_composite(dk)
        hl = Image.new("L", im.size, 0); _PD(hl, Q).ellipse((corpo[0] + bw * .14, corpo[1] + 30, corpo[0] + bw * .44, corpo[1] + corpo_alt * .5), fill=90)
        lt_ = Image.new("RGBA", im.size, (255, 255, 255, 0)); lt_.putalpha(ImageChops.multiply(hl.filter(ImageFilter.GaussianBlur(16 * Q)), al)); im.alpha_composite(lt_); d = _PD(im, Q)
    det = a.get("detalhe")  # gola/gravata/cinto
    if det == "gravata": d.polygon([(cx - 14, topo_corpo + 20), (cx + 14, topo_corpo + 20), (cx + 20, topo_corpo + 170), (cx, topo_corpo + 200), (cx - 20, topo_corpo + 170)], fill=(200, 40, 40, 255), outline=k)
    if det == "cinto": d.rectangle((corpo[0] + 6, topo_corpo + corpo_alt * .55, corpo[2] - 6, topo_corpo + corpo_alt * .55 + 26), fill=(230, 180, 50, 255))
    if det == "avental": d.rounded_rectangle((cx - bw * .38, topo_corpo + 60, cx + bw * .38, corpo[3] - 10), 30, fill=(250, 250, 250, 255), outline=k, width=5)
    if det == "botoes":
        for i in range(4): d.ellipse((cx - 8, topo_corpo + 60 + i * 55, cx + 8, topo_corpo + 76 + i * 55), fill=(235, 190, 60, 255))
    # bracos (palito)
    ombro_y = topo_corpo + 70
    # angulos (rad) a partir de "para baixo"; positivo = para fora do corpo. (braco, antebraco) por lado (esq, dir)
    poses = {"normal": ((.25, .15), (.25, .15)), "cintura": ((.9, -1.5), (.9, -1.5)), "aponta": ((.25, .15), (1.5, 1.55)),
             "bracos_cima": ((2.5, 2.9), (2.5, 2.9)), "explica": ((.25, .15), (.7, 2.0)), "segura": ((.2, -1.25), (.2, -1.25)),
             "cruzado": ((.05, -1.75), (.05, -1.75)), "acena": ((.25, .15), (2.3, 2.9 + math.sin(t * 10) * .35)),
             "mao_cabeca": ((.25, .15), (2.0, -2.6)), "empurra": ((1.3, 1.45), (1.3, 1.45))}
    pz = a.get("bracos") or poses.get(a.get("pose", "normal"), poses["normal"])
    gs = None if a.get("bracos") else _gesto(a.get("pose"), t, cx, ombro_y, bw, cx + a.get("inclina", 0) * 20, topo_corpo - r * .78 + resp * .5, r)  # V3
    if gs: pz = poses[gs["base"]]
    global _LEAN; _LEAN = gs.get("lean", 0) if gs else 0  # V4: inclinacao do corpo pedida pelo gesto
    for s, (u, f) in zip((-1, 1), pz):
        ox = cx + s * bw * .42; L1, L2 = 120, 110
        alvo_m = gs["maos"].get(s) if gs else None
        if alvo_m: (x1, y1), (x2, y2) = _ik(ox, ombro_y, alvo_m[0], alvo_m[1], s)
        else:
            x1, y1 = ox + s * math.sin(u) * L1, ombro_y + math.cos(u) * L1
            x2, y2 = x1 + s * math.sin(f) * L2, y1 + math.cos(f) * L2
        d.line([(ox, ombro_y), (x1, y1), (x2, y2)], fill=k, width=int(11 * LIMB), joint="curve")
        d.ellipse((x2 - 16 * LIMB, y2 - 16 * LIMB, x2 + 16 * LIMB, y2 + 16 * LIMB), fill=k)
        if alvo_m and alvo_m[2] == "dedo":
            d.line([(x2, y2), (x2 - s * 3, y2 - 50)], fill=k, width=10); d.ellipse((x2 - s * 3 - 7, y2 - 57, x2 - s * 3 + 7, y2 - 43), fill=k)
        if alvo_m and alvo_m[2] == "punho": d.ellipse((x2 - 22, y2 - 22, x2 + 22, y2 + 22), fill=k)
        if alvo_m and alvo_m[2] == "martelo":  # V4
            hx_, hy_ = x2 + s * 14, y2 - 120
            d.line([(x2, y2), (hx_, hy_)], fill=(150, 95, 50, 255), width=16); d.line([(x2, y2), (hx_, hy_)], fill=k, width=4)
            d.rounded_rectangle((hx_ - 52, hy_ - 26, hx_ + 52, hy_ + 22), 8, fill=(120, 125, 135, 255), outline=k, width=6)
        if alvo_m and alvo_m[2] == "serrote":  # V4
            pts = [(x2 + s * 20, y2 - 18), (x2 + s * 250, y2 - 4), (x2 + s * 250, y2 + 30), (x2 + s * 20, y2 + 46)]
            d.polygon(pts, fill=(200, 205, 215, 255), outline=k, width=5)
            for j in range(9): xx = x2 + s * (40 + j * 24); d.polygon([(xx, y2 + 44), (xx + s * 12, y2 + 60), (xx + s * 24, y2 + 44)], fill=(200, 205, 215, 255), outline=k)
            d.rounded_rectangle((x2 - 26, y2 - 30, x2 + 26, y2 + 52), 12, fill=(170, 60, 40, 255), outline=k, width=5)
    # cabeca (esfera branca com sombreamento + contorno grosso)
    hx, hy = cx + a.get("inclina", 0) * 20, topo_corpo - r * .78 + resp * .5
    vira = a.get("_vira", a.get("vira"))  # V3: -1 (esq) .. 1 (dir), cabeca virada
    gira = a.get("gira", 0) + (-3.5 * vira if vira is not None and a.get("gira_auto", True) else 0)
    if gira: corpo_im = im; im = Image.new("RGBA", corpo_im.size); d = _PD(im, Q)
    d.ellipse((hx - r, hy - r, hx + r, hy + r), fill=pele + (255,))
    sh = Image.new("L", im.size, 0); _PD(sh, Q).ellipse((hx - r * .55, hy - r * .35, hx + r * 1.15, hy + r * 1.25), fill=55)
    hm = Image.new("L", im.size, 0); _PD(hm, Q).ellipse((hx - r, hy - r, hx + r, hy + r), fill=255)
    sh = ImageChops.multiply(sh.filter(ImageFilter.GaussianBlur(30 * Q)), hm)
    dark = Image.new("RGBA", im.size, (40, 40, 60, 0)); dark.putalpha(sh); im.alpha_composite(dark); d = _PD(im, Q)
    if a.get("_v4"):  # V4: brilho especular na cabeca (esfera)
        hl = Image.new("L", im.size, 0); _PD(hl, Q).ellipse((hx - r * .66, hy - r * .8, hx - r * .06, hy - r * .22), fill=150)
        lt_ = Image.new("RGBA", im.size, (255, 255, 255, 0)); lt_.putalpha(ImageChops.multiply(hl.filter(ImageFilter.GaussianBlur(18 * Q)), hm)); im.alpha_composite(lt_); d = _PD(im, Q)
    d.ellipse((hx - r, hy - r, hx + r, hy + r), outline=k, width=lw)
    # rosto: olhar desloca olhos
    if vira is None: ol = {"esq": -.18, "dir": .18}.get(a.get("olhar"), 0) * r; mx = 0
    else: ol = vira * r * .30; mx = vira * r * .22  # V3: olhos e boca deslocam = cabeca virada
    piscando = (t + a.get("seed", 0) * .7) % 3.7 < .12 and olho != "fechado"
    ey = hy - r * .08 - by * r
    for s in (-1, 1):
        ex = hx + s * r * .36 + ol
        if piscando or olho == "fechado": d.arc((ex - 18, ey - 10, ex + 18, ey + 14), 200, 340, fill=k, width=7)
        elif olho == "grande": d.ellipse((ex - 26 * OLHO, ey - 26 * OLHO, ex + 26 * OLHO, ey + 26 * OLHO), fill=(255, 255, 255, 255), outline=k, width=6); d.ellipse((ex - 9 * OLHO, ey - 9 * OLHO, ex + 9 * OLHO, ey + 9 * OLHO), fill=k)
        elif olho == "arco": d.arc((ex - 18, ey - 6, ex + 18, ey + 20), 200, 340, fill=k, width=8)
        elif olho == "meio": d.ellipse((ex - 11, ey - 4, ex + 11, ey + 12), fill=k); d.line([(ex - 20, ey - 4), (ex + 20, ey - 4)], fill=k, width=7)
        else: d.ellipse((ex - 11 * OLHO, ey - 11 * OLHO, ex + 11 * OLHO, ey + 11 * OLHO), fill=k)
    _sobrancelhas(d, hx, ey, r, ol, bl, br, k)
    my = hy + r * .42; falando = a.get("fala") and (math.sin(t * 22) > -.2) and a.get("_visema") is None
    hx0, hx = hx, hx + mx  # V3: boca acompanha a cabeca virada (mx = 0 sem olhar_em)
    if a.get("_visema") not in (None, "fechada") and boca != "gargalhada": _boca_visema(d, hx, my, a["_visema"], boca, k)
    elif falando and boca in ("reta", "reta_lado", "sorriso", "sorriso_lado", "triste"):
        d.ellipse((hx - 22, my - 14, hx + 22, my + 22), fill=(60, 20, 25, 255), outline=k, width=5)
    elif boca == "reta": d.line([(hx - 26, my), (hx + 26, my)], fill=k, width=7)
    elif boca == "reta_lado": d.line([(hx - 10, my + 2), (hx + 34, my - 6)], fill=k, width=7)
    elif boca == "sorriso": d.arc((hx - 40, my - 30, hx + 40, my + 20), 20, 160, fill=k, width=7)
    elif boca == "sorriso_lado": d.arc((hx - 20, my - 30, hx + 46, my + 14), 20, 140, fill=k, width=7)
    elif boca == "triste": d.arc((hx - 34, my, hx + 34, my + 40), 200, 340, fill=k, width=7)
    elif boca == "o": d.ellipse((hx - 22, my - 18, hx + 22, my + 30), fill=(60, 20, 25, 255), outline=k, width=6)
    elif boca in ("dentes", "dentes_sorriso"):
        d.rounded_rectangle((hx - 46, my - 16, hx + 46, my + 26), 12, fill=(255, 255, 255, 255), outline=k, width=6)
        d.line([(hx - 44, my + 5), (hx + 44, my + 5)], fill=k, width=4)
        for i in range(-2, 3): d.line([(hx + i * 18, my - 14), (hx + i * 18, my + 24)], fill=k, width=3)
    elif boca == "gargalhada": d.chord((hx - 48, my - 24, hx + 48, my + 44), 0, 180, fill=(70, 20, 25, 255), outline=k, width=6)
    if a.get("bigode"): d.ellipse((hx - 46, my - 30, hx, my - 4), fill=(80, 45, 25, 255)); d.ellipse((hx, my - 30, hx + 46, my - 4), fill=(80, 45, 25, 255))
    hx = hx0
    if a.get("suor"): d.polygon([(hx + r * .8, hy - r * .5), (hx + r * .7, hy - r * .2), (hx + r * .9, hy - r * .2)], fill=(120, 190, 255, 255)); d.ellipse((hx + r * .68, hy - r * .3, hx + r * .92, hy - r * .06), fill=(120, 190, 255, 255))
    if a.get("vapor"):
        for s in (-1, 1):
            for j in range(3):
                q = (t * 1.5 + j / 3) % 1
                x0 = hx + s * (r * .9 + q * 60); y0 = hy - r * .9 - q * 120
                d.ellipse((x0 - 22 - q * 20, y0 - 22 - q * 20, x0 + 22 + q * 20, y0 + 22 + q * 20), fill=(255, 255, 255, int(220 * (1 - q))))
    _chapeu(d, im, a.get("chapeu", "nenhum"), hx, hy, r, cor(a.get("cor_chapeu"), (40, 40, 45)))
    if gira:  # V3: inclina a cabeca (com chapeu) em volta do pescoco
        im = im.rotate(gira, resample=Image.BICUBIC, center=(hx * Q, (hy + r * .85) * Q)); corpo_im.alpha_composite(im); im = corpo_im
    if a.get("espelhar"): im = im.transpose(Image.FLIP_LEFT_RIGHT)
    salto = gs["salto"] if gs else 0  # V3: comemora pula
    return im, (im.width / 2, im.height - 30 * Q + salto * Q)




# ---------------- VFX ----------------
def vfx_explosao(fr, k, cx, cy, tam):
    d = ImageDraw.Draw(fr, "RGBA"); rnd = random.Random(11)
    for i in range(26):
        ang = rnd.random() * 2 * math.pi; dist = ease(k, "out") * tam * (.4 + rnd.random() * .8)
        x, y = cx + math.cos(ang) * dist, cy + math.sin(ang) * dist * .8 - k * tam * .3
        rr = tam * (.18 + rnd.random() * .2) * (1 - k * .4)
        c = lerpc((255, 200, 80), (110, 105, 110), clamp(k * 1.6 + rnd.random() * .25)) if i % 3 else lerpc((255, 120, 40), (70, 65, 70), clamp(k * 1.3))
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=c + (int(255 * (1 - k * .7)),))
    if k < .35: brilho(fr, int(cx), int(cy), int(tam * 1.3), (255, 220, 150), int(255 * (1 - k / .35)))

def vfx_linhas(fr, k, cx, cy, tipo="impacto", seed=3):
    """V2: linhas de enfase. impacto = radiais em volta do ponto (susto, grito, 'correu');
    velocidade = tracos horizontais (corrida, chicote)."""
    d = ImageDraw.Draw(fr, "RGBA"); rnd = random.Random(seed + int(k * 6))
    alfa = int(220 * (1 - k))
    if tipo == "velocidade":
        for i in range(18):
            y = rnd.random() * H; x = rnd.random() * W; L = 180 + rnd.random() * 320
            d.line([(x, y), (x + L, y)], fill=(255, 255, 255, alfa), width=4)
        return
    for i in range(22):
        ang = rnd.random() * 2 * math.pi; r0 = 400 + rnd.random() * 160; r1 = r0 + 160 + rnd.random() * 260
        d.line([(cx + math.cos(ang) * r0, cy + math.sin(ang) * r0), (cx + math.cos(ang) * r1, cy + math.sin(ang) * r1)],
               fill=(255, 255, 255, alfa), width=5)

def vfx_particulas(fr, t, tipo, w2s):
    d = ImageDraw.Draw(fr, "RGBA"); rnd = random.Random(5)
    for i in range(70):
        x = rnd.random() * WW; sp = 80 + rnd.random() * 120
        if tipo == "chuva":
            y = (rnd.random() * WH + t * sp * 9) % WH; p1, p2 = w2s(x, y), w2s(x - 20, y + 70)
            d.line([p1, p2], fill=(200, 220, 255, 140), width=3)
        else:  # poeira/brilhos subindo
            y = (rnd.random() * WH - t * sp) % WH; p = w2s(x, y)
            d.ellipse((p[0] - 4, p[1] - 4, p[0] + 4, p[1] + 4), fill=(255, 240, 200, 150))

# ---------------- V3: efeitos de climax ----------------
def _poli_rot(cx, cy, w, h, ang):
    c, s = math.cos(ang), math.sin(ang)
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]

def vfx_fogo(fr, v, lt, t, p2s, e):
    """chamas animadas em camadas (vermelho > laranja > amarelo), brilho e brasas. x,y = base (pes) no projeto."""
    sx, sy = p2s(v.get("x", 540), v.get("y", 1750)); larg = v.get("largura", 600) * e; alt = v.get("altura", 520) * e
    cresce = ease(lt / v.get("cresce", .45), "out") * v.get("intensidade", 1.0)
    if cresce <= .01: return
    brilho(fr, int(sx), int(sy - alt * .35), int(max(larg, alt) * .75), (255, 130, 40), int(150 * min(1, cresce)))
    lay_ = Image.new("RGBA", fr.size, (0, 0, 0, 0)) if V6_LIMPO else None   # V6: chama numa camada propria para ganhar brilho suave (nao fica "clipart" chapado)
    d = ImageDraw.Draw(lay_ if lay_ is not None else fr, "RGBA"); rnd = random.Random(v.get("seed", 21)); n = max(4, int(larg / (60 * e)))
    linguas = []
    for i in range(n):
        ph = rnd.random() * 6.28; xb = sx - larg / 2 + (i + .5) * larg / n + (rnd.random() - .5) * larg / n * .5
        borda = 1 - abs((i + .5) / n - .5) * 1.3
        h = alt * cresce * (.45 + .55 * borda) * (.78 + .14 * math.sin(t * 11 + ph) + .08 * math.sin(t * 23 + ph * 2))
        linguas.append((xb, h, larg / n * 1.55, ph))
    for camada, corc, kw in ((0, (215, 45, 20, 235), 1.0), (1, (255, 140, 25, 240), .68), (2, (255, 230, 110, 245), .36)):
        for xb, h, wb, ph in linguas:
            hh, ww = h * (1 - camada * .22), wb * kw
            sway = math.sin(t * 4.3 + ph) * ww * .45
            esq, dir_ = [], []
            for j in range(9):
                q = j / 8; wq = ww * .5 * (1 - q) ** .75 * (1 + .3 * math.sin(q * 3.1))
                cxq = xb + sway * q ** 1.6 + math.sin(t * 9 + q * 6 + ph) * ww * .1 * q
                yq = sy - hh * q
                esq.append((cxq - wq, yq)); dir_.append((cxq + wq, yq))
            base = [(xb + ww * .5 * math.cos(math.pi * q / 6), sy + ww * .18 * math.sin(math.pi * q / 6)) for q in range(7)]
            d.polygon(esq + dir_[::-1] + base, fill=corc)
    for j in range(int(14 * min(1, cresce))):  # brasas subindo
        q = (t * .8 + j / 14) % 1; x = sx + (rnd.random() - .5) * larg + math.sin(t * 3 + j) * 20 * e
        y = sy - alt * (.3 + q * 1.1); rr = (3 + rnd.random() * 4) * e
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 210, 90, int(230 * (1 - q))))
    if lay_ is not None:
        gl = lay_.filter(ImageFilter.GaussianBlur(max(8, alt * .07))); r_, g_, b_, a_ = gl.split()
        fr.alpha_composite(Image.merge("RGBA", (r_, g_, b_, a_.point(lambda v: min(255, int(v * 1.1))))))
        fr.alpha_composite(lay_.filter(ImageFilter.GaussianBlur(1.2)))

def luz_fogo(fr, fontes, t):
    """V6: luz de fogo (aditiva, oscilante) sobre o quadro todo: tinge cenario e personagens como no render 3D. fontes = [(x, y, raio, forca)] em pixels da tela."""
    w4, h4 = W // 4, H // 4; acc = Image.new("L", (w4, h4), 0); d = ImageDraw.Draw(acc); rmax = 1
    for sx, sy, r, f in fontes:
        fl = f * (1 + .12 * math.sin(t * 17 + sx * .01) + .07 * math.sin(t * 29 + sy * .01)); rmax = max(rmax, r)
        d.ellipse(((sx - r) / 4, (sy - r) / 4, (sx + r) / 4, (sy + r) / 4), fill=int(min(255, 62 * fl)))
    acc = acc.filter(ImageFilter.GaussianBlur(max(2, rmax / 4 * .45))).resize((W, H), Image.BILINEAR)
    col = ImageChops.multiply(Image.new("RGB", (W, H), (255, 125, 40)), Image.merge("RGB", (acc, acc, acc)))
    return ImageChops.screen(fr.convert("RGB"), col).convert("RGBA")

def vfx_fumaca(fr, v, lt, t, p2s, e):
    """fumaca em bolhas toon subindo (escura por padrao). "cobre": true enche o quadro de baixo para cima."""
    d = ImageDraw.Draw(fr, "RGBA"); rnd = random.Random(v.get("seed", 33))
    escura = v.get("escura", True); c0 = (55, 55, 62) if escura else (175, 175, 180); c1 = (120, 120, 128) if escura else (230, 230, 235)
    if v.get("cobre"):
        k = ease(lt / v.get("dur", 2.0), "inout")
        for i in range(46):
            x = rnd.random() * W; y = H + 200 - k * (H + 600) * (.6 + rnd.random() * .6) + math.sin(t * 1.3 + i) * 30
            rr = 160 + rnd.random() * 220 + k * 120
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=lerpc(c0, c1, rnd.random() * .5) + (int(235 * min(1, k * 2.5)),))
        return
    sx, sy = p2s(v.get("x", 540), v.get("y", 1500)); larg = v.get("largura", 300) * e; alt = v.get("altura", 1300) * e
    entra = min(1, lt / .5); vel = v.get("vel", .32); vento = v.get("vento", 120) * e
    for i in range(22):
        q = (lt * vel + i / 22) % 1; ph = rnd.random() * 6.28
        x = sx + (rnd.random() - .5) * larg * .6 + math.sin(q * 3 + ph) * 26 * e + q * q * vento; y = sy - q * alt
        rr = (34 + q * 150 + rnd.random() * 30) * e * (larg / (300 * e)) ** .5
        a_ = int(215 * (1 - q) ** 1.2 * min(1, q * 6) * entra)
        if a_ < 6: continue
        cc = lerpc(c0, c1, q * .8)
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=cc + (a_,))
        d.ellipse((x - rr * .55, y - rr * .75, x + rr * .25, y - rr * .05), fill=lerpc(cc, (255, 255, 255), .18) + (int(a_ * .6),))

def vfx_onda(fr, v, lt, t, p2s, e):
    """onda gigante: parede de agua diagonal subindo, crista com espuma e enrolando, spray; depois cobre o quadro (bolhas)."""
    dur = v.get("dur", 1.6); k = clamp(lt / dur); cor_ = tuple(v.get("cor", (25, 105, 200))); lado = -1 if v.get("de") == "esquerda" else 1
    d = ImageDraw.Draw(fr, "RGBA"); rnd = random.Random(v.get("seed", 9))
    nivel = lerp(H + 420, -520, k ** 1.6); incl = .55 * (1 - k) + .08
    def topo(x):
        xx = x if lado > 0 else W - x
        return nivel + (xx - W / 2) * incl + math.sin(x / 170 + t * 3.0) * 55 + math.sin(x / 63 - t * 5) * 16
    pts = [(x, topo(x)) for x in range(-40, W + 41, 30)]
    corpo = Image.new("L", (W, H), 0); ImageDraw.Draw(corpo).polygon(pts + [(W + 40, H + 10), (-40, H + 10)], fill=255)
    grad = gradiente_v(W, H, lerpc(cor_, (0, 10, 40), .35), lerpc(cor_, (0, 10, 40), .6)); grad.putalpha(corpo)
    fr.alpha_composite(grad)
    face = Image.new("L", (W, H), 0); ImageDraw.Draw(face).polygon(pts + [(x, y + 260) for x, y in pts[::-1]], fill=150)
    face = face.filter(ImageFilter.GaussianBlur(30)); cl = Image.new("RGBA", (W, H), lerpc(cor_, (170, 235, 255), .6) + (0,))
    cl.putalpha(ImageChops.multiply(face, corpo)); fr.alpha_composite(cl)  # face clara logo abaixo da crista
    for j in range(8):  # listras de luz subindo na parede de agua
        yj = (j * 230 + t * 300) % 1840
        d.line([(x, y + 120 + yj + math.sin(x / 90 + j + t * 2) * 18) for x, y in pts], fill=(200, 240, 255, 80), width=7)
    for i, (x, y) in enumerate(pts):  # crista enrolando: lingua de agua escura por cima, com espuma
        ph = x * .05 + t * 6; tip = (x - lado * 70, y - 70 - 25 * math.sin(ph))
        d.polygon([(x - 26, y + 10), tip, (x + 34, y - 6)], fill=lerpc(cor_, (0, 20, 60), .25) + (255,))
    for x, y in pts:
        rr = 30 + 16 * math.sin(x * .07 + t * 6)
        d.ellipse((x - rr, y - rr * .8, x + rr, y + rr * .8), fill=(245, 250, 255, 255), outline=(20, 40, 70, 255), width=4)
    for x, y in pts: d.ellipse((x - 22, y - 15, x + 22, y + 15), fill=(250, 253, 255, 255))
    for x, y in pts[::2]: d.arc((x - 40, y - 110, x + 40, y - 30), 200 if lado > 0 else 250, 340 if lado > 0 else 20, fill=(240, 250, 255, 230), width=6)
    if k < 1:
        for i in range(50):  # spray acima da crista
            x = rnd.random() * W; q = (t * 1.7 + rnd.random()) % 1; y = topo(x) - 60 - q * 320; rr = 5 + rnd.random() * 12
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(240, 250, 255, int(230 * (1 - q))))
    else:
        for i in range(30):  # bolhas depois de cobrir
            x = rnd.random() * W + math.sin(t * 2 + i) * 20; y = (rnd.random() * H - t * 380 * (.5 + rnd.random())) % H; rr = 6 + rnd.random() * 16
            d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(220, 245, 255, 200), width=3)

_MATERIAL = {"pedra": [(125, 120, 115), (150, 145, 135), (100, 96, 92)], "madeira": [(130, 85, 45), (160, 110, 60), (105, 65, 35)],
             "tijolo": [(170, 75, 55), (190, 95, 70), (140, 60, 45)]}

def vfx_desabamento(fr, v, lt, t, p2s, e):
    """pecas (pedra, viga, tijolo) caindo com gravidade e rotacao, poeira ao bater no chao e nevoa de poeira."""
    d = ImageDraw.Draw(fr, "RGBA"); rnd = random.Random(v.get("seed", 17))
    mat = v.get("material", "misto"); cores = sum(_MATERIAL.values(), []) if mat == "misto" else _MATERIAL.get(mat, _MATERIAL["pedra"])
    x0, larg, chao = v.get("x", 540), v.get("largura", 1080), v.get("chao", 1750); g = 5200; dur = v.get("dur", 2.0)
    poeira = []
    for i in range(v.get("pecas", 30)):
        ts = rnd.random() * dur * .55; viga = rnd.random() < .3
        w_, h_ = (rnd.uniform(160, 300), rnd.uniform(34, 50)) if viga else (rnd.uniform(50, 120), rnd.uniform(40, 95))
        px = x0 + (rnd.random() - .5) * larg; yc = chao - rnd.uniform(0, 90); y_ini = chao - rnd.uniform(1500, 2100)
        w0 = rnd.uniform(-5, 5); c = rnd.choice(cores); tau = lt - ts
        cm = rnd.choice(_MATERIAL["madeira"]); raios = [rnd.uniform(.7, 1.0) for _ in range(7)]  # sorteia antes do continue (pecas estaveis)
        if tau < 0: continue
        y = y_ini + .5 * g * tau * tau; ang = w0 * tau
        if y >= yc:
            tq = math.sqrt(2 * (yc - y_ini) / g); dep = tau - tq; y = yc - abs(math.sin(dep * 9)) * 40 * math.exp(-dep * 6); ang = w0 * tq
            poeira.append((px, yc, dep))
        sx, sy = p2s(px, y)
        if viga:
            c = cm if mat != "tijolo" else c; pol = _poli_rot(sx, sy, w_ * e, h_ * e, ang)
        elif mat == "tijolo" or (mat == "misto" and c in _MATERIAL["tijolo"]): pol = _poli_rot(sx, sy, w_ * e, w_ * .5 * e, ang)
        else:
            pol = [(sx + math.cos(ang + j * .9) * w_ * .85 * e * raios[j], sy + math.sin(ang + j * .9) * h_ * .85 * e * raios[j]) for j in range(7)]
        d.polygon(pol, fill=c + (255,), outline=(22, 22, 26, 255), width=max(2, int(4 * e)))
        luz = [(x_ + (sx - x_) * .35, y_ + (sy - y_) * .35) for x_, y_ in pol[:3]] + [(sx, sy)]
        d.polygon(luz, fill=lerpc(c, (255, 255, 255), .22) + (255,))
    for px, yc, dep in poeira:  # nuvem de poeira no impacto
        if dep > 1.4: continue
        for j in range(4):
            sx, sy = p2s(px + (j - 1.5) * 50 * (1 + dep * 2), yc - 20 - dep * 60 * (j % 2 + 1)); rr = (40 + dep * 170) * e
            d.ellipse((sx - rr, sy - rr * .7, sx + rr, sy + rr * .7), fill=(205, 185, 150, int(170 * (1 - dep / 1.4))))
    nev = int(70 * clamp(lt / dur)) if v.get("nevoa", True) else 0
    if nev: fr.alpha_composite(Image.new("RGBA", fr.size, (200, 180, 150, nev)))

def vfx_faiscas(fr, v, lt, t, p2s, e):
    """V6 (faiscas/chispas citadas nas fichas): tracos quentes com gravidade a partir de (x, y). dur .8; "n", "angulo" [graus min, max], "forca"."""
    dur = v.get("dur", .8)
    if lt > dur: return
    d = ImageDraw.Draw(fr, "RGBA"); rnd = random.Random(v.get("seed", 21)); sx, sy = p2s(v.get("x", 540), v.get("y", 1100))
    a0, a1 = v.get("angulo", (0, 360))
    for i in range(int(v.get("n", 34))):
        ang = math.radians(a0 + rnd.random() * (a1 - a0)); vel = (420 + rnd.random() * 720) * v.get("forca", 1) * e; vida = .3 + rnd.random() * .5
        if lt > vida: continue
        px = sx + math.cos(ang) * vel * lt; py = sy + math.sin(ang) * vel * lt + 1500 * e * lt * lt
        qx = sx + math.cos(ang) * vel * (lt - .035); qy = sy + math.sin(ang) * vel * (lt - .035) + 1500 * e * (lt - .035) ** 2
        a_ = int(255 * (1 - lt / vida)); cc = lerpc((255, 245, 190), (255, 120, 30), clamp(lt / vida))
        d.line([(qx, qy), (px, py)], fill=cc + (a_,), width=max(2, int(5 * e)))

def vfx_lascas(fr, v, lt, t, p2s, e):
    """V6 (particulas de madeira/lascas): pecas pequenas girando e caindo. "cor" [r,g,b] (madeira), dur 1.1, "n"."""
    dur = v.get("dur", 1.1)
    if lt > dur: return
    d = ImageDraw.Draw(fr, "RGBA"); rnd = random.Random(v.get("seed", 17)); sx, sy = p2s(v.get("x", 540), v.get("y", 1100)); base = tuple(v.get("cor", (165, 110, 55)))
    for i in range(int(v.get("n", 22))):
        ang = math.radians(rnd.random() * 360); vel = (200 + rnd.random() * 520) * e; tam = (9 + rnd.random() * 15) * e; rot = rnd.random() * 6.28 + lt * (4 + rnd.random() * 8)
        px = sx + math.cos(ang) * vel * lt; py = sy + math.sin(ang) * vel * lt * .8 - 160 * e * lt + 1700 * e * lt * lt
        a_ = int(255 * min(1, (dur - lt) / .3)); cc = lerpc(base, (95, 62, 30), rnd.random())
        pts = [(px + math.cos(rot + o) * r_, py + math.sin(rot + o) * r_) for o, r_ in ((0, tam), (2.5, tam * .45), (3.14, tam), (5.6, tam * .45))]
        d.polygon(pts, fill=cc + (a_,), outline=(40, 25, 10, a_))

def vfx_nuvem_poeira(fr, v, lt, t, p2s, e):
    """V6: nuvem de poeira que cresce e some (impacto no chao). dur 1.2; "cor" [r,g,b]."""
    dur = v.get("dur", 1.2)
    if lt > dur: return
    d = ImageDraw.Draw(fr, "RGBA"); rnd = random.Random(v.get("seed", 9)); sx, sy = p2s(v.get("x", 540), v.get("y", 1500)); k = lt / dur; cc = tuple(v.get("cor", (205, 190, 165)))
    for i in range(9):
        dx = (rnd.random() - .5) * 2 * (80 + 360 * ease(k, "out")) * e * v.get("largura", 1); rr = (50 + rnd.random() * 60 + 120 * k) * e; dy = -rnd.random() * 120 * e * ease(k, "out")
        d.ellipse((sx + dx - rr, sy + dy - rr * .7, sx + dx + rr, sy + dy + rr * .7), fill=cc + (int(170 * (1 - k) ** 1.4),))

VFX_V3 = {"fogo": vfx_fogo, "fumaca": vfx_fumaca, "onda": vfx_onda, "desabamento": vfx_desabamento,
          "faiscas": vfx_faiscas, "lascas": vfx_lascas, "nuvem_poeira": vfx_nuvem_poeira}  # V6

# ---------------- legenda (1-2 palavras, branca, contorno fino + sombra) ----------------
def blocos_legenda(pal, max_pal=2, max_car=11):
    out, cur = [], []
    for p in pal:
        cur.append(p); txt = " ".join(x["w"] for x in cur)
        if len(cur) >= max_pal or len(txt) >= max_car or re.search(r"[.,!?:;…]$", p["w"]):
            out.append(cur); cur = []
    if cur: out.append(cur)
    res = []
    for i, b in enumerate(out):
        fim = out[i + 1][0]["start"] if i + 1 < len(out) else b[-1]["end"] + .3
        res.append({"t": " ".join(x["w"] for x in b), "ini": b[0]["start"], "fim": min(fim, b[-1]["end"] + .45), "ws": b})
    return res

AMARELO_LEG = (255, 214, 40)
def render_legenda_ativa(palavras, k):
    """V6 (ficha de 44 Shorts: 37 de 44 destacam a palavra falada em cor): bloco com a palavra k em amarelo, as demais brancas."""
    if LEG_SEM_PONTUACAO: palavras = [re.sub(r"[.,:;…]+$", "", p) or p for p in palavras]
    if LEG_CAIXA_ALTA: palavras = [p.upper() for p in palavras]
    f = fonte(LEG_TAM_REF if LEG_REF else (LEG_TAM_V6 if LEG_CAIXA_ALTA else TAM_LEGENDA)); txt = " ".join(palavras); w = int(f.getlength(txt)) + 60; h = f.size + 60
    xs, x = [], 30.0
    for i, p in enumerate(palavras):
        xs.append(x); x += f.getlength(p + (" " if i + 1 < len(palavras) else ""))
    def desenha(d, dx, dy, cores, sw, sf):
        for i, p in enumerate(palavras): d.text((xs[i] + dx, h / 2 + dy), p, font=f, fill=cores(i), anchor="lm", stroke_width=sw, stroke_fill=sf)
    sw_ = 9 if LEG_CAIXA_ALTA else (7 if LEG_REF else 5)
    im = Image.new("RGBA", (w, h)); desenha(ImageDraw.Draw(im), 3, 4, lambda i: (0, 0, 0, 120), sw_, (0, 0, 0, 120))
    im = im.filter(ImageFilter.GaussianBlur(2.5))
    desenha(ImageDraw.Draw(im), 0, 0, lambda i: AMARELO_LEG if (i == k and not LEG_REF) else (255, 255, 255), sw_, (15, 15, 18))
    if w > W - 80: im = im.resize((W - 80, int(h * (W - 80) / w)), Image.LANCZOS)
    return im

def render_legenda(txt):
    f = fonte(TAM_LEGENDA); w = int(f.getlength(txt)) + 60; h = f.size + 60
    im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im)
    d.text((w / 2 + 3, h / 2 + 4), txt, font=f, fill=(0, 0, 0, 120), anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0, 120))
    im = im.filter(ImageFilter.GaussianBlur(2.5)); d = ImageDraw.Draw(im)
    d.text((w / 2, h / 2), txt, font=f, fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=(15, 15, 18))
    if w > W - 80: im = im.resize((W - 80, int(h * (W - 80) / w)), Image.LANCZOS)
    return im

# ---------------- audio ----------------
def duracao(arq):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", arq]).decode())

def palavras_estimadas(texto, dur):
    ws = texto.split(); tot = sum(len(w) + 2 for w in ws); out, acc = [], .15
    for w in ws:
        d = (dur - .4) * (len(w) + 2) / tot; out.append({"w": w, "start": round(acc, 3), "end": round(acc + d, 3)}); acc += d
    return out

SFX = {"whoosh": "anoisesrc=d=0.35:c=pink:a=0.6,bandpass=f=1200:w=900,afade=t=in:d=0.12,afade=t=out:st=0.12:d=0.23",
       "impacto": "anoisesrc=d=0.9:c=brown:a=1,lowpass=f=180,afade=t=out:st=0.05:d=0.85,volume=2.2",
       "pop": "sine=f=700:d=0.07,afade=t=out:st=0.01:d=0.06",
       "rumble": "anoisesrc=d=2.5:c=brown:a=0.9,lowpass=f=90,afade=t=in:d=0.6,afade=t=out:st=1.5:d=1,volume=2",
       "fogo": "anoisesrc=d=2.5:c=pink:a=0.8,bandpass=f=700:w=600,tremolo=f=13:d=0.7,afade=t=in:d=0.3,afade=t=out:st=1.6:d=0.9,volume=1.6",  # V3
       "onda": "anoisesrc=d=2.8:c=pink:a=1,lowpass=f=650,afade=t=in:d=1.1,afade=t=out:st=1.8:d=1,volume=2.2",
       "desabamento": "anoisesrc=d=2.4:c=brown:a=1,lowpass=f=260,tremolo=f=7:d=0.6,afade=t=out:st=0.6:d=1.8,volume=2.6",
       "sting": "sine=f=60:d=1.4,afade=t=out:st=0.05:d=1.3,volume=2.5",  # virada (golpe grave)
       "ding": "sine=f=1320:d=0.28,afade=t=out:st=0.02:d=0.26,volume=0.8"}  # overlays (celular)

def mixar(cfg, video, audio, eventos, saida):
    if cfg.get("mix_relativo"):  # opt-in: musica/SFX em nivel relativo a voz (docs/padrao-obrigatorio-videos.md)
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import mix_relativo, trilha
        return mix_relativo.mixar_relativo(cfg, video, audio, eventos, saida, SFX, duracao, trilha)
    ins = ["-i", video, "-i", audio]; fil = [f"[1:a]loudnorm=I={cfg.get('lufs', -15)}:TP=-1.5:LRA=11,apad[v0]"]; mix = ["[v0]"]; n = 2
    if cfg.get("musica") and os.path.exists(cfg["musica"]):
        ins += ["-stream_loop", "-1", "-i", cfg["musica"]]; fil.append(f"[{n}:a]volume={cfg.get('volume_musica', 0.10)}[mu]"); mix.append("[mu]"); n += 1
    for i, (t, nome) in enumerate(eventos):
        arq = f"_sfx_{nome}.wav"
        if not os.path.exists(arq):
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", SFX.get(nome, SFX["pop"]), arq], check=True)
        ms = max(0, int(t * 1000)); ins += ["-i", arq]
        fil.append(f"[{n}:a]adelay={ms}|{ms},volume={cfg.get('volume_sfx', 0.35)}[s{i}]"); mix.append(f"[s{i}]"); n += 1
    fil.append("".join(mix) + f"amix=inputs={len(mix)}:duration=first:normalize=0,alimiter=limit=0.9[a]")
    dur = f"{duracao(video):.3f}"
    # Passo 1: mixagem em WAV (só áudio). Passo 2: mede a mixagem. Passo 3: normalização LINEAR (só ganho) para
    # -14 LUFS com pico real <= -1,5 dBTP. Antes o pico ficava em ~-0,1 dBTP e podia estourar na recompressão
    # das plataformas. O vídeo continua copiado sem recodificar (imagem idêntica).
    tmp = saida + ".mix.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fil), "-map", "[a]",
                    "-t", dur, "-c:a", "pcm_s16le", tmp], check=True)
    alvo = f"I={cfg.get('lufs', -15)}:TP=-1.5:LRA=20"
    med = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", tmp, "-af", f"loudnorm={alvo}:print_format=json",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    m = json.loads(med[med.rfind("{"):med.rfind("}") + 1])
    ln = (f"loudnorm={alvo}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
          f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video, "-i", tmp, "-filter_complex", f"[1:a]{ln}[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", dur, saida],
                   check=True)
    os.remove(tmp)

# ---------------- V4: cor e luz, atuacao, integracao do boneco, transicoes ----------------
V4, V4CFG = False, {}
ANTECIPA = 0  # reacoes (expr_em/pose_em) adiantadas N quadros; ligado por cfg['antecipa_reacao_quadros']
LOOKS = {  # tom das sombras/luzes, saturacao, contraste, bloom, raios de luz (cor, alfa), brilho do boneco, cor da luz de recorte
    "dia":        dict(sombra=(25, 55, 115), luz=(255, 238, 205), sat=1.30, con=1.10, bloom=.22, raios=None, bon=1.00, rim=(255, 246, 225)),
    "entardecer": dict(sombra=(70, 35, 110), luz=(255, 165, 85), sat=1.34, con=1.10, bloom=.38, raios=((255, 190, 120), 80), bon=.96, rim=(255, 185, 115)),
    "noite":      dict(sombra=(8, 22, 85), luz=(140, 175, 255), sat=1.20, con=1.14, bloom=.45, raios=((165, 195, 255), 55), bon=.78, rim=(150, 190, 255)),
    "tempestade": dict(sombra=(18, 32, 72), luz=(165, 195, 230), sat=1.12, con=1.16, bloom=.28, raios=None, bon=.80, rim=(175, 210, 255)),
    "fogo":       dict(sombra=(70, 12, 18), luz=(255, 145, 55), sat=1.36, con=1.14, bloom=.60, raios=((255, 150, 70), 70), bon=.94, rim=(255, 150, 60)),
    "interior":   dict(sombra=(55, 28, 40), luz=(255, 205, 150), sat=1.28, con=1.10, bloom=.38, raios=((255, 210, 150), 60), bon=.94, rim=(255, 210, 160)),
}
_LUT_CACHE, _RAIOS = {}, {}

def _luts(forca):
    if forca not in _LUT_CACHE:
        _LUT_CACHE[forca] = ([int((255 - v) * forca) for v in range(256)], [int(max(0, v - 110) / 145 * 255 * forca * .7) for v in range(256)],
                             [min(255, max(0, (v - 165) * 3)) for v in range(256)] * 3)
    return _LUT_CACHE[forca]

def _raios(cor_, alfa, src):
    key = (tuple(cor_), alfa, tuple(src))
    if key not in _RAIOS:
        w, h = W // 4, H // 4; m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m); rnd = random.Random(4)
        sx, sy = src[0] * w, src[1] * h
        for i in range(16):
            a = math.radians(rnd.uniform(55, 125)); lg = math.radians(rnd.uniform(1.2, 3.5)); L_ = h * 1.7
            d.polygon([(sx, sy), (sx + math.cos(a - lg) * L_, sy + math.sin(a - lg) * L_), (sx + math.cos(a + lg) * L_, sy + math.sin(a + lg) * L_)],
                      fill=int(rnd.uniform(.35, 1) * alfa))
        m = m.filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR)
        _RAIOS[key] = Image.composite(Image.new("RGB", (W, H), tuple(cor_)), Image.new("RGB", (W, H), (0, 0, 0)), m)
    return _RAIOS[key]

def aplicar_look(fr, sh, lt):
    """V4: grade de cor da referencia - sombras frias/luzes quentes (split-toning), bloom nas luzes, raios de luz."""
    lk = dict(LOOKS.get(sh.get("_look"), LOOKS["dia"]), **sh.get("look_ajuste", {}))
    if V6_LIMPO: lk = dict(lk, bloom=lk["bloom"] * .4, raios=None, sat=lk["sat"] + .08, sombra=tuple(int(c * 1.6) for c in lk["sombra"]))
    rgb = fr.convert("RGB"); L = rgb.convert("L"); ls, lh, lb = _luts(V4CFG.get("tom", .24))
    rgb = Image.composite(Image.new("RGB", (W, H), lk["sombra"]), rgb, L.point(ls))
    rgb = Image.composite(Image.new("RGB", (W, H), lk["luz"]), rgb, L.point(lh))
    if lk["bloom"]:
        sm = rgb.resize((W // 4, H // 4), Image.BILINEAR).point(lb).filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BILINEAR)
        rgb = ImageChops.screen(rgb, ImageEnhance.Brightness(sm).enhance(lk["bloom"]))
    if lk["raios"] and sh.get("raios", True):
        ray = _raios(lk["raios"][0], lk["raios"][1], sh.get("raios_de", (.8, -.05)))
        rgb = ImageChops.screen(rgb, ImageEnhance.Brightness(ray).enhance(.85 + .15 * math.sin(lt * 1.7)))
    rgb = ImageEnhance.Color(rgb).enhance(lk["sat"]); rgb = ImageEnhance.Contrast(rgb).enhance(lk["con"])
    if V6_LIMPO: rgb = ImageEnhance.Brightness(rgb).enhance(1.16)   # cena mais clara/legivel no celular (Gemini: cena escura demais)
    return rgb.convert("RGBA")

def _v4_ator(img, ax, ay, o, oo, lt, t, sh, fr, sx, sy, es):
    """V4: atuacao (balanco, cabeca/corpo no ritmo da fala, pop na troca de expressao, inclinacao do gesto) +
    integracao na luz da cena (tinta ambiente amostrada do fundo, brilho do look, luz de recorte)."""
    lk = LOOKS.get(sh.get("_look"), LOOKS["dia"]); ang, kz, dy = 0.0, 1.0, 0.0; sd = o.get("seed", 0)
    if o.get("atua", V4CFG.get("atuacao", True)):
        ang += math.sin(t * 1.3 + sd) * 1.3
        if o.get("vida", V4CFG.get("vida")):  # opt-in: nunca congela (balanco sutil + cabecada nas palavras enfatizadas)
            ang += math.sin(t * .85 + sd * 1.7) * .9; dy -= (math.sin(t * 1.9 + sd) * .5 + .5) * 4 * es
            for te in o.get("enfase", []):
                q = (lt - te) / .22
                if 0 <= q < 1: dy += math.sin(q * math.pi) * 10 * es; ang += math.sin(q * math.pi) * 1.6
        if oo.get("fala"): dy -= abs(math.sin(t * 9 + sd)) * 9 * es; ang += math.sin(t * 4.6 + sd) * 2.2
        trocas = [tt for ch in ("expr_em", "pose_em") for tt, _ in o.get(ch, []) if 0 < tt <= lt]
        if trocas:
            q = (lt - max(trocas)) / .24
            if q < 1: kz = 1 + .09 * math.sin(q * math.pi); dy -= 26 * es * math.sin(q * math.pi)
        if o.get("em", 0) > 0 and lt - o["em"] < .22: kz *= .72 + .28 * ease((lt - o["em"]) / .22, "out")
        ang += (_LEAN + o.get("inclina_corpo", 0)) * (-1 if o.get("espelhar") else 1)
    if o.get("integra", V4CFG.get("integra", True)):
        bx0, by0 = int(clamp(sx - 160, 0, W - 2)), int(clamp(sy - 900 * es, 0, H - 2))
        amb = fr.crop((bx0, by0, int(clamp(sx + 160, bx0 + 1, W)), int(clamp(sy, by0 + 1, H)))).convert("RGB").resize((1, 1), Image.BOX).getpixel((0, 0))
        mx_ = max(1, max(amb)); amb = tuple(int(lerp(255, c * 255 / mx_, .28) * lk["bon"]) for c in amb)
        al = img.split()[3]; rgb = ImageChops.multiply(img.convert("RGB"), Image.new("RGB", img.size, amb))
        dd = max(2, int(7 * es * 2)); edge = ImageChops.subtract(al, ImageChops.offset(al, -dd, dd))
        edge = ImageChops.multiply(edge.filter(ImageFilter.GaussianBlur(max(1, dd // 3))), al).point(lambda v: int(v * .7))
        rgb = Image.composite(Image.new("RGB", img.size, lk["rim"]), rgb, edge)
        img = rgb.convert("RGBA"); img.putalpha(al)
    if abs(kz - 1) > .003:
        img = img.resize((max(1, int(img.width * kz)), max(1, int(img.height * kz))), Image.BILINEAR); ax, ay = ax * kz, ay * kz
    if abs(ang) > .05:
        img = img.rotate(ang, resample=Image.BILINEAR, center=(ax, ay))
    return img, ax, ay - dy

def _zoom(fr, z):
    if z <= 1.002: return fr
    w, h = int(W / z), int(H / z); x0, y0 = (W - w) // 2, (H - h) // 2
    return fr.crop((x0, y0, x0 + w, y0 + h)).resize((W, H), Image.BILINEAR)

def _zblur(fr, z, f):
    a = _zoom(fr, z)
    if f < .08: return a
    return Image.blend(Image.blend(a, _zoom(fr, z * (1 + .05 * f)), .5), _zoom(fr, z * (1 + .11 * f)), .33)

def trans_viagem(a, b, k):
    """V4: a camera 'atravessa' para o proximo lugar - o plano velho afunda num zoom borrado e o novo chega assentando."""
    m = math.sin(k * math.pi)
    return Image.blend(_zblur(a, 1 + .55 * k, m), _zblur(b, 1.32 - .32 * ease(k, "out"), m), ease(k))

def trans_deslize(a, b, k, d=1):
    """V4: pan lateral rapido de um enquadramento ao outro (mesmo lugar), com borrao de movimento."""
    off = int(W * ease(k)); out = Image.new("RGBA", (W, H))
    out.paste(a, (-off * d, 0)); out.paste(b, ((W - off) * d, 0))
    return whip(out, k, d)

# ---------------- V5: PONTE POR TELAS (opt-in: "ponte_telas": true no projeto.json; sem ela tudo renderiza identico) ----------------
# Troca de lugar = a camera sai da cena A por uma TELA (computador), atravessa um palco e MERGULHA numa segunda tela (telao) onde a cena B ja esta
# rodando, ate ela preencher o quadro. Tres fases de dur_transicao (padrao .26 s) cada, com os MESMOS parametros de camera do motor:
#   1) viagem: zoom que sai da cena A ate mostrar a tela do computador (ease out2, desfoque radial sin(pi*k) de _zblur);
#   2) deslize: pan lateral ate o telao (ease inout, desfoque de movimento whip());
#   3) viagem: zoom que entra no telao ate a cena B preencher o quadro (ease out2).
# Camera viva: o mesmo tremido de mao do motor (V4: 4/z px e 0,3 grau). Nos extremos (k=0 e k=1) o quadro e IDENTICO a cena A / cena B.
_PALCO = {}
PALCO_S1, PALCO_S2 = .56, .64          # tamanho das telas no palco (fracao do quadro)

def _palco_bg(w, h):
    key = (w, h)
    if key not in _PALCO:
        SW = 2 * w; bg = Image.new("RGB", (SW, h)); d = ImageDraw.Draw(bg)
        for y in range(h): k = y / h; d.line([(0, y), (SW, y)], fill=(int(lerp(10, 26, k)), int(lerp(16, 40, k)), int(lerp(40, 92, k))))
        d = ImageDraw.Draw(bg, "RGBA"); rnd = random.Random(8)
        for cx in (int(w * .15), int(w * 1.2), int(w * 1.8)):    # refletores
            d.polygon([(cx - 14, 0), (cx + 14, 0), (cx + 220, int(h * .8)), (cx - 220, int(h * .8))], fill=(255, 244, 200, 18)); d.ellipse([cx - 22, -12, cx + 22, 22], fill=(255, 250, 230, 230))
        for _ in range(500):                                      # torcida ao fundo do telao
            x, y = rnd.randint(w, SW), rnd.randint(int(h * .62), int(h * .84)); d.ellipse([x, y, x + 7, y + 7], fill=tuple(rnd.choice([60, 90, 150, 215]) for _ in range(3)) + (140,))
        d.rectangle([0, int(h * .86), SW, h], fill=(20, 22, 38, 255)); d.rectangle([0, int(h * .86), SW, int(h * .86) + 9], fill=(96, 72, 50, 255))   # bancada/piso
        _PALCO[key] = bg.filter(ImageFilter.GaussianBlur(1.2)).convert("RGBA")
    return _PALCO[key]

def _palco_tela(out, conteudo, cx, cy, z, c_world, s, w, h, estilo):
    """desenha uma tela (moldura + conteudo) do palco na camera (cx, cy, z)."""
    rw, rh = s * w, s * h; pad = .045 * rw
    x0, y0 = (c_world[0] - rw / 2 - cx) * z + w / 2, (c_world[1] - rh / 2 - cy) * z + h / 2
    X0, Y0, X1, Y1 = x0 - pad * z, y0 - pad * z, x0 + (rw + pad) * z, y0 + (rh + pad) * z
    d = ImageDraw.Draw(out)
    def ret(x0_, y0_, x1_, y1_, fill):          # retangulo tolerante a coordenadas invertidas/fora do quadro (zoom grande)
        if x1_ < x0_ or y1_ < y0_: return
        d.rectangle([x0_, y0_, x1_, y1_], fill=fill)
    piso = (.86 * h - cy) * z + h / 2
    if estilo == "pc":     # pescoco e base do monitor sobre a bancada
        bx = (X0 + X1) / 2; ret(bx - .05 * rw * z, Y1, bx + .05 * rw * z, piso, (40, 44, 62)); ret(bx - .22 * rw * z, piso - 12 * z, bx + .22 * rw * z, piso + 6 * z, (40, 44, 62))
    else:                  # telao: dois postes ate o piso
        for fx in (.12, .88):
            px = X0 + (X1 - X0) * fx; ret(px - .018 * rw * z, Y1, px + .018 * rw * z, piso, (24, 26, 40))
    d.rounded_rectangle([X0, Y0, X1, Y1], radius=max(2, int(10 * z)), fill=(10, 12, 20))
    W_, H_ = max(1, int(round(X1 - X0 - 2 * pad * z))), max(1, int(round(Y1 - Y0 - 2 * pad * z)))
    out.paste(conteudo.convert("RGB").resize((W_, H_), Image.BILINEAR), (int(round(x0)), int(round(y0))))

def trans_tela(a, b, lt, d, dire=1, idx=0):
    """quadro da ponte por telas no instante lt (0 .. 3d) da cena B; a = cena A (continua), b = cena B."""
    w, h = a.size; th = V4CFG.get("tremido", 1.0)
    c1, c2 = ((.5 * w, .56 * h), (1.5 * w, .46 * h)) if dire >= 0 else ((1.5 * w, .56 * h), (.5 * w, .46 * h))
    z1, z2 = 1 / PALCO_S1, 1 / PALCO_S2
    if lt < d:
        k = lt / d; u = ease(k, "out2"); cx, cy, z = c1[0], lerp(c1[1], h * .5, u * .35), lerp(z1, 1.0, u)
    elif lt < 2 * d:
        k = (lt - d) / d; u = ease(k, "inout"); cx, cy, z = lerp(c1[0], c2[0], u), lerp(h * .5 + (c1[1] - h * .5) * .65, c2[1], u), 1.0
    else:
        k = min(1.0, (lt - 2 * d) / d); u = ease(k, "out2"); cx, cy, z = c2[0], lerp(c2[1] + (h * .5 - c2[1]) * .35, c2[1], u), lerp(1.0, z2, u)
    s0 = idx * 1.7; m_ = 1.0 if 0 < lt < 3 * d else 0.0       # camera de mao (V4), zerada nos extremos para casar com A e B
    cx += (math.sin(lt * 1.9 + s0) * .6 + math.sin(lt * 3.7 + s0 * 2) * .4) * 4 * th / z * m_; cy += (math.cos(lt * 1.6 + s0) * .6 + math.sin(lt * 4.1 + s0) * .4) * 4 * th / z * m_
    bg = _palco_bg(w, h); vw, vh = w / z, h / z; x0, y0 = cx - vw / 2, cy - vh / 2
    out = bg.crop((int(x0), int(y0), int(x0 + vw), int(y0 + vh))).resize((w, h), Image.BILINEAR).convert("RGB") if (x0 >= 0 and y0 >= 0 and x0 + vw <= bg.width and y0 + vh <= bg.height) else Image.new("RGB", (w, h), (10, 16, 40))
    s1 = (c1, PALCO_S1, a, "pc"); s2 = (c2, PALCO_S2, b, "telao")
    for c_, s_, cont, est in (s1, s2): _palco_tela(out, cont, cx, cy, z, c_, s_, w, h, est)
    out = out.convert("RGBA")
    fase_blur = math.sin(math.pi * (k if (lt < d or lt >= 2 * d) else 0)) * .9
    if lt < d or lt >= 2 * d: return _zblur(out, 1.0, fase_blur)
    return whip(out, (lt - d) / d, dire)

# ---------------- camera + render ----------------
def _catmull(pts, k):
    """pts = [[cx,cy,zoom,rot], ...] igualmente espacados em k (0..1); spline Catmull-Rom (movimento curvo, tipo drone/grua)."""
    n = len(pts)
    if n == 1: return tuple(pts[0])
    f = min(max(k, 0), 1) * (n - 1); i = min(int(f), n - 2); u = f - i
    P = lambda j: [float(v) for v in list(pts[min(max(j, 0), n - 1)]) + [0] * (4 - len(pts[min(max(j, 0), n - 1)]))]
    p0, p1, p2, p3 = P(i - 1), P(i), P(i + 1), P(i + 2)
    return tuple(.5 * (2 * b + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (-a + 3 * b - 3 * c + d) * u ** 3) for a, b, c, d in zip(p0, p1, p2, p3))

def _ef_drone(de, para):  # arco lateral + sobe + abre (afasta) com leve giro: "drone" revelando o cenario
    (x0, y0, z0, r0), (x1, y1, z1, r1) = de, para; dx = 90
    return [[x0, y0, z0, r0], [x0 + dx, (y0 + y1) / 2 - 60, (z0 + z1) / 2 * .97, r0 + 1.5], [x1 + dx * .4, y1 - 20, z1, r1 + 2.0], [x1, y1, z1, r1]]

def _ef_empurrao(de, para):  # push-in com giro (virada): chega girando ate 4 graus
    (x0, y0, z0, r0), (x1, y1, z1, r1) = de, para
    return [[x0, y0, z0, r0], [(x0 + x1) / 2, (y0 + y1) / 2, z0 + (z1 - z0) * .35, r0 + 1], [x1, y1, z1 * 1.04, r1 + 4]]

def _ef_recuo(de, para):  # afastamento: comeca fechado, abre e revela (zoom out suave com leve queda)
    (x0, y0, z0, r0), (x1, y1, z1, r1) = de, para
    return [[x0, y0, max(z0, z1), r0], [(x0 + x1) / 2, (y0 + y1) / 2 + 15, (max(z0, z1) + min(z0, z1)) / 2, r0 - .6], [x1, y1, min(z0, z1), r1]]

def _ef_grua(de, para):  # grua: varre na vertical mantendo o zoom, com sobe-e-desce curto
    (x0, y0, z0, r0), (x1, y1, z1, r1) = de, para
    return [[x0, y0, z0, r0], [x0, y0 + (y1 - y0) * .5 - 40, z0 * 1.02, r0], [x1, y1, z1, r1]]

_EFEITOS_CAM = {"drone": _ef_drone, "empurrao": _ef_empurrao, "recuo": _ef_recuo, "grua": _ef_grua}

def camera(sh, lt):
    c = sh.get("camera", {}); dur = max(.1, sh["fim"] - sh["inicio"])
    de = c.get("de", [540, 960, 1.0, 0]); para = c.get("para", [de[0], de[1], de[2] * 1.08, de[3] if len(de) > 3 else 0])
    de = list(de) + [0] * (4 - len(de)); para = list(para) + [0] * (4 - len(para))
    k = ease(lt / dur, c.get("ease", "inout"))
    cx, cy, z, rot = (lerp(a, b, k) for a, b in zip(de, para))
    pts = c.get("caminho") or _EFEITOS_CAM.get(c.get("efeito"), lambda d, p: None)(de, para)  # opt-in: caminho curvo / efeitos de camera
    if pts:
        cx, cy, z, rot = _catmull(pts, ease(lt / dur, c.get("ease", "inout")) if not c.get("caminho") else clamp(lt / dur))
    for ch in c.get("chutes", []):  # opt-in: "tranco" de zoom em impacto/virada: {"em": seg, "forca": .12, "dur": .3}
        q = (lt - ch.get("em", 0)) / ch.get("dur", .3)
        if 0 <= q < 1: z *= 1 + ch.get("forca", .12) * (1 - ease(q, "out"))
    tre = c.get("tremor", 0)
    for v in sh.get("vfx", []):
        if v["tipo"] == "tremor" and v.get("em", 0) <= lt <= v.get("em", 0) + v.get("dur", 1.2): tre = max(tre, v.get("forca", 18))
        elif v["tipo"] in ("desabamento", "onda") and v.get("tremor", True) and v.get("em", 0) <= lt <= v.get("em", 0) + v.get("dur", 2.0):
            tre = max(tre, v.get("forca", 14 if v["tipo"] == "desabamento" else 9))  # V3
    if tre:
        cx += math.sin(lt * 53) * tre; cy += math.cos(lt * 47) * tre
    if V4:  # V4: camera de mao (nunca 100% parada) + entrada "snap" (chega com tranco de zoom)
        s0 = sh.get("_idx", 0) * 1.7; th = sh.get("tremido", V4CFG.get("tremido", 1.0))
        if th:
            cx += (math.sin(lt * 1.9 + s0) * .6 + math.sin(lt * 3.7 + s0 * 2) * .4) * 4 * th / z
            cy += (math.cos(lt * 1.6 + s0) * .6 + math.sin(lt * 4.1 + s0) * .4) * 4 * th / z; rot += math.sin(lt * 1.3 + s0) * .3 * th
        if sh.get("entrada") == "snap" and lt < .32: z *= 1 + .28 * (1 - ease(lt / .32, "out"))
    if sh.get("limitar_camera", sh.get("cenario", {}).get("tipo") == "placa3d") and sh.get("_bg") is not None:  # V3.1
        bw, bh = sh["_bg"].size; zz = max(.6, z); hx, hy = W / (2 * zz), H / (2 * zz)
        cx = min(max(cx, hx), bw / S - hx) if bw / S >= 2 * hx else bw / S / 2
        cy = min(max(cy, hy), bh / S - hy) if bh / S >= 2 * hy else bh / S / 2
    return cx, cy, max(.6, z), rot

def _foco_em(sh, lt):
    """Rack focus: sh["foco"]=[{"em":s,"ator":i|"fundo","dur":.4}, ...] -> posicao de foco (indice fracionario do ator; -1 = fundo). None = desligado."""
    fl = sh.get("foco")
    if not fl: return None
    pos = lambda f: -1.0 if f.get("ator") == "fundo" else float(f.get("ator", 0))
    f_atual = pos(fl[0])
    for f in sorted(fl[1:], key=lambda x: x.get("em", 0)):
        q = (lt - f.get("em", 0)) / max(.05, f.get("dur", .4))
        if q <= 0: break
        f_atual = lerp(f_atual, pos(f), ease(min(1, q), "inout")) if q < 1 else pos(f)
    return f_atual

def _paralaxe(fr, sh, lt, dur, c):
    """Travelling 2.5D: o primeiro plano desliza mais que o fundo (camera 'atravessando' o cenario).
    camera.travelling={"dx":90,"forca":1.0,"mapa":"arquivo_prof.png"}; sem mapa usa gradiente (embaixo=perto, topo=longe)."""
    import numpy as np
    tv = c["travelling"]; k = ease(lt / dur, c.get("ease", "inout")) - .5; amp = tv.get("dx", 90) * k * tv.get("forca", 1.0) * (W / 1080)
    key = (tv.get("mapa"), W, H)
    if key not in _PROF:
        if tv.get("mapa") and os.path.exists(tv["mapa"]): m = np.asarray(Image.open(tv["mapa"]).convert("L").resize((W, H)), dtype=np.float32) / 255
        else: m = np.repeat((np.linspace(0, 1, H, dtype=np.float32) ** 1.6)[:, None], W, axis=1)
        _PROF[key] = m
    m = _PROF[key]; a = np.asarray(fr.convert("RGB")); xs = np.arange(W)[None, :] - (m * amp).astype(np.int32)
    out = np.take_along_axis(a, np.clip(xs, 0, W - 1)[:, :, None].repeat(3, axis=2), axis=1)
    return Image.fromarray(out).convert("RGBA")
_PROF = {}

def montar_quadro(sh, lt, t):
    CABECAS.clear()
    cx, cy, z, rot = camera(sh, lt)
    vw, vh = W / z * S, H / z * S; x0, y0 = cx * S - vw / 2, cy * S - vh / 2
    bg = sh["_bg"]
    fr = bg.crop((int(x0), int(y0), int(x0 + vw), int(y0 + vh))).resize((W, H), Image.BILINEAR)
    fator = W / vw
    if sh.get("camera", {}).get("travelling"): fr = _paralaxe(fr, sh, lt, max(.1, sh["fim"] - sh["inicio"]), sh["camera"])  # opt-in
    foco = _foco_em(sh, lt); raio_foco = sh.get("foco_raio", 5)
    if foco is not None:  # fundo desfocado quando o foco esta num ator; nitido quando o foco e o fundo
        _fb = max(0.0, min(1.0, foco + 1))
        if _fb > .05: fr = fr.filter(ImageFilter.GaussianBlur(raio_foco * _fb))
    dof = sh.get("dof", V4CFG.get("dof"))  # opt-in: desfoque de fundo em planos fechados (so o cenario; atores ficam nitidos)
    if dof:
        dz = dof if isinstance(dof, dict) else {}
        if z >= dz.get("z_min", 1.25): fr = fr.filter(ImageFilter.GaussianBlur(dz.get("raio", 4) * min(1.0, (z - dz.get("z_min", 1.25)) / .25 + .4)))
    def w2s(x, y): return ((x - x0) * fator, (y - y0) * fator)
    def p2s(x, y): return w2s(x * S, y * S)  # coordenadas do projeto (1080x1920)
    if sh.get("_dyn"): sh["_dyn"](fr, t, w2s, fator, lt)
    dur = max(.1, sh["fim"] - sh["inicio"]); kk = clamp(lt / dur)
    itens = []
    for p in sh.get("props", []): itens.append((p.get("y", 1500), "p", p))
    for a in sh.get("atores", []): itens.append((lerp(a.get("y", 1650), a.get("para", [0, a.get("y", 1650)])[1], kk) if a.get("para") else a.get("y", 1650), "a", a))
    frente = []
    for _, tp, o in sorted(itens, key=lambda x: x[0]):
        if lt < o.get("em", 0) or ("ate" in o and lt > o["ate"]): continue
        if tp == "p" and o.get("frente"): frente.append(o); continue
        if tp == "p":
            img = o["_img"]
            if o.get("_img2") is not None and int(lt * 9) % 2: img = o["_img2"]
            px_, py_, esc_ = o.get("x", 540), o.get("y", 1500), o.get("escala", 1)
            if o.get("para"):   # opt-in: prop que se move na cena (ancorado na camera), ex.: trem saindo do tunel, ave cruzando
                km = ease((lt - o.get("em", 0)) / max(.1, o.get("dur_mov", 1.5)), o.get("ease", "inout")); px_ = lerp(px_, o["para"][0], km); py_ = lerp(py_, o["para"][1], km); esc_ = lerp(esc_, o.get("escala_para", esc_), km)
                if o.get("espelha") and o["para"][0] < o.get("x", 540): img = img.transpose(Image.FLIP_LEFT_RIGHT)
            sx, sy = p2s(px_, py_); e = fator * S * esc_
            e *= (1 - (1 - ease((lt - o.get("em", 0)) / .25, "out")) * .3) if o.get("pop") else 1
            im = img.resize((max(1, int(img.width * e)), max(1, int(img.height * e))), Image.BILINEAR)
            fr.alpha_composite(im, (int(sx - im.width / 2), int(sy - im.height)))
        else:
            ka = ease((lt - o.get("em", 0)) / max(.1, o.get("dur_mov", dur - o.get("em", 0))), "inout") if o.get("para") else 0
            x = lerp(o.get("x", 540), o["para"][0], ka) if o.get("para") else o.get("x", 540)
            y = lerp(o.get("y", 1650), o["para"][1], ka) if o.get("para") else o.get("y", 1650)
            fala = o.get("fala_em") and any(a_ <= lt <= b_ for a_, b_ in o["fala_em"])
            e = fator * S * .5  # 1 px do boneco base = 0,5 unidade do projeto
            oo = dict(o, fala=fala or o.get("fala"))
            if V4: oo["_v4"] = True
            for chave in ("expr", "pose"):  # V2: [[t, valor], ...] troca expressao/pose no meio do plano (reacao na palavra)
                for t_, v_ in sorted(o.get(chave + "_em", [])):
                    if lt >= t_ - ANTECIPA / FPS: oo[chave] = v_  # ANTECIPA=0 (padrao): comportamento antigo
            if o.get("olhar_em"):  # V3: virar a cabeca animado
                oo["_vira"] = _anim(o["olhar_em"], lt, _conv_olhar(o.get("vira", o.get("olhar", 0)) or 0), _conv_olhar)
            if o.get("gira_em"): oo["gira"] = _anim(o["gira_em"], lt, o.get("gira", 0))
            if oo.get("fala") and PALAVRAS and BOCA_SYNC and o.get("boca_sync", True): oo["_visema"] = visema(t)  # V3
            img, (ax, ay) = desenhar_boneco(oo, t, e)
            if foco is not None:  # rack focus: ator fora de foco fica desfocado (so quem esta no foco fica nitido)
                _i = next((j for j, a_ in enumerate(sh["atores"]) if a_ is o), 0); _d = 1.0 if foco < 0 else min(1.0, abs(_i - foco))
                if _d > .05: img = img.filter(ImageFilter.GaussianBlur(raio_foco * _d * .6))
            sx, sy = p2s(x, y); es = e * o.get("escala", 1)
            if V4: img, ax, ay = _v4_ator(img, ax, ay, o, oo, lt, t, sh, fr, sx, sy, es)
            if o.get("sombra", True):
                sombra_chao(fr, sx, sy, int(150 * es), int(30 * es), SOMBRA_A)
                if SOMBRA_CONTATO: sombra_chao(fr, sx, sy, int(100 * es), int(15 * es), 185)
            fr.alpha_composite(img, (int(sx - ax), int(sy - ay)))
            hr = 122 * e * o.get("escala", 1); hy_ = sy - 595 * e * o.get("escala", 1)
            CABECAS.append((sx - hr * 1.3, hy_ - hr * 1.9, sx + hr * 1.3, hy_ + hr * 1.15))
    for o in frente:  # V2: objeto em primeiro plano, maior, desfocado e com paralaxe (profundidade)
        par = o.get("paralaxe", 1.35); sx, sy = p2s(o.get("x", 540), o.get("y", 1900))
        sx = W / 2 + (sx - W / 2) * par; sy = H / 2 + (sy - H / 2) * par
        e = fator * S * o.get("escala", 1) * par; img = o["_img"]
        im = img.resize((max(1, int(img.width * e)), max(1, int(img.height * e))), Image.BILINEAR)
        if o.get("desfoque", 6): im = im.filter(ImageFilter.GaussianBlur(o.get("desfoque", 6)))
        fr.alpha_composite(im, (int(sx - im.width / 2), int(sy - im.height)))
    for v in sh.get("vfx", []):
        em = v.get("em", 0)
        if v["tipo"] == "linhas" and em <= lt <= em + v.get("dur", .5):
            sx, sy = p2s(v.get("x", 540), v.get("y", 900)); vfx_linhas(fr, (lt - em) / v.get("dur", .5), sx, sy, v.get("estilo", "impacto"))
        if v["tipo"] == "explosao" and em <= lt <= em + v.get("dur", 1.4):
            sx, sy = p2s(v.get("x", 540), v.get("y", 1100)); vfx_explosao(fr, (lt - em) / v.get("dur", 1.4), sx, sy, v.get("tam", 500) * fator * S)
        elif v["tipo"] in ("chuva", "poeira"): vfx_particulas(fr, t, v["tipo"], w2s)
        elif v["tipo"] == "brilho" and lt >= em:
            sx, sy = p2s(v.get("x", 540), v.get("y", 800)); brilho(fr, int(sx), int(sy), int(v.get("raio", 300) * fator), tuple(v.get("cor", (255, 230, 160))), v.get("forca", 160))
        if v["tipo"] in VFX_V3 and lt >= em and (lt <= em + v.get("dur", 1e9) or v.get("fica", v["tipo"] in ("onda", "desabamento"))):
            VFX_V3[v["tipo"]](fr, v, lt - em, t, p2s, fator * S)
    if LUZ_FOGO:
        fs = []
        for v in sh.get("vfx", []):
            if v["tipo"] == "fogo" and lt >= v.get("em", 0):
                sx, sy = p2s(v.get("x", 540), v.get("y", 1750)); al = v.get("altura", 520) * fator * S
                fs.append((sx, sy - al * .35, max(v.get("largura", 600), v.get("altura", 520)) * fator * S * 1.5, v.get("intensidade", 1.0)))
            elif v["tipo"] == "explosao" and v.get("em", 0) <= lt <= v.get("em", 0) + v.get("dur", 1.4):
                sx, sy = p2s(v.get("x", 540), v.get("y", 1100)); fs.append((sx, sy, v.get("tam", 500) * fator * S * 1.2, 1.3 * (1 - (lt - v.get("em", 0)) / v.get("dur", 1.4))))
        if fs: fr = luz_fogo(fr, fs, t)
    if abs(rot) > .05: fr = _rot(fr, rot)
    # foco raso: desfoca o fundo em closes (simula profundidade de campo) -> feito no bg pre-processado
    gr = sh.get("_grade")
    if gr: fr = Image.blend(fr, Image.new("RGBA", (W, H), gr + (255,)), sh.get("forca_grade", .12))
    if V4 and sh.get("_look"): fr = aplicar_look(fr, sh, lt)  # V4: substitui saturacao/contraste fixos
    else:
        if SATURACAO != 1.0: fr = ImageEnhance.Color(fr).enhance(SATURACAO)  # V2: cores vivas como na referencia
        if CONTRASTE != 1.0: fr = ImageEnhance.Contrast(fr).enhance(CONTRASTE)
    fr.alpha_composite(VINHETA)
    return fr

def _rot(fr, rot):
    r_ = math.radians(abs(rot)); z = (math.cos(r_) + (H / W) * math.sin(r_)) * 1.01  # V2: cobre o quadro inteiro (sem cantos pretos)
    big = fr.resize((int(W * z), int(H * z)), Image.BILINEAR).rotate(rot, resample=Image.BILINEAR)
    return big.crop(((big.width - W) // 2, (big.height - H) // 2, (big.width - W) // 2 + W, (big.height - H) // 2 + H))

def whip(fr, k, direcao=1):
    """borrão de movimento horizontal + deslocamento (chicote)"""
    forca = math.sin(k * math.pi); n = 7; desl = int(220 * forca) * direcao
    if forca < .05: return fr
    acc = None
    for i in range(n):
        off = int(desl * (i / (n - 1) - .5) * 2)
        sh = ImageChops.offset(fr, off, 0)
        acc = sh if acc is None else Image.blend(acc, sh, 1 / (i + 1))
    return acc

def resolver_camera(sh):
    """camera de/para pode ser [cx,cy,zoom,rot] ou {"ator":i,"parte":"rosto|corpo|pes","zoom":z,"dx":0,"dy":0,"rot":0}
    -> enquadra o ator automaticamente (rosto = close; corpo = plano medio)."""
    c = sh.get("camera", {})
    for k in ("de", "para"):
        v = c.get(k)
        if isinstance(v, dict):
            a = sh["atores"][v.get("ator", 0)]; e = a.get("escala", 1)
            x, y = (a["para"] if (k == "para" and a.get("para")) else (a.get("x", 540), a.get("y", 1650)))
            alt = {"rosto": 300, "busto": 250, "corpo": 190, "pes": 0}.get(v.get("parte", "rosto"), 300) * e
            # rosto um pouco acima do centro da tela (a legenda fica em ~70%)
            z = v.get("zoom", 3.0); off = {"rosto": -150, "busto": -110, "corpo": -60, "pes": 0}.get(v.get("parte", "rosto"), 0) / z
            c[k] = [x + v.get("dx", 0), y - alt - off + v.get("dy", 0), z, v.get("rot", 0)]
    if "de" in c and "para" not in c:
        d = c["de"]; c["para"] = [d[0], d[1], d[2] * c.get("push", 1.08), d[3] if len(d) > 3 else 0]
    if "de" in c and list(c["de"])[:3] == list(c["para"])[:3]:  # V2: camera parada vira push-in leve
        d = list(c["para"]) + [0] * (4 - len(c["para"])); c["para"] = [d[0], d[1], d[2] * 1.06, d[3]]
    sh["camera"] = c
    if V4: preparar_v4(sh)

def camera_intensa(de, pa, i):
    """V6: camera intensa e variada (fichas: zoom in em 41 de 44 videos, pan/travelling em 30+, zoom out/aereo, mudanca a cada ~2,5 s).
    Troca o movimento fraco por um destes, em rodizio por plano: push-in forte, travelling lateral, push-in com giro, recuo, grua, arranque."""
    z, s_ = de[2], (1 if i % 2 == 0 else -1); k = i % 6
    if k == 0: return de, [pa[0], pa[1], z * 1.38, pa[3]]
    if k == 1: return de, [pa[0] + s_ * 190 / z, pa[1], z * 1.12, pa[3] + s_ * 1.2]
    if k == 2: return de, [pa[0], pa[1], z * 1.30, pa[3] + s_ * 3.5]
    if k == 3: return [de[0], de[1], z * 1.32, de[3] + s_ * 2.0], [pa[0], pa[1], z, pa[3]]       # recuo (abre)
    if k == 4: return de, [pa[0], pa[1] + s_ * 230 / z, z * 1.10, pa[3]]                          # grua
    return de, [pa[0] + s_ * 70 / z, pa[1], z * 1.48, pa[3] - s_ * 2.0]                           # arranque rapido (ease out2)

def preparar_v4(sh):
    """V4: look pelo arco de luz, hora do fundo, camera viva (dolly + deriva) e desfoque de fundo pelo zoom."""
    if sh.get("_v4ok"): return
    sh["_v4ok"] = True; lk = sh.get("look")
    if lk is None:
        for t_, nome in sorted(V4CFG.get("arco", [])):
            if sh.get("inicio", 0) >= t_ - 1e-6: lk = nome
    sh["_look"] = lk or V4CFG.get("look", "dia")
    cen = sh.get("cenario", {})
    if "hora" not in cen and cen.get("tipo") == "placa3d": cen["hora"] = "noite" if sh["_look"] == "noite" else "dia"
    c = sh.get("camera", {})
    if "de" in c and sh.get("camera_viva", V4CFG.get("camera_viva", True)):
        de = list(c["de"]) + [0] * (4 - len(c["de"])); pa = list(c["para"]) + [0] * (4 - len(c["para"]))
        s_ = 1 if sh.get("_idx", 0) % 2 == 0 else -1
        if abs(pa[2] / de[2] - 1) < .14 and math.hypot(pa[0] - de[0], pa[1] - de[1]) < 60 / de[2]:
            if V4CFG.get("camera_intensa"): de, pa = camera_intensa(de, pa, sh.get("_idx", 0))   # V6
            else: pa = [pa[0] + s_ * 55 / de[2], pa[1], de[2] * 1.18, pa[3] + s_ * 1.8]   # movimento fraco -> dolly + deriva lateral
        c["de"], c["para"] = de, pa; c.setdefault("ease", "out2")
        if "desfoque_fundo" not in sh and sh.get("atores"):
            z0 = de[2]; sh["desfoque_fundo"] = 7 if z0 >= 2.6 else (3 if z0 >= 1.6 else 0)


def carregar_extras(cfg):
    global ANCORA
    arq = cfg.get("extras")
    if arq and os.path.exists(arq):
        spec = importlib.util.spec_from_file_location("extras", arq); mod = importlib.util.module_from_spec(spec); mod.M = sys.modules[__name__]; spec.loader.exec_module(mod)
        CENARIOS.update(getattr(mod, "CENARIOS", {})); PROPS.update(getattr(mod, "PROPS", {}))
        ANCORA = getattr(mod, "ANCORA", ANCORA)  # V3.1

_OVL = None
def overlays():
    """modulo overlays.py (celular/contador), carregado so quando um plano tem "overlays" (06/12/2026)."""
    global _OVL
    if _OVL is None:
        sp = importlib.util.spec_from_file_location("overlays", os.path.join(os.path.dirname(os.path.abspath(__file__)), "overlays.py"))
        _OVL = importlib.util.module_from_spec(sp); sp.loader.exec_module(_OVL)
    return _OVL

ANCORA = None  # V3.1: func(cenario, ancora) -> {"x", "y", "escala"?} (extras_placas_3d.py registra)
def resolver_ancoras(sh):
    """V3.1: posiciona/escala atores e props pela calibracao do fundo ("ancora"). Valores explicitos vencem."""
    cen = sh.get("cenario", {})
    for eh_prop, o in [(False, a) for a in sh.get("atores", [])] + [(True, p) for p in sh.get("props", [])]:
        if "ancora" not in o and "para_ancora" not in o: continue
        if ANCORA is None: raise RuntimeError("'ancora' precisa de extras com ANCORA (extras_placas_3d.py)")
        if "ancora" in o:
            pos = ANCORA(cen, o["ancora"])
            if eh_prop: pos.pop("escala", None)
            for k, v in pos.items(): o.setdefault(k, v)
            o["x"] = o["x"] + o.get("ancora_dx", 0); o["y"] = o["y"] + o.get("ancora_dy", 0)
            if "escala_k" in o: o["escala"] = round(o.get("escala", 1) * o["escala_k"], 3)
        if "para_ancora" in o:
            pp = ANCORA(cen, o["para_ancora"]); o.setdefault("para", [pp["x"] + o.get("ancora_dx", 0), pp["y"] + o.get("ancora_dy", 0)])

VINHETA = None
CABECAS = []
SATURACAO, CONTRASTE = 1.22, 1.06  # V2: padrao; projeto.json pode mudar com "saturacao"/"contraste"

def y_legenda_livre(y, h, w=500):
    """legenda nunca em cima de rosto: tenta y padrao, depois abaixo das cabecas, depois acima"""
    def bate(yc): return any(not (yc + h / 2 < b[1] or yc - h / 2 > b[3]) and b[2] > W / 2 - w / 2 and b[0] < W / 2 + w / 2 for b in CABECAS)
    if not bate(y): return y
    for yc in [max(b[3] for b in CABECAS) + h / 2 + 20, min(b[1] for b in CABECAS) - h / 2 - 20, 1700, 380]:
        if 260 < yc < H - 180 and not bate(yc): return yc
    return y

FATORES_ZOOM_CORTE = (1.0, .72, 1.48, .82, 1.7)   # corte de camera bem perceptivel: abre, fecha, abre, fecha
_PRIV = ("_bg", "_dyn", "_idx", "_v4ok", "_look", "_grade")
def dividir_planos_longos(cfg, dur):
    """V6: plano longo vira varios cortes de camera na mesma cena (referencias: planos de ~1,2-2 s, estimulo constante). Cada corte muda o enquadramento
    (zoom alterna 1,0/.84/1,24/...) e entra com snap. Atores que andam (para) nao dividem. Chave do projeto: plano_max_s (padrao 1.8; 0 desliga)."""
    mx = float(cfg.get("plano_max_s", 1.8))
    if mx <= 0: return
    import copy
    novos = []; sh_ = cfg["shots"]
    for i, sh in enumerate(sh_):
        ini = sh["inicio"]; fim = sh["fim"] if "fim" in sh else (sh_[i + 1]["inicio"] if i + 1 < len(sh_) else dur); d = fim - ini
        mx_ = mx if sh.get("atores") else min(mx, float(cfg.get("plano_max_vazio_s", 1.2)))   # cenario sem personagem: corta mais cedo (Gemini: plano vazio longo derruba retencao)
        if d <= mx_ * 1.08 or any(a.get("para") for a in sh.get("atores", [])) or sh.get("nao_dividir"): novos.append(sh); continue
        n = int(math.ceil(d / mx_ - 1e-9)); passo = d / n
        for k in range(n):
            o = passo * k
            if k == 0: sub = copy.deepcopy(sh)
            else:
                sub = copy.deepcopy({kk: vv for kk, vv in sh.items() if kk not in _PRIV})
                sub["transicao"] = "corte"; sub.pop("sfx", None); sub.pop("texto_tela", None); sub["entrada"] = "snap"
            sub["inicio"] = ini + o; sub["fim"] = ini + passo * (k + 1) if k + 1 < n else fim
            if k:
                fz = FATORES_ZOOM_CORTE[k % len(FATORES_ZOOM_CORTE)]
                cam = sub.get("camera", {})
                for lado in ("de", "para"):
                    c_ = cam.get(lado)
                    if isinstance(c_, dict): c_["zoom"] = c_.get("zoom", 1.6) * fz; c_["dx"] = -c_.get("dx", 0) if k % 2 else c_.get("dx", 0)
                    elif isinstance(c_, list) and len(c_) > 2: c_[2] *= fz
                vf = []
                for v in sub.get("vfx", []):
                    em = v.get("em", 0) - o
                    if v["tipo"] in ("fogo", "fumaca", "chuva", "poeira", "brilho", "onda"):
                        v2 = dict(v, em=max(0, em)); v2["cresce"] = .01 if em < 0 else v.get("cresce", .45); vf.append(v2)
                    elif em >= 0: vf.append(dict(v, em=em))
                sub["vfx"] = vf
                for a_ in sub.get("atores", []):
                    for ch in ("expr_em", "pose_em", "olhar_em", "gira_em"):
                        if a_.get(ch):
                            ant = [x for x in a_[ch] if x[0] <= o]; fut = [[x[0] - o] + list(x[1:]) for x in a_[ch] if x[0] > o]
                            a_[ch] = ([[0] + list(ant[-1][1:])] if ant else []) + fut
                    if a_.get("fala_em"): a_["fala_em"] = [[max(0, x - o), y - o] for x, y in a_["fala_em"] if y > o]
                for ov in sub.get("overlays", []): ov["em"] = max(0, ov.get("em", 0) - o)
            novos.append(sub)
    cfg["shots"] = novos

def ativar_v4(cfg):
    """V4: liga pelo projeto.json ("v4": true, opcoes em "v4_cfg"); define transicoes automaticas e loudness -14."""
    global V4, V4CFG, ANTECIPA
    if cfg.get("padrao") in ("v5", "v6"):  # PADRAO NOVO: liga de uma vez as chaves de audio/vida (docs/padrao-obrigatorio-videos.md); projetos sem "padrao" ficam como antes
        cfg["v4"] = True; cfg["mix_relativo"] = cfg.get("mix_relativo", True); cfg.setdefault("antecipa_reacao_quadros", 2)
        vc = cfg.setdefault("v4_cfg", {}); vc.setdefault("vida", True); vc.setdefault("dof", {"z_min": 1.25, "raio": 4})
        if not cfg.get("musica"):
            cfg.setdefault("trilha", {"bpm": 100, "clima": "misterio"})
            if cfg.get("virada") is not None: cfg["trilha"].setdefault("virada", cfg["virada"])
    V6 = cfg.get("padrao") == "v6"
    global LIMB, OLHO, ALT_CORPO, PERNA, TRACO, LARG_CORPO, SOMBRA_A, SOMBRA_CONTATO, LEG_CAIXA_ALTA, LEG_SEM_PONTUACAO, LUZ_FOGO, V6_LIMPO
    V6_LIMPO = V6 and cfg.get("boneco_estilo") != "volume"; ALT_CORPO, PERNA = (285, 140) if V6 else (330, 170); LIMB, OLHO = (1.4, 1.4) if V6 else (1.0, 1.0)
    TRACO, LARG_CORPO, SOMBRA_A, SOMBRA_CONTATO, LEG_CAIXA_ALTA, LEG_SEM_PONTUACAO, LUZ_FOGO = (1.5, 245, 120, True, True, True, True) if V6 else (1.0, 210, 90, False, False, False, False)
    global LEG_REF; LEG_REF = V6 and cfg.get("legenda_estilo") == "ref"
    if LEG_REF: LEG_CAIXA_ALTA = False
    if V6:  # V6 (18/12/2026): segue a ficha de 44 Shorts virais (docs/segredo-viral-rick-gustales.md); superconjunto do v5, tudo por chave, projetos antigos nao mudam
        vc = cfg.setdefault("v4_cfg", {}); vc.setdefault("sem_corte_seco", False); vc.setdefault("tremido", 0.6); vc.setdefault("camera_intensa", True); vc.setdefault("integra", cfg.get("boneco_estilo") == "volume"); cfg.setdefault("vinheta", 85)  # corte seco predominante; sem tremido de mao (shake em 5 de 44); camera intensa e variada
        cfg.setdefault("boca_sync", False); cfg.setdefault("legenda_ativa", True)                              # lip sync: nao em 31 de 44; legenda 2-3 palavras com a falada em cor
    V4 = bool(cfg.get("v4")); V4CFG = dict(cfg.get("v4_cfg", {})); ANTECIPA = int(cfg.get("antecipa_reacao_quadros", 0))
    if not V4: return
    cfg.setdefault("lufs", -14)
    if "arco" in cfg: V4CFG.setdefault("arco", cfg["arco"])
    shots = cfg["shots"]
    for i, sh in enumerate(shots):
        sh["_idx"] = i
        if V6: sh.setdefault("entrada", "snap")   # V6: cada corte entra com tranco de zoom (referencias: punch-in de 20-35%)
        tr = sh.get("transicao")
        if i > 0 and V6 and tr is None and not V4CFG.get("sem_corte_seco", False): sh["transicao"] = "corte"; continue  # V6: corte seco por padrao
        if i > 0 and (tr is None or (tr == "corte" and V4CFG.get("sem_corte_seco", True) and not sh.get("corte_seco"))):
            a_, b_ = shots[i - 1].get("cenario", {}), sh.get("cenario", {})
            mesmo = a_.get("tipo") == b_.get("tipo") and a_.get("nome") == b_.get("nome")
            sh["transicao"] = "deslize" if mesmo else ("tela" if cfg.get("ponte_telas") else "viagem")
            if sh["transicao"] == "deslize": sh.setdefault("dir_whip", 1 if i % 2 else -1)

def main(cfg_path, saida):
    global VINHETA, SATURACAO, CONTRASTE, PALAVRAS, BOCA_SYNC
    base = os.path.dirname(os.path.abspath(cfg_path)); cfg = json.load(open(cfg_path, encoding="utf-8")); os.chdir(base)
    if cfg.get("padrao") == "v6":   # V6: divide planos longos ANTES de numerar os planos
        _a = cfg.get("audio"); _d = cfg["duracao"] if (cfg.get("sem_audio") or not _a) else duracao(_a)
        dividir_planos_longos(cfg, _d)
    ativar_v4(cfg)
    carregar_extras(cfg); VINHETA = vinheta(W, H, cfg.get("vinheta", 150))
    SATURACAO, CONTRASTE = cfg.get("saturacao", SATURACAO), cfg.get("contraste", CONTRASTE)
    audio = cfg.get("audio"); sem_audio = cfg.get("sem_audio") or not audio
    dur = cfg["duracao"] if sem_audio else duracao(audio)
    if cfg.get("palavras") and os.path.exists(cfg["palavras"]): pal = json.load(open(cfg["palavras"], encoding="utf-8"))
    else: pal = palavras_estimadas(cfg["roteiro"], dur)
    ativa = bool(cfg.get("legenda_ativa"))  # V6
    leg = blocos_legenda(pal, 1 if LEG_REF else (2 if LEG_CAIXA_ALTA else 3), 12 if LEG_CAIXA_ALTA else 18) if ativa else blocos_legenda(pal); PALAVRAS = pal; BOCA_SYNC = cfg.get("boca_sync", True)  # V3
    for b in leg:
        if ativa:
            ws_ = [x["w"] for x in b["ws"]]; b["imgs"] = [render_legenda_ativa(ws_, k) for k in range(len(ws_))]; b["img"] = b["imgs"][0]
        else: b["img"] = render_legenda(b["t"])
    shots = cfg["shots"]; eventos = []
    cache_bg = {}
    for i, sh in enumerate(shots):
        if "fim" not in sh: sh["fim"] = shots[i + 1]["inicio"] if i + 1 < len(shots) else dur
        resolver_ancoras(sh)  # V3.1
        resolver_camera(sh)
        cp = sh.get("cenario", {"tipo": "cor"}); chave = json.dumps(cp, sort_keys=True)
        if chave not in cache_bg:
            img, dyn = CENARIOS[cp.get("tipo", "cor")](cp); cache_bg[chave] = (img, dyn, {})
        img, dyn, blurs = cache_bg[chave]
        foco = sh.get("desfoque_fundo", 0)
        if foco:
            if foco not in blurs: blurs[foco] = img.filter(ImageFilter.GaussianBlur(foco))
            img = blurs[foco]
        sh["_bg"], sh["_dyn"] = img, dyn
        lz = sh.get("luz_cor") or cp.get("luz")
        sh["_grade"] = {"quente": (255, 150, 60), "fria": (60, 110, 255), "noite": (30, 50, 140), "por_do_sol": (255, 120, 80)}.get(lz) if isinstance(lz, str) else (tuple(lz) if lz else None)
        for p in sh.get("props", []): p["_img"] = PROPS[p["tipo"]](p)
        tr = sh.get("transicao", "corte")
        if i > 0 and tr == "whip": eventos.append((sh["inicio"] - .12, "whoosh"))
        if i > 0 and tr in ("viagem", "deslize"): eventos.append((sh["inicio"] - .05, "whoosh"))  # V4
        if i > 0 and tr == "tela":  # V5: ponte por telas = whoosh na saida, whoosh no pan e pop ao entrar no telao
            d_ = V4CFG.get("dur_transicao", .26); eventos += [(sh["inicio"] - .05, "whoosh"), (sh["inicio"] + d_, "whoosh"), (sh["inicio"] + 2 * d_, "pop")]
        if i > 0 and tr == "flash": eventos.append((sh["inicio"], "impacto"))  # V2
        for v in sh.get("vfx", []):
            if v["tipo"] == "linhas": eventos.append((sh["inicio"] + v.get("em", 0), "pop"))  # V2
        for v in sh.get("vfx", []):
            if v["tipo"] == "explosao": eventos.append((sh["inicio"] + v.get("em", 0), "impacto"))
            if v["tipo"] == "tremor": eventos.append((sh["inicio"] + v.get("em", 0), "rumble"))
            if v["tipo"] in ("fogo", "onda", "desabamento") and v.get("som", True): eventos.append((sh["inicio"] + v.get("em", 0), v["tipo"]))  # V3
        for s_ in sh.get("sfx", []): eventos.append((sh["inicio"] + s_.get("em", 0), s_["nome"]))
        if sh.get("overlays"): eventos += overlays().eventos(sh)  # celular/contador (opcional nos Shorts)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "_video.mp4"], stdin=subprocess.PIPE)
    n = int(dur * FPS) + 1
    for fi in range(n):
        t = fi / FPS
        idx = max([i for i, s in enumerate(shots) if s["inicio"] <= t] or [0]); sh = shots[idx]; lt = t - sh["inicio"]
        fr = montar_quadro(sh, lt, t)
        tr = sh.get("transicao", "corte")
        if idx > 0:
            if tr in ("viagem", "deslize") and lt < V4CFG.get("dur_transicao", .26):  # V4
                prev = shots[idx - 1]; cab = list(CABECAS); a_ = montar_quadro(prev, t - prev["inicio"], t); CABECAS[:] = cab
                k_ = lt / V4CFG.get("dur_transicao", .26)
                fr = trans_viagem(a_, fr, k_) if tr == "viagem" else trans_deslize(a_, fr, k_, sh.get("dir_whip", 1))
            if tr == "tela" and lt < 3 * V4CFG.get("dur_transicao", .26):   # V5: ponte por telas (opt-in)
                prev = shots[idx - 1]; cab = list(CABECAS); a_ = montar_quadro(prev, t - prev["inicio"], t); CABECAS[:] = cab
                fr = trans_tela(a_, fr, lt, V4CFG.get("dur_transicao", .26), sh.get("dir_whip", 1), idx)
            if tr == "dissolve" and lt < .35:
                prev = shots[idx - 1]; cab = list(CABECAS); fr = Image.blend(montar_quadro(prev, t - prev["inicio"], t), fr, ease(lt / .35)); CABECAS[:] = cab
            elif tr == "whip" and lt < .12:
                fr = whip(fr, .5 + lt / .24, sh.get("dir_whip", 1))
            elif tr == "flash" and lt < .25:
                fr = Image.blend(fr, Image.new("RGBA", (W, H), (255, 255, 255, 255)), 1 - lt / .25)
        if idx + 1 < len(shots) and shots[idx + 1].get("transicao") == "whip" and shots[idx + 1]["inicio"] - t < .12:
            fr = whip(fr, (.12 - (shots[idx + 1]["inicio"] - t)) / .24, shots[idx + 1].get("dir_whip", 1))
        if sh.get("texto_tela") and lt >= sh["texto_tela"].get("em", 0):
            tt = sh["texto_tela"]; f = fonte(tt.get("tam", 64)); d = ImageDraw.Draw(fr)
            d.text((W / 2, tt.get("y", 1550)), tt["texto"], font=f, fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=(20, 30, 60))
        if sh.get("overlays"): overlays().desenhar(fr, sh, lt, sys.modules[__name__])
        b = next((x for x in leg if x["ini"] - .03 <= t < x["fim"]), None)
        if b and not sh.get("sem_legenda"):
            e = 1 + .08 * (1 - ease((t - b["ini"]) / .1, "out")); img = b["img"]
            if b.get("imgs"): img = b["imgs"][max([k for k, w_ in enumerate(b["ws"]) if w_["start"] <= t + .03] or [0])]
            if e > 1.005: img = img.resize((int(img.width * e), int(img.height * e)), Image.BILINEAR)
            yl = y_legenda_livre(cfg.get("y_legenda", Y_LEGENDA), b["img"].height, b["img"].width)
            if b.get("_y") is not None and abs(b["_y"] - yl) < 200 and b.get("_sh") == idx: yl = b["_y"]
            b["_y"], b["_sh"] = yl, idx
            fr.alpha_composite(img, (int(W / 2 - img.width / 2), int(yl - img.height / 2)))
        ff.stdin.write(fr.convert("RGB").tobytes())
        if fi % 300 == 0: print(f"{fi}/{n}", flush=True)
    ff.stdin.close(); ff.wait()
    if sem_audio: os.replace("_video.mp4", saida)
    else: mixar(cfg, "_video.mp4", audio, eventos, saida); os.remove("_video.mp4")
    print("OK", saida)

if __name__ == "__main__":
    main(sys.argv[1], os.path.abspath(sys.argv[2]))
