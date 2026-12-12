#!/usr/bin/env python3
"""Ponte 3D entre cenas (V5) para o motor do Fato Chocante (Shorts 9:16 e longo 16:9): MAPA UNICO em 3D real (Blender) com os cenarios do proprio FC
(blender/cenarios_lote*.py, os mesmos que geram as placas) e VOO DE CAMERA entre eles (drone: sobe, cruza em arco, desce e mergulha no cenario B),
como no video de referencia. Nada novo e modelado; sem cabine/campo/telao do Ultimo Lance. Quem renderiza o voo e blender/mapa_voo.py.

Opt-in: "ponte_telas": true no projeto.json (com "v4": true). "ponte3d_s": duracao da ponte (padrao 2.0 s), metade antes e metade depois do corte.
"ponte3d_res": [w, h] do render 3D (padrao 2/3 do quadro; o voo e escalado para o quadro). "ponte3d_amostras": amostras do EEVEE (padrao 8).
Blender: variavel de ambiente BLENDER (executavel do Blender) ou BPY_PYTHON (python com o modulo bpy instalado) ou o proprio python se tiver bpy.
Sem Blender, ou em plano que nao e placa3d dos cenarios da biblioteca, cai para a "viagem" do motor (aviso).
Nos extremos o voo se mistura (0,3 s) com o quadro normal do plano (com os bonecos), entao entra e sai sem salto.
"""
import json, os, shutil, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
MAPA = os.path.join(os.path.dirname(AQUI), "blender", "mapa_voo.py")
NOMES = {"palacio", "navio", "rua_epoca", "laboratorio", "fabrica", "hospital", "mina", "estacao_trem", "tribunal", "sala_aula", "taverna_cozinha",
         "cidade_noite", "escritorio", "fazenda", "faroeste", "oriente", "asakusa"}
ANGULOS = {"frente", "direita", "esquerda"}
MISTURA = 0.3                                                        # s de mistura nas pontas


def _cmd(cfg=None):
    exe = os.environ.get("BLENDER")
    if exe and os.path.exists(exe): return [exe, "-b", "--python", MAPA, "--"]
    py = os.environ.get("BPY_PYTHON")
    if py and os.path.exists(py): return [py, MAPA]
    try:
        import bpy  # noqa: F401
        return [sys.executable, MAPA]
    except Exception: return None


def disponivel(): return _cmd() is not None and os.path.exists(MAPA)


def _valido(sh):
    c = sh.get("cenario", {}); return c.get("tipo") == "placa3d" and c.get("nome") in NOMES and c.get("angulo", "frente") in ANGULOS


def janelas(shots, dur, cfg, fps):
    """Janelas da ponte: [{idx, t0, t1, cut}] (metade antes e metade depois do corte). Trocas sem tempo para a ponte voltam para 'viagem'."""
    T, out = float(cfg.get("ponte3d_s", 2.0)), []
    h = T / 2
    for i, sh in enumerate(shots):
        if i == 0 or sh.get("transicao") != "tela": continue
        if not (_valido(shots[i - 1]) and _valido(sh)):
            sh["transicao"] = "viagem"; print(f"AVISO: ponte 3D no plano {i}: cenario fora da biblioteca 3D, usando viagem"); continue
        cut = sh["inicio"]; fim_b = shots[i + 1]["inicio"] if i + 1 < len(shots) else dur
        if cut - shots[i - 1]["inicio"] < h or fim_b - cut < h or cut - h < 0:
            sh["transicao"] = "viagem"; print(f"AVISO: ponte 3D no plano {i} sem tempo ({T:.1f} s): usando viagem"); continue
        out.append({"idx": i, "t0": round(cut - h, 4), "t1": round(cut + h, 4), "cut": cut})
    for a, b in zip(out, out[1:]):                          # pontes que se sobrepoem: a segunda vira viagem
        if b["t0"] < a["t1"]: shots[b["idx"]]["transicao"] = "viagem"; b["_x"] = True
    return [j for j in out if not j.get("_x")]


def pasta_pontes(proj_dir): return os.path.join(proj_dir, "_ponte3d")


def _recorte(render, sh, lt, t):
    """bonecos do plano em lt como PNG RGBA do quadro inteiro (transparente onde so ha cenario): diferenca entre o quadro com e sem atores."""
    from PIL import ImageChops
    com = render(sh, lt, t).convert("RGB"); sem = render(dict(sh, atores=[]), lt, t).convert("RGB")
    al = ImageChops.difference(com, sem).convert("L").point(lambda v: min(255, v * 6)); out = com.convert("RGBA"); out.putalpha(al); return out


def _cartoes(base, k, j, a, b, render, camera, N, fps):
    """cartoes dos bonecos de A e de B em cada quadro da ponte (A viva ate o corte e congelada depois; B congelada no 1o quadro antes do corte)."""
    pasta = os.path.join(base, f"cartoes{k}")
    if os.path.exists(os.path.join(pasta, f"B{N - 1:05d}.png")) and os.path.exists(os.path.join(pasta, "cams.json")): return json.load(open(os.path.join(pasta, "cams.json")))
    os.makedirs(pasta, exist_ok=True); ca, cb = [], []
    for q in range(N):
        t = j["t0"] + q / fps; lta = (t - a["inicio"]) if t < j["cut"] else (j["cut"] - a["inicio"] - 1 / fps); ltb = (t - b["inicio"]) if t >= j["cut"] else 0.0
        _recorte(render, a, lta, t).save(os.path.join(pasta, f"A{q:05d}.png"), compress_level=1); _recorte(render, b, ltb, t).save(os.path.join(pasta, f"B{q:05d}.png"), compress_level=1)
        if camera: ca.append(list(camera(a, lta)[:3])); cb.append(list(camera(b, ltb)[:3]))
    cams = {"dir": pasta, "de": ca, "para": cb}; json.dump(cams, open(os.path.join(pasta, "cams.json"), "w")); return cams


def renderizar(cfg, shots, jans, render, proj_dir, w, h, fps, camera=None):
    """Voo 3D de cada janela (Blender, mapa unico). camera(sh, lt) -> (cx, cy, zoom, rot) do motor: o voo parte e chega no mesmo enquadramento das cenas."""
    if not jans: return
    base = pasta_pontes(proj_dir); os.makedirs(base, exist_ok=True)
    nomes = []
    for j in jans:
        for i in (j["idx"] - 1, j["idx"]):
            n = shots[i]["cenario"]["nome"]
            if n not in nomes: nomes.append(n)
    pontes = []
    for k, j in enumerate(jans):
        a, b = shots[j["idx"] - 1], shots[j["idx"]]; N = int(round((j["t1"] - j["t0"]) * fps))
        fa = list(camera(a, j["t0"] - a["inicio"])[:3]) if camera else [w / 2, h / 2, 1.0]; fb = list(camera(b, j["t1"] - b["inicio"])[:3]) if camera else [w / 2, h / 2, 1.0]
        cards = _cartoes(base, k, j, a, b, render, camera, N, fps) if render else None            # bonecos 2D como cartoes dentro do mapa 3D
        pontes.append({"de": a["cenario"]["nome"], "para": b["cenario"]["nome"], "ang_de": a["cenario"].get("angulo", "frente"), "ang_para": b["cenario"].get("angulo", "frente"),
                       "hora_de": a["cenario"].get("hora", "dia"), "hora_para": b["cenario"].get("hora", "dia"), "n": N, "dir": 1 if k % 2 == 0 else -1, "fit_de": fa, "fit_para": fb, "cards": cards})
    rw, rh = cfg.get("ponte3d_res") or [int(w * 2 / 3) // 2 * 2, int(h * 2 / 3) // 2 * 2]
    spec = {"formato": "9x16" if h > w else "16x9", "res": [rw, rh], "amostras": cfg.get("ponte3d_amostras", 8), "dist": 90, "cenarios": nomes, "pontes": pontes}
    arq = os.path.join(base, "voo.json"); json.dump(spec, open(arq, "w"))
    cmd = _cmd(cfg) + [base, arq]; print(f"ponte 3D: renderizando {len(pontes)} voo(s) no Blender ({rw}x{rh}, {pontes[0]['n']} quadros cada)...", flush=True)
    for tent in range(3):                                                         # o render retoma por quadro: se o Blender morrer (OOM), repete
        if subprocess.run(cmd, stdout=subprocess.DEVNULL).returncode == 0: break
        print(f"ponte 3D: Blender caiu, retomando ({tent + 1}/3)...", flush=True)
    else: raise RuntimeError("ponte 3D: Blender falhou 3 vezes")
    print("ponte 3D pronta", flush=True)


def na_janela(jans, t):
    return any(j["t0"] <= t < j["t1"] for j in jans)


def quadro(jans, proj_dir, t, fps, base=None):
    """quadro da ponte em t (RGBA), ou None se t nao esta em nenhuma janela. base = quadro normal do plano em t (com os bonecos): o voo se mistura com ele nas pontas."""
    from PIL import Image
    for k, j in enumerate(jans):
        if j["t0"] <= t < j["t1"]:
            q = min(int(round((j["t1"] - j["t0"]) * fps)) - 1, int((t - j["t0"]) * fps + 1e-6))
            im = Image.open(os.path.join(pasta_pontes(proj_dir), f"p{k}", f"f{q:06d}.jpg")).convert("RGBA")
            if base is not None:
                if im.size != base.size: im = im.resize(base.size, Image.LANCZOS)
                e = min(t - j["t0"], j["t1"] - t) / MISTURA; wgt = 1.0 if e >= 1 else e * e * (3 - 2 * e)
                im = Image.blend(base.convert("RGBA"), im, wgt)
            return im
    return None


def eventos(jans):
    """SFX: whoosh ao sair da cena A, whoosh no corte e pop ao encaixar na B."""
    out = []
    for j in jans: out += [(j["t0"], "whoosh"), (j["cut"] - .15, "whoosh"), (j["t1"] - .2, "pop")]
    return out
