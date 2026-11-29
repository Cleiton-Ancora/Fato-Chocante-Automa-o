"""Lote 3 da biblioteca de fundos 3D: escritorio, cidade_noite, fazenda, faroeste, oriente.
Uso: blender -b --python cenarios_lote3.py -- <pasta_saida> [cenario1,cenario2|todos] [angulo1,angulo2]
     (nuvem: python3 cenarios_lote3.py <pasta> ...; PLACA_ESC=0.2 para teste rapido)
Requer biblioteca_3d.py, cenarios_lote1.py e cenarios_lote2.py na mesma pasta.
cidade_noite tem as horas 'entardecer' e 'noite' (sem 'dia'): hook de hora (B.HORA['hook']) troca o azul da noite
por um tom roxo-alaranjado, ceu de por do sol e sol baixo; postes/letreiros/janelas ja acesos.
"""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import biblioteca_3d as B
import cenarios_lote1 as L1
import cenarios_lote2 as L2
from math import radians, sin, cos, pi, atan2, degrees, sqrt

fp = L2.fp
ENT_MUL = (0.62, 0.42, 0.50)   # entardecer: multiplica a rampa (no lugar do azul da noite)


def M(cor, nome=None, **k):
    return B.toon(cor, nome or f"m{cor}", **k)


def cache(chave, f):
    if chave not in B._cache: B._cache[chave] = f()
    return B._cache[chave]


def prisma(nome, pts, faces, mat, pai=None, loc=(0, 0, 0), esp=.014):
    bm = B.bmesh.new(); vs = [bm.verts.new(p) for p in pts]
    for f in faces: bm.faces.new([vs[i] for i in f])
    B.bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return B.malha(nome, bm, mat, pai, loc, esp, lisa=False)


def hook_entardecer(ceu_ent=((255, 140, 70), (75, 58, 135)), mundo=(120, 75, 85), sol=1.5):
    """registra a hora 'entardecer' (usar com horas=('entardecer', 'noite'))."""
    def hook(h):
        e = h == "entardecer"; mul = ENT_MUL if e else B.NOITE_MUL
        for m in bpy.data.materials:
            if not m.node_tree: continue
            for nd in m.node_tree.nodes:
                if nd.type == "MIX" and nd.data_type == "RGBA" and nd.blend_type == "MIX":
                    v = tuple(nd.inputs[6].default_value)[:3]
                    if min(max(abs(a - b) for a, b in zip(v, ref)) for ref in (B.NOITE_MUL, ENT_MUL)) < 1e-3:
                        nd.inputs[6].default_value = mul + (1,)
        if e:
            for rp, d, nn in B.HORA.get("grad", []):
                rp.elements[0].color = B.lin(ceu_ent[0]); rp.elements[1].color = B.lin(ceu_ent[1])
            for l, d, nn in B.HORA["luzes"]:
                if l.type == "SUN": l.energy = sol; l.color = (1, .62, .38)
            bg = B.HORA["mundo"][0]; bg.inputs[0].default_value = B.lin(mundo); bg.inputs[1].default_value = .5
    B.HORA["hook"] = hook


def arvore(nome, loc, h=3.2, r=1.5, cor=(70, 140, 60), tronco=(110, 75, 50)):
    rr = B.raiz(nome, loc)
    B.cilindro(nome + "_t", .16, h, M(tronco, f"tronco{tronco}"), rr, (0, 0, h / 2), .012, 10, r2=.11)
    F = M(cor, f"copa{cor}", sombra=(.55, .6, .65), tex=B.tex_ruido(cor, .15, 2))
    for k in range(5):
        a = 2 * pi * k / 5; d = r * .45 if k else 0
        B.esfera(f"{nome}_c{k}", r * (.75 if k else .9), F, rr, (cos(a) * d, sin(a) * d, h + r * (.15 if k else .55)), (1, 1, .85), .014, 14)
    return rr


def lixeira(nome, loc, cor=(60, 110, 70)):
    r = B.raiz(nome, loc)
    B.cilindro(nome + "_c", .25, .85, M(cor, f"lixo{cor}"), r, (0, 0, .425), .01, 18, r2=.28)
    B.cilindro(nome + "_t", .3, .06, M((50, 50, 55), "lixo_t"), r, (0, 0, .88), .008, 18)
    return r


# ================= CIDADE (moderna) =================
def predio(nome, loc, rz=0, l=5, p=6, a=16, cor=(150, 155, 165), andar=3.2, acesas=.5, letreiro=None, cor_let=(255, 60, 120),
           vidro=False, topo=True, terreo=True):
    r = B.raiz(nome, loc, rz)
    B.caixa(nome + "_c", (l, p, a), M(cor, f"pred{cor}", tex=B.tex_ruido(cor, .06, .8)), r, (0, p / 2, a / 2), .02)
    JD = cache("_pjd", lambda: M((80, 105, 140), "pred_jan", brilho=1.25))
    JN = cache("_pjn", lambda: B.emissivo((255, 214, 140), 2.4, "pred_jan_on", hora=False))
    JF = cache("_pjf", lambda: M((215, 215, 210), "pred_faixa"))
    nj = max(2, int(l / 1.6)); z0 = 4.4 if terreo else 1.0
    nand = max(1, int((a - z0 - .6) / andar))
    for k in range(nand):
        z = z0 + andar * (k + .5)
        for j in range(nj):
            x = -l / 2 + l * (j + .5) / nj; w = l / nj * (.9 if vidro else .55)
            v = B.caixa(f"{nome}_j{k}_{j}", (w, .06, andar * (.62 if vidro else .5)), JD, r, (x, -.03, z), 0)
            if random.random() < acesas: B.por_hora(v, JD, JN)
        if not vidro and k % 2 == 0: B.caixa(f"{nome}_fx{k}", (l + .06, .12, .14), JF, r, (0, -.02, z - andar * .5), 0)
    if terreo:
        VD = cache("_pvit", lambda: M((60, 80, 100), "vitrine", brilho=1.3))
        VN = cache("_pvitn", lambda: B.emissivo((255, 222, 170), 0.95, "vitrine_on", hora=False))
        B.por_hora(B.caixa(nome + "_vit", (l * .82, .06, 2.4), VD, r, (0, -.04, 1.4), .008), VD, VN)
        B.caixa(nome + "_mq", (l + .1, .3, .25), M((45, 45, 52), "marquise"), r, (0, -.12, 2.8), .01)
        if letreiro:
            LT = B.emissivo(cor_let, 1.6, f"neon{cor_let}", noite=(cor_let, 6.0))
            B.caixa(nome + "_lp", (l * .88, .12, .75), M((30, 30, 36), "painel_let"), r, (0, -.12, 3.5), .008)
            B.texto(nome + "_lt", letreiro, min(.5, l * .78 / (len(letreiro) * .66)), LT, r, (0, -.2, 3.5))
    if topo:
        B.caixa(nome + "_par", (l + .2, p + .2, .5), M((110, 112, 120), "platibanda"), r, (0, p / 2, a + .25), .01)
        if random.random() < .6: B.caixa(nome + "_cxa", (1.4, 1.4, 1.2), M((180, 180, 175), "caixa_agua"), r, (l * .2, p * .6, a + 1.1), .01)
        else:
            B.cilindro(nome + "_ant", .04, 3, M((90, 90, 95), "antena"), r, (-l * .2, p * .5, a + 1.5), .004, 6)
            B.esfera(nome + "_antl", .1, B.emissivo((255, 40, 40), 3, "antena_luz", noite=((255, 40, 40), 8)), r, (-l * .2, p * .5, a + 3.05), esp=0, seg=8)
    return r


def carro(nome, loc, rz=0, cor=(200, 40, 40), farol=False):
    pal = B.P(); r = B.raiz(nome, loc, rz)
    C = M(cor, f"carro{cor}", brilho=1.35); VD = cache("_cvd", lambda: M((40, 55, 75), "vidro_carro", brilho=1.4))
    PN = cache("_pneu", lambda: M((28, 28, 32), "pneu"))
    B.caixa(nome + "_b", (3.9, 1.75, .6), C, r, (0, 0, .62), .014)
    prisma(nome + "_cab", [(-1.45, -.8, .92), (1.0, -.8, .92), (1.0, .8, .92), (-1.45, .8, .92), (-1.05, -.7, 1.42), (.42, -.7, 1.42), (.42, .7, 1.42), (-1.05, .7, 1.42)],
           ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)), VD, r)
    B.caixa(nome + "_tet", (1.55, 1.46, .07), C, r, (-.3, 0, 1.45), .01)
    for s in (-1, 1): B.caixa(f"{nome}_col{s}", (.12, .06, .5), C, r, (-.3, s * .77, 1.17), 0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.cilindro(f"{nome}_rd{sx}{sy}", .34, .26, PN, r, (sx * 1.25, sy * .8, .34), .01, 20, rot=(90, 0, 0))
            B.cilindro(f"{nome}_cb{sx}{sy}", .18, .28, pal["ferro"], r, (sx * 1.25, sy * .8, .34), 0, 12, rot=(90, 0, 0))
    FA = cache("_farol", lambda: B.emissivo((255, 250, 225), 1.5, "farol", noite=((255, 250, 225), 7)))
    LA = cache("_lant", lambda: B.emissivo((230, 30, 30), 1.2, "lanterna_c", noite=((255, 30, 30), 5)))
    for s in (-1, 1):
        B.caixa(f"{nome}_fa{s}", (.05, .34, .14), FA, r, (1.96, s * .6, .72), 0)
        B.caixa(f"{nome}_la{s}", (.05, .3, .12), LA, r, (-1.96, s * .62, .74), 0)
    for s in (-1, 1): B.caixa(f"{nome}_pc{s}", (.12, 1.8, .16), M((50, 50, 55), "parachoque"), r, (s * 1.98, 0, .4), .008)
    B.caixa(nome + "_pl", (.03, .42, .12), pal["branco"], r, (-2.05, 0, .52), .004)
    if farol: B.luz_ponto(nome + "_luz", (2.8, 0, .7), 0, 140, (1, .95, .85), .3, r)
    return r


def poste_mod(nome, loc, rz=0, braco=1.6, cor=(255, 215, 150)):
    r = B.raiz(nome, loc, rz); F = cache("_pmf", lambda: M((70, 75, 85), "poste_mod"))
    B.cilindro(nome + "_h", .09, 6.2, F, r, (0, 0, 3.1), .01, 12, r2=.06)
    B.tubo(nome + "_br", [(0, 0, 6.0), (0, -braco * .5, 6.35), (0, -braco, 6.35)], .05, F, r)
    B.caixa(nome + "_cab", (.32, .62, .12), F, r, (0, -braco, 6.32), .01)
    LZ = cache("_pml", lambda: B.emissivo(cor, 3.0, "poste_lz", noite=(cor, 9)))
    B.caixa(nome + "_lz", (.26, .5, .04), LZ, r, (0, -braco, 6.25), 0)
    B.luz_ponto(nome + "_luz", (0, -braco, 5.95), 0, 900, tuple(v / 255 for v in cor), .4, r)
    return r


def semaforo(nome, loc, rz=0):
    r = B.raiz(nome, loc, rz); F = cache("_semf", lambda: M((45, 48, 52), "semaforo"))
    B.cilindro(nome + "_h", .07, 3.4, F, r, (0, 0, 1.7), .008, 10)
    B.caixa(nome + "_cx", (.36, .3, 1.0), F, r, (0, 0, 3.6), .01)
    cores = [((240, 40, 40), True), ((240, 190, 40), False), ((40, 220, 90), False)]
    for k, (c, on) in enumerate(cores):
        mt = B.emissivo(c, 2.5, f"sem{c}", noite=(c, 7)) if on else M(tuple(v * .35 for v in c), f"sem_off{c}")
        B.cilindro(f"{nome}_l{k}", .11, .05, mt, r, (0, -.16, 3.9 - k * .3), 0, 16, rot=(90, 0, 0))
        B.caixa(f"{nome}_ab{k}", (.28, .14, .03), F, r, (0, -.22, 4.02 - k * .3), 0, rot=(-25, 0, 0))
    return r


def ponto_onibus(nome, loc, rz=0):
    r = B.raiz(nome, loc, rz); F = cache("_pmf", lambda: M((70, 75, 85), "poste_mod")); pal = B.P()
    for s in (-1, 1): B.caixa(f"{nome}_p{s}", (.08, .08, 2.6), F, r, (s * 1.5, .5, 1.3), .006)
    B.caixa(nome + "_tet", (3.4, 1.5, .1), F, r, (0, .15, 2.65), .01)
    B.caixa(nome + "_vd", (3.0, .04, 2.0), M((170, 205, 225), "vidro_ponto", brilho=1.3), r, (0, .55, 1.3), .006)
    B.caixa(nome + "_bc", (2.4, .4, .06), pal["madeira"], r, (0, .3, .48), .008)
    for s in (-1, 1): B.caixa(f"{nome}_bp{s}", (.05, .35, .46), F, r, (s * 1.0, .3, .23), .004)
    PB = B.emissivo((240, 245, 255), 1.2, "painel_onibus", noite=((240, 245, 255), 4))
    B.caixa(nome + "_ad", (.9, .08, 1.6), PB, r, (1.85, .5, 1.2), .008)
    placa = L2.placa_txt(nome + "_pl", "ÔNIBUS", (-1.2, -.05, 2.95), 0, 1.3, .32, (30, 90, 170), tam=.17); placa.parent = r
    return r


def faixa_pedestre(y0, y1, x0, x1):
    BR = cache("_tinta_rua", lambda: M((235, 235, 230), "tinta_rua"))
    x = x0
    while x < x1 - .2:
        B.caixa(f"faixa{x:.1f}", (.5, y1 - y0, .02), BR, loc=(x + .25, (y0 + y1) / 2, .012), esp=0); x += .95
    for k, y in enumerate((y0 - .5, y1 + .5)): B.caixa(f"retencao{k}", (x1 - x0, .3, .02), BR, loc=((x0 + x1) / 2, y, .012), esp=0)


def hidrante(nome, loc):
    r = B.raiz(nome, loc); V = M((200, 40, 40), "hidrante", brilho=1.3)
    B.cilindro(nome + "_c", .13, .6, V, r, (0, 0, .3), .01, 14)
    B.esfera(nome + "_t", .14, V, r, (0, 0, .62), (1, 1, .7), .01, 14)
    for s in (-1, 1): B.cilindro(f"{nome}_b{s}", .06, .14, V, r, (s * .16, 0, .42), .006, 10, rot=(0, 90, 0))
    return r


def cone(nome, loc):
    r = B.raiz(nome, loc)
    B.caixa(nome + "_b", (.42, .42, .05), M((40, 40, 40), "cone_b"), r, (0, 0, .025), .006)
    B.cilindro(nome + "_c", .17, .65, M((250, 110, 20), "cone", brilho=1.3), r, (0, 0, .37), .01, 16, r2=.03)
    B.cilindro(nome + "_f", .125, .12, M((240, 240, 235), "cone_f"), r, (0, 0, .4), .004, 16, r2=.1)
    return r


ANG_CID = L1.ANG_RUA
CAL_CID = L1.CAL_RUA


def cidade_noite():
    pal = B.P()
    B.ceu(dia=((255, 150, 90), (80, 90, 160)), noite=((38, 38, 85), (6, 8, 26)), dist=62, larg=160, alt=90)
    B.sol_lua((16, 56, 34), 2.6)
    so = B.esfera("sol_ent", 4.0, B.emissivo((255, 175, 95), 3.0, "sol_ent", hora=False), None, (-18, 57, 7), esp=0); B.so_na(so, "entardecer")
    ASF = M((58, 60, 66), "asfalto", tex=B.tex_ruido((58, 60, 66), .12, 3))
    B.caixa("asfalto", (60, 80, .1), ASF, loc=(0, 30, -.05), esp=0)
    CAL = M((165, 165, 160), "calcada_mod", tex=B.tex_tijolo((170, 170, 165), (155, 155, 150), (110, 110, 105), 1.5, .6, .6, .02))
    for s in (-1, 1):
        B.caixa(f"calc{s}", (3.2, 60, .16), CAL, loc=(s * 5.6, 20, .08), esp=.01)
        B.caixa(f"meiofio{s}", (.15, 60, .18), M((120, 120, 118), "meiofio"), loc=(s * 4.02, 20, .09), esp=.008)
    faixa_pedestre(.3, 2.8, -3.8, 3.8)
    AM = M((240, 200, 50), "tinta_amarela")
    for k in range(18):
        y = -7 + k * 3
        if -.6 < y < 3.8: continue
        B.caixa(f"div{k}", (.14, 1.6, .02), AM, loc=(0, y, .012), esp=0)
    # predios dos lados (frente para a rua)
    dirs = [("FARMÁCIA 24H", (60, 230, 120)), ("PIZZARIA", (255, 70, 60)), ("HOTEL", (255, 200, 60)), (None, None), ("CINEMA", (255, 60, 200)), ("LANCHES", (60, 200, 255))]
    esqs = [("BAR", (255, 90, 160)), ("MERCADO", (80, 220, 255)), (None, None), ("ACADEMIA", (255, 150, 40)), ("SORVETES", (180, 120, 255)), ("BANCO", (90, 160, 255))]
    cores = [(150, 155, 170), (185, 160, 135), (120, 130, 150), (170, 175, 165), (140, 115, 110), (160, 165, 185)]
    for i, (lt, cl) in enumerate(dirs):
        predio(f"pd{i}", (7.2, -2.5 + i * 5.4, .16), -90, 5.2, 6, 12 + (i * 7) % 13, cores[i], acesas=.5, letreiro=lt, cor_let=cl or (255, 255, 255), vidro=(i == 2))
    for i, (lt, cl) in enumerate(esqs):
        predio(f"pe{i}", (-7.2, -2.5 + i * 5.4, .16), 90, 5.2, 6, 13 + (i * 5) % 14, cores[(i + 3) % 6], acesas=.5, letreiro=lt, cor_let=cl or (255, 255, 255), vidro=(i == 4))
    # skyline no fim da rua
    for i, (x, a, l) in enumerate(((-14, 34, 7), (-6, 48, 6), (3, 40, 8), (11, 56, 7), (19, 30, 8), (-22, 26, 8), (26, 42, 7))):
        predio(f"sk{i}", (x, 36 + (i % 3) * 3, 0), 0, l, 6, a, [(95, 105, 130), (120, 125, 140), (85, 95, 120)][i % 3], acesas=.38, vidro=(i % 2 == 0), terreo=False)
    # postes, semaforos, mobiliario
    for s in (-1, 1):
        for k, y in enumerate((-1.0, 7.5, 16.0, 24.5)): poste_mod(f"poste{s}{k}", (s * 4.45, y, .16), -90 * s)
        semaforo(f"sem{s}", (s * 4.5, 3.7, .16), 0 if s > 0 else 0)
    ponto_onibus("ponto", (-5.6, 9.5, .16), 90)
    for k, (x, y) in enumerate(((5.8, 5.2), (-5.8, 4.6), (5.8, 14.0), (-5.8, 15.2))):
        B.cilindro(f"canteiro{k}", .55, .4, M((120, 120, 118), "canteiro"), loc=(x, y, .36), esp=.01, seg=16)
        arvore(f"arv{k}", (x, y, .5), 2.8, 1.1, (60, 130, 70))
    lixeira("lixo0", (5.0, 6.6, .16)); hidrante("hid0", (-4.6, 6.4, .16))
    # carros
    carro("car0", (3.0, 6.5, 0), 90, (40, 90, 200)); carro("car1", (3.0, 12.5, 0), 90, (230, 230, 225))
    carro("car2", (-3.0, 11.0, 0), -90, (220, 180, 40)); carro("car3", (-3.0, 19.0, 0), -90, (60, 60, 65))
    carro("car4", (-1.6, 22.0, 0), -90, (200, 40, 40), farol=True)
    # 1o plano
    x, y = fp("frente", 1.5, .65, ANG_CID); cone("fp_cone", (x, y, 0))
    x, y = fp("frente", 1.5, -.6, ANG_CID); cone("fp_cone2", (x, y, 0))
    x, y = fp("direita", 1.5, .55, ANG_CID); lixeira("fp_lixo", (x, y, 0), (60, 60, 140))
    x, y = fp("esquerda", 1.5, -.55, ANG_CID); cone("fp_cone3", (x, y, 0))
    B.luz_geral(sol=1.8, sol_rot=(78, -6, -60), fill=160, mundo=(110, 120, 160), mundo_f=.55)
    hook_entardecer()


# ================= ESCRITORIO =================
def monitor(nome, loc, rz=0, pai=None, tela=(90, 150, 230), grafico=False):
    r = B.raiz(nome, loc, rz, pai); PM = cache("_mon", lambda: M((30, 32, 38), "monitor"))
    B.caixa(nome + "_m", (.66, .05, .42), PM, r, (0, 0, .38), .008)
    T = cache(("tela", tela), lambda: B.emissivo(tela, 1.1, f"tela{tela}", noite=(tela, 2.0)))
    B.caixa(nome + "_t", (.6, .02, .36), T, r, (0, -.03, .38), 0)
    if grafico:
        BR = cache("_tela_b", lambda: B.emissivo((250, 250, 240), 1.3, "tela_barra", noite=((250, 250, 240), 2.2)))
        for k in range(5): B.caixa(f"{nome}_g{k}", (.07, .01, .05 + k * .05), BR, r, (-.2 + k * .1, -.045, .24 + (.05 + k * .05) / 2), 0)
    B.caixa(nome + "_pe", (.05, .05, .17), PM, r, (0, .03, .1), .004); B.caixa(nome + "_bs", (.24, .18, .02), PM, r, (0, .03, .01), .004)
    return r


def cadeira_esc(nome, loc, rz=0, cor=(40, 45, 58)):
    r = B.raiz(nome, loc, rz); C = M(cor, f"estof{cor}"); F = cache("_mcad", lambda: M((60, 62, 68), "metal_cad"))
    for k in range(5):
        a = 2 * pi * k / 5 + .3
        B.tubo(f"{nome}_p{k}", [(0, 0, .1), (cos(a) * .3, sin(a) * .3, .06)], .02, F, r)
        B.esfera(f"{nome}_rd{k}", .035, F, r, (cos(a) * .3, sin(a) * .3, .035), esp=.004, seg=8)
    B.cilindro(nome + "_h", .03, .35, F, r, (0, 0, .27), .004, 10)
    B.caixa(nome + "_a", (.5, .48, .09), C, r, (0, 0, .48), .012)
    B.caixa(nome + "_e", (.46, .07, .58), C, r, (0, .25, .88), .012, rot=(-8, 0, 0))
    B.tubo(nome + "_bc", [(0, .2, .5), (0, .28, .62)], .022, F, r)
    for s in (-1, 1): B.caixa(f"{nome}_br{s}", (.05, .3, .04), F, r, (s * .27, .02, .68), .004)
    return r


def estacao(nome, loc, rz=0, cor_cad=(40, 45, 58), tela=(90, 150, 230), grafico=False, cadeira=True):
    """mesa branca com monitor, teclado, mouse, caneca, papeis e cadeira (usuario de costas para a camera)."""
    pal = B.P(); r = B.raiz(nome, loc, rz); BR = cache("_mbr", lambda: M((238, 238, 234), "mesa_branca"))
    F = cache("_mcad", lambda: M((60, 62, 68), "metal_cad"))
    B.caixa(nome + "_t", (1.6, .8, .04), BR, r, (0, 0, .74), .01)
    for s in (-1, 1): B.caixa(f"{nome}_l{s}", (.05, .7, .72), F, r, (s * .76, 0, .36), .006)
    B.caixa(nome + "_fr", (1.5, .03, .4), F, r, (0, .36, .52), .004)
    monitor(nome + "_mon", (0, .15, .76), 0, r, tela, grafico)
    B.caixa(nome + "_tec", (.45, .15, .02), M((50, 52, 58), "teclado"), r, (0, -.15, .77), .004)
    B.esfera(nome + "_mou", .035, M((50, 52, 58), "teclado"), r, (.33, -.15, .77), (1, 1.4, .5), .003, 8)
    if random.random() < .6: L2.caneca(nome + "_can", (-.55, -.1, .76), r)
    for k in range(random.randint(1, 3)): B.caixa(f"{nome}_pp{k}", (.21, .3, .01), pal["branco"], r, (.55, .05, .765 + k * .01), .002, rot=(0, 0, random.uniform(-15, 15)))
    if cadeira: cadeira_esc(nome + "_cad", (.1, -.65, 0), 180 + random.uniform(-20, 20), cor_cad).parent = r
    return r


def divisoria(nome, loc, rz=0, l=1.7, a=1.25, cor=(70, 130, 140)):
    r = B.raiz(nome, loc, rz); AL = cache("_alu", lambda: M((190, 192, 198), "aluminio", brilho=1.25))
    B.caixa(nome + "_p", (l, .05, a), M(cor, f"tecido{cor}", tex=B.tex_ruido(cor, .08, 6)), r, (0, 0, a / 2), .008)
    B.caixa(nome + "_m", (l + .04, .07, .05), AL, r, (0, 0, a), .004)
    for s in (-1, 1): B.caixa(f"{nome}_m{s}", (.05, .07, a), AL, r, (s * l / 2, 0, a / 2), .004)
    return r


def arquivo(nome, loc, rz=0, n=4):
    r = B.raiz(nome, loc, rz); C = M((150, 155, 162), "arquivo", brilho=1.2)
    B.caixa(nome + "_c", (.5, .6, .35 * n), C, r, (0, 0, .175 * n), .01)
    for k in range(n):
        B.caixa(f"{nome}_g{k}", (.44, .02, .3), M((135, 140, 148), "gaveta"), r, (0, -.31, .175 + k * .35), .004)
        B.caixa(f"{nome}_pu{k}", (.14, .03, .025), M((60, 60, 66), "puxador"), r, (0, -.33, .26 + k * .35), 0)
    return r


def bebedouro(nome, loc, rz=0):
    r = B.raiz(nome, loc, rz); BR = cache("_mbr", lambda: M((238, 238, 234), "mesa_branca"))
    B.caixa(nome + "_c", (.34, .34, 1.0), BR, r, (0, 0, .5), .01)
    B.cilindro(nome + "_g", .15, .45, M((140, 200, 240), "galao", brilho=1.35), r, (0, 0, 1.25), .01, 18)
    B.esfera(nome + "_gt", .15, M((140, 200, 240), "galao", brilho=1.35), r, (0, 0, 1.47), (1, 1, .4), .008, 16)
    for k, c in enumerate(((60, 120, 230), (230, 60, 60))): B.cilindro(f"{nome}_tn{k}", .02, .05, M(c, f"torn{c}"), r, (-.06 + k * .12, -.19, .8), .003, 8, rot=(90, 0, 0))
    return r


def impressora(nome, loc, rz=0):
    r = B.raiz(nome, loc, rz); C = M((205, 205, 200), "impressora")
    B.caixa(nome + "_mv", (.8, .6, .7), M((120, 125, 132), "movel_imp"), r, (0, 0, .35), .01)
    B.caixa(nome + "_c", (.6, .5, .32), C, r, (0, 0, .86), .01)
    B.caixa(nome + "_bd", (.4, .25, .02), C, r, (0, -.3, .9), .004, rot=(12, 0, 0))
    B.caixa(nome + "_pp", (.3, .2, .02), B.P()["branco"], r, (0, -.3, .92), 0, rot=(12, 0, 0))
    B.caixa(nome + "_pn", (.15, .02, .06), B.emissivo((80, 230, 120), 2, "led_imp"), r, (.18, -.26, .98), 0)
    return r


def quadro_branco(nome, loc, rz=0, l=2.2, a=1.2):
    r = B.raiz(nome, loc, rz); AL = cache("_alu", lambda: M((190, 192, 198), "aluminio", brilho=1.25))
    B.caixa(nome + "_m", (l + .06, .04, a + .06), AL, r, (0, 0, 0), .008)
    B.caixa(nome + "_b", (l, .04, a), M((250, 250, 248), "quadro_branco"), r, (0, -.01, 0), 0)
    B.texto(nome + "_t", "METAS DO MÊS", .13, M((40, 70, 170), "marcador_azul"), r, (-l * .18, -.04, a * .35))
    for k, (h, c) in enumerate(((.25, (220, 60, 60)), (.4, (60, 160, 80)), (.55, (40, 70, 170)), (.7, (230, 150, 30)))):
        B.caixa(f"{nome}_br{k}", (.14, .01, h), M(c, f"marc{c}"), r, (l * .12 + k * .22, -.04, -a * .4 + h / 2), 0)
    B.tubo(nome + "_ln", [(-l * .45, -.04, -a * .3), (-l * .32, -.04, -.1), (-l * .2, -.04, -.2), (-l * .06, -.04, .1)], .012, M((220, 60, 60), "marc(220, 60, 60)"), r)
    B.caixa(nome + "_bj", (l * .6, .1, .03), AL, r, (0, -.06, -a / 2 - .02), .004)
    return r


def planta_alta(nome, loc, h=1.4):
    r = B.raiz(nome, loc); BR = cache("_vaso_b", lambda: M((235, 235, 230), "vaso_branco"))
    B.cilindro(nome + "_v", .25, .5, BR, r, (0, 0, .25), .01, 18, r2=.2)
    B.cilindro(nome + "_tr", .03, h, M((110, 80, 50), "caule"), r, (0, 0, .5 + h / 2), .004, 8)
    F = M((50, 140, 70), "folha_alta", sombra=(.5, .58, .6))
    for k in range(9):
        a = 2 * pi * k / 9; z = .7 + (k % 3) * h * .3
        f = B.esfera(f"{nome}_f{k}", .22, F, r, (cos(a) * .22, sin(a) * .22, z + h * .2), (1.6, .45, .25), .008, 10)
        f.rotation_euler = (radians(-25), 0, a)
    return r


def predios_fora(y=16, z=-42, n=9):
    for i in range(n):
        x = -22 + i * 5.5 + random.uniform(-1, 1); a = 48 + random.uniform(0, 26)
        predio(f"fora{i}", (x, y + (i % 3) * 7, z), 0, random.uniform(4.5, 6.5), 6, a, [(150, 160, 180), (190, 180, 165), (120, 130, 150), (170, 175, 185)][i % 4],
               acesas=.45, vidro=(i % 2 == 1), terreo=False)


def escritorio():
    pal = B.P()
    B.ceu(dia=((215, 230, 245), (90, 150, 225)), dist=70, larg=160, alt=90); B.sol_lua((-20, 64, 30), 3)
    predios_fora()
    B.sala(parede=(228, 228, 222), lambri=None, piso="xadrez", teto="liso", y1=6.0, alt=3.6,
           cor_piso=((128, 133, 145), (116, 121, 133)), cor_teto=(242, 242, 240), tex_parede=B.tex_ruido((228, 228, 222), .03, 1.6),
           vaos_fundo=[(-4.9, .7, 5.2, 2.5), (4.9, .7, 5.2, 2.5)], cornija=False)
    AL = cache("_alu", lambda: M((190, 192, 198), "aluminio", brilho=1.25))
    for cx in (-4.9, 4.9):
        for k in range(5): B.caixa(f"mont{cx}_{k}", (.07, .14, 2.5), AL, loc=(cx - 2.6 + k * 1.3, 6.02, 1.95), esp=.006)
        B.caixa(f"peit{cx}", (5.3, .3, .06), AL, loc=(cx, 5.95, .7), esp=.006)
        B.caixa(f"travessa{cx}", (5.2, .1, .07), AL, loc=(cx, 6.02, 2.4), esp=0)
        for k in range(4): B.caixa(f"pers{cx}_{k}", (5.2, .04, .06), M((210, 212, 215), "persiana_esc"), loc=(cx, 5.9, 3.12 - k * .07), esp=0)
    # parede central: logo da empresa e relogio
    B.caixa("logo_fundo", (3.6, .06, 1.0), M((30, 80, 140), "logo_azul"), loc=(0, 5.96, 2.45), esp=.01)
    B.texto("logo_t", "GRUPO NOVA", .32, M((245, 245, 245), "logo_letra"), loc=(.25, 5.9, 2.45))
    B.cilindro("logo_c", .3, .05, M((250, 180, 40), "logo_amarelo"), loc=(-1.25, 5.9, 2.45), esp=.008, seg=24, rot=(90, 0, 0))
    L2.relogio("relogio", (0, 5.95, 1.4), 0, .32, aro=M((40, 42, 48), "aro_rel"))
    # fileira de estacoes no fundo (de costas para a camera) com divisorias
    tels = [(90, 150, 230), (110, 200, 160), (90, 150, 230), (230, 170, 90), (90, 150, 230), (160, 120, 220)]
    cads = [(40, 45, 58), (150, 40, 45), (40, 45, 58), (40, 80, 140), (40, 45, 58), (40, 45, 58)]
    for k, x in enumerate((-6.2, -4.3, -2.2, 2.2, 4.3, 6.2)):
        estacao(f"est{k}", (x, 5.0, 0), 0, cads[k], tels[k], grafico=(k % 2 == 0))
    for k, x in enumerate((-5.25, -3.25, 3.25, 5.25)): divisoria(f"div{k}", (x, 5.0, 0), 90, 1.0, 1.25, (70, 130, 140))
    # 2a fileira (meio do quadro, fora do corredor central e dos pontos de calibracao)
    for k, x in enumerate((-4.7, -2.75, 2.75, 4.7)):
        estacao(f"est2_{k}", (x, 3.3, 0), 0, cads[(k + 2) % 6], tels[(k + 3) % 6], grafico=(k % 2 == 1))
    for k, x in enumerate((-3.72, 3.72)): divisoria(f"div2_{k}", (x, 3.3, 0), 90, 1.0, 1.25, (180, 120, 60))
    # ilha lateral esquerda (perpendicular) e mesa de reuniao
    for k, y in enumerate((-.6, 1.2)):
        estacao(f"ilE{k}", (-6.9, y, 0), 90, (40, 45, 58), tels[(k + 1) % 6], cadeira=True)
    arquivo("arqE0", (-7.6, 3.0, 0), 90); arquivo("arqE1", (-7.6, 3.55, 0), 90, 3)
    bebedouro("beb", (-7.65, -2.6, 0), 90)
    quadro_branco("qb", (-7.93, -.2, 1.65), -90 + 180, 2.4, 1.2)
    # lado direito: impressora, estante, TV com grafico, cafe
    impressora("imp", (7.5, -1.0, 0), -90)
    B.estante("estD", (7.7, 3.3, 0), -90, 1.6, .4, 2.0, n=4)
    tv = B.raiz("tv", (7.94, 1.0, 1.9), -90)
    B.caixa("tv_m", (1.6, .06, .95), M((25, 25, 30), "tv"), tv, (0, 0, 0), .01)
    TV = B.emissivo((30, 50, 90), 1.2, "tv_tela", noite=((30, 50, 90), 2.0))
    B.caixa("tv_t", (1.5, .02, .85), TV, tv, (0, -.04, 0), 0)
    for k, (h, c) in enumerate(((.25, (90, 200, 255)), (.4, (90, 230, 140)), (.32, (255, 200, 80)), (.6, (255, 110, 90)))):
        B.caixa(f"tv_b{k}", (.18, .01, h), B.emissivo(c, 1.6, f"tvb{c}", noite=(c, 2.6)), tv, (-.45 + k * .3, -.06, -.35 + h / 2), 0)
    B.caixa("cafe_bal", (1.4, .6, .9), M((120, 85, 60), "balcao_cafe"), loc=(7.6, -3.4, .45), esp=.01)
    B.caixa("cafe_maq", (.35, .35, .45), M((40, 40, 45), "cafeteira"), loc=(7.6, -3.1, 1.13), esp=.008)
    for k in range(3): L2.caneca(f"cafe_c{k}", (7.55, -3.6 - k * .18, .9))
    # plantas e lixeiras
    for k, (x, y) in enumerate(((-7.4, 5.4), (7.4, 5.4), (-1.0, 5.4), (1.0, 5.4))): planta_alta(f"pl{k}", (x, y, 0), 1.3 if k < 2 else .9)
    # luminarias de teto (paineis)
    PL = B.emissivo((245, 248, 255), 2.0, "painel_teto", noite=((255, 242, 220), 4.0))
    for i, x in enumerate((-4.5, 0, 4.5)):
        for j, y in enumerate((-1.5, 2.5)):
            B.caixa(f"painel{i}{j}", (1.2, 1.2, .04), PL, loc=(x, y, 3.56), esp=.006)
            B.luz_ponto(f"painel{i}{j}_luz", (x, y, 3.2), 50, 320, (1, .95, .88), .6)
    # 1o plano
    x, y = fp("frente", 1.5, .7); planta_alta("fp_pl", (x, y, 0), 1.2)
    x, y = fp("frente", 1.5, -.65); cadeira_esc("fp_cad", (x, y, 0), 140, (150, 40, 45))
    x, y = fp("direita", 1.5, .55)
    B.caixa("fp_caixa", (.6, .45, .4), M((185, 145, 95), "papelao"), loc=(x, y, .2), esp=.01)
    B.caixa("fp_fita", (.6, .08, .41), M((200, 175, 120), "fita_crepe"), loc=(x, y, .2), esp=0)
    x, y = fp("esquerda", 1.5, -.55); planta_alta("fp_plE", (x, y, 0), 1.0)
    B.luz_geral(sol=2.8, sol_rot=(55, -8, 160), fill=240, mundo=(150, 160, 175), mundo_f=.7)


# ================= FAZENDA =================
def celeiro(nome, loc, l=7.0, p=7.0, h=4.2, cor=(175, 42, 36)):
    pal = B.P(); r = B.raiz(nome, loc)
    V = M(cor, "celeiro", tex=B.tex_listras(cor, tuple(v * .82 for v in cor), 14)); BR = pal["branco"]
    B.caixa(nome + "_c", (l, p, h), V, r, (0, p / 2, h / 2), .016)
    hr = 2.6
    prisma(nome + "_emp", [(-l / 2, 0, h), (l / 2, 0, h), (0, 0, h + hr), (-l / 2, p, h), (l / 2, p, h), (0, p, h + hr)],
           ((0, 1, 2), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)), V, r)
    TL = M((80, 75, 75), "telhado_celeiro", tex=B.tex_tijolo((85, 80, 80), (70, 66, 66), (50, 48, 48), 2, 2, .35, .02, "yz"))
    ang = degrees(atan2(hr, l / 2)); lg = sqrt((l / 2) ** 2 + hr ** 2) + .55
    for s in (-1, 1): B.caixa(f"{nome}_tel{s}", (lg, p + .6, .14), TL, r, (s * (l / 4 + .12), p / 2, h + hr / 2 + .1), .012, rot=(0, s * ang, 0))
    for s in (-1, 1): B.caixa(f"{nome}_frisoE{s}", (lg - .4, .1, .12), BR, r, (s * l / 4, -.07, h + hr / 2 - .02), .006, rot=(0, s * ang, 0))
    for s in (-1, 1):
        B.caixa(f"{nome}_pt{s}", (1.4, .08, 2.8), V, r, (s * .72, -.04, 1.4), .01)
        for t in (-1, 1): B.caixa(f"{nome}_ptx{s}{t}", (3.1, .05, .12), BR, r, (s * .72, -.1, 1.4), 0, rot=(0, t * 63.4, 0))
        B.caixa(f"{nome}_ptm{s}", (.12, .06, 2.8), BR, r, (s * 1.4, -.1, 1.4), 0)
    B.caixa(nome + "_ptt", (2.9, .06, .12), BR, r, (0, -.1, 2.82), 0)
    B.caixa(nome + "_sot", (1.1, .08, 1.0), M((60, 40, 30), "sotao"), r, (0, -.04, h + .8), .01)
    B.caixa(nome + "_sotm", (1.3, .06, .1), BR, r, (0, -.1, h + 1.32), 0)
    for s in (-1, 1): B.caixa(f"{nome}_sotl{s}", (.1, .06, 1.1), BR, r, (s * .6, -.1, h + .8), 0)
    B.tubo(nome + "_roldana", [(0, -.1, h + 1.9), (0, -.8, h + 1.9)], .05, pal["madeira_esc"], r)
    B.tubo(nome + "_corda", [(0, -.75, h + 1.9), (0, -.75, h + .2)], .012, pal["corda"], r)
    for s in (-1, 1): B.caixa(f"{nome}_jan{s}", (.8, .08, .8), M((60, 40, 30), "sotao"), r, (s * 2.6, -.04, 2.6), .008)
    B.luminaria(nome + "_lamp", "lampiao", (2.0, -.25, 3.2), dia=0, noite=380, pai=r)
    return r


def silo(nome, loc, r_=1.5, h=9.0):
    r = B.raiz(nome, loc); C = M((185, 188, 195), "silo", brilho=1.25)
    B.cilindro(nome + "_c", r_, h, C, r, (0, 0, h / 2), .016, 28)
    for k in range(6): B.anel(f"{nome}_a{k}", r_ + .02, .03, M((140, 142, 150), "silo_anel"), r, (0, 0, .8 + k * h / 6))
    B.esfera(nome + "_d", r_ + .05, M((150, 70, 55), "silo_domo"), r, (0, 0, h), (1, 1, .55), .014, 24)
    for s in (-1, 1): B.tubo(f"{nome}_esc{s}", [(s * .2, -r_ - .1, .2), (s * .2, -r_ - .1, h)], .02, B.P()["ferro"], r)
    return r


def casa(nome, loc, rz=0, cor=(240, 236, 225)):
    pal = B.P(); r = B.raiz(nome, loc, rz); W = M(cor, f"casa{cor}", tex=B.tex_listras(cor, tuple(v * .9 for v in cor), 18))
    l, p, h = 6.0, 5.0, 3.2
    B.caixa(nome + "_c", (l, p, h), W, r, (0, p / 2, h / 2), .014)
    TL = M((70, 95, 120), "telha_casa", tex=B.tex_tijolo((70, 95, 120), (60, 82, 105), (40, 55, 70), 3, .5, .25, .03))
    prisma(nome + "_tel", [(-l / 2 - .3, -.3, h), (l / 2 + .3, -.3, h), (l / 2 + .3, p / 2, h + 1.8), (-l / 2 - .3, p / 2, h + 1.8),
                           (-l / 2 - .3, p + .3, h), (l / 2 + .3, p + .3, h)], ((0, 1, 2, 3), (3, 2, 5, 4), (0, 3, 4), (1, 2, 5), (0, 1, 5, 4)), TL, r)
    B.caixa(nome + "_cham", (.5, .5, 1.6), M((150, 80, 60), "chamine_c"), r, (1.8, 2.8, h + 1.2), .01)
    B.porta(nome + "_pt", (0, -.02, 0), 0, 1.0, 2.2, cor=(120, 60, 40)).parent = r
    JD = cache("_jcd", lambda: M((80, 110, 140), "jan_casa")); JN = cache("_jcn", lambda: B.emissivo((255, 205, 120), 3.0, "jan_casa_on", hora=False))
    for s in (-1, 1):
        B.por_hora(B.caixa(f"{nome}_j{s}", (1.0, .06, 1.1), JD, r, (s * 1.9, -.03, 1.6), 0), JD, JN)
        B.caixa(f"{nome}_jm{s}", (1.2, .1, 1.3), pal["branco"], r, (s * 1.9, -.0, 1.6), .006)
        for t in (-1, 1): B.caixa(f"{nome}_jx{s}{t}", (.3, .06, 1.15), M((60, 100, 70), "venezianas"), r, (s * 1.9 + t * .68, -.06, 1.6), .006)
    B.caixa(nome + "_var", (l, 1.6, .1), pal["madeira_cl"], r, (0, -.8, .15), .01)
    B.caixa(nome + "_vart", (l + .2, 1.8, .1), TL, r, (0, -.85, 2.6), .01, rot=(-8, 0, 0))
    for k in range(4): B.caixa(f"{nome}_varp{k}", (.12, .12, 2.5), pal["branco"], r, (-l / 2 + .2 + k * (l - .4) / 3, -1.55, 1.3), .006)
    B.luminaria(nome + "_lamp", "lampiao", (1.0, -1.2, 1.75), dia=0, noite=320, pai=r)
    return r


def cerca(nome, a, b, h=1.15, passo=2.0):
    pal = B.P(); dx, dy = b[0] - a[0], b[1] - a[1]; L = sqrt(dx * dx + dy * dy); n = max(1, int(L / passo))
    M_ = cache("_cerca", lambda: M((150, 110, 70), "cerca"))
    for k in range(n + 1):
        t = k / n; B.caixa(f"{nome}_p{k}", (.12, .12, h), M_, loc=(a[0] + dx * t, a[1] + dy * t, h / 2), esp=.008)
    rz = degrees(atan2(dy, dx))
    for z in (h * .45, h * .85): B.caixa(f"{nome}_r{z:.2f}", (L, .05, .12), M_, loc=((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z), esp=.006, rot=(0, 0, rz))


def trator(nome, loc, rz=0, cor=(190, 40, 35)):
    pal = B.P(); r = B.raiz(nome, loc, rz); C = M(cor, f"trator{cor}", brilho=1.3); PN = cache("_pneu", lambda: M((28, 28, 32), "pneu"))
    B.caixa(nome + "_mot", (1.9, .8, .75), C, r, (.65, 0, 1.0), .014)
    B.caixa(nome + "_gr", (.06, .7, .65), pal["ferro"], r, (1.62, 0, 1.0), .006)
    for k in range(5): B.caixa(f"{nome}_grl{k}", (.07, .66, .03), M((40, 40, 44), "grade"), r, (1.64, 0, .75 + k * .12), 0)
    B.cilindro(nome + "_esc", .06, 1.0, pal["ferro"], r, (1.0, .25, 1.85), .006, 10)
    B.caixa(nome + "_cab", (.9, .9, .5), C, r, (-.45, 0, 1.05), .012)
    for s in (-1, 1):
        B.cilindro(f"{nome}_rt{s}", .78, .38, PN, r, (-.7, s * .78, .78), .012, 24, rot=(90, 0, 0))
        B.cilindro(f"{nome}_rtc{s}", .4, .4, M((235, 190, 40), "aro_trator"), r, (-.7, s * .78, .78), .008, 20, rot=(90, 0, 0))
        B.cilindro(f"{nome}_rf{s}", .38, .22, PN, r, (1.25, s * .55, .38), .01, 18, rot=(90, 0, 0))
        B.cilindro(f"{nome}_rfc{s}", .2, .24, M((235, 190, 40), "aro_trator"), r, (1.25, s * .55, .38), .006, 14, rot=(90, 0, 0))
        B.caixa(f"{nome}_para{s}", (1.2, .45, .08), C, r, (-.7, s * .78, 1.62), .008)
    B.caixa(nome + "_banco", (.45, .45, .1), M((40, 40, 44), "banco_trator"), r, (-.75, 0, 1.55), .008)
    B.caixa(nome + "_enc", (.08, .45, .4), M((40, 40, 44), "banco_trator"), r, (-1.0, 0, 1.75), .008)
    B.tubo(nome + "_dir", [(-.1, 0, 1.3), (-.35, 0, 1.75)], .025, pal["ferro"], r)
    B.anel(nome + "_vol", .18, .02, pal["ferro"], r, (-.38, 0, 1.78), rot=(0, -60, 0))
    return r


def feno_mat():
    return cache("_feno", lambda: M((220, 190, 95), "feno3", tex=B.tex_listras((220, 190, 95), (195, 165, 80), 10)))


def fardo_redondo(nome, loc, rz=0):
    r = B.raiz(nome, loc, rz)
    B.cilindro(nome + "_c", .7, 1.2, feno_mat(), r, (0, 0, .7), .014, 24, rot=(90, 0, 0))
    B.cilindro(nome + "_f", .5, 1.22, M((200, 165, 80), "feno_face"), r, (0, 0, .7), 0, 20, rot=(90, 0, 0))
    return r


def fardo(nome, loc, rz=0):
    r = B.raiz(nome, loc, rz)
    B.caixa(nome + "_c", (1.0, .5, .42), feno_mat(), r, (0, 0, .21), .012)
    for s in (-1, 1): B.caixa(f"{nome}_cd{s}", (.03, .52, .44), M((150, 100, 60), "barbante"), r, (s * .25, 0, .21), 0)
    return r


def catavento(nome, loc, h=7.0):
    pal = B.P(); r = B.raiz(nome, loc); F = M((130, 132, 140), "catavento", brilho=1.25)
    for sx in (-1, 1):
        for sy in (-1, 1): B.tubo(f"{nome}_p{sx}{sy}", [(sx * 1.0, sy * 1.0, 0), (sx * .15, sy * .15, h)], .04, F, r)
    for k in range(4):
        z = h * (k + 1) / 5; d = 1.0 - .85 * z / h
        B.tubo(f"{nome}_an{k}", [(-d, -d, z), (d, -d, z), (d, d, z), (-d, d, z), (-d, -d, z)], .02, F, r)
    rot = B.raiz(nome + "_rot", (0, -.3, h + .3), pai=r)
    for k in range(14):
        a = 360 * k / 14; pa_ = B.raiz(f"{nome}_pa{k}", (0, 0, 0), pai=rot); pa_.rotation_euler = (0, radians(a), 0)
        B.caixa(f"{nome}_pl{k}", (.22, .02, 1.0), F, pa_, (0, 0, .75), .004, rot=(0, 0, 25))
    B.anel(nome + "_ar", 1.15, .03, F, rot, (0, 0, 0), rot=(90, 0, 0))
    B.cilindro(nome + "_cubo", .14, .3, pal["ferro"], rot, (0, .1, 0), .006, 12, rot=(90, 0, 0))
    B.caixa(nome + "_cauda", (.04, 1.6, .6), F, r, (0, .9, h + .3), .006)
    return r


def poco(nome, loc):
    pal = B.P(); r = B.raiz(nome, loc)
    PD = M((150, 145, 135), "pedra_poco", tex=B.tex_tijolo((150, 145, 135), (130, 125, 118), (90, 86, 80), 3, .5, .3, .04, "xz"))
    B.cilindro(nome + "_c", .8, .85, PD, r, (0, 0, .425), .014, 20)
    B.cilindro(nome + "_ag", .66, .02, M((20, 30, 45), "agua_escura"), r, (0, 0, .86), 0, 20)
    for s in (-1, 1): B.caixa(f"{nome}_p{s}", (.12, .12, 1.8), pal["madeira"], r, (s * .75, 0, 1.3), .008)
    prisma(nome + "_tel", [(-1.0, -.7, 2.15), (1.0, -.7, 2.15), (1.0, .7, 2.15), (-1.0, .7, 2.15), (-1.0, 0, 2.7), (1.0, 0, 2.7)],
           ((0, 1, 5, 4), (3, 2, 5, 4), (0, 3, 4), (1, 2, 5)), M((150, 65, 45), "telha"), r)
    B.cilindro(nome + "_eixo", .07, 1.5, pal["madeira_esc"], r, (0, 0, 1.75), .006, 12, rot=(0, 90, 0))
    B.tubo(nome + "_corda", [(0, 0, 1.72), (0, 0, 1.2)], .012, pal["corda"], r)
    B.torno(nome + "_balde", [(0, 0), (.12, 0), (.15, .22), (0, .22)], pal["madeira_cl"], r, (0, 0, .98), .006, 14)
    return r


def galinha(nome, loc, rz=0):
    r = B.raiz(nome, loc, rz); BR = M((245, 240, 230), "galinha")
    B.esfera(nome + "_c", .16, BR, r, (0, 0, .28), (1.3, 1, 1), .008, 14)
    B.esfera(nome + "_rb", .1, BR, r, (-.2, 0, .38), (.8, .6, 1.2), .006, 10)
    B.esfera(nome + "_cb", .08, BR, r, (.17, 0, .45), esp=.006, seg=12)
    B.esfera(nome + "_cr", .04, M((220, 30, 30), "crista"), r, (.18, 0, .54), (1.2, .5, 1), 0, 8)
    B.cilindro(nome + "_bi", .03, .07, M((240, 180, 40), "bico"), r, (.27, 0, .45), 0, 8, r2=0, rot=(0, 90, 0))
    for s in (-1, 1): B.tubo(f"{nome}_pn{s}", [(0, s * .05, .16), (0, s * .05, 0)], .012, M((240, 180, 40), "bico"), r)
    return r


def abobora(nome, loc, r_=.25):
    r = B.raiz(nome, loc)
    B.esfera(nome + "_c", r_, M((235, 120, 30), "abobora", tex=B.tex_listras((235, 120, 30), (210, 95, 20), 24)), r, (0, 0, r_ * .75), (1, 1, .75), .01, 18)
    B.cilindro(nome + "_t", .03, .1, M((90, 110, 50), "cabo_ab"), r, (0, 0, r_ * 1.5), .004, 6)
    return r


def espantalho(nome, loc, rz=0):
    pal = B.P(); r = B.raiz(nome, loc, rz)
    B.caixa(nome + "_p", (.1, .1, 2.3), pal["madeira"], r, (0, 0, 1.15), .008)
    B.caixa(nome + "_b", (1.6, .08, .08), pal["madeira"], r, (0, 0, 1.6), .006)
    B.caixa(nome + "_cam", (.6, .3, .7), M((180, 60, 50), "camisa_xadrez", tex=B.tex_xadrez((180, 60, 50), (120, 40, 35), 8)), r, (0, 0, 1.4), .01)
    for s in (-1, 1): B.caixa(f"{nome}_mg{s}", (.55, .2, .2), M((180, 60, 50), "camisa_xadrez", tex=B.tex_xadrez((180, 60, 50), (120, 40, 35), 8)), r, (s * .55, 0, 1.6), .008)
    B.esfera(nome + "_cab", .2, M((215, 195, 155), "saco"), r, (0, 0, 2.0), esp=.008, seg=14)
    B.cilindro(nome + "_ab", .38, .03, M((200, 170, 90), "palha"), r, (0, 0, 2.15), .006, 18)
    B.cilindro(nome + "_ct", .17, .22, M((200, 170, 90), "palha"), r, (0, 0, 2.27), .006, 16, r2=.12)
    return r


def milharal(x0, x1, y0, y1, dx=.8, dy=.9):
    F = M((80, 150, 60), "milho", sombra=(.55, .6, .65)); AM = M((235, 200, 70), "espiga")
    y = y0; k = 0
    while y <= y1:
        x = x0
        while x <= x1:
            h = random.uniform(1.4, 1.9)
            B.capsula(f"milho{k}", .1, h, F, None, (x + random.uniform(-.1, .1), y, h / 2 + .1), (1, 1, 1), .008)
            B.esfera(f"pend{k}", .06, AM, None, (x, y, h + .3), (1, 1, 2), .004, 8); x += dx; k += 1
        y += dy


ANG_FAZ = L1.ANG_RUA
CAL_FAZ = L1.CAL_RUA


def fazenda():
    pal = B.P()
    B.ceu(dia=((250, 225, 180), (100, 165, 230))); B.sol_lua((12, 38, 18), 2.4)
    B.chao("grama", -40, 40, -8, 40)
    B.caixa("trilha", (3.0, 26, .02), M((150, 115, 75), "trilha", tex=B.tex_ruido((150, 115, 75), .2, 1.5)), loc=(0, 5, .005), esp=0)
    B.caixa("terreiro", (12, 6, .02), M((150, 115, 75), "trilha", tex=B.tex_ruido((150, 115, 75), .2, 1.5)), loc=(-3, 15, .006), esp=0)
    B.montanhas(34, 8, (5, 11), (110, 150, 120))
    celeiro("celeiro", (-5.5, 15.0, 0)); silo("silo", (-11, 17.5, 0))
    casa("casa", (7.8, 16.5, 0))
    for s in (-1, 1): cerca(f"cercaL{s}", (s * 2.2, 3.6), (s * 2.2, 12.5))
    cerca("cercaD", (2.2, 4.4), (12.5, 4.4)); cerca("cercaE", (-2.2, 4.4), (-14.5, 4.4))
    trator("trator", (6.2, 8.2, 0), 200)
    for k, (x, y, rz) in enumerate(((-4.6, 6.6, 0), (-6.4, 7.9, 30), (-5.0, 9.6, -20))): fardo_redondo(f"fr{k}", (x, y, 0), rz)
    for k, (x, y, z) in enumerate(((-2.9, 13.2, 0), (-2.9, 13.75, 0), (-2.9, 13.45, .42))): fardo(f"fq{k}", (x, y, z), 90)
    L1.carroca("carroca", (3.8, 12.8, 0), -15)
    poco("poco", (10.0, 11.0, 0)); catavento("catavento", (12.5, 23.0, 0))
    for k, (x, y, h, rr) in enumerate(((-13, 9, 3.6, 1.8), (-8.5, 24, 4.0, 2.0), (10.5, 6.0, 3.2, 1.5), (14.5, 14.5, 3.8, 1.9), (-1.5, 28, 3.6, 1.8), (4.5, 26, 3.4, 1.7), (17, 30, 4.2, 2.1))):
        arvore(f"arv{k}", (x, y, 0), h, rr, [(70, 140, 60), (85, 150, 55), (60, 125, 65)][k % 3])
    milharal(-15.5, -9.0, .6, 3.6); espantalho("espantalho", (-11.5, 2.2, 0), 15)
    for k, (x, y, rz) in enumerate(((-2.8, 11.4, 30), (-3.5, 10.9, 160), (-2.1, 10.5, -60), (-3.3, 12.1, 90))): galinha(f"gal{k}", (x, y, 0), rz)
    for k, (x, y, rr) in enumerate(((2.9, 5.4, .28), (3.4, 5.8, .22), (2.7, 6.1, .2), (3.6, 5.2, .18))): abobora(f"ab{k}", (x, y, 0), rr)
    L1.poste("poste", (-2.6, 12.0, 0))
    # 1o plano
    x, y = fp("frente", 1.5, .65, ANG_FAZ); fardo("fp_fardo", (x + .1, y, 0), 70)
    x, y = fp("frente", 1.5, -.6, ANG_FAZ); L2.latao_leite("fp_latao", (x, y, 0))
    x, y = fp("direita", 1.5, .55, ANG_FAZ); abobora("fp_ab", (x, y, 0), .3); abobora("fp_ab2", (x + .4, y + .3, 0), .22)
    x, y = fp("esquerda", 1.5, -.55, ANG_FAZ); B.caixote("fp_cx", (x, y, 0), 15, .5)
    for k in range(5): B.esfera(f"fp_maca{k}", .07, M((200, 40, 40), "maca"), loc=(x - .12 + (k % 3) * .12, y - .05 + (k // 3) * .12, .52), esp=.005, seg=10)
    B.luz_geral(sol=3.4, sol_rot=(50, -6, 30), fill=220, mundo=(130, 150, 170), mundo_f=.7)


# ================= FAROESTE =================
def oeste_predio(nome, loc, rz=0, l=4.6, p=5.5, a=4.0, ff=6.0, cor=(170, 120, 80), placa="SALOON", cor_placa=(60, 40, 25), saloon=False):
    pal = B.P(); r = B.raiz(nome, loc, rz)
    T = M(cor, f"oeste{cor}", tex=B.tex_tijolo(cor, tuple(v * .86 for v in cor), tuple(v * .55 for v in cor), 1, 3, .22, .012, "yz"))
    B.caixa(nome + "_c", (l, p, a), T, r, (0, p / 2, a / 2), .014)
    B.caixa(nome + "_ff", (l, .15, ff), T, r, (0, -.02, ff / 2), .014)
    B.caixa(nome + "_fft", (l + .2, .3, .16), pal["madeira_esc"], r, (0, -.05, ff), .01)
    B.caixa(nome + "_ffc", (l * .4, .2, .5), T, r, (0, -.02, ff + .25), .01)
    B.caixa(nome + "_pl", (l * .86, .08, .75), M(cor_placa, f"placa_oeste{cor_placa}"), r, (0, -.14, a + 1.05), .01)
    B.texto(nome + "_plt", placa, min(.42, l * .76 / (len(placa) * .66)), M((240, 220, 170), "letra_oeste"), r, (0, -.2, a + 1.05))
    JD = cache("_ojd", lambda: M((50, 45, 45), "vidro_oeste")); JN = cache("_ojn", lambda: B.emissivo((255, 190, 100), 2.6, "vidro_oeste_on", hora=False))
    for s in (-1, 1):
        B.por_hora(B.caixa(f"{nome}_v{s}", (1.0, .06, 1.2), JD, r, (s * 1.45, -.12, 1.45), 0), JD, JN)
        B.caixa(f"{nome}_vm{s}", (1.15, .1, 1.35), pal["madeira_esc"], r, (s * 1.45, -.1, 1.45), .006)
        B.por_hora(B.caixa(f"{nome}_vs{s}", (.7, .06, .9), JD, r, (s * 1.2, -.12, a - .3), 0), JD, JN)
    B.por_hora(B.caixa(nome + "_vao", (1.1, .05, 2.2), JD, r, (0, -.12, 1.1), 0), JD, JN)
    if saloon:
        for s in (-1, 1):
            B.caixa(f"{nome}_vai{s}", (.52, .05, .8), pal["madeira_cl"], r, (s * .28, -.2, 1.2), .008)
            for k in range(3): B.caixa(f"{nome}_vr{s}{k}", (.05, .06, .6), pal["madeira_esc"], r, (s * (.1 + k * .14), -.23, 1.2), 0)
    else:
        B.porta(nome + "_pt", (0, -.15, 0), 0, 1.1, 2.2, cor=tuple(v * .6 for v in cor)).parent = r
    # varanda
    B.caixa(nome + "_var", (l, 2.2, .08), pal["madeira"], r, (0, -1.15, 3.05), .01, rot=(-6, 0, 0))
    for s in (-1, 1): B.caixa(f"{nome}_vp{s}", (.14, .14, 3.0), pal["madeira_esc"], r, (s * (l / 2 - .15), -2.1, 1.65), .008)
    B.luminaria(nome + "_lamp", "lampiao", (l * .28, -1.2, 2.2), dia=0, noite=340, pai=r)
    B.tubo(nome + "_lc", [(l * .28, -1.2, 2.95), (l * .28, -1.2, 3.1)], .01, pal["ferro"], r)
    return r


def cavalo(nome, loc, rz=0, cor=(125, 72, 40), crina=(40, 28, 20), sela=(110, 60, 30)):
    r = B.raiz(nome, loc, rz); C = M(cor, f"cavalo{cor}"); CR = M(crina, f"crina{crina}")
    B.esfera(nome + "_c", .5, C, r, (0, 0, 1.38), (1.55, .76, .8), .014, 20)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.cilindro(f"{nome}_p{sx}{sy}", .075, 1.0, C, r, (sx * .55, sy * .2, .55), .01, 10, r2=.06)
            B.cilindro(f"{nome}_cs{sx}{sy}", .08, .1, CR, r, (sx * .55, sy * .2, .05), .006, 10)
    pe = B.capsula(nome + "_pes", .2, .55, C, r, (.78, 0, 1.85), (1, .85, 1), .012); pe.rotation_euler = (0, radians(38), 0)
    cb = B.capsula(nome + "_cab", .15, .42, C, r, (1.12, 0, 2.08), (1, .85, 1), .012); cb.rotation_euler = (0, radians(115), 0)
    for s in (-1, 1):
        B.cilindro(f"{nome}_or{s}", .05, .16, C, r, (.98, s * .08, 2.36), .006, 8, r2=0)
        B.esfera(f"{nome}_ol{s}", .03, B.TINTA, r, (1.12, s * .12, 2.16), esp=0, seg=8)
    B.tubo(nome + "_cri", [(.55, 0, 1.8), (.75, 0, 2.1), (.95, 0, 2.3)], .06, CR, r)
    B.tubo(nome + "_rab", [(-.76, 0, 1.55), (-.92, 0, 1.25), (-.95, 0, .85)], .07, CR, r)
    B.caixa(nome + "_man", (.6, .85, .05), M((150, 40, 40), "manta"), r, (-.05, 0, 1.74), .006)
    B.caixa(nome + "_sela", (.45, .7, .12), M(sela, f"sela{sela}"), r, (-.05, 0, 1.8), .008)
    B.cilindro(nome + "_ar", .04, .14, M(sela, f"sela{sela}"), r, (.15, 0, 1.9), .004, 8)
    return r


def cacto(nome, loc, h=3.0, esc=1.0):
    r = B.raiz(nome, loc, 0, None, esc); V = M((70, 140, 70), "cacto", tex=B.tex_listras((70, 140, 70), (55, 115, 58), 16))
    B.capsula(nome + "_c", .25, h, V, r, (0, 0, h / 2), (1, 1, 1), .012)
    for s, z, hh in ((-1, h * .45, h * .35), (1, h * .6, h * .28)):
        B.capsula(f"{nome}_bh{s}", .15, .35, V, r, (s * .35, 0, z), (1, 1, 1), .01).rotation_euler = (0, radians(90), 0)
        B.capsula(f"{nome}_bv{s}", .16, hh, V, r, (s * .58, 0, z + hh / 2), (1, 1, 1), .01)
    return r


def cocho(nome, loc, rz=0):
    pal = B.P(); r = B.raiz(nome, loc, rz)
    B.caixa(nome + "_c", (1.6, .6, .5), pal["madeira"], r, (0, 0, .25), .01)
    B.caixa(nome + "_ag", (1.45, .45, .02), M((70, 140, 180), "agua_cocho", brilho=1.3), r, (0, 0, .45), 0)
    return r


def cartaz(nome, loc, rz=0, pai=None, valor="$500"):
    r = B.raiz(nome, loc, rz, pai); PP = M((235, 215, 165), "papel_velho"); T = M((50, 35, 25), "tinta_cartaz")
    B.caixa(nome + "_p", (.55, .02, .75), PP, r, (0, 0, 0), .004)
    B.texto(nome + "_t", "PROCURADO", .07, T, r, (0, -.015, .28))
    B.esfera(nome + "_r", .12, M((200, 170, 130), "rosto_cartaz"), r, (0, -.012, .04), (1, .1, 1.2), 0, 12)
    B.texto(nome + "_v", valor, .09, T, r, (0, -.015, -.25))
    return r


def caixa_dagua_oeste(nome, loc):
    pal = B.P(); r = B.raiz(nome, loc)
    for sx in (-1, 1):
        for sy in (-1, 1): B.tubo(f"{nome}_p{sx}{sy}", [(sx * 1.2, sy * 1.2, 0), (sx * .9, sy * .9, 5)], .08, pal["madeira_esc"], r)
    B.cilindro(nome + "_t", 1.5, 2.4, pal["madeira"], r, (0, 0, 6.2), .016, 24)
    for k in range(3): B.anel(f"{nome}_a{k}", 1.52, .03, pal["ferro"], r, (0, 0, 5.3 + k * .9))
    B.cilindro(nome + "_tp", 1.65, .9, pal["madeira_esc"], r, (0, 0, 7.85), .014, 24, r2=.1)
    return r


def bola_mato(nome, loc, r_=.45):
    r = B.raiz(nome, loc); F = M((160, 130, 80), "mato_seco")
    for k in range(14):
        a, b = random.uniform(0, 2 * pi), random.uniform(-1.2, 1.2)
        p = [(cos(a + t) * cos(b) * r_, sin(a + t) * cos(b) * r_, r_ + sin(b + t * .5) * r_) for t in (0, .7, 1.4, 2.1)]
        B.tubo(f"{nome}_{k}", p, .015, F, r)
    return r


ANG_OES = L1.ANG_RUA
CAL_OES = L1.CAL_RUA


def faroeste():
    pal = B.P()
    B.ceu(dia=((255, 210, 150), (90, 155, 220)), noite=((50, 50, 100), (8, 10, 34))); B.sol_lua((-12, 38, 16), 2.6)
    B.chao("areia", -40, 40, -8, 40, (220, 180, 120))
    for k, (x, y, rr, h) in enumerate(((-22, 34, 6, 9), (-8, 37, 4.5, 6), (6, 35, 7, 11), (20, 36, 5, 8), (30, 33, 6, 6))):
        B.cilindro(f"mesa_rocha{k}", rr, h, M((200, 105, 70), "rocha_vermelha", sombra=(.6, .55, .65), tex=B.tex_ruido((200, 105, 70), .15, .6)),
                   loc=(x, y, h / 2 - .2), esp=.03, seg=9, r2=rr * .85)
    TB = M((140, 100, 65), "tabuas_calcada", tex=B.tex_tijolo((140, 100, 65), (120, 85, 55), (70, 50, 35), 1, 2.4, .25, .012))
    for s in (-1, 1): B.caixa(f"calcada{s}", (2.1, 32, .3), TB, loc=(s * 6.2, 10.5, .15), esp=.01)
    dirs = [("SALOON", (140, 60, 40), (70, 30, 25), True), ("BANCO", (190, 170, 130), (40, 60, 40), False), ("HOTEL", (160, 110, 75), (60, 40, 30), False),
            ("BARBEIRO", (200, 190, 170), (120, 40, 40), False), ("ARMAZÉM", (175, 125, 80), (60, 40, 25), False)]
    esqs = [("XERIFE", (165, 120, 85), (40, 40, 60), False), ("CORREIO", (190, 160, 120), (40, 60, 90), False), ("FERREIRO", (130, 95, 70), (50, 30, 20), False),
            ("ESTÁBULO", (170, 80, 55), (60, 35, 25), False), ("DILIGÊNCIAS", (185, 150, 105), (70, 40, 30), False)]
    for i, (pl, cor, cp, sal) in enumerate(dirs):
        oeste_predio(f"od{i}", (7.25, -2.0 + i * 5.2, .3), -90, 4.6, 5.5, 3.8 + (i % 2) * .4, 5.6 + (i % 3) * .6, cor, pl, cp, sal)
    for i, (pl, cor, cp, sal) in enumerate(esqs):
        b = oeste_predio(f"oe{i}", (-7.25, -2.0 + i * 5.2, .3), 90, 4.6, 5.5, 3.8 + ((i + 1) % 2) * .4, 5.6 + ((i + 1) % 3) * .6, cor, pl, cp, sal)
        if i == 0:
            cartaz("cart0", (-2.15, -2.2, 1.6), 0, b); cartaz("cart1", (2.15, -2.2, 1.6), 0, b, "$1000")
            B.cilindro("estrela_xer", .3, .05, M((240, 190, 50), "ouro_xer", brilho=1.35), b, (0, -.2, 5.9), .008, 5, rot=(90, 0, 0))
    caixa_dagua_oeste("caixa_dagua", (-9.5, 27, 0))
    # postes de amarrar, cavalos, cocho
    for s in (-1, 1):
        for k, y in enumerate((5.4, 8.6)): B.caixa(f"amarra{s}{k}", (.12, .12, 1.1), pal["madeira_esc"], loc=(s * 4.9, y, .55), esp=.008)
        B.caixa(f"amarra_t{s}", (.1, 3.4, .1), pal["madeira_esc"], loc=(s * 4.9, 7.0, 1.05), esp=.008)
    cavalo("cav0", (3.75, 6.2, 0), 0); cavalo("cav1", (3.75, 7.9, 0), 0, (240, 235, 225), (180, 170, 160), (60, 40, 25))
    cavalo("cav2", (-3.75, 8.2, 0), 180, (70, 45, 30))
    cocho("cocho", (4.6, 10.6, 0), 90)
    L1.carroca("carroca", (-3.4, 13.2, 0), 8)
    for k, (x, y) in enumerate(((5.6, 1.2), (5.75, 1.75), (-5.7, 4.5), (5.6, 13.4))): B.barril(f"bar{k}", (x, y, .3), k * 40, .3, .8)
    B.caixote("cx0", (-5.6, 12.5, .3), 15, .55); B.caixote("cx1", (-5.75, 13.1, .3), 40, .45)
    for k, (x, y, h, e) in enumerate(((-3, 27, 3.2, 1), (4.5, 30, 3.8, 1.1), (-13, 23, 3.0, 1), (13, 22, 3.4, 1), (-1.5, 20, 1.8, .8), (9.5, 26, 2.6, 1))): cacto(f"cacto{k}", (x, y, 0), h, e)
    bola_mato("mato0", (1.7, 9.5, 0)); bola_mato("mato1", (-1.2, 16, 0), .35)
    # 1o plano
    x, y = fp("frente", 1.5, .62, ANG_OES); B.barril("fp_bar", (x, y, 0), 20, .3, .8)
    x, y = fp("frente", 1.5, -.6, ANG_OES); B.caixote("fp_cx", (x, y, 0), 25, .5); B.anel("fp_laco", .2, .025, pal["corda"], loc=(x, y, .53))
    x, y = fp("direita", 1.5, .55, ANG_OES); B.barril("fp_barD", (x, y, 0), 0, .28, .75)
    x, y = fp("esquerda", 1.5, -.55, ANG_OES)
    cv = B.raiz("fp_cavalete", (x, y, 0), 30)
    for s in (-1, 1):
        for t in (-1, 1): B.tubo(f"fp_cvp{s}{t}", [(s * .4, t * .2, 0), (s * .4, 0, .75)], .03, pal["madeira"], cv)
    B.caixa("fp_cvt", (1.0, .12, .1), pal["madeira"], cv, (0, 0, .78), .008)
    B.caixa("fp_sela", (.45, .55, .14), M((110, 60, 30), "sela(110, 60, 30)"), cv, (0, 0, .9), .01)
    B.luz_geral(sol=3.6, sol_rot=(50, -6, -30), fill=220, mundo=(150, 140, 130), mundo_f=.7)


# ================= ORIENTE =================
def telhado_curvo(nome, loc, l, p, h, mat, pai=None, nx=28, ny=14, ponta=.45, esp=.02):
    """telhado de quatro aguas com lados concavos e pontas levantadas (Japao/China)."""
    rx = (l - p) / 2
    def fz(x, y):
        u = max(0, abs(x) - rx) / (p / 2); v = abs(y) / (p / 2); m = min(1, max(u, v))
        return h * (1 - m) ** 1.7 + h * ponta * min(u, v) ** 3
    bm = B.bmesh.new(); vs = []
    for j in range(ny + 1):
        lin_ = []
        for i in range(nx + 1):
            x = -l / 2 + l * i / nx; y = -p / 2 + p * j / ny; lin_.append(bm.verts.new((x, y, fz(x, y))))
        vs.append(lin_)
    for j in range(ny):
        for i in range(nx): bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    ob = B.malha(nome, bm, mat, pai, loc, esp)
    so = ob.modifiers.new("espessura", "SOLIDIFY"); so.thickness = .12; so.offset = -1
    ob.modifiers.move(len(ob.modifiers) - 1, 0)
    # cumeeira com pontas enroladas
    CU = cache("_cumeeira", lambda: M((40, 45, 55), "cumeeira"))
    B.tubo(nome + "_cum", [(-rx - .05, 0, h + .05), (rx + .05, 0, h + .05)], .12, CU, pai).location = loc
    for s in (-1, 1): B.esfera(f"{nome}_pt{s}", .22, CU, pai, (loc[0] + s * (rx + .15), loc[1], loc[2] + h + .25), (.6, .6, 1.2), .01, 10)
    return ob


def mat_telha_or():
    return cache("_telha_or", lambda: M((70, 85, 105), "telha_oriente", tex=B.tex_listras((70, 85, 105), (52, 64, 82), 7)))


def shoji(nome, loc, l, a, pai=None, rz=0):
    r = B.raiz(nome, loc, rz, pai)
    PD = cache("_shoji_d", lambda: M((240, 230, 200), "papel_shoji"))
    PN = cache("_shoji_n", lambda: B.emissivo((255, 205, 135), 2.0, "papel_shoji_on", hora=False))
    B.por_hora(B.caixa(nome + "_p", (l, .04, a), PD, r, (0, 0, a / 2), .006), PD, PN)
    MD = cache("_shoji_m", lambda: M((70, 40, 28), "madeira_shoji"))
    for k in range(4): B.caixa(f"{nome}_v{k}", (.04, .05, a), MD, r, (-l / 2 + l * k / 3, -.02, a / 2), 0)
    for k in range(1, 5): B.caixa(f"{nome}_h{k}", (l, .05, .04), MD, r, (0, -.02, a * k / 5), 0)
    return r


def lanterna_papel(nome, loc, cor=(215, 40, 35), pai=None, luz=False):
    r = B.raiz(nome, loc, 0, pai); P_ = B.TINTA
    L = cache(("lan", cor), lambda: B.emissivo(cor, .9, f"lanterna{cor}", noite=((255, 120, 60), 4.5)))
    B.esfera(nome + "_c", .28, L, r, (0, 0, 0), (1, 1, 1.25), .01, 16)
    for s in (-1, 1): B.cilindro(f"{nome}_tp{s}", .14, .08, P_, r, (0, 0, s * .36), 0, 12)
    B.tubo(nome + "_cd", [(0, 0, .4), (0, 0, .9)], .01, P_, r)
    B.tubo(nome + "_bl", [(0, 0, -.4), (0, 0, -.65)], .025, M((240, 190, 50), "borla"), r)
    if luz: B.luz_ponto(nome + "_luz", (0, -.3, 0), 0, 120, (1, .55, .3), .3, r)
    return r


def toro(nome, loc, h=1.8):
    r = B.raiz(nome, loc); PD = M((165, 162, 155), "pedra_toro", tex=B.tex_ruido((165, 162, 155), .15, 4))
    B.cilindro(nome + "_b", .35, .2, PD, r, (0, 0, .1), .01, 6)
    B.cilindro(nome + "_h", .12, h * .4, PD, r, (0, 0, .2 + h * .2), .01, 8)
    B.cilindro(nome + "_s", .3, .12, PD, r, (0, 0, .26 + h * .4), .01, 6)
    LZ = cache("_toro_l", lambda: B.emissivo((255, 200, 120), .6, "toro_luz", noite=((255, 190, 100), 5)))
    B.caixa(nome + "_lz", (.3, .3, .32), PD, r, (0, 0, .5 + h * .4), .01)
    for s in (-1, 1): B.caixa(f"{nome}_jn{s}", (.16, .32, .18), LZ, r, (s * 0, 0, .5 + h * .4), 0, rot=(0, 0, 45 + s * 45))
    B.cilindro(nome + "_tt", .5, .25, PD, r, (0, 0, .78 + h * .4), .012, 6, r2=.08)
    B.esfera(nome + "_j", .08, PD, r, (0, 0, .96 + h * .4), (1, 1, 1.4), .006, 8)
    B.luz_ponto(nome + "_luz", (0, -.35, .5 + h * .4), 0, 70, (1, .7, .4), .2, r)
    return r


def cerejeira(nome, loc, h=3.0, r_=1.7):
    rr = B.raiz(nome, loc); T = M((90, 60, 50), "tronco_cer")
    B.tubo(nome + "_t", [(0, 0, 0), (.15, 0, h * .5), (-.1, .1, h * .85)], .16, T, rr)
    for k in range(4):
        a = 2 * pi * k / 4 + .4; B.tubo(f"{nome}_g{k}", [(0, 0, h * .6), (cos(a) * r_ * .7, sin(a) * r_ * .6, h * .95)], .06, T, rr)
    R = M((250, 175, 200), "sakura", sombra=(.6, .55, .65), tex=B.tex_ruido((250, 175, 200), .12, 3))
    for k in range(7):
        a = 2 * pi * k / 7; d = r_ * (.55 if k else 0)
        B.esfera(f"{nome}_f{k}", r_ * (.6 if k else .75), R, rr, (cos(a) * d, sin(a) * d * .8, h + (.1 if k else .4)), (1, 1, .7), .012, 14)
    return rr


def pinheiro(nome, loc, h=3.0):
    rr = B.raiz(nome, loc); T = M((95, 65, 50), "tronco_pin")
    pts = [(0, 0, 0), (.3, 0, h * .3), (-.2, 0, h * .6), (.2, 0, h)]
    B.tubo(nome + "_t", pts, .18, T, rr)
    V = M((50, 105, 70), "pinho", sombra=(.5, .58, .62))
    for k, (x, z, rr_) in enumerate(((.9, h * .45, .8), (-.8, h * .7, .75), (.6, h * .95, .7), (0, h * 1.15, .6))):
        B.tubo(f"{nome}_g{k}", [(pts[min(k + 1, 3)][0], 0, z - .1), (x, 0, z)], .06, T, rr)
        B.esfera(f"{nome}_c{k}", rr_, V, rr, (x, 0, z + .1), (1.4, 1.1, .45), .012, 14)
    return rr


def ponte(nome, loc, rz=0, comp=4.6, alt=.9, larg=1.4):
    r = B.raiz(nome, loc, rz); V = cache("_verm_or", lambda: M((195, 45, 40), "vermelho_oriente")); pal = B.P()
    n = 12
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n; x0, x1 = -comp / 2 + comp * t0, -comp / 2 + comp * t1
        z0, z1 = alt * sin(pi * t0), alt * sin(pi * t1); ang = degrees(atan2(z1 - z0, x1 - x0))
        B.caixa(f"{nome}_d{k}", (sqrt((x1 - x0) ** 2 + (z1 - z0) ** 2) + .02, larg, .1), pal["madeira"], r, ((x0 + x1) / 2, 0, (z0 + z1) / 2 + .1), .008, rot=(0, -ang, 0))
    for s in (-1, 1):
        B.tubo(f"{nome}_cr{s}", [(-comp / 2 + comp * k / n, s * larg / 2, alt * sin(pi * k / n) + .9) for k in range(n + 1)], .05, V, r)
        for k in range(0, n + 1, 2): B.tubo(f"{nome}_ps{s}{k}", [(-comp / 2 + comp * k / n, s * larg / 2, alt * sin(pi * k / n) + .05), (-comp / 2 + comp * k / n, s * larg / 2, alt * sin(pi * k / n) + .95)], .045, V, r)
    return r


def incensario(nome, loc):
    r = B.raiz(nome, loc); BZ = M((120, 95, 55), "bronze", brilho=1.3)
    B.torno(nome + "_c", [(0, .45), (.55, .5), (.62, .7), (.55, 1.0), (.45, 1.05), (0, 1.05)], BZ, r, (0, 0, 0), .012, 24)
    for k in range(3):
        a = 2 * pi * k / 3; B.tubo(f"{nome}_p{k}", [(cos(a) * .4, sin(a) * .4, .55), (cos(a) * .55, sin(a) * .55, 0)], .07, BZ, r)
    B.torno(nome + "_tp", [(0, 1.05), (.48, 1.05), (.3, 1.35), (.12, 1.45), (.1, 1.6), (0, 1.7)], BZ, r, (0, 0, 0), .01, 20)
    for s in (-1, 1): B.anel(f"{nome}_al{s}", .14, .03, BZ, r, (s * .62, 0, .9), rot=(0, 90, 0))
    F = M((210, 210, 215), "fumaca_inc")
    for k in range(4): B.esfera(f"{nome}_fm{k}", .1 + k * .04, F, r, (sin(k) * .12, 0, 1.85 + k * .28), esp=0, seg=10)
    return r


def gongo(nome, loc, rz=0):
    r = B.raiz(nome, loc, rz); V = cache("_verm_or", lambda: M((195, 45, 40), "vermelho_oriente")); BZ = M((200, 150, 60), "bronze_gongo", brilho=1.4)
    for s in (-1, 1): B.caixa(f"{nome}_p{s}", (.14, .14, 2.4), V, r, (s * .9, 0, 1.2), .01)
    B.caixa(nome + "_t", (2.3, .18, .16), V, r, (0, 0, 2.4), .01)
    B.cilindro(nome + "_g", .62, .06, BZ, r, (0, 0, 1.4), .012, 32, rot=(90, 0, 0))
    B.cilindro(nome + "_gc", .2, .1, M((160, 115, 45), "bronze_esc", brilho=1.3), r, (0, 0, 1.4), .006, 20, rot=(90, 0, 0))
    for s in (-1, 1): B.tubo(f"{nome}_cd{s}", [(s * .4, 0, 2.32), (s * .3, 0, 1.95)], .012, B.TINTA, r)
    B.cilindro(nome + "_bs", .3, .1, V, r, (0, 0, .05), .008, 6)
    return r


def bambu(nome, loc, n=6, h=3.2):
    r = B.raiz(nome, loc); V = M((110, 165, 70), "bambu", brilho=1.2); N = M((80, 130, 55), "no_bambu")
    for k in range(n):
        a = 2 * pi * k / n; x, y = cos(a) * .25, sin(a) * .25; hh = h * random.uniform(.75, 1.1)
        c = B.cilindro(f"{nome}_c{k}", .055, hh, V, r, (x, y, hh / 2), .006, 10); c.rotation_euler = (radians(random.uniform(-6, 6)), radians(random.uniform(-6, 6)), 0)
        for j in range(1, int(hh / .5)): B.cilindro(f"{nome}_n{k}{j}", .065, .04, N, r, (x, y, j * .5), 0, 10)
        for j in range(3): B.esfera(f"{nome}_f{k}{j}", .12, M((90, 160, 70), "folha_bambu"), r, (x + cos(a + j) * .18, y + sin(a + j) * .18, hh - j * .25), (1.8, .4, .18), .004, 8)
    return r


def vaso_porcelana(nome, loc, h=.9):
    r = B.raiz(nome, loc)
    B.torno(nome + "_v", [(0, 0), (.2 * h, 0), (.38 * h, .35 * h), (.32 * h, .7 * h), (.14 * h, .85 * h), (.18 * h, h), (0, h)],
            M((235, 238, 245), "porcelana", tex=B.tex_listras((235, 238, 245), (50, 80, 170), 9)), r, (0, 0, 0), .01, 24)
    return r


def galeria(nome, loc, rz, comp=12.0):
    """corredor coberto lateral (frente = -Y local): plataforma, colunas vermelhas, shojis e telhado curvo."""
    r = B.raiz(nome, loc, rz); V = cache("_verm_or", lambda: M((195, 45, 40), "vermelho_oriente"))
    PD = M((150, 145, 138), "pedra_plat", tex=B.tex_tijolo((150, 145, 138), (135, 130, 124), (95, 90, 85), 1, .9, .6, .03))
    B.caixa(nome + "_pl", (comp, 3.2, .45), PD, r, (0, 0, .225), .012)
    n = int(comp / 2.4)
    for k in range(n + 1):
        x = -comp / 2 + .3 + k * (comp - .6) / n
        B.cilindro(f"{nome}_col{k}", .14, 2.8, V, r, (x, -1.2, 1.85), .01, 12)
    for k in range(n): shoji(f"{nome}_sh{k}", (-comp / 2 + .3 + (k + .5) * (comp - .6) / n, .9, .45), (comp - .6) / n - .1, 2.4, r)
    B.caixa(nome + "_par", (comp, .2, 2.8), M((235, 228, 210), "reboco"), r, (0, 1.1, 1.85), 0)
    B.caixa(nome + "_vg", (comp + .4, .2, .3), M((40, 110, 100), "verde_oriente"), r, (0, -1.2, 3.35), .008)
    telhado_curvo(nome + "_tel", (0, 0, 3.45), comp + 1.6, 4.4, 1.2, mat_telha_or(), r, ponta=.5)
    return r


ANG_ORI = L1.ANG_RUA
CAL_ORI = L1.CAL_RUA


def oriente():
    pal = B.P(); V = cache("_verm_or", lambda: M((195, 45, 40), "vermelho_oriente")); VD = M((40, 110, 100), "verde_oriente")
    B.ceu(dia=((250, 220, 190), (110, 160, 215))); B.sol_lua((-14, 38, 20), 2.4)
    B.chao("areia", -40, 40, -8, 40, (215, 210, 195))
    B.caixa("cascalho", (60, 30, .02), M((222, 218, 205), "cascalho", tex=B.tex_listras((225, 221, 208), (200, 196, 182), 9)), loc=(0, 6, .006), esp=0)
    PD = M((150, 145, 138), "pedra_plat", tex=B.tex_tijolo((150, 145, 138), (135, 130, 124), (95, 90, 85), 1, .9, .6, .03))
    B.caixa("caminho", (3.6, 17, .06), PD, loc=(0, 0.0, .03), esp=.008)
    B.montanhas(34, 7, (8, 15), (120, 140, 165))
    # salao principal
    B.caixa("plataforma", (15, 6.4, .7), PD, loc=(0, 12.4, .35), esp=.012)
    for k in range(3): B.caixa(f"degrau{k}", (4.0, .4, .7 - k * .23), PD, loc=(0, 9.0 - k * .4, (.7 - k * .23) / 2), esp=.008)
    for k, x in enumerate((-6.3, -3.8, -1.3, 1.3, 3.8, 6.3)): B.cilindro(f"col{k}", .22, 3.4, V, loc=(x, 9.6, 2.4), esp=.012, seg=14)
    for k, (x, l) in enumerate(((-5.05, 2.2), (-2.55, 2.2), (0, 2.3), (2.55, 2.2), (5.05, 2.2))): shoji(f"sh{k}", (x, 10.3, .7), l, 2.9)
    B.caixa("parede_sal", (13, .2, 3.4), M((235, 228, 210), "reboco"), loc=(0, 10.5, 2.4), esp=0)
    B.caixa("viga_sal", (14.2, .3, .35), VD, loc=(0, 9.6, 4.05), esp=.01)
    for k in range(13): B.caixa(f"suporte{k}", (.25, .5, .2), V, loc=(-6.6 + k * 1.1, 9.5, 4.3), esp=.006)
    telhado_curvo("telhado1", (0, 12.0, 4.4), 17.5, 8.2, 1.7, mat_telha_or(), ponta=.55)
    B.caixa("corpo2", (10, 4.0, 1.9), V, loc=(0, 12.0, 6.0), esp=.012)
    for k, x in enumerate((-3.8, -1.3, 1.3, 3.8)): shoji(f"sh2_{k}", (x, 9.97, 5.3), 1.9, 1.3)
    pl = B.raiz("placa_ouro", (0, 9.9, 6.55))
    B.caixa("pl_m", (2.4, .08, .5), M((240, 190, 50), "ouro_or", brilho=1.35), pl, (0, 0, 0), .008)
    B.caixa("pl_t", (2.2, .06, .38), M((25, 40, 90), "azul_placa"), pl, (0, -.03, 0), 0)
    for k in range(4): B.caixa(f"pl_s{k}", (.2, .03, .24), M((240, 190, 50), "ouro_or", brilho=1.35), pl, (-.75 + k * .5, -.07, 0), 0, rot=(0, 45, 0))
    telhado_curvo("telhado2", (0, 12.0, 6.95), 12.5, 6.0, 1.9, mat_telha_or(), ponta=.6)
    for k, x in enumerate((-4.8, -2.4, 2.4, 4.8)): lanterna_papel(f"lan{k}", (x, 9.2, 3.0), luz=(k in (1, 2)))
    for s in (-1, 1): vaso_porcelana(f"vaso{s}", (s * 2.55, 9.7, .7), 1.0)
    # galerias laterais e muro
    galeria("galD", (9.2, 2.5, 0), -90, 9.0); galeria("galE", (-9.2, 2.5, 0), 90, 9.0)
    for k, x in enumerate((-8.2, 8.2)): lanterna_papel(f"lanG{k}", (x, 1.2, 2.6), (225, 60, 40))
    B.caixa("muro", (34, .6, 3.2), M((235, 228, 210), "reboco"), loc=(0, 16.5, 1.6), esp=.012)
    telhado_curvo("muro_tel", (0, 16.5, 3.2), 34.5, 1.4, .35, mat_telha_or(), ponta=.2)
    # patio
    for s in (-1, 1):
        for k, y in enumerate((4.8, 7.8)): toro(f"toro{s}{k}", (s * 2.9, y, 0))
    incensario("incensario", (0, 6.6, .06))
    gongo("gongo", (5.4, 6.8, 0), 0)
    cerejeira("cer0", (6.3, 2.6, 0), 2.9, 1.6); cerejeira("cer1", (-6.6, 9.0, 0), 3.2, 1.8)
    pinheiro("pin0", (8.6, 10.0, 0), 2.8); pinheiro("pin1", (-8.8, 10.5, 0), 2.6)
    # lago com ponte e carpas
    B.cilindro("lago", 1.8, .06, M((60, 120, 150), "agua_lago", brilho=1.25, tex=B.tex_listras((60, 120, 150), (75, 140, 170), 3)), loc=(-5.6, 4.6, .03), esp=0, seg=28)
    for k in range(16):
        a = 2 * pi * k / 16; L2.rocha(f"borda{k}", (-5.6 + cos(a) * 1.85, 4.6 + sin(a) * 1.85, .05), random.uniform(.2, .3), (135, 130, 125))
    for k, (dx, dy, rz) in enumerate(((.6, -.8, 30), (-.9, .5, 140), (.2, 1.1, 260))):
        B.esfera(f"carpa{k}", .14, M((245, 120, 40), "carpa"), loc=(-5.6 + dx, 4.6 + dy, .08), esc=(1.8, .7, .35), esp=.004, seg=10).rotation_euler = (0, 0, radians(rz))
    ponte("ponte", (-5.6, 4.6, 0), 90, 4.4, .8, 1.2)
    for k, (x, y, rr) in enumerate(((4.2, 5.2, .45), (4.8, 4.7, .3), (-3.9, 8.0, .5), (3.6, 8.4, .35), (-3.4, 7.5, .25))): L2.rocha(f"pedra{k}", (x, y, .1), rr, (120, 118, 112))
    for k in range(4): B.anel(f"rastelo{k}", .8 + k * .3, .012, M((200, 196, 182), "rastelo"), loc=(4.4, 5.0, .02))
    for s in (-1, 1): bambu(f"bambu{s}", (s * 6.5, -1.6, 0))
    # 1o plano
    x, y = fp("frente", 1.5, .65, ANG_ORI); L2.rocha("fp_rocha", (x, y, .1), .3, (130, 126, 120)); bambu("fp_bambu", (x + .3, y + .25, 0), 3, 1.6)
    x, y = fp("frente", 1.5, -.6, ANG_ORI); vaso_porcelana("fp_vaso", (x, y, 0), .7)
    x, y = fp("direita", 1.5, .55, ANG_ORI); L2.rocha("fp_rochaD", (x, y, .1), .32, (130, 126, 120))
    vaso_porcelana("fp_vasoD", (x - .45, y + .3, 0), .55)
    x, y = fp("esquerda", 1.5, -.55, ANG_ORI); bambu("fp_bambuE", (x, y, 0), 4, 1.9)
    B.luz_geral(sol=3.2, sol_rot=(52, -6, 30), fill=220, mundo=(130, 140, 165), mundo_f=.7)


CENARIOS = {"escritorio": (escritorio, None, None, ("dia", "noite")),
            "cidade_noite": (cidade_noite, ANG_CID, CAL_CID, ("entardecer", "noite")),
            "fazenda": (fazenda, ANG_FAZ, CAL_FAZ, ("dia", "noite")),
            "faroeste": (faroeste, ANG_OES, CAL_OES, ("dia", "noite")),
            "oriente": (oriente, ANG_ORI, CAL_ORI, ("dia", "noite"))}

if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    pasta = args[0] if args else "placas"
    nomes = list(CENARIOS) if len(args) < 2 or args[1] == "todos" else args[1].split(",")
    so = args[2].split(",") if len(args) > 2 else None
    import time
    for n in nomes:
        t = time.time(); f, ang, cal, horas = CENARIOS[n]
        B.render_placas(n, f, ang, cal, pasta, horas=horas, so_angulos=so)
        print(f"TEMPO {n} {time.time() - t:.0f}s", flush=True)
