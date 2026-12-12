#!/usr/bin/env python3
"""Ponte 3D entre cenas (V5) para o motor do Fato Chocante (Shorts 9:16 e longo 16:9). Reaproveita SO a navegacao de camera 3D do Ultimo Lance longo
(drone, arcos, paralaxe, DOF por profundidade, ease smoother), mas entre as cenas do PROPRIO Fato Chocante: a cena A e a B viram paineis flutuando
num espaco neutro; a camera recua da A, varre em arco e MERGULHA na B ate preencher o quadro. Sem cabine, computador, campo ou telao.
Nos extremos o quadro e IDENTICO a cena A / cena B.

Opt-in: "ponte_telas": true no projeto.json (com "v4": true). "ponte3d_s": duracao da ponte (padrao 2.0 s), metade antes e metade depois do corte.
Sem node/Playwright/three instalados, a ponte cai para a "viagem" do motor (aviso).
"""
import json, math, os, shutil, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
CENA3D = os.path.join(AQUI, "cena3d")
PAINEL_H = 4.0                                                       # igual a cena3d/paineis.js


def _ease(k):
    k = max(0.0, min(1.0, k)); return k * k * k * (k * (k * 6 - 15) + 10)


def _catmull(pts, u):
    n = len(pts); x = max(0.0, min(1.0, u)) * (n - 1); i = min(int(x), n - 2); t = x - i
    p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, n - 1)]
    return tuple(0.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3) for a, b, c, d in zip(p0, p1, p2, p3))


def camera_ponte(n, d=1):
    """n quadros [{cam, dof}] do voo entre as cenas: fit na A > recuo > varredura em arco > aproximacao > fit na B. d = +1/-1 (lado do arco)."""
    D = (PAINEL_H / 2) / math.tan(math.radians(20)); yaw = -d * 0.55; bc = (d * 13, 0, -9)
    fitB = tuple(bc[i] + (math.sin(yaw), 0, math.cos(yaw))[i] * D for i in range(3))
    # voo de drone (mundo continuo): sobe e recua de A > alto em arco sobre os dois cenarios > desce em curva > mergulha ate B encher o quadro
    ks = [((0, 0, D), (0, 0, 0), 40, 0), ((-d * 2, 3.5, 13), (d * 3, 0, -3), 44, 1.5), ((-d * 3, 11, 10), (d * 6, -2, -6), 52, -2),
          ((d * 9, 8, 2), (d * 13, -1, -9), 52, 2), ((bc[0] + math.sin(yaw) * 12, 2.2, bc[2] + math.cos(yaw) * 12), bc, 46, 1), (fitB, bc, 40, 0)]
    pos, alvo, fov, rol = [k[0] for k in ks], [k[1] for k in ks], [(k[2],) for k in ks], [(k[3],) for k in ks]
    out = []
    for i in range(n):
        u = _ease(i / max(1, n - 1)); p = _catmull(pos, u); a = _catmull(alvo, u)
        out.append({"cam": {"pos": list(p), "alvo": list(a), "fov": _catmull(fov, u)[0], "roll": _catmull(rol, u)[0]},
                    "dof": {"abertura": .03 * math.sin(math.pi * u) ** 1.2, "max": .012, "foco": math.dist(p, a)}})
    return out


def disponivel():
    return shutil.which("node") is not None and os.path.isdir(os.path.join(CENA3D, "node_modules", "three")) and os.path.exists("/opt/node22/lib/node_modules/playwright/index.mjs")


def janelas(shots, dur, cfg, fps):
    """Janelas da ponte: [{idx, t0, t1, cut}] (metade antes e metade depois do corte). Trocas sem tempo para a ponte voltam para 'viagem'."""
    T, out = float(cfg.get("ponte3d_s", 2.0)), []
    h = T / 2
    for i, sh in enumerate(shots):
        if i == 0 or sh.get("transicao") != "tela": continue
        cut = sh["inicio"]; fim_b = shots[i + 1]["inicio"] if i + 1 < len(shots) else dur
        if cut - shots[i - 1]["inicio"] < h or fim_b - cut < h or cut - h < 0:
            sh["transicao"] = "viagem"; print(f"AVISO: ponte 3D no plano {i} sem tempo ({T:.1f} s): usando viagem"); continue
        out.append({"idx": i, "t0": round(cut - h, 4), "t1": round(cut + h, 4), "cut": cut})
    for a, b in zip(out, out[1:]):                          # pontes que se sobrepoem: a segunda vira viagem
        if b["t0"] < a["t1"]: shots[b["idx"]]["transicao"] = "viagem"; b["_x"] = True
    return [j for j in out if not j.get("_x")]


def pasta_pontes(proj_dir): return os.path.join(proj_dir, "_ponte3d")


def renderizar(cfg, shots, jans, render, proj_dir, w, h, fps):
    """Pre-render das pontes: A(t) e B(t) como paineis (B congelada no 1o quadro antes do corte) + camera 3D; grava <proj>/_ponte3d/p<k>/fNNNNNN.jpg."""
    if not jans: return
    base = pasta_pontes(proj_dir); os.makedirs(base, exist_ok=True)
    for k, j in enumerate(jans):
        out = os.path.join(base, f"p{k}"); N = int(round((j["t1"] - j["t0"]) * fps))
        if os.path.exists(os.path.join(out, f"f{N - 1:06d}.jpg")): continue
        sp = os.path.join(base, f"sp{k}"); shutil.rmtree(sp, ignore_errors=True); os.makedirs(sp)
        prev, sh = shots[j["idx"] - 1], shots[j["idx"]]
        a_last = render(prev, j["cut"] - prev["inicio"] - 1 / fps, j["cut"] - 1 / fps); b0 = render(sh, 0, j["cut"])
        cam = camera_ponte(N, 1 if k % 2 == 0 else -1); frames = []
        for q in range(N):
            t = j["t0"] + q / fps
            a = render(prev, t - prev["inicio"], t) if t < j["cut"] else a_last
            b = b0 if t < j["cut"] else render(sh, t - j["cut"], t)
            a.convert("RGB").save(f"{sp}/a{q:05d}.png", compress_level=1); b.convert("RGB").save(f"{sp}/b{q:05d}.png", compress_level=1)
            f = cam[q]; f["pcImg"], f["telaoImg"], f["t"] = f"/sprites/a{q:05d}.png", f"/sprites/b{q:05d}.png", t; frames.append(f)
        trk = {"base": sp, "opcoes": {"w": w, "h": h, "modo": "paineis", "dir": 1 if k % 2 == 0 else -1, "semLance": True}, "frames": frames}
        json.dump(trk, open(os.path.join(base, f"track{k}.json"), "w"))
        shutil.rmtree(out, ignore_errors=True)
        subprocess.run(["node", os.path.join(CENA3D, "render3d.mjs"), os.path.join(base, f"track{k}.json"), out], check=True, stdout=subprocess.DEVNULL)
        shutil.rmtree(sp, ignore_errors=True)
        print(f"ponte 3D {k + 1}/{len(jans)} pronta ({N} quadros)", flush=True)


def quadro(jans, proj_dir, t, fps):
    """quadro RGBA da ponte em t, ou None se t nao esta em nenhuma janela."""
    from PIL import Image
    for k, j in enumerate(jans):
        if j["t0"] <= t < j["t1"]:
            q = min(int(round((j["t1"] - j["t0"]) * fps)) - 1, int((t - j["t0"]) * fps + 1e-6))
            return Image.open(os.path.join(pasta_pontes(proj_dir), f"p{k}", f"f{q:06d}.jpg")).convert("RGBA")
    return None


def eventos(jans):
    """SFX: whoosh ao sair da cena A, whoosh no corte e pop ao encaixar na B."""
    out = []
    for j in jans: out += [(j["t0"], "whoosh"), (j["cut"] - .15, "whoosh"), (j["t1"] - .2, "pop")]
    return out
