#!/usr/bin/env python3
"""Overlays animados por codigo (06/12/2026): tela de celular/app e contador grande, desenhados quadro a quadro (Pillow).
Usado pelos dois motores: fc-v4-16x9 (motor_16x9.py, videos longos) e fc-v4 (motor_cinematico.py, Shorts).
So entra quando o plano tem "overlays": [...]; plano sem a chave renderiza identico (teste de regressao por hash).

Cada overlay (tempos em segundos a partir do inicio do plano):
  comum: "em" (entra, padrao 0), "dur" (fica N s e sai em fade; sem ele fica ate o fim do plano), "som" (true: SFX auto)

  {"tipo": "celular", "tela": "saldo" | "notificacao" | "chat",
   "pos": "centro" | "canto" | "mao" | "close", "x", "y", "altura" (px do projeto), "inclina" (graus), "cor" [r,g,b],
   "hora": "21:47", "pele": [r,g,b] (so pos mao)}
    saldo:       "app" ("Meu Banco"), "nome" ("Olá"), "rotulo" ("Saldo disponível"), "de", "para", "casas" (2),
                 "prefixo" ("R$ "), "conta_em" (em+0.5), "conta_dur" (1.6), "passo" (conta em degraus, ex.: 1),
                 "extrato": [{"texto": "Pix recebido", "valor": "+R$ 1,00", "em": 1.0}, ...]
    notificacao: "data" ("sábado, 6 de dezembro"), "notificacoes": [{"app", "titulo", "texto", "em"}, ...]
                 (ou "titulo"/"texto"/"app" para uma so, entrando em em+0.4)
    chat:        "contato" ("Gui"), "mensagens": [{"de": "eu" | "outro", "texto", "em"}, ...]

  {"tipo": "contador", "de": 0, "para": 1000000, "prefixo": "R$ ", "sufixo": "", "casas": 0, "rotulo": "...",
   "x", "y" (centro; padrao meio da tela, 42% da altura), "tam" (px), "conta_dur" (1.6), "passo", "cor" [r,g,b] (branco),
   "cor_final" [r,g,b] (amarelo), "fundo": true (faixa escura atras)}

  {"tipo": "seta", "x", "y" (ponta da seta = o alvo, px do projeto), "angulo" (graus para onde a seta APONTA: 0 direita, 90 baixo,
   180 esquerda, 270 cima; padrao 90), "tam" (comprimento em px), "cor" [r,g,b] (amarelo), "rotulo" (texto curto junto da cauda, opcional),
   "pulsa": true (padrao: a seta avanca e recua sobre o alvo)}
  Numero em destaque no gancho (ex.: "82 buracos"): usar "contador" com "de" igual a "para" (fica parado, amarelo, com "rotulo").

  {"tipo": "placa", "texto": "DIA 3" (ou lista de linhas), "x", "y" (centro), "largura" (px), "cor" [r,g,b] (amarelo), "cor_texto" [r,g,b],
   "poste": true (haste de madeira abaixo), "inclina" (graus)}   -> placa de contagem de dias, aviso, placa de transito (cor/forma por parametro)
  {"tipo": "cronometro", "de": 60, "para": 0 (segundos), "x", "y", "tam", "conta_dur" (padrao = |de-para|, em s de video), "cor" [r,g,b] (vermelho),
   "centesimos": false}   -> relogio digital mm:ss (ou ss.cc) contando

SFX automaticos ("som": true, padrao): celular entra -> whoosh; cada notificacao/mensagem/linha de extrato -> ding;
contador termina -> pop. Desligue com "som": false.
"""
import math
from PIL import Image, ImageDraw, ImageFilter

AMARELO = (255, 214, 40)


def fmt_num(v, casas=0):
    s = f"{v:,.{casas}f}"; return s.replace(",", "X").replace(".", ",").replace("X", ".")


def _ease(k, tipo="out"):
    k = max(0.0, min(1.0, k))
    if tipo == "out": return 1 - (1 - k) ** 3
    if tipo == "back":  # passa um pouco e assenta
        c = 1.7; k -= 1; return 1 + (c + 1) * k ** 3 + c * k ** 2
    return 3 * k * k - 2 * k * k * k


def _alfa(im, a):
    if a >= .999: return im
    im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * max(0, a)))); return im


def _quebrar(d, txt, f, larg):
    linhas, cur = [], ""
    for w in str(txt).split():
        t = (cur + " " + w).strip()
        if cur and d.textlength(t, font=f) > larg: linhas.append(cur); cur = w
        else: cur = t
    if cur: linhas.append(cur)
    return linhas or [""]


def _visivel(ov, lt, dur_plano):
    """(alfa, k_entrada) ou None se fora do tempo."""
    em = ov.get("em", 0); fim = em + ov["dur"] if ov.get("dur") else dur_plano + 1
    if lt < em or lt >= fim: return None
    a = min(1, (lt - em) / .2)
    if ov.get("dur"): a *= min(1, (fim - lt) / .25)
    return a, _ease((lt - em) / .4, "out")


# ---------------- contador grande ----------------
def contador(fr, ov, lt, dur_plano, M):
    v_ = _visivel(ov, lt, dur_plano)
    if not v_: return
    a, ke = v_; W, H = fr.size; em = ov.get("em", 0)
    cd = ov.get("conta_dur", 1.6); k = _ease((lt - em - .1) / cd, "out")
    if k > .998: k = 1.0   # termina exatamente no valor final
    de, para, casas = ov.get("de", 0), ov["para"], ov.get("casas", 0)
    pre, suf = ov.get("prefixo", ""), ov.get("sufixo", "")
    v = de + (para - de) * k
    if ov.get("passo"): v = de + int((v - de) / ov["passo"]) * ov["passo"]
    txt = pre + fmt_num(v, casas) + suf
    tam = int(ov.get("tam") or (200 if W > H else 170)); f = M.fonte(tam, "Black")
    larg_max = max(f.getlength(pre + fmt_num(x, casas) + suf) for x in (de, para))
    while larg_max > W * .86 and tam > 40:
        tam -= 8; f = M.fonte(tam, "Black"); larg_max = max(f.getlength(pre + fmt_num(x, casas) + suf) for x in (de, para))
    fim_k = (lt - em - .1 - cd) / .3
    pk = 1 + .12 * math.sin(max(0, min(1, fim_k)) * math.pi)   # "pulo" quando termina de contar
    pk *= .6 + .4 * ke
    cor = tuple(ov.get("cor_final", AMARELO)) if k >= .999 else tuple(ov.get("cor", (255, 255, 255)))
    cx, cy = ov.get("x", W / 2), ov.get("y", H * .42)
    bw, bh = int(larg_max + tam * .8), int(tam * 1.5)
    im = Image.new("RGBA", (bw, bh)); d = ImageDraw.Draw(im)
    if ov.get("fundo"): d.rounded_rectangle((0, 0, bw - 1, bh - 1), bh // 5, fill=(10, 12, 20, 190))
    sw = max(4, tam // 22)
    sombra = Image.new("RGBA", (bw, bh)); ImageDraw.Draw(sombra).text((bw / 2 + tam * .03, bh / 2 + tam * .05), txt, font=f, fill=(0, 0, 0, 150),
                                                                        anchor="mm", stroke_width=sw, stroke_fill=(0, 0, 0, 150))
    im.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(tam / 25)))
    d.text((bw / 2, bh / 2), txt, font=f, fill=cor, anchor="mm", stroke_width=sw, stroke_fill=(15, 15, 20))
    if abs(pk - 1) > .005: im = im.resize((max(1, int(bw * pk)), max(1, int(bh * pk))), Image.BILINEAR)
    fr.alpha_composite(_alfa(im, a), (int(cx - im.width / 2), int(cy - im.height / 2)))
    if ov.get("rotulo"):
        fr_ = M.fonte(max(28, int(tam * .3)), "Bold"); ka = max(0, min(1, (lt - em - .35) / .3)) * a
        ri = Image.new("RGBA", (int(fr_.getlength(ov["rotulo"]) + 40), int(fr_.size * 1.6))); rd = ImageDraw.Draw(ri)
        rd.text((ri.width / 2, ri.height / 2), ov["rotulo"], font=fr_, fill=(255, 255, 255), anchor="mm", stroke_width=max(3, sw - 2), stroke_fill=(15, 15, 20))
        fr.alpha_composite(_alfa(ri, ka), (int(cx - ri.width / 2), int(cy + bh * pk / 2 - tam * .1)))


# ---------------- seta ----------------
def seta(fr, ov, lt, dur_plano, M):
    """seta grossa (amarelo, contorno preto) que entra com "pop" e avanca/recua sobre o alvo; padrao dos Shorts mais vistos."""
    v_ = _visivel(ov, lt, dur_plano)
    if not v_: return
    a, ke = v_; W, H = fr.size; em = ov.get("em", 0)
    tam = float(ov.get("tam") or (230 if W <= H else 190)); ang = math.radians(ov.get("angulo", 90))
    ux, uy = math.cos(ang), math.sin(ang)
    esc = (.55 + .45 * _ease((lt - em) / .35, "back")) * tam
    vai = esc * .14 * abs(math.sin((lt - em) * math.pi * 2.2)) if ov.get("pulsa", True) else 0
    tx, ty = ov["x"] - ux * vai, ov["y"] - uy * vai          # ponta
    h, hw, sw, L = esc * .42, esc * .30, esc * .13, esc       # cabeca (comprimento/meia-largura), meia-espessura da haste, total
    loc = [(0, 0), (-h, -hw), (-h, -sw), (-L, -sw), (-L, sw), (-h, sw), (-h, hw)]
    pts = [(tx + x * ux - y * uy, ty + x * uy + y * ux) for x, y in loc]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]; m = int(esc * .12) + 6
    x0, y0 = int(min(xs)) - m, int(min(ys)) - m; bw, bh = int(max(xs)) + m - x0, int(max(ys)) + m - y0
    im = Image.new("RGBA", (bw, bh)); d = ImageDraw.Draw(im); rel = [(x - x0, y - y0) for x, y in pts]
    cor = tuple(ov.get("cor", AMARELO)); borda = max(4, int(esc * .045))
    sombra = Image.new("RGBA", (bw, bh)); ImageDraw.Draw(sombra).polygon([(x + borda, y + borda * 1.4) for x, y in rel], fill=(0, 0, 0, 140))
    im.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(borda)))
    d.polygon(rel, fill=(15, 15, 20, 255)); d.line(rel + [rel[0]], fill=(15, 15, 20, 255), width=borda * 2, joint="curve")
    interior = Image.new("RGBA", (bw, bh)); di = ImageDraw.Draw(interior); di.polygon(rel, fill=cor + (255,))
    mask = Image.new("L", (bw, bh), 0); ImageDraw.Draw(mask).polygon(rel, fill=255); mask = mask.filter(ImageFilter.MinFilter(max(3, borda | 1)))
    im.paste(interior, (0, 0), mask)
    fr.alpha_composite(_alfa(im, a), (x0, y0))
    if ov.get("rotulo"):
        f = M.fonte(max(34, int(tam * .26)), "Black"); cx, cy = tx - ux * (L + f.size * 1.5), ty - uy * (L + f.size * 1.5)
        ri = Image.new("RGBA", (int(f.getlength(ov["rotulo"]) + 40), int(f.size * 1.7))); ImageDraw.Draw(ri).text(
            (ri.width / 2, ri.height / 2), ov["rotulo"], font=f, fill=(255, 255, 255), anchor="mm", stroke_width=max(4, f.size // 9), stroke_fill=(15, 15, 20))
        fr.alpha_composite(_alfa(ri, a), (int(min(max(cx - ri.width / 2, 10), W - ri.width - 10)), int(min(max(cy - ri.height / 2, 10), H - ri.height - 10))))


# ---------------- placa ----------------
def placa(fr, ov, lt, dur_plano, M):
    """placa com texto (dias, avisos, transito); entra com 'pop' e pequena inclinacao."""
    v_ = _visivel(ov, lt, dur_plano)
    if not v_: return
    a, ke = v_; W, H = fr.size; em = ov.get("em", 0)
    linhas = ov["texto"] if isinstance(ov["texto"], list) else [ov["texto"]]
    lar = int(ov.get("largura") or (W * .62)); tam = int(lar * (.30 if len(linhas) == 1 else .22)); f = M.fonte(tam, "Black")
    while max(f.getlength(l) for l in linhas) > lar * .86 and tam > 24: tam -= 4; f = M.fonte(tam, "Black")
    alt = int(tam * (1.9 + .95 * (len(linhas) - 1))); poste = ov.get("poste", True); ph = int(alt * .9) if poste else 0
    im = Image.new("RGBA", (lar + 40, alt + ph + 40)); d = ImageDraw.Draw(im); ox = 20
    if poste:
        pw = max(14, lar // 14); d.rectangle((ox + lar / 2 - pw / 2, 20 + alt - 6, ox + lar / 2 + pw / 2, 20 + alt + ph), fill=(122, 82, 42, 255), outline=(40, 25, 10, 255), width=5)
    cor = tuple(ov.get("cor", AMARELO)); ct = tuple(ov.get("cor_texto", (25, 25, 30)))
    d.rounded_rectangle((ox + 6, 26, ox + lar + 6, 26 + alt), alt // 8, fill=(0, 0, 0, 90))
    d.rounded_rectangle((ox, 20, ox + lar, 20 + alt), alt // 8, fill=cor + (255,), outline=(15, 15, 20, 255), width=max(6, alt // 16))
    for i, l in enumerate(linhas):
        d.text((ox + lar / 2, 20 + alt * (i + .5) / len(linhas)), l, font=f, fill=ct, anchor="mm")
    esc = (.5 + .5 * _ease((lt - em) / .4, "back")); ang = ov.get("inclina", -3) * (1 - _ease((lt - em) / .5, "out") * .5)
    im = im.resize((max(1, int(im.width * esc)), max(1, int(im.height * esc))), Image.BILINEAR).rotate(ang, resample=Image.BICUBIC, expand=True)
    fr.alpha_composite(_alfa(im, a), (int(ov.get("x", W / 2) - im.width / 2), int(ov.get("y", H * .4) - im.height / (2 if not poste else 3))))


# ---------------- cronometro ----------------
def cronometro(fr, ov, lt, dur_plano, M):
    v_ = _visivel(ov, lt, dur_plano)
    if not v_: return
    a, ke = v_; W, H = fr.size; em = ov.get("em", 0)
    de, para = float(ov.get("de", 60)), float(ov.get("para", 0)); cd = ov.get("conta_dur") or abs(de - para)
    k = max(0.0, min(1.0, (lt - em) / max(.01, cd))); val = max(0.0, de + (para - de) * k)
    txt = f"{val:05.2f}".replace(".", ":") if ov.get("centesimos") else f"{int(val) // 60:02d}:{int(val) % 60:02d}"
    tam = int(ov.get("tam") or (170 if W <= H else 140)); f = M.fonte(tam, "Black"); bw, bh = int(f.getlength("00:00") + tam * .8), int(tam * 1.5)
    im = Image.new("RGBA", (bw, bh)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, bw - 1, bh - 1), bh // 6, fill=(12, 12, 16, 235), outline=(70, 70, 80, 255), width=max(4, tam // 20))
    final = k >= .999; cor = tuple(ov.get("cor", (255, 60, 50))) if (final or para < de) else (255, 255, 255)
    d.text((bw / 2, bh / 2), txt, font=f, fill=cor, anchor="mm", stroke_width=max(2, tam // 40), stroke_fill=(0, 0, 0))
    pk = (.7 + .3 * ke) * (1 + (.06 * math.sin((lt - em) * 14) if final else 0))
    if abs(pk - 1) > .005: im = im.resize((max(1, int(bw * pk)), max(1, int(bh * pk))), Image.BILINEAR)
    fr.alpha_composite(_alfa(im, a), (int(ov.get("x", W / 2) - im.width / 2), int(ov.get("y", H * .2) - im.height / 2)))


# ---------------- celular ----------------
def _pos_celular(ov, W, H):
    vert = H > W
    pre = {"centro": (W / 2, H * .5, H * (.62 if vert else .84), 0),
           "canto": (W * (.74 if vert else .78), H * (.6 if vert else .52), H * (.42 if vert else .78), -4),
           "mao": (W / 2, H * (.56 if vert else .6), H * (.6 if vert else .86), 5),
           "close": (W / 2, H * (.62 if vert else .7), H * (1.0 if vert else 1.6), 0)}[ov.get("pos", "centro")]
    return ov.get("x", pre[0]), ov.get("y", pre[1]), ov.get("altura", pre[2]), ov.get("inclina", pre[3])


def _base(ov, pw, ph, M):
    """corpo do aparelho + fundo da tela + barra de status (estatico, em cache)."""
    ch = ("_base", pw, ov.get("tela", "saldo"))
    if ov.get("_cb") == ch: return ov["_b"]
    u = pw / 100; tela = ov.get("tela", "saldo"); cor = tuple(ov.get("cor", (98, 40, 200)))
    im = Image.new("RGBA", (pw, ph)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, pw - 1, ph - 1), int(14 * u), fill=(16, 16, 20), outline=(78, 80, 92), width=max(2, int(1.2 * u)))
    m = int(3.6 * u); sx0, sy0, sx1, sy1 = m, m, pw - m, ph - m; rs = int(11 * u)
    tela_im = Image.new("RGBA", (sx1 - sx0, sy1 - sy0)); td = ImageDraw.Draw(tela_im); tw, th = tela_im.size
    if tela == "notificacao":
        for y in range(th):  # papel de parede em degrade
            k = y / th; td.line((0, y, tw, y), fill=(int(cor[0] * (1 - k) * .7 + 10), int(cor[1] * (1 - k) * .7 + 14), int(cor[2] * (1 - k) * .9 + 30)))
    elif tela == "chat":
        td.rectangle((0, 0, tw, th), fill=(232, 224, 213))
        td.rectangle((0, 0, tw, int(19 * u)), fill=(32, 44, 51))
    else:
        td.rectangle((0, 0, tw, th), fill=(244, 245, 249))
        td.rectangle((0, 0, tw, int(40 * u)), fill=cor)
    mask = Image.new("L", tela_im.size, 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, tw - 1, th - 1), rs, fill=255)
    im.paste(tela_im, (sx0, sy0), mask)
    clara = tela == "saldo" or tela == "chat"
    cst = (255, 255, 255)
    f = M.fonte(int(4.6 * u), "Bold"); d.text((sx0 + 8 * u, sy0 + 5.2 * u), ov.get("hora", "21:47"), font=f, fill=cst, anchor="lm")
    bx = sx1 - 8 * u
    d.rounded_rectangle((bx - 7 * u, sy0 + 3.6 * u, bx, sy0 + 6.8 * u), int(.8 * u), outline=cst, width=max(1, int(.5 * u)))
    d.rectangle((bx - 6.2 * u, sy0 + 4.4 * u, bx - 1.8 * u, sy0 + 6 * u), fill=cst)
    for i in range(4):
        hh = (i + 1) * .8 * u; d.rectangle((bx - 16 * u + i * 1.6 * u, sy0 + 6.8 * u - hh, bx - 15 * u + i * 1.6 * u, sy0 + 6.8 * u), fill=cst)
    d.rounded_rectangle((pw / 2 - 11 * u, sy0 + 2.6 * u, pw / 2 + 11 * u, sy0 + 8 * u), int(2.7 * u), fill=(5, 5, 7))
    d.rounded_rectangle((pw / 2 - 14 * u, ph - m - 3 * u, pw / 2 + 14 * u, ph - m - 2 * u), int(.5 * u),
                        fill=(30, 30, 36) if clara else (230, 230, 235))
    ov["_cb"], ov["_b"] = ch, (im, (sx0, sy0, sx1, sy1), u)
    return ov["_b"]


def _mao(ov, pw, ph, M):
    """mao estilizada (polegar na lateral esquerda, dedos na direita, palma embaixo), cor de pele lisa com sombra."""
    ch = ("_mao", pw)
    if ov.get("_cm") == ch: return ov["_m"]
    u = pw / 100; pele = tuple(ov.get("pele", (224, 172, 132))); esc = tuple(int(c * .82) for c in pele)
    mg = int(30 * u); im = Image.new("RGBA", (pw + 2 * mg, ph + 2 * mg)); d = ImageDraw.Draw(im); ox, oy = mg, mg
    d.rounded_rectangle((ox - 6 * u, oy + ph * .72, ox + pw + 8 * u, oy + ph + 40 * u), int(30 * u), fill=esc)   # palma
    d.rounded_rectangle((ox - 4 * u, oy + ph * .74, ox + pw + 6 * u, oy + ph + 40 * u), int(30 * u), fill=pele)
    for i in range(4):   # dedos na direita
        y = oy + ph * (.42 + i * .1); d.rounded_rectangle((ox + pw - 7 * u, y, ox + pw + 13 * u, y + ph * .085), int(6 * u), fill=esc)
        d.rounded_rectangle((ox + pw - 6 * u, y + .8 * u, ox + pw + 12 * u, y + ph * .08), int(6 * u), fill=pele)
    d.rounded_rectangle((ox - 16 * u, oy + ph * .5, ox + 6 * u, oy + ph * .8), int(10 * u), fill=esc)   # polegar
    d.rounded_rectangle((ox - 15 * u, oy + ph * .505, ox + 5 * u, oy + ph * .79), int(10 * u), fill=pele)
    d.ellipse((ox - 4 * u, oy + ph * .51, ox + 4.5 * u, oy + ph * .56), fill=tuple(min(255, c + 22) for c in pele))   # unha
    ov["_cm"], ov["_m"] = ch, (im, mg)
    return ov["_m"]


def _tela_saldo(ov, im, area, u, lt, M, ev):
    sx0, sy0, sx1, sy1 = area; d = ImageDraw.Draw(im); tw = sx1 - sx0; em = ov.get("em", 0)
    d.text((sx0 + 8 * u, sy0 + 17 * u), ov.get("app", "Meu Banco"), font=M.fonte(int(5.5 * u), "Bold"), fill=(255, 255, 255), anchor="lm")
    d.text((sx0 + 8 * u, sy0 + 27 * u), ov.get("nome", "Olá"), font=M.fonte(int(7.5 * u), "Bold"), fill=(255, 255, 255), anchor="lm")
    cx0, cy0, cx1, cy1 = sx0 + 5 * u, sy0 + 34 * u, sx1 - 5 * u, sy0 + 70 * u
    d.rounded_rectangle((cx0, cy0 + 1.2 * u, cx1, cy1 + 1.2 * u), int(5 * u), fill=(215, 217, 226))
    d.rounded_rectangle((cx0, cy0, cx1, cy1), int(5 * u), fill=(255, 255, 255))
    d.text((cx0 + 6 * u, cy0 + 9 * u), ov.get("rotulo", "Saldo disponível"), font=M.fonte(int(4.6 * u), "SemiBold"), fill=(110, 112, 125), anchor="lm")
    ce = ov.get("conta_em", em + .5); cd = ov.get("conta_dur", 1.6); k = _ease((lt - ce) / cd, "out")
    if k > .998: k = 1.0
    de, para, casas = ov.get("de", 0), ov.get("para", 0), ov.get("casas", 2)
    v = de + (para - de) * k
    if ov.get("passo"): v = de + int((v - de) / ov["passo"]) * ov["passo"]   # conta em degraus (ex.: R$ 1 por vez)
    txt = ov.get("prefixo", "R$ ") + fmt_num(v, casas)
    tam = int(11 * u); f = M.fonte(tam, "Bold"); larg = tw - 22 * u
    alvo = ov.get("prefixo", "R$ ") + fmt_num(max(abs(de), abs(para)), casas)
    while f.getlength(alvo) > larg and tam > 8: tam -= 2; f = M.fonte(tam, "Bold")
    pk = 1 + .08 * math.sin(max(0, min(1, (lt - ce - cd) / .3)) * math.pi)
    cor = (20, 22, 30) if para >= de or k < .999 else (200, 40, 40)
    if pk > 1.003:
        f = M.fonte(int(tam * pk), "Bold")
    d.text((cx0 + 6 * u, cy0 + 24 * u), txt, font=f, fill=cor, anchor="lm")
    ex, ey = cx1 - 8 * u, cy0 + 9 * u   # icone de olho
    d.ellipse((ex - 3.2 * u, ey - 1.9 * u, ex + 3.2 * u, ey + 1.9 * u), outline=(150, 150, 165), width=max(1, int(.6 * u)))
    d.ellipse((ex - 1 * u, ey - 1 * u, ex + 1 * u, ey + 1 * u), fill=(150, 150, 165))
    y = cy1 + 8 * u
    if ov.get("extrato"):
        d.text((sx0 + 6 * u, y), "Últimas movimentações", font=M.fonte(int(4.4 * u), "Bold"), fill=(40, 42, 55), anchor="lm"); y += 7 * u
    for i, it in enumerate(ov.get("extrato", [])):
        t0 = it.get("em", em + .9 + i * .5)
        if lt < t0: continue
        a = min(1, (lt - t0) / .2); dx = (1 - _ease((lt - t0) / .3)) * 20 * u
        lin = Image.new("RGBA", (int(tw - 10 * u), int(13 * u))); ld = ImageDraw.Draw(lin)
        ld.rounded_rectangle((0, 0, lin.width - 1, lin.height - 1), int(3 * u), fill=(255, 255, 255))
        val = str(it.get("valor", "")); neg = val.strip().startswith("-")
        ld.ellipse((3 * u, 3.5 * u, 9 * u, 9.5 * u), fill=(200, 40, 40) if neg else (30, 160, 90))
        ld.text((12 * u, 6.5 * u), str(it.get("texto", "")), font=M.fonte(int(4.6 * u), "SemiBold"), fill=(40, 42, 55), anchor="lm")
        ld.text((lin.width - 3 * u, 6.5 * u), val, font=M.fonte(int(4.6 * u), "Bold"), fill=(200, 40, 40) if neg else (30, 140, 80), anchor="rm")
        im.alpha_composite(_alfa(lin, a), (int(sx0 + 5 * u + dx), int(y))); y += 15 * u
        if y > sy1 - 16 * u: break


def _tela_notificacao(ov, im, area, u, lt, M, ev):
    sx0, sy0, sx1, sy1 = area; d = ImageDraw.Draw(im); tw = sx1 - sx0; em = ov.get("em", 0); mx = (sx0 + sx1) / 2
    d.text((mx, sy0 + 16 * u), ov.get("data", "sábado, 6 de dezembro"), font=M.fonte(int(4.4 * u), "SemiBold"), fill=(235, 235, 245), anchor="mm")
    d.text((mx, sy0 + 31 * u), ov.get("hora", "21:47"), font=M.fonte(int(18 * u), "Bold"), fill=(255, 255, 255), anchor="mm")
    ns = ov.get("notificacoes") or ([{"app": ov.get("app", "Meu Banco"), "titulo": ov.get("titulo", "Pix recebido"),
                                      "texto": ov.get("texto", "Você recebeu R$ 1,00"), "em": em + .4}])
    vis = [(i, n) for i, n in enumerate(ns) if lt >= n.get("em", em + .4 + i * .6)]
    y = sy0 + 46 * u
    for i, n in reversed(vis):   # a mais nova no topo
        t0 = n.get("em", em + .4 + i * .6); k = _ease((lt - t0) / .35, "back"); a = min(1, (lt - t0) / .15)
        cw = int(tw - 8 * u); fb = M.fonte(int(5.6 * u), "Bold"); fr_ = M.fonte(int(5.2 * u), "SemiBold")
        lin = _quebrar(d, n.get("texto", ""), fr_, cw - 8 * u)[:3]; chh = int((18 + 6.6 * len(lin)) * u)
        c = Image.new("RGBA", (cw, chh)); cd = ImageDraw.Draw(c)
        cd.rounded_rectangle((0, 0, cw - 1, chh - 1), int(5 * u), fill=(245, 245, 250, 235))
        cd.rounded_rectangle((4 * u, 3.5 * u, 10 * u, 9.5 * u), int(1.4 * u), fill=tuple(ov.get("cor", (98, 40, 200))))
        cd.text((12.5 * u, 6.5 * u), str(n.get("app", "Meu Banco")).upper(), font=M.fonte(int(4 * u), "Bold"), fill=(110, 110, 125), anchor="lm")
        cd.text((cw - 4 * u, 6.5 * u), "agora", font=M.fonte(int(4 * u), "SemiBold"), fill=(130, 130, 140), anchor="rm")
        cd.text((4 * u, 14.5 * u), str(n.get("titulo", "")), font=fb, fill=(20, 20, 28), anchor="lm")
        for j, l in enumerate(lin): cd.text((4 * u, (21 + 6.6 * j) * u), l, font=fr_, fill=(45, 45, 55), anchor="lm")
        yy = y - (1 - k) * 30 * u
        im.alpha_composite(_alfa(c, a), (int(sx0 + 4 * u), int(yy))); y += chh + 3 * u
        if y > sy1 - 20 * u: break


def _tela_chat(ov, im, area, u, lt, M, ev):
    sx0, sy0, sx1, sy1 = area; d = ImageDraw.Draw(im); tw = sx1 - sx0; em = ov.get("em", 0)
    d.ellipse((sx0 + 5 * u, sy0 + 10 * u, sx0 + 13 * u, sy0 + 18 * u), fill=(150, 160, 170))
    d.text((sx0 + 16 * u, sy0 + 14 * u), ov.get("contato", "Gui"), font=M.fonte(int(6 * u), "Bold"), fill=(255, 255, 255), anchor="lm")
    ms = [(i, m) for i, m in enumerate(ov.get("mensagens", [])) if lt >= m.get("em", em + .4 + i * .9)]
    f = M.fonte(int(5.8 * u), "SemiBold"); bolhas = []
    for i, m in ms:
        lin = _quebrar(d, m.get("texto", ""), f, tw * .7); bw = int(max(d.textlength(l, font=f) for l in lin) + 9 * u)
        bh = int((7.2 * len(lin) + 5) * u); bolhas.append((i, m, lin, bw, bh))
    tot = sum(b[4] + 3 * u for b in bolhas); y = max(sy0 + 25 * u, sy1 - 12 * u - tot)
    for i, m, lin, bw, bh in bolhas:
        t0 = m.get("em", em + .4 + i * .9); k = _ease((lt - t0) / .25, "back"); a = min(1, (lt - t0) / .12)
        eu = m.get("de", "outro") == "eu"
        b = Image.new("RGBA", (bw, bh)); bd = ImageDraw.Draw(b)
        bd.rounded_rectangle((0, 0, bw - 1, bh - 1), int(3.5 * u), fill=(214, 249, 196) if eu else (255, 255, 255))
        for j, l in enumerate(lin): bd.text((4.5 * u, (6.1 + 7.2 * j) * u), l, font=f, fill=(25, 25, 30), anchor="lm")
        if k < .999: b = b.resize((max(1, int(bw * max(.3, k))), max(1, int(bh * max(.3, k)))), Image.BILINEAR)
        x = sx1 - 5 * u - b.width if eu else sx0 + 5 * u
        im.alpha_composite(_alfa(b, a), (int(x), int(y + (bh - b.height) / 2))); y += bh + 3 * u


TELAS = {"saldo": _tela_saldo, "notificacao": _tela_notificacao, "chat": _tela_chat}


def celular(fr, ov, lt, dur_plano, M):
    v_ = _visivel(ov, lt, dur_plano)
    if not v_: return
    a, ke = v_; W, H = fr.size; cx, cy, alt, inc = _pos_celular(ov, W, H)
    ph = int(alt); pw = int(ph / 2.05)
    base, area, u = _base(ov, pw, ph, M); im = base.copy()
    TELAS[ov.get("tela", "saldo")](ov, im, area, u, lt, M, None)
    if ov.get("pos") == "mao":
        mao, mg = _mao(ov, pw, ph, M); comp = Image.new("RGBA", mao.size); comp.alpha_composite(im, (mg, mg)); comp.alpha_composite(mao); im = comp
    sombra = Image.new("RGBA", (im.width + 80, im.height + 80)); al = im.split()[3].point(lambda v: int(v * .45))
    sombra.paste((0, 0, 0, 255), (40 + 12, 40 + 20), al); sombra = sombra.filter(ImageFilter.GaussianBlur(18)); sombra.alpha_composite(im, (40, 40)); im = sombra
    ang = inc * (1 - .3 * (1 - ke)) + 2.5 * math.sin(lt * 1.3) * ov.get("balanco", 1 if ov.get("pos") == "mao" else 0)
    if abs(ang) > .05: im = im.rotate(ang, Image.BICUBIC, expand=True)
    dy = (1 - ke) * H * .55
    fr.alpha_composite(_alfa(im, a), (int(cx - im.width / 2), int(cy - im.height / 2 + dy)))


TIPOS = {"celular": celular, "contador": contador, "seta": seta, "placa": placa, "cronometro": cronometro}


def desenhar(fr, sh, lt, M):
    """desenha todos os overlays do plano sobre o quadro (depois da cena, antes da legenda)."""
    dur_plano = sh["fim"] - sh["inicio"]
    for ov in sh.get("overlays", []): TIPOS[ov["tipo"]](fr, ov, lt, dur_plano, M)


def eventos(sh):
    """SFX automaticos do plano (tempo absoluto, nome do SFX)."""
    ev, t = [], sh["inicio"]
    for ov in sh.get("overlays", []):
        if not ov.get("som", True): continue
        em = ov.get("em", 0)
        if ov["tipo"] in ("seta", "placa"): ev.append((t + em, "pop"))
        elif ov["tipo"] == "cronometro": ev.append((t + em + (ov.get("conta_dur") or abs(ov.get("de", 60) - ov.get("para", 0))), "pop"))
        elif ov["tipo"] == "contador": ev.append((t + em + .1 + ov.get("conta_dur", 1.6), "pop"))
        elif ov["tipo"] == "celular":
            ev.append((t + em, "whoosh")); tela = ov.get("tela", "saldo")
            if tela == "notificacao":
                ns = ov.get("notificacoes") or [{"em": em + .4}]
                ev += [(t + n.get("em", em + .4 + i * .6), "ding") for i, n in enumerate(ns)]
            elif tela == "chat": ev += [(t + m.get("em", em + .4 + i * .9), "ding") for i, m in enumerate(ov.get("mensagens", []))]
            elif tela == "saldo":
                ev.append((t + ov.get("conta_em", em + .5) + ov.get("conta_dur", 1.6), "pop"))
                ev += [(t + it.get("em", em + .9 + i * .5), "ding") for i, it in enumerate(ov.get("extrato", []))]
    return ev
