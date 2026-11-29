"""Lote 4 da biblioteca de fundos 3D (Bloco 6): asakusa - rua de Toquio (era Taisho, ~1920) com pagode de 5 andares
e torre de tijolo de 12 andares ao fundo. Angulos: frente, direita, esquerda + 'alto' (contra-plongee nos dois predios).
Uso: blender -b --python cenarios_lote4.py -- <pasta_saida> [asakusa] [angulo1,angulo2]
     (nuvem: python3 cenarios_lote4.py <pasta> ...; PLACA_ESC=0.2 para teste rapido)
Camadas para animacao (angulo 'alto', hora 'dia'): <pasta>/asakusa/camadas/asakusa_alto_dia_base.png (sem pagode e torre),
..._pagode.png e ..._torre.png (fundo transparente, resto da cena como holdout) + calibracao.json["camadas"]["alto"]
(y em px 1620x2880 dos andares do pagode e da quebra da torre) -> o extras.py da historia anima o balanco/desabamento.
Requer biblioteca_3d.py e cenarios_lote1/2/3.py na mesma pasta.
"""
import sys, os, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import biblioteca_3d as B
import cenarios_lote1 as L1
import cenarios_lote2 as L2
import cenarios_lote3 as L3
from math import radians, sin, cos, pi
from mathutils import Vector

M, cache, telhado_curvo, mat_telha_or, lanterna_papel, shoji = L3.M, L3.cache, L3.telhado_curvo, L3.mat_telha_or, L3.lanterna_papel, L3.shoji
fp = L2.fp

ANG_ASA = dict(L1.ANG_RUA, alto=((0.0, -3.0, 1.2), (0.5, 30.0, 17.0)))
CAL_ASA = dict(L1.CAL_RUA, alto=[(-1.5, 9.0), (1.5, 9.0), (-3.0, 12.0), (3.0, 12.0)])
PAGODE_LOC, TORRE_LOC = (-6.3, 34.0, 0.0), (8.8, 52.0, 0.0)
CAMADAS = {}


def V(): return cache("_verm_or", lambda: M((195, 45, 40), "vermelho_oriente"))
def REB(): return cache("_reboco", lambda: M((235, 228, 210), "reboco"))


def pagode(nome, loc, andares=5):
    """pagode de madeira (andares soltos empilhados + shinbashira). Registra em CAMADAS os z dos andares."""
    r = B.raiz(nome, loc); pal = B.P(); MD = cache("_mad_pag", lambda: M((90, 55, 35), "madeira_pagode"))
    BZ = cache("_bronze", lambda: M((175, 140, 70), "bronze_sorin", brilho=1.35))
    PD = M((150, 145, 138), "pedra_plat", tex=B.tex_tijolo((150, 145, 138), (135, 130, 124), (95, 90, 85), 1, .9, .6, .03))
    B.caixa(nome + "_base", (9.0, 9.0, 1.0), PD, r, (0, 0, .5), .014)
    for k in range(3): B.caixa(f"{nome}_deg{k}", (3.0, .5, 1.0 - k * .33), PD, r, (0, -4.75 - k * .5, (1.0 - k * .33) / 2), .008)
    z = 1.0; zs = []
    for k in range(andares):
        w = 6.4 - k * .55; h = 4.4 if k == 0 else 3.6; zs.append(z)
        B.caixa(f"{nome}_c{k}", (w, w, h), REB(), r, (0, 0, z + h / 2), .014)
        for sx in (-1, 1):
            for sy in (-1, 1): B.cilindro(f"{nome}_col{k}{sx}{sy}", .22, h, V(), r, (sx * w / 2, sy * w / 2, z + h / 2), .01, 10)
        for s in (-1, 1):
            B.caixa(f"{nome}_vf{k}{s}", (w + .1, .25, .35), V(), r, (0, s * w / 2, z + h - .2), .008)
            B.caixa(f"{nome}_vl{k}{s}", (.25, w + .1, .35), V(), r, (s * w / 2, 0, z + h - .2), .008)
        B.caixa(f"{nome}_porta{k}", (w * .34, .08, h * .62), MD, r, (0, -w / 2 - .02, z + h * .36), .008)
        for s in (-1, 1): B.caixa(f"{nome}_jan{k}{s}", (w * .16, .08, h * .4), pal["madeira_esc"], r, (s * w * .32, -w / 2 - .02, z + h * .45), .006)
        if k > 0: B.caixa(f"{nome}_bal{k}", (w + 1.0, w + 1.0, .25), MD, r, (0, 0, z + .12), .01)
        for j in range(9): B.caixa(f"{nome}_sup{k}{j}", (.3, .5, .25), V(), r, (-w / 2 + w * j / 8, -w / 2 - .25, z + h + .05), .005)
        telhado_curvo(f"{nome}_tel{k}", (0, 0, z + h), w + 3.4, w + 3.4, 1.35, mat_telha_or(), r, ponta=.65)
        for sx in (-1, 1):
            for sy in (-1, 1): lanterna_papel(f"{nome}_sino{k}{sx}{sy}", (sx * (w / 2 + 1.5), sy * (w / 2 + 1.5), z + h - .1), (190, 160, 70), r)
        z += h + 1.0
    zs.append(z)
    B.cilindro(nome + "_sorin", .18, 8.0, BZ, r, (0, 0, z + 3.4), .008, 12)
    for j in range(9): B.anel(f"{nome}_anel{j}", .55 - j * .025, .07, BZ, r, (0, 0, z + 1.2 + j * .62))
    B.esfera(nome + "_joia", .4, BZ, r, (0, 0, z + 7.6), (1, 1, 1.4), .01, 14)
    CAMADAS["pagode"] = {"loc": list(loc), "z_andares": zs, "z_topo": z + 8.0}
    return r


def torre(nome, loc, andares=12, r_=4.3, h_and=4.0):
    """arranha-ceu octogonal de tijolo (10 andares de tijolo + 2 de madeira, mirante e coroa). Registra a quebra."""
    r = B.raiz(nome, loc); pal = B.P()
    TJ = M((165, 70, 50), "tijolo_torre", tex=B.tex_tijolo((165, 70, 50), (145, 58, 42), (215, 200, 180), 2.2, .5, .25, .03, plano="xz"))
    BR = cache("_branco_t", lambda: M((236, 230, 215), "cornija_torre"))
    MDt = M((110, 70, 45), "madeira_torre")
    JD = cache("_jfd", lambda: M((60, 85, 120), "jan_fech")); JN = cache("_jfn", lambda: B.emissivo((255, 200, 110), 3.0, "jan_acesa", hora=False))
    B.cilindro(nome + "_emb", r_ + .6, 1.2, M((120, 110, 100), "embasamento"), r, (0, 0, .6), .014, 8)
    z = 1.2; zk = []
    for k in range(andares):
        rr = r_ - k * .06; madeira = k >= 10
        zk.append(z)
        B.cilindro(f"{nome}_a{k}", rr, h_and, MDt if madeira else TJ, r, (0, 0, z + h_and / 2), .014, 8)
        B.cilindro(f"{nome}_cor{k}", rr + .22, .35, BR, r, (0, 0, z + h_and - .1), .01, 8)
        for j in range(8):
            a = radians(22.5 + 45 * j); d = rr * cos(radians(22.5)) + .02
            jan = B.caixa(f"{nome}_j{k}{j}", (1.0, .12, h_and * .5), JD, r, (cos(a) * d, sin(a) * d, z + h_and * .5), 0, rot=(0, 0, 0))
            jan.rotation_euler = (0, 0, a + pi / 2)
            if random.random() < .55: B.por_hora(jan, JD, JN)
            arco = B.caixa(f"{nome}_ja{k}{j}", (1.25, .16, .22), BR, r, (cos(a) * (d + .03), sin(a) * (d + .03), z + h_and * .78), .006)
            arco.rotation_euler = (0, 0, a + pi / 2)
        z += h_and
    B.cilindro(nome + "_mir", r_ - .2, .3, MDt, r, (0, 0, z + .15), .01, 8)
    for j in range(16):
        a = 2 * pi * j / 16; B.cilindro(f"{nome}_gr{j}", .06, 1.1, BR, r, (cos(a) * (r_ - .3), sin(a) * (r_ - .3), z + .85), 0, 6)
    B.cilindro(nome + "_coroa", r_ - .6, 4.2, M((60, 75, 95), "telhado_torre"), r, (0, 0, z + 2.4), .014, 8, r2=.3)
    B.cilindro(nome + "_mastro", .08, 3.0, pal["ferro"], r, (0, 0, z + 5.6), .006, 8)
    CAMADAS["torre"] = {"loc": list(loc), "z_quebra": zk[8], "z_topo": z + 7.1, "z_andares": zk}
    return r


def machiya(nome, loc, rz, l=4.2, cor=(40, 60, 120)):
    """sobrado de comercio japones (frente = -Y local): terreo de madeira com treliça e noren, 2o andar rebocado."""
    r = B.raiz(nome, loc, rz); pal = B.P(); MDm = cache("_mad_mach", lambda: M((105, 62, 38), "madeira_machiya"))
    B.caixa(nome + "_t", (l, 5.0, 3.2), MDm, r, (0, 2.5, 1.6), .014)
    for k in range(14): B.caixa(f"{nome}_tr{k}", (.06, .08, 2.4), pal["madeira_esc"], r, (-l / 2 + .2 + k * (l * .4) / 13, -.05, 1.4), 0)
    noren = M(cor, f"noren{cor}", tex=B.tex_listras(cor, tuple(min(255, int(v * 1.5)) for v in cor), 3))
    for k in range(3): B.caixa(f"{nome}_nr{k}", (.5, .04, .95), noren, r, (l * .18 + (k - 1) * .53, -.12, 2.45), .006)
    B.caixa(nome + "_porta", (1.6, .06, 2.4), pal["madeira_esc"], r, (l * .18, -.03, 1.2), 0)
    telhado_curvo(nome + "_beiral", (0, .4, 3.2), l + .8, 1.6, .35, mat_telha_or(), r, ponta=.15)
    B.caixa(nome + "_s", (l, 4.0, 2.4), REB(), r, (0, 3.0, 4.4), .014)
    for k in range(3): B.caixa(f"{nome}_vg{k}", (.18, .1, 2.4), pal["madeira_esc"], r, (-l / 2 + .09 + k * (l - .18) / 2, .97, 4.4), 0)
    shoji(nome + "_sh", (0, .96, 3.85), l * .5, 1.1, r)
    telhado_curvo(nome + "_tel", (0, 3.0, 5.6), l + 1.0, 4.6, 1.3, mat_telha_or(), r, ponta=.2)
    lanterna_papel(nome + "_lan", (-l * .32, -.6, 2.5), (215, 40, 35) if random.random() < .6 else (240, 225, 190), r, luz=random.random() < .5)
    B.caixa(nome + "_placa", (.45, .08, 1.5), M((235, 220, 180), "placa_vert"), r, (-l * .12, -.12, 2.3), .008)
    return r


def poste(nome, loc, h=8.0):
    r = B.raiz(nome, loc); MDp = cache("_poste", lambda: M((95, 70, 50), "poste_mad"))
    B.cilindro(nome + "_p", .13, h, MDp, r, (0, 0, h / 2), .01, 8)
    B.caixa(nome + "_x", (1.8, .12, .12), MDp, r, (0, 0, h - .6), .006)
    for s in (-1, 1): B.cilindro(f"{nome}_iso{s}", .07, .2, M((235, 235, 230), "isolador"), r, (s * .8, 0, h - .45), 0, 8)
    return r


def riquixa(nome, loc, rz=0):
    r = B.raiz(nome, loc, rz); pal = B.P(); PR = M((30, 30, 35), "riquixa_preto")
    for s in (-1, 1):
        B.anel(f"{nome}_roda{s}", .62, .05, pal["madeira_esc"], r, (s * .55, 0, .64), (0, 90, 0))
        B.cilindro(f"{nome}_cubo{s}", .08, .12, pal["ferro"], r, (s * .55, 0, .64), 0, 8, rot=(0, 90, 0))
        B.tubo(f"{nome}_vara{s}", [(s * .4, -.2, .8), (s * .35, -2.2, .75)], .04, pal["madeira"], r)
    B.caixa(nome + "_ass", (.95, .7, .5), PR, r, (0, .1, 1.05), .01)
    B.caixa(nome + "_enc", (.95, .12, .7), PR, r, (0, .45, 1.55), .01)
    telhado_curvo(nome + "_cap", (0, .35, 1.9), 1.05, .7, .25, M((150, 30, 30), "capota"), r, ponta=0)
    return r


def portao(nome, loc):
    """portao de templo vermelho com lanterna gigante (generico)."""
    r = B.raiz(nome, loc)
    for s in (-1, 1):
        B.cilindro(f"{nome}_col{s}", .4, 6.0, V(), r, (s * 3.0, 0, 3.0), .012, 12)
        B.caixa(f"{nome}_base{s}", (1.1, 1.1, .4), M((150, 145, 138), "pedra_c"), r, (s * 3.0, 0, .2), .01)
    B.caixa(nome + "_viga", (7.6, .7, .7), V(), r, (0, 0, 5.8), .012)
    telhado_curvo(nome + "_tel", (0, 0, 6.1), 9.6, 3.2, 1.6, mat_telha_or(), r, ponta=.6)
    L = cache("_lan_g", lambda: B.emissivo((215, 40, 35), .9, "lanterna_grande", noite=((255, 120, 60), 4.0)))
    B.esfera(nome + "_lan", 1.25, L, r, (0, 0, 3.9), (1, 1, 1.25), .016, 24)
    for s in (-1, 1): B.cilindro(f"{nome}_lt{s}", .8, .3, B.TINTA, r, (0, 0, 3.9 + s * 1.55), 0, 20)
    B.luz_ponto(nome + "_luz", (0, -1.8, 3.6), 0, 300, (1, .55, .3), .5, r)
    return r


def telhados_fundo(y0=26, y1=60, n=26):
    for k in range(n):
        x = random.choice((-1, 1)) * random.uniform(4, 26); y = random.uniform(y0, y1)
        if abs(x - PAGODE_LOC[0]) < 6 and abs(y - PAGODE_LOC[1]) < 6: continue
        if abs(x - TORRE_LOC[0]) < 7 and abs(y - TORRE_LOC[1]) < 7: continue
        l = random.uniform(5, 8); h = random.uniform(4, 7)
        B.caixa(f"casa_f{k}", (l, 5, h), random.choice((REB(), cache("_mad_mach", lambda: M((105, 62, 38), "madeira_machiya")))), loc=(x, y, h / 2), esp=.014)
        telhado_curvo(f"casa_ft{k}", (x, y, h), l + 1.0, 5.6, 1.4, mat_telha_or(), ponta=.2)


def asakusa():
    pal = B.P()
    B.ceu(dia=((250, 225, 195), (105, 160, 220)), dist=70, larg=200, alt=230); B.sol_lua((-30, 68, 40), 3.6)
    B.chao("terra", -40, 40, -8, 70, (170, 150, 120))
    PD = M((150, 145, 138), "pedra_plat", tex=B.tex_tijolo((150, 145, 138), (135, 130, 124), (95, 90, 85), 1, .9, .6, .03))
    B.caixa("caminho", (3.2, 30, .06), PD, loc=(0, 11, .03), esp=.008)
    for k, y in enumerate((1.5, 6.3, 11.1, 15.9, 20.7)):
        machiya(f"machE{k}", (-6.6, y, 0), 90, 4.4, random.choice(((40, 60, 120), (150, 40, 40), (40, 100, 80))))
        machiya(f"machD{k}", (6.6, y, 0), -90, 4.4, random.choice(((40, 60, 120), (150, 40, 40), (120, 90, 40))))
    portao("portao", (0, 25.5, 0))
    pagode("pagode", PAGODE_LOC)
    torre("torre", TORRE_LOC)
    telhados_fundo()
    for k, y in enumerate((3.0, 11.0, 19.0)):
        for s in (-1, 1): poste(f"poste{k}{s}", (s * 4.0, y, 0))
    for s in (-1, 1):
        for a, b in ((3.0, 11.0), (11.0, 19.0)):
            for dx in (-.8, .8): B.tubo(f"fio{s}{a}{dx}", [(s * 4.0 + dx, a, 7.55), (s * 4.0 + dx, (a + b) / 2, 7.2), (s * 4.0 + dx, b, 7.55)], .015, B.TINTA)
    riquixa("riquixa", (2.6, 6.0, 0), -20)
    for k, (x, y) in enumerate(((-3.9, 4.2), (-3.7, 13.5), (3.8, 9.0), (4.0, 17.2))): B.barril(f"barril{k}", (x, y, 0), 0, .3, .8)
    for k, (x, y) in enumerate(((-4.0, 8.4), (3.9, 2.4), (-3.8, 18.0))): B.caixote(f"caixote{k}", (x, y, 0), random.uniform(0, 30), .55)
    for k, y in enumerate((4.0, 9.0)):
        B.tubo(f"varal{k}", [(-4.6, y - 1.2, 3.6), (0, y, 4.4), (4.6, y + 1.2, 3.6)], .012, B.TINTA)
        for j in range(5): lanterna_papel(f"lv{k}{j}", (-3.0 + j * 1.5, y - .8 + j * .4, 4.0 - abs(j - 2) * .12), (230, 60, 40) if j % 2 else (240, 225, 190))
    for s in (-1, 1): L3.toro(f"toro{s}", (s * 2.6, 23.0, 0))
    L3.cerejeira("cer0", (-3.6, 27.5, 0), 3.4, 2.0); L3.pinheiro("pin0", (4.2, 28.0, 0), 3.2)
    # 1o plano
    x, y = fp("frente", 1.5, .65, ANG_ASA); B.barril("fp_barril", (x, y, 0), 0, .32, .85)
    x, y = fp("frente", 1.5, -.62, ANG_ASA); B.caixote("fp_caix", (x, y, 0), 10, .55); B.caixote("fp_caix2", (x + .05, y + .05, .55), 35, .45)
    x, y = fp("direita", 1.5, .55, ANG_ASA); B.caixote("fp_caixD", (x, y, 0), 15, .6)
    x, y = fp("esquerda", 1.5, -.55, ANG_ASA); L3.bambu("fp_bambuE", (x, y, 0), 4, 1.9)
    B.luz_geral(sol=3.3, sol_rot=(52, -6, 28), fill=230, mundo=(130, 140, 165), mundo_f=.7)


def _membros(nome):
    o = bpy.data.objects[nome]; return [o] + list(o.children_recursive)


def render_camadas(nome, pasta, ang="alto", hora="dia", grupos=("pagode", "torre")):
    """base sem os grupos + 1 PNG transparente por grupo (inteiro, sem o resto da cena) + 'frente' (o que fica entre a
    camera e os predios, y < y_frente, transparente) e px dos andares. Compor: base -> grupos animados -> frente."""
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene; cam = bpy.data.objects["placa"]; alvo = bpy.data.objects["placa_alvo"]
    pos, alv = ANG_ASA[ang]; cam.location = pos; alvo.location = alv; bpy.context.view_layer.update()
    B.set_hora(hora); saida = os.path.join(pasta, nome, "camadas"); os.makedirs(saida, exist_ok=True)
    g_obs = {g: _membros(g) for g in grupos}; todos = set(o for v in g_obs.values() for o in v)
    vis0 = {o: o.hide_render for o in bpy.data.objects}
    for o in todos: o.hide_render = True
    sc.render.filepath = os.path.join(saida, f"{nome}_{ang}_{hora}_base.png"); bpy.ops.render.render(write_still=True)
    sc.render.film_transparent = True
    for g in grupos:
        for o in bpy.data.objects: o.hide_render = True
        for o in g_obs[g]: o.hide_render = vis0[o]
        sc.render.filepath = os.path.join(saida, f"{nome}_{ang}_{hora}_{g}.png"); bpy.ops.render.render(write_still=True)
    y_frente = min(CAMADAS[g]["loc"][1] for g in grupos) - 6
    for o in bpy.data.objects:
        if o in todos or o.type not in ("MESH", "CURVE", "FONT") or o.name.startswith(("chao", "ceu", "caminho", "sol_", "lua_", "estrela")):
            o.hide_render = True; continue
        cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
        o.hide_render = vis0[o] or max(c.y for c in cs) > y_frente
    sc.render.filepath = os.path.join(saida, f"{nome}_{ang}_{hora}_frente.png"); bpy.ops.render.render(write_still=True)
    for o in bpy.data.objects: o.hide_render = vis0[o]
    sc.render.film_transparent = False
    def px(x, y, z):
        p = world_to_camera_view(sc, cam, Vector((x, y, z))); return [round(p.x * B.WW, 1), round((1 - p.y) * B.WH, 1)]
    info = {}
    for g in grupos:
        c = CAMADAS[g]; x, y, _ = c["loc"]
        info[g] = {"base": px(x, y, 0), "topo": px(x, y, c["z_topo"]), "andares_y": [px(x, y, z)[1] for z in c["z_andares"]]}
        if "z_quebra" in c: info[g]["quebra"] = px(x, y, c["z_quebra"])
    arq = os.path.join(pasta, nome, "calibracao.json"); cal = json.load(open(arq)) if os.path.exists(arq) else {}
    cal.setdefault("camadas", {})[ang] = info; json.dump(cal, open(arq, "w"), indent=1, ensure_ascii=False)
    print("CAMADAS OK", json.dumps(info))


CENARIOS = {"asakusa": (asakusa, ANG_ASA, CAL_ASA, ("dia", "noite"))}

if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    pasta = args[0] if args else "placas"
    nomes = list(CENARIOS) if len(args) < 2 or args[1] == "todos" else args[1].split(",")
    so = args[2].split(",") if len(args) > 2 else None
    import time
    for n in nomes:
        t = time.time(); f, ang, cal, horas = CENARIOS[n]
        B.render_placas(n, f, ang, cal, pasta, horas=horas, so_angulos=so)
        if so is None or "alto" in so: render_camadas(n, pasta)
        print(f"TEMPO {n} {time.time() - t:.0f}s", flush=True)
