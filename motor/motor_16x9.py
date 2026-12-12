#!/usr/bin/env python3
"""Motor fc-v4-16x9 (04/12/2026): os MESMOS bonecos, cenarios 3D, camera, VFX e SFX do fc-v4 (motor_cinematico.py),
em 1920x1080, para videos longos de 8 a 20 min.

Nao altera o motor dos Shorts: importa motor_cinematico.py como modulo e troca, so neste processo, o tamanho do quadro
(W/H 1920x1080, mundo 2880x1620), a legenda e o laco de render. Shorts continuam identicos (teste de regressao por hash).

Uso:
  python3 motor/motor_16x9.py projeto.json saida.mp4 [--partes N]
  python3 motor/motor_16x9.py projeto.json folha.jpg --folha [passo_s]   (folha de contato, sem video)
  python3 motor/motor_16x9.py projeto.json previa.mp4 --ate 10            (previa: so os primeiros 10 s, com audio)
  --partes N (padrao: nucleos da maquina, max 4): divide o video em N faixas de quadros renderizadas em paralelo,
  junta sem recodificar e mixa o audio uma vez so (mesma mixagem/loudness do fc-v4, -14 LUFS com "v4": true).

Entrada: o mesmo projeto.json do fc-v4 (audio, palavras, extras, v4, arco, shots[cenario, camera, atores, props, vfx, sfx]),
com coordenadas do PROJETO em 1920x1080 (x 0-1920, y 0-1080). Diferencas:
- cenario placa3d usa fundos/<nome>/<nome>_<angulo>_<hora>_16x9.jpg + calibracao_16x9.json (gerados por
  blender/rodar_16x9.sh a partir das mesmas cenas 3D); "ancora" funciona igual (calibracao 16:9).
- "legenda": "frase" (padrao; ate 6 palavras/34 letras, palavra falada em amarelo) | "palavra" (estilo Shorts, 1-2
  palavras) | "nenhuma". "tam_legenda" (padrao 54), "y_legenda" (padrao 960).
- "capitulos": [{"t": 0, "titulo": "..."}, ...] -> cartela "CAPITULO N" nos primeiros 3,2 s de cada um e o arquivo
  <saida>.capitulos.txt (00:00 Titulo) para a descricao do YouTube.
- "fps": 30 (padrao) ou 24 (render ~20% mais rapido em videos muito longos).
- "overlays": [...] por plano: tela de celular/app animada (saldo, notificacao, chat) e contador grande (motor/overlays.py).
- "crf": 20 (padrao). Camera sem "de" comeca no centro [960, 540, 1.0]. "texto_tela".y padrao 860.
Desempenho: fundos e props carregados so para os planos da faixa (cache dos 6 ultimos), N processos em paralelo.
"""
import argparse, importlib.util, json, math, os, re, subprocess, sys, time
from collections import OrderedDict

AQUI = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("FUNDOS_SUFIXO", "_16x9")   # lido pelo extras_placas_3d.py ao carregar
_spec = importlib.util.spec_from_file_location("motor_cinematico", os.path.join(AQUI, "motor_cinematico.py"))
M = importlib.util.module_from_spec(_spec); sys.modules["motor_cinematico"] = M; _spec.loader.exec_module(M)
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

W, H = 1920, 1080
AMARELO = (255, 214, 40)


def configurar(cfg):
    M.W, M.H = W, H
    M.WW, M.WH = int(W * M.S), int(H * M.S)
    M.FPS = int(cfg.get("fps", 30))
    M.Y_LEGENDA = cfg.get("y_legenda", 960)
    M.TAM_LEGENDA = cfg.get("tam_legenda", 54)
    M.y_legenda_livre = y_legenda_livre


def y_legenda_livre(y, h, w=900):
    """16:9: legenda embaixo; se cobrir um rosto, vai para o topo."""
    def bate(yc): return any(not (yc + h / 2 < b[1] or yc - h / 2 > b[3]) and b[2] > W / 2 - w / 2 and b[0] < W / 2 + w / 2 for b in M.CABECAS)
    if not bate(y): return y
    for yc in (H - h / 2 - 24, h / 2 + 40):
        if not bate(yc): return yc
    return y


# ---------------- legenda ----------------
def blocos_frase(pal, max_p=6, max_c=34):
    out, cur = [], []
    for p in pal:
        txt = " ".join(x["w"] for x in cur + [p])
        if cur and (len(cur) >= max_p or len(txt) > max_c): out.append(cur); cur = []
        cur.append(p)
        if re.search(r"[.!?…]$", p["w"]) or (re.search(r"[,;:]$", p["w"]) and len(cur) >= 3): out.append(cur); cur = []
    if cur: out.append(cur)
    res = []
    for i, b in enumerate(out):
        fim = out[i + 1][0]["start"] if i + 1 < len(out) else b[-1]["end"] + .4
        res.append({"pal": b, "t": " ".join(x["w"] for x in b), "ini": b[0]["start"], "fim": min(fim, b[-1]["end"] + .6), "_img": {}})
    return res


def img_frase(b, ativa):
    """frase inteira em branco, palavra falada em amarelo (contorno escuro + sombra), mesma fonte do fc-v4."""
    if ativa in b["_img"]: return b["_img"][ativa]
    f = M.fonte(M.TAM_LEGENDA); esp = f.getlength(" "); ws = [x["w"] for x in b["pal"]]
    larg = [f.getlength(w) for w in ws]; tw = sum(larg) + esp * (len(ws) - 1)
    w, h = int(tw) + 70, f.size + 56
    im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im); x = 35
    for wd, lg in zip(ws, larg):
        d.text((x + 3, h / 2 + 4), wd, font=f, fill=(0, 0, 0, 120), anchor="lm", stroke_width=5, stroke_fill=(0, 0, 0, 120)); x += lg + esp
    im = im.filter(ImageFilter.GaussianBlur(2.5)); d = ImageDraw.Draw(im); x = 35
    for i, (wd, lg) in enumerate(zip(ws, larg)):
        d.text((x, h / 2), wd, font=f, fill=AMARELO if i == ativa else (255, 255, 255), anchor="lm", stroke_width=5, stroke_fill=(15, 15, 18)); x += lg + esp
    if w > W - 120: im = im.resize((W - 120, int(h * (W - 120) / w)), Image.LANCZOS)
    b["_img"][ativa] = im
    return im


# ---------------- capitulos ----------------
def cartela_capitulo(n, titulo, k):
    """cartela no canto inferior esquerdo: entra deslizando, fica, sai em fade (k = 0..1 do tempo de tela)."""
    f1, f2 = M.fonte(30), M.fonte(52)
    w = int(max(f1.getlength(f"CAPÍTULO {n}"), f2.getlength(titulo))) + 90; h = 150
    im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 22, fill=(12, 14, 22, 210))
    d.rectangle((0, 18, 10, h - 18), fill=AMARELO + (255,))
    d.text((40, 42), f"CAPÍTULO {n}", font=f1, fill=AMARELO, anchor="lm")
    d.text((40, 100), titulo, font=f2, fill=(255, 255, 255), anchor="lm")
    ent = M.ease(min(1, k / .12), "out"); sai = 1 - M.clamp((k - .85) / .15)
    if sai < 1: im.putalpha(im.split()[3].point(lambda v: int(v * sai)))
    return im, int(-w + (w + 70) * ent), 70


def escrever_capitulos(caps, saida):
    linhas = []
    for c in caps:
        s = int(c["t"]); linhas.append(f"{s // 3600}:{s // 60 % 60:02d}:{s % 60:02d} {c['titulo']}" if s >= 3600 else f"{s // 60:02d}:{s % 60:02d} {c['titulo']}")
    open(saida + ".capitulos.txt", "w", encoding="utf-8").write("\n".join(linhas) + "\n")


# ---------------- preparo ----------------
def preparar(cfg_path):
    base = os.path.dirname(os.path.abspath(cfg_path)); cfg = json.load(open(cfg_path, encoding="utf-8")); os.chdir(base)
    configurar(cfg)
    M.ativar_v4(cfg); M.carregar_extras(cfg); M.VINHETA = M.vinheta(W, H, cfg.get("vinheta", 150))
    M.SATURACAO, M.CONTRASTE = cfg.get("saturacao", M.SATURACAO), cfg.get("contraste", M.CONTRASTE)
    audio = cfg.get("audio"); sem_audio = cfg.get("sem_audio") or not audio
    dur = cfg["duracao"] if sem_audio else M.duracao(audio)
    if cfg.get("palavras") and os.path.exists(cfg["palavras"]): pal = json.load(open(cfg["palavras"], encoding="utf-8"))
    else: pal = M.palavras_estimadas(cfg["roteiro"], dur)
    M.PALAVRAS = pal; M.BOCA_SYNC = cfg.get("boca_sync", True)
    modo = cfg.get("legenda", "frase")
    if modo == "palavra":
        leg = M.blocos_legenda(pal)
        for b in leg: b["img"] = M.render_legenda(b["t"])
    elif modo == "nenhuma": leg = []
    else: leg = blocos_frase(pal)
    shots = cfg["shots"]; eventos = []
    for i, sh in enumerate(shots):
        if "fim" not in sh: sh["fim"] = shots[i + 1]["inicio"] if i + 1 < len(shots) else dur
        c = sh.setdefault("camera", {})
        if "de" not in c: c["de"] = [W / 2, H / 2, 1.0, 0]
        M.resolver_ancoras(sh); M.resolver_camera(sh)
        cp = sh.get("cenario", {"tipo": "cor"}); lz = sh.get("luz_cor") or cp.get("luz")
        sh["_grade"] = {"quente": (255, 150, 60), "fria": (60, 110, 255), "noite": (30, 50, 140), "por_do_sol": (255, 120, 80)}.get(lz) if isinstance(lz, str) else (tuple(lz) if lz else None)
        tr = sh.get("transicao", "corte")
        if i > 0 and tr == "whip": eventos.append((sh["inicio"] - .12, "whoosh"))
        if i > 0 and tr in ("viagem", "deslize"): eventos.append((sh["inicio"] - .05, "whoosh"))
        if i > 0 and tr == "flash": eventos.append((sh["inicio"], "impacto"))
        for v in sh.get("vfx", []):
            if v["tipo"] == "linhas": eventos.append((sh["inicio"] + v.get("em", 0), "pop"))
        for v in sh.get("vfx", []):
            if v["tipo"] == "explosao": eventos.append((sh["inicio"] + v.get("em", 0), "impacto"))
            if v["tipo"] == "tremor": eventos.append((sh["inicio"] + v.get("em", 0), "rumble"))
            if v["tipo"] in ("fogo", "onda", "desabamento") and v.get("som", True): eventos.append((sh["inicio"] + v.get("em", 0), v["tipo"]))
        for s_ in sh.get("sfx", []): eventos.append((sh["inicio"] + s_.get("em", 0), s_["nome"]))
        if sh.get("overlays"): eventos += M.overlays().eventos(sh)
    cfg["_pontes"] = []
    if cfg.get("ponte_telas") and M._ponte3d_ok(cfg):    # V5: janelas da ponte 3D (iguais em todos os processos)
        sys.path.insert(0, AQUI); import ponte3d
        cfg["_pontes"] = ponte3d.janelas(shots, dur, cfg, M.FPS); eventos += ponte3d.eventos(cfg["_pontes"]); cfg["_proj_dir"] = os.getcwd()
    return cfg, dur, leg, shots, eventos, audio, sem_audio


_CACHE = OrderedDict()
def garantir(sh):
    """carrega fundo (com desfoque) e props do plano so quando ele vai ser desenhado; guarda os 6 ultimos cenarios."""
    if sh.get("_bg") is not None: return
    cp = sh.get("cenario", {"tipo": "cor"}); chave = json.dumps(cp, sort_keys=True)
    if chave not in _CACHE:
        img, dyn = M.CENARIOS[cp.get("tipo", "cor")](cp)
        if img.size != (M.WW, M.WH): raise RuntimeError(f"cenario {cp} saiu {img.size}, esperado {M.WW}x{M.WH} (16:9)")
        _CACHE[chave] = (img, dyn, {})
        while len(_CACHE) > 6: _CACHE.popitem(last=False)
    _CACHE.move_to_end(chave); img, dyn, blurs = _CACHE[chave]
    foco = sh.get("desfoque_fundo", 0)
    if foco:
        if foco not in blurs: blurs[foco] = img.filter(ImageFilter.GaussianBlur(foco))
        img = blurs[foco]
    sh["_bg"], sh["_dyn"] = img, dyn
    for p in sh.get("props", []):
        if "_img" not in p: p["_img"] = M.PROPS[p["tipo"]](p)


def soltar(sh):
    sh["_bg"] = None
    for p in sh.get("props", []): p.pop("_img", None)


# ---------------- render de uma faixa ----------------
_VIVO = set()
def quadro(cfg, leg, shots, t):
    """um quadro completo (cena, transicao, texto, capitulo, legenda) no tempo t."""
    global _VIVO
    W_, H_ = W, H; caps = cfg.setdefault("_caps", sorted(cfg.get("capitulos", []), key=lambda c: c["t"]))
    idx = max([i for i, s in enumerate(shots) if s["inicio"] <= t] or [0]); sh = shots[idx]; lt = t - sh["inicio"]
    precisa = {idx} | ({idx - 1} if idx > 0 else set())
    for j in _VIVO - precisa: soltar(shots[j])
    for j in precisa: garantir(shots[j])
    _VIVO = precisa
    fr = M.montar_quadro(sh, lt, t)
    tr = sh.get("transicao", "corte")
    pf = None; ov_ok = False
    if cfg.get("_pontes"):
        import ponte3d
        if sh.get("overlays") and ponte3d.na_janela(cfg["_pontes"], t): M.overlays().desenhar(fr, sh, lt, M); ov_ok = True   # celular/contador somem junto com o cenario no meio do voo
        try: pf = ponte3d.quadro(cfg["_pontes"], cfg["_proj_dir"], t, M.FPS, fr)
        except FileNotFoundError: pf = None
    if pf is not None: fr = pf   # V5: dentro da ponte 3D o quadro vem do render 3D (drone entre as telas)
    if idx > 0 and pf is None:
        if tr in ("viagem", "deslize") and lt < M.V4CFG.get("dur_transicao", .26):
            prev = shots[idx - 1]; cab = list(M.CABECAS); a_ = M.montar_quadro(prev, t - prev["inicio"], t); M.CABECAS[:] = cab
            k_ = lt / M.V4CFG.get("dur_transicao", .26)
            fr = M.trans_viagem(a_, fr, k_) if tr == "viagem" else M.trans_deslize(a_, fr, k_, sh.get("dir_whip", 1))
        if tr == "dissolve" and lt < .35:
            prev = shots[idx - 1]; cab = list(M.CABECAS); fr = Image.blend(M.montar_quadro(prev, t - prev["inicio"], t), fr, M.ease(lt / .35)); M.CABECAS[:] = cab
        elif tr == "whip" and lt < .12:
            fr = M.whip(fr, .5 + lt / .24, sh.get("dir_whip", 1))
        elif tr == "flash" and lt < .25:
            fr = Image.blend(fr, Image.new("RGBA", (W_, H_), (255, 255, 255, 255)), 1 - lt / .25)
    if idx + 1 < len(shots) and shots[idx + 1].get("transicao") == "whip" and shots[idx + 1]["inicio"] - t < .12:
        fr = M.whip(fr, (.12 - (shots[idx + 1]["inicio"] - t)) / .24, shots[idx + 1].get("dir_whip", 1))
    if sh.get("texto_tela") and lt >= sh["texto_tela"].get("em", 0):
        tt = sh["texto_tela"]; f = M.fonte(tt.get("tam", 72)); d = ImageDraw.Draw(fr)
        d.text((W_ / 2, tt.get("y", 860)), tt["texto"], font=f, fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=(20, 30, 60))
    if sh.get("overlays") and not ov_ok: M.overlays().desenhar(fr, sh, lt, M)
    for n, c in enumerate(caps, 1):
        if c["t"] <= t < c["t"] + c.get("dur", 3.2):
            im, x, y = cartela_capitulo(n, c["titulo"], (t - c["t"]) / c.get("dur", 3.2)); fr.alpha_composite(im, (x, y))
    bl = next((x for x in leg if x["ini"] - .03 <= t < x["fim"]), None)
    if bl and not sh.get("sem_legenda"):
        if "pal" in bl:
            ativa = max([i for i, p in enumerate(bl["pal"]) if p["start"] - .03 <= t] or [0]); img = img_frase(bl, ativa); e = 1.0
        else:
            img = bl["img"]; e = 1 + .08 * (1 - M.ease((t - bl["ini"]) / .1, "out"))
        if e > 1.005: img = img.resize((int(img.width * e), int(img.height * e)), Image.BILINEAR)
        yl = y_legenda_livre(cfg.get("y_legenda", M.Y_LEGENDA), img.height, img.width)
        if bl.get("_y") is not None and abs(bl["_y"] - yl) < 200 and bl.get("_sh") == idx: yl = bl["_y"]
        bl["_y"], bl["_sh"] = yl, idx
        fr.alpha_composite(img, (int(W_ / 2 - img.width / 2), int(yl - img.height / 2)))
    return fr


def render_faixa(cfg, dur, leg, shots, a, b, arq_video):
    FPS = M.FPS
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", str(cfg.get("crf", 20)), "-pix_fmt", "yuv420p",
                           "-g", str(FPS * 4), arq_video], stdin=subprocess.PIPE)
    t0 = time.time()
    for fi in range(a, b):
        ff.stdin.write(quadro(cfg, leg, shots, fi / FPS).convert("RGB").tobytes())
        if (fi - a) % 300 == 0: print(f"[{a}-{b}] {fi - a}/{b - a} {(fi - a + 1) / max(.1, time.time() - t0):.1f} q/s", flush=True)
    ff.stdin.close(); ff.wait()


def folha(proj, saida, passo=None):
    """folha de contato: 1 quadro final (com legenda e capitulo) no meio de cada plano, ou a cada 'passo' segundos."""
    cfg, dur, leg, shots, *_ = preparar(proj)
    ts = [i * passo for i in range(int(dur / passo) + 1)] if passo else [(s["inicio"] + s["fim"]) / 2 for s in shots]
    tiles = []
    for t in ts:
        fr = quadro(cfg, leg, shots, t).convert("RGB").resize((480, 270), Image.LANCZOS)
        ImageDraw.Draw(fr).text((6, 4), f"{t:.1f}s", fill="yellow"); tiles.append(fr)
    cols = 4; rows = (len(tiles) + cols - 1) // cols; out = Image.new("RGB", (cols * 480, rows * 270), "black")
    for j, im in enumerate(tiles): out.paste(im, ((j % cols) * 480, (j // cols) * 270))
    out.save(saida, quality=85); print("folha", saida, len(tiles), "quadros")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("projeto"); ap.add_argument("saida")
    ap.add_argument("--partes", type=int, default=min(4, os.cpu_count() or 1))
    ap.add_argument("--faixa", help="interno: a:b (quadros) -> so o video desta faixa")
    ap.add_argument("--folha", type=float, nargs="?", const=0, help="so a folha de contato (saida .jpg); valor = passo em s")
    ap.add_argument("--ate", type=float, help="previa: renderiza so de 0 ate N segundos (com audio), para aprovar antes do video inteiro")
    a = ap.parse_args(); saida = os.path.abspath(a.saida); proj = os.path.abspath(a.projeto)
    if a.folha is not None: return folha(proj, saida, a.folha or None)
    cfg, dur, leg, shots, eventos, audio, sem_audio = preparar(proj)
    if cfg.get("_pontes") and not a.faixa:    # V5: pre-render das pontes 3D antes de dividir em faixas
        import ponte3d
        def _render(sh_, lt_, t_): garantir(sh_); return M.montar_quadro(sh_, lt_, t_)
        ponte3d.renderizar(cfg, shots, cfg["_pontes"], _render, cfg["_proj_dir"], W, H, M.FPS, camera=lambda sh_, lt_: (garantir(sh_), M.camera(sh_, lt_))[1])
        for sh_ in shots: soltar(sh_)
    n = int(dur * M.FPS) + 1
    if a.ate: n = min(n, int(a.ate * M.FPS) + 1)
    if a.faixa:
        i, j = map(int, a.faixa.split(":")); render_faixa(cfg, dur, leg, shots, i, j, saida); return
    t0 = time.time(); partes = max(1, min(a.partes, n // (M.FPS * 5) or 1))
    cortes = [round(n * k / partes) for k in range(partes + 1)]
    pedacos = [f"{saida}.parte{k}.mp4" for k in range(partes)]
    if partes == 1:
        render_faixa(cfg, dur, leg, shots, 0, n, pedacos[0])
    else:
        procs = [subprocess.Popen([sys.executable, os.path.abspath(__file__), proj, pedacos[k], "--faixa", f"{cortes[k]}:{cortes[k + 1]}"])
                 for k in range(partes)]
        if any(p.wait() for p in procs): sys.exit("FALHA: uma das partes do render deu erro")
    lista = saida + ".lista.txt"
    open(lista, "w").write("".join(f"file '{p}'\n" for p in pedacos))
    video = saida + ".video.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lista, "-c", "copy", video], check=True)
    for p in pedacos + [lista]: os.remove(p)
    if sem_audio: os.replace(video, saida)
    else: M.mixar(cfg, video, audio, eventos, saida); os.remove(video)
    if cfg.get("capitulos") and not a.ate: escrever_capitulos(cfg["capitulos"], saida)
    print(f"OK {saida} {(n - 1) / M.FPS:.1f}s de video em {time.time() - t0:.0f}s ({partes} partes)")


if __name__ == "__main__":
    main()
