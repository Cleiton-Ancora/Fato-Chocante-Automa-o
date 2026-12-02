"""Thumb V4 (Fato Chocante) - capa profissional com o visual do motor V4, sem IA: quadro do climax renderizado pelo
motor (look do arco, bloom, feixes, bonecos integrados) + recorte circular do gancho + titulo grande.

Uso (na pasta do projeto do video, com FUNDOS_DIR se usar fundos 3D):
  python3 thumb_v4.py projeto.json "TITULO DA CAPA" [--destaque PALAVRA] [--climax S32] [--gancho S01] [--t 0.7]
                      [--gancho-t 0.6] [--inset-centro x,y,r] [--sem-inset] [--seta]
Saida (na pasta atual):
  thumb_youtube.jpg  1080x1920, < 2 MB  -> vidiq_upload_image + thumbnailImageId (SO no YouTube)
MOTOR=<motor_cinematico.py> (padrao: ../../motor/motor_cinematico.py relativo a este arquivo, ou ao lado dele).

Regras (01/12/2026):
- vidIQ so aceita capa no YouTube (thumbnailImageId no rascunho, imagem via vidiq_upload_image, JPEG <= 2 MB, canal verificado;
  recusa nao derruba o upload). Video ja enviado: vidiq_update_video_thumbnail (5 creditos).
- Capa SO no YouTube (decisao do usuario, 01/12/2026). TikTok e Instagram recebem o video sem capa e sem titulo sobreposto.
- Fundo: testa os 3 planos mais fortes do ultimo terco em 20/45/70% e fica com o mais nitido. Quadro no meio da poeira/explosao
  fica ilegivel (pagode: S32 a 70% reprovado, S30 a 20% aprovado). Ajuste manual: --climax <id> --t <0.2-0.8>.
- Fonte Anton, caixa alta, contorno preto, destaque amarelo; seta so com --seta (apontando para nada fica amador)."""
import sys, os, json, argparse, importlib.util
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

AQUI = os.path.dirname(os.path.abspath(__file__))
def _motor():
    for p in [os.environ.get("MOTOR"), os.path.join(AQUI, "motor_cinematico.py"), os.path.join(AQUI, "..", "..", "motor", "motor_cinematico.py")]:
        if p and os.path.exists(p): return p
    sys.exit("motor_cinematico.py nao encontrado (defina MOTOR=...)")

FONTES = ["/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf",
          "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
def fonte(t):
    for p in FONTES:
        if os.path.exists(p): return ImageFont.truetype(p, t)
    return ImageFont.load_default()

AMARELO, AZUL, BRANCO, PRETO = (255, 212, 0), (14, 28, 64), (255, 255, 255), (12, 12, 18)
W, H = 1080, 1920
VFX_CLIMAX = {"explosao": 5, "desabamento": 5, "fogo": 4, "onda": 4, "tremor": 2, "poeira": 1, "brilho": 1, "linhas": 1}

def carregar(cfg_path):
    spec = importlib.util.spec_from_file_location("motor_cinematico", _motor())
    M = importlib.util.module_from_spec(spec); sys.modules["motor_cinematico"] = M; spec.loader.exec_module(M)
    os.chdir(os.path.dirname(os.path.abspath(cfg_path))); cfg = json.load(open(os.path.basename(cfg_path), encoding="utf-8"))
    M.ativar_v4(cfg); M.carregar_extras(cfg); M.VINHETA = M.vinheta(M.W, M.H, cfg.get("vinheta", 150))
    M.PALAVRAS = json.load(open(cfg["palavras"], encoding="utf-8")) if cfg.get("palavras") and os.path.exists(cfg["palavras"]) else []
    M.BOCA_SYNC = False
    if cfg.get("audio") and os.path.exists(cfg["audio"]) and not cfg.get("sem_audio"): dur = M.duracao(cfg["audio"])
    else: dur = cfg.get("duracao") or (M.PALAVRAS[-1]["end"] + .3 if M.PALAVRAS else cfg["shots"][-1]["inicio"] + 2)
    sh = cfg["shots"]
    for i, s in enumerate(sh): s.setdefault("fim", sh[i + 1]["inicio"] if i + 1 < len(sh) else dur)
    return M, cfg, dur

def quadro(M, sh, k):
    """Renderiza o plano sh na fracao k da duracao (mesmo caminho do motor/folha_planos)."""
    M.resolver_ancoras(sh); M.resolver_camera(sh)
    cp = sh.get("cenario", {"tipo": "cor"}); img, dyn = M.CENARIOS[cp.get("tipo", "cor")](cp)
    if sh.get("desfoque_fundo"): img = img.filter(ImageFilter.GaussianBlur(sh["desfoque_fundo"]))
    sh["_bg"], sh["_dyn"] = img, dyn
    lz = sh.get("luz_cor") or cp.get("luz")
    sh["_grade"] = {"quente": (255, 150, 60), "fria": (60, 110, 255), "noite": (30, 50, 140), "por_do_sol": (255, 120, 80)}.get(lz) if isinstance(lz, str) else (tuple(lz) if lz else None)
    for p in sh.get("props", []): p["_img"] = M.PROPS[p["tipo"]](p)
    lt = (sh["fim"] - sh["inicio"]) * k
    fr = M.montar_quadro(sh, lt, sh["inicio"] + lt).convert("RGB"); cabs = list(M.CABECAS)
    return fr, cabs

def candidatos_climax(cfg, dur, n=3):
    """Os n planos com mais peso de VFX/bonecos no ultimo terco (empate: o mais tarde)."""
    cands = [s for s in cfg["shots"] if s["inicio"] >= dur * .6] or cfg["shots"]
    return sorted(cands, key=lambda s: (sum(VFX_CLIMAX.get(v["tipo"], 0) for v in s.get("vfx", [])) + 2 * len(s.get("atores", [])), s["inicio"]), reverse=True)[:n]

def nota_quadro(fr):
    """Proxy objetivo de capa legivel: detalhe (bordas) + contraste na area abaixo do titulo."""
    from PIL import ImageStat
    reg = fr.convert("L").crop((0, 700, W, 1700)).resize((270, 250))
    return ImageStat.Stat(reg.filter(ImageFilter.FIND_EDGES)).mean[0] * 2 + ImageStat.Stat(reg).stddev[0]

def quebrar(txt, f, larg):
    """Divide em 1-3 linhas equilibradas (menor linha mais larga possivel) que caibam em larg."""
    import itertools
    pal = txt.split(); melhor = None
    for n in range(1, min(3, len(pal)) + 1):
        for cortes in itertools.combinations(range(1, len(pal)), n - 1):
            ls = [" ".join(pal[i:j]) for i, j in zip((0,) + cortes, cortes + (len(pal),))]
            m = max(f.getlength(l) for l in ls)
            if m <= larg and (melhor is None or m < melhor[0] - 1): melhor = (m, ls)
        if melhor: return melhor[1]
    return [txt]

def titulo_png(texto, destaque=None, y0=170):
    """Bloco de titulo (Anton, caixa alta, contorno + sombra), palavra de destaque em amarelo. Retorna (png, y_fim)."""
    texto = texto.upper(); dst = {w.upper().strip(".,!?") for w in (destaque or "").split()} or {texto.split()[-1].strip(".,!?")}
    tam = 190
    while tam > 90:
        f = fonte(tam); ls = quebrar(texto, f, 960)
        if all(f.getlength(l) <= 960 for l in ls): break
        tam -= 8
    camada = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sombra = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(camada), ImageDraw.Draw(sombra); y, alt = y0, int(tam * 1.18)
    for l in ls:
        x = (W - f.getlength(l)) / 2
        for w in l.split(" "):
            c = AMARELO if w.strip(".,!?") in dst else BRANCO
            ds.text((x + 10, y + 14), w, font=f, fill=(0, 0, 0, 200), stroke_width=12, stroke_fill=(0, 0, 0, 200))
            d.text((x, y), w, font=f, fill=c, stroke_width=12, stroke_fill=PRETO)
            x += f.getlength(w + " ")
        y += alt
    out = sombra.filter(ImageFilter.GaussianBlur(10)); out.alpha_composite(camada)
    return out, y

def pilula(img, txt, cx, cy):
    f = fonte(46); w = int(f.getlength(txt)) + 60; h = 74
    p = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 37, fill=AZUL + (235,), outline=AMARELO, width=4)
    d.text((w / 2, h / 2 + 2), txt, font=f, fill=AMARELO, anchor="mm")
    img.alpha_composite(p, (int(cx - w / 2), int(cy - h / 2)))

def inset_circular(fr, cabs, diam=440, centro=None):
    """Recorte circular centrado na 1a cabeca do quadro do gancho (ou no centro); centro=(x, y, r) fixa o recorte."""
    if centro: cx, cy, r = centro
    elif cabs:
        x0, y0, x1, y1 = cabs[0]; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + (y1 - y0) * .35; r = max(x1 - x0, y1 - y0) * 1.25
    else: cx, cy, r = W / 2, H * .55, 380
    r = max(r, 260)
    if r > W / 2 - 1 and cabs and not centro: r = max((y1 - y0) * .8, 260)   # cabeca muito grande (close): recorte so cabeca e ombros
    r = min(r, W / 2 - 1); cx = min(max(cx, r), W - r); cy = min(max(cy, r), H - r)
    box = (int(cx - r), int(cy - r), int(cx + r), int(cy + r))
    rec = fr.crop(box).resize((diam, diam), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", (diam * 4, diam * 4), 0); ImageDraw.Draw(m).ellipse((0, 0, diam * 4 - 1, diam * 4 - 1), fill=255)
    rec.putalpha(m.resize((diam, diam), Image.LANCZOS))
    b = diam + 36; anel = Image.new("RGBA", (b, b), (0, 0, 0, 0)); da = ImageDraw.Draw(anel)
    da.ellipse((0, 0, b - 1, b - 1), fill=AMARELO); da.ellipse((10, 10, b - 11, b - 11), fill=BRANCO)
    anel.alpha_composite(rec, (18, 18))
    sh = Image.new("RGBA", (b + 60, b + 60), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((30, 40, b + 30, b + 50), fill=(0, 0, 0, 170))
    sh = sh.filter(ImageFilter.GaussianBlur(16)); sh.alpha_composite(anel, (30, 30))
    return sh

def seta(img, de, para, larg=34):
    """Seta curta amarela com contorno (do inset para o climax)."""
    import math
    (x0, y0), (x1, y1) = de, para; a = math.atan2(y1 - y0, x1 - x0); L = math.hypot(x1 - x0, y1 - y0)
    pts = [(0, -larg / 2), (L - 80, -larg / 2), (L - 80, -larg * 1.6), (L, 0), (L - 80, larg * 1.6), (L - 80, larg / 2), (0, larg / 2)]
    rot = [(x0 + px * math.cos(a) - py * math.sin(a), y0 + px * math.sin(a) + py * math.cos(a)) for px, py in pts]
    d = ImageDraw.Draw(img); d.polygon(rot, fill=AMARELO, outline=PRETO, width=8)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("projeto"); ap.add_argument("titulo")
    ap.add_argument("--destaque"); ap.add_argument("--climax"); ap.add_argument("--gancho"); ap.add_argument("--t", type=float, default=.7)
    ap.add_argument("--sem-inset", action="store_true"); ap.add_argument("--seta", action="store_true")
    ap.add_argument("--inset-centro", help="x,y,r do recorte no quadro do gancho (1080x1920), ex.: 520,640,520")
    ap.add_argument("--gancho-t", type=float, default=.6); ap.add_argument("--marca", default="FATO CHOCANTE")
    ap.add_argument("--saida", default=".")
    a = ap.parse_args(); saida = os.path.abspath(a.saida)
    M, cfg, dur = carregar(a.projeto)
    byid = {s.get("id"): s for s in cfg["shots"]}
    cands = [byid[a.climax]] if a.climax else candidatos_climax(cfg, dur)
    ks = [a.t] if a.climax else [.2, .45, .7]
    melhor = max(((nota_quadro(f), s_.get("id"), k, f) for s_ in cands for k in ks for f in [quadro(M, s_, k)[0]]), key=lambda x: x[0])
    _, _, kc, fundo = melhor; sc = byid[melhor[1]]
    fundo = ImageEnhance.Contrast(ImageEnhance.Color(fundo).enhance(1.15)).enhance(1.08).convert("RGBA")
    # degrade escuro no topo (titulo) e na base (respiro para a UI do Shorts)
    g = Image.new("L", (1, H)); [g.putpixel((0, y), int(215 * max(0, 1 - y / 760) ** 1.3 + 150 * max(0, (y - 1500) / 420) ** 1.5)) for y in range(H)]
    fundo.alpha_composite(Image.merge("RGBA", [Image.new("L", (W, H), 0)] * 3 + [g.resize((W, H))]))
    tit, yfim = titulo_png(a.titulo, a.destaque)
    if not a.sem_inset:
        sg = byid[a.gancho] if a.gancho else cfg["shots"][0]
        if sg is not sc:
            fg, cabs = quadro(M, sg, a.gancho_t)
            ins = inset_circular(fg, cabs, centro=tuple(float(v) for v in a.inset_centro.split(",")) if a.inset_centro else None)
            ix, iy = 40, max(yfim + 160, 1010); fundo.alpha_composite(ins, (ix, iy))
            if a.seta: seta(fundo, (ix + ins.width - 40, iy + ins.height * .42), (ix + ins.width + 230, iy + ins.height * .10))
    fundo.alpha_composite(tit)
    if a.marca: pilula(fundo, a.marca, W / 2, yfim + 70)
    os.makedirs(saida, exist_ok=True)
    rgb = fundo.convert("RGB"); q = 92
    while True:
        rgb.save(os.path.join(saida, "thumb_youtube.jpg"), quality=q, optimize=True)
        if os.path.getsize(os.path.join(saida, "thumb_youtube.jpg")) < 1_900_000 or q <= 70: break
        q -= 4
    print("climax:", sc.get("id"), "k=%.2f" % kc, "| thumb_youtube.jpg", os.path.getsize(os.path.join(saida, "thumb_youtube.jpg")) // 1024, "KB")

if __name__ == "__main__":
    main()
