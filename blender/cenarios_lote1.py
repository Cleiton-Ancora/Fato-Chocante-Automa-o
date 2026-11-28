"""Lote 1 da biblioteca de fundos 3D: palacio, navio, rua_epoca, laboratorio, fabrica.
Uso: blender -b --python cenarios_lote1.py -- <pasta_saida> [cenario1,cenario2|todos] [angulo1,angulo2]
     (nuvem: python3 cenarios_lote1.py <pasta> ...; PLACA_ESC=0.25 para teste rapido)
Requer biblioteca_3d.py na mesma pasta.
"""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import biblioteca_3d as B
from math import radians, sin, cos, pi

# ---------------- pecas especificas ----------------
def coluna(nome, loc, h=4.6, r=.32, cor=(235, 228, 215)):
    pal = B.P(); M = B.toon(cor, f"marmore{cor}", tex=B.tex_ruido(cor, .1, 3)); rr = B.raiz(nome, loc)
    B.caixa(nome + "_b", (r * 2.6, r * 2.6, .3), M, rr, (0, 0, .15), .012)
    B.cilindro(nome + "_f", r, h - .7, M, rr, (0, 0, .3 + (h - .7) / 2), .014, 24)
    for k in range(6): B.caixa(f"{nome}_cn{k}", (.05, r * 2.05, h - .9), M, rr, (0, 0, .3 + (h - .7) / 2), 0, rot=(0, 0, k * 30))
    B.cilindro(nome + "_a", r * 1.3, .15, pal["ouro"], rr, (0, 0, h - .32), .01, 24)
    B.caixa(nome + "_c", (r * 2.8, r * 2.8, .25), M, rr, (0, 0, h - .12), .012)
    return rr

def trono(loc):
    pal = B.P(); r = B.raiz("trono", loc); V = B.toon((170, 25, 40), "veludo", tex=B.tex_ruido((170, 25, 40), .08, 6))
    B.caixa("tr_ass", (1.2, .9, .5), pal["ouro"], r, (0, 0, .25), .016)
    B.caixa("tr_alm", (1.0, .75, .14), V, r, (0, -.05, .55), .012)
    B.caixa("tr_enc", (1.25, .22, 2.2), pal["ouro"], r, (0, .4, 1.1), .016)
    B.caixa("tr_encv", (.9, .1, 1.6), V, r, (0, .27, 1.25), .012)
    for s in (-1, 1):
        B.caixa(f"tr_br{s}", (.16, .9, .2), pal["ouro"], r, (s * .62, 0, .72), .012)
        B.esfera(f"tr_bp{s}", .1, pal["ouro"], r, (s * .62, -.45, .78), esp=.008)
        B.esfera(f"tr_topo{s}", .11, pal["ouro"], r, (s * .62, .4, 2.25), esp=.008)
    coroa = B.raiz("tr_coroa", (0, .4, 2.2), pai=r)
    B.cilindro("tr_cb", .25, .14, pal["ouro"], coroa, (0, 0, .07), .01, 20)
    for k in range(5):
        a = 2 * pi * k / 5; B.cilindro(f"tr_cp{k}", .05, .22, pal["ouro"], coroa, (cos(a) * .22, sin(a) * .22, .22), .006, 8, r2=.01)
    B.esfera("tr_joia", .07, B.toon((200, 30, 60), "rubi", brilho=1.4), coroa, (0, -.25, .07), esp=.006)
    return r

def armadura(nome, loc, rz=0, cor_pluma=(190, 30, 40)):
    pal = B.P(); r = B.raiz(nome, loc, rz); A = B.toon((175, 180, 195), "aco", brilho=1.35, sombra=(.45, .5, .65))
    B.caixa(nome + "_ped", (.7, .6, .2), B.P()["madeira_esc"], r, (0, 0, .1), .01)
    for s in (-1, 1):
        B.capsula(f"{nome}_pr{s}", .09, .55, A, r, (s * .14, 0, .62), esp=.012)
        B.esfera(f"{nome}_bota{s}", .11, A, r, (s * .14, -.05, .27), (1, 1.4, .7), .01)
    B.capsula(nome + "_tr", .26, .4, A, r, (0, 0, 1.3), (1, .75, 1), .016)
    B.caixa(nome + "_cinto", (.5, .4, .08), B.toon((100, 60, 35), "couro"), r, (0, 0, 1.0), .008)
    for s in (-1, 1):
        B.esfera(f"{nome}_omb{s}", .16, A, r, (s * .3, 0, 1.6), (1, 1, .8), .012)
        B.capsula(f"{nome}_br{s}", .07, .45, A, r, (s * .36, 0, 1.25), esp=.01)
    B.esfera(nome + "_elmo", .2, A, r, (0, 0, 1.92), (1, 1, 1.15), .016)
    B.caixa(nome + "_viseira", (.24, .05, .04), B.TINTA, r, (0, -.19, 1.93), 0)
    B.capsula(nome + "_pluma", .06, .25, B.toon(cor_pluma, f"pluma{cor_pluma}"), r, (0, .06, 2.22), esp=.008).rotation_euler = (radians(30), 0, 0)
    B.tubo(nome + "_lanca", [(.42, -.05, .2), (.42, -.05, 2.7)], .025, pal["madeira_esc"], r)
    B.cilindro(nome + "_ponta", .06, .25, A, r, (.42, -.05, 2.82), .008, 8, r2=.0)
    esc = B.cilindro(nome + "_esc", .3, .06, B.toon((40, 60, 140), "escudo"), r, (-.38, -.12, 1.2), .012, 24, rot=(90, 0, 0)); esc.scale = (1, 1.3, 1)
    B.esfera(nome + "_esc_e", .1, pal["ouro"], r, (-.38, -.17, 1.2), (1, .4, 1), .006)
    return r

def estandarte(nome, loc, cor=(40, 60, 140), emblema=(240, 190, 50)):
    pal = B.P(); r = B.raiz(nome, loc)
    B.tubo(nome + "_vara", [(-.6, 0, 0), (.6, 0, 0)], .03, pal["ouro"], r)
    B.caixa(nome + "_p", (.95, .03, 2.2), B.toon(cor, f"band{cor}"), r, (0, 0, -1.1), .012)
    bm = B.bmesh.new(); vs = [bm.verts.new(p) for p in [(-.475, 0, -2.2), (.475, 0, -2.2), (0, 0, -2.7)]]; bm.faces.new(vs)
    B.malha(nome + "_ponta", bm, B.toon(cor, f"band{cor}"), r, (0, 0, 0), .012, lisa=False)
    for s in (-1, 1): B.caixa(f"{nome}_fx{s}", (.06, .04, 2.2), pal["ouro"], r, (s * .44, -.02, -1.1), 0)
    B.cilindro(nome + "_em", .25, .03, B.toon(emblema, f"emb{emblema}"), r, (0, -.03, -1.0), .008, 24, rot=(90, 0, 0))
    B.esfera(nome + "_em2", .12, B.toon(cor, f"band{cor}"), r, (0, -.05, -1.0), (1, .3, 1), 0)
    return r

def vitral(nome, loc, l=2.0, a=3.0):
    r = B.raiz(nome, loc); pal = B.P()
    cores = [(220, 40, 50), (40, 90, 220), (240, 200, 50), (50, 170, 90), (150, 60, 190)]
    mats = [B.emissivo(c, 2.0, f"vit{c}", noite=(tuple(v * .5 for v in c), .9)) for c in cores]
    n, m = 5, 7
    for i in range(n):
        for j in range(m):
            x = -l / 2 + l * (i + .5) / n; z = -a / 2 + a * (j + .5) / m
            B.caixa(f"{nome}_{i}{j}", (l / n * .9, .04, a / m * .9), mats[(i * 3 + j * 2 + (i * j) % 3) % 5], r, (x, 0, z), 0)
    for k in range(13):  # arco no topo
        ang = radians(180 * k / 12); B.caixa(f"{nome}_arc{k}", (.22, .05, .22), mats[k % 5], r, (cos(ang) * l * .42, 0, a / 2 + .08 + sin(ang) * l * .42), 0, rot=(0, -180 * k / 12, 0))
    B.tubo(nome + "_mold", [(cos(radians(a_)) * l * .55, -.05, a / 2 + sin(radians(a_)) * l * .55) for a_ in range(0, 181, 10)] + [(-l * .55, -.05, -a / 2 - .1), (l * .55, -.05, -a / 2 - .1), (l * .55, -.05, a / 2)], .06, pal["ouro"], r)
    return r

def vaso_planta(nome, loc, h=.5, cor=(180, 90, 60)):
    pal = B.P(); r = B.raiz(nome, loc)
    B.torno(nome + "_v", [(0, 0), (h * .44, 0), (h * .56, h * .6), (h * .44, h * .9), (0, h * .9)], B.toon(cor, f"vaso{cor}"), r, (0, 0, 0), .01, 20)
    for j in range(7): B.esfera(f"{nome}_f{j}", .22, pal["verde"], r, (cos(j) * .2, sin(j) * .15, h * 1.3 + (j % 3) * .2), (1, .7, .6), .01, 12)
    return r

def vela_navio(nome, loc, l=6.0, a=3.4, cor=(240, 232, 210), bojo=.6):
    """vela de pano inflada (frente para -Y)."""
    bm = B.bmesh.new(); nx, nz = 12, 8; vs = []
    for j in range(nz + 1):
        lin_ = []
        for i in range(nx + 1):
            u = i / nx; v = j / nz; x = (-.5 + u) * l * (1 - .12 * v); z = -v * a
            y = -bojo * sin(pi * u) * sin(pi * min(1, v * 1.1 + .05))
            lin_.append(bm.verts.new((x, y, z)))
        vs.append(lin_)
    for j in range(nz):
        for i in range(nx): bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    return B.malha(nome, bm, B.toon(cor, "vela_pano", sombra=(.6, .6, .7), tex=B.tex_listras(cor, (220, 210, 185), 1.0)), None, loc, .014)

def canhao(nome, loc, rz=0):
    pal = B.P(); r = B.raiz(nome, loc, rz)
    B.caixa(nome + "_car", (.6, .9, .3), pal["madeira_esc"], r, (0, 0, .3), .01)
    for sx in (-1, 1):
        for sy in (-1, 1): B.cilindro(f"{nome}_rd{sx}{sy}", .14, .08, pal["madeira"], r, (sx * .33, sy * .3, .15), .008, 16, rot=(0, 90, 0))
    B.cilindro(nome + "_cano", .16, 1.4, pal["ferro"], r, (0, -.35, .58), .014, 20, r2=.12, rot=(90, 0, 0))
    B.esfera(nome + "_cul", .13, pal["ferro"], r, (0, .38, .58), esp=.01)
    for k in range(3): B.anel(f"{nome}_an{k}", .155 - k * .012, .018, pal["ferro"], r, (0, -.1 - k * .4, .58), rot=(90, 0, 0))
    return r

def timao(nome, loc, rz=0):
    pal = B.P(); r = B.raiz(nome, loc, rz)
    B.caixa(nome + "_pst", (.2, .25, 1.0), pal["madeira_esc"], r, (0, .1, .5), .01)
    rd = B.raiz(nome + "_roda", (0, -.05, 1.15), pai=r)
    B.anel(nome + "_ar", .45, .04, pal["madeira"], rd, rot=(90, 0, 0)); B.anel(nome + "_ai", .14, .035, pal["madeira"], rd, rot=(90, 0, 0))
    B.cilindro(nome + "_cubo", .1, .12, pal["latao"], rd, (0, 0, 0), .008, 16, rot=(90, 0, 0))
    for k in range(8):
        a = 2 * pi * k / 8
        B.tubo(f"{nome}_rai{k}", [(cos(a) * .1, 0, sin(a) * .1), (cos(a) * .66, 0, sin(a) * .66)], .025, pal["madeira"], rd)
        B.esfera(f"{nome}_pg{k}", .045, pal["madeira"], rd, (cos(a) * .68, 0, sin(a) * .68), (1, 1, 1), .006, 10)
    return r

def roda(nome, r_, pai, loc, rot=(0, 90, 0), mat=None):
    pal = B.P(); rr = B.raiz(nome, loc, pai=pai); rr.rotation_euler = [radians(a) for a in rot]
    B.anel(nome + "_ar", r_, .05, mat or pal["madeira_esc"], rr)
    B.cilindro(nome + "_cubo", .09, .16, pal["ferro"], rr, (0, 0, 0), .008, 12)
    for k in range(10):
        a = 2 * pi * k / 10; B.tubo(f"{nome}_ra{k}", [(0, 0, 0), (cos(a) * r_, sin(a) * r_, 0)], .022, mat or pal["madeira_esc"], rr)
    return rr

def carroca(nome, loc, rz=0):
    pal = B.P(); r = B.raiz(nome, loc, rz)
    B.caixa(nome + "_lei", (1.4, 2.4, .1), pal["madeira"], r, (0, 0, .85), .012)
    for s in (-1, 1): B.caixa(f"{nome}_lat{s}", (.06, 2.4, .45), pal["madeira_cl"], r, (s * .7, 0, 1.1), .01)
    B.caixa(nome + "_tras", (1.4, .06, .45), pal["madeira_cl"], r, (0, 1.2, 1.1), .01)
    for s in (-1, 1):
        roda(f"{nome}_rd{s}", .62, r, (s * .82, .3, .62))
        B.tubo(f"{nome}_vara{s}", [(s * .45, -1.15, .85), (s * .4, -2.9, .8)], .04, pal["madeira_esc"], r)
    B.caixote(nome + "_cx", (-.25, .4, .9), 10, .5).parent = r
    B.barril(nome + "_br", (.3, -.4, .9), 0, .25, .6).parent = r
    B.esfera(nome + "_feno", .45, B.toon((220, 190, 90), "feno"), r, (.1, .6, 1.2), (1.2, 1, .6), .012, 14)
    return r

def poste(nome, loc):
    pal = B.P(); r = B.raiz(nome, loc)
    B.cilindro(nome + "_base", .16, .4, pal["ferro"], r, (0, 0, .2), .01, 12)
    B.cilindro(nome + "_h", .06, 3.0, pal["ferro"], r, (0, 0, 1.7), .01, 12)
    B.luminaria(nome + "_lp", "lampiao", (0, 0, 3.15), dia=0, noite=420, pai=r)
    return r

def varal(nome, xa, xb, y, z):
    pal = B.P(); pts = [(xa + (xb - xa) * i / 16, y, z - .9 * sin(pi * i / 16)) for i in range(17)]
    B.tubo(nome, pts, .015, pal["corda"])
    cores = [(230, 230, 230), (190, 60, 60), (70, 110, 190), (230, 200, 90), (120, 170, 110)]
    for k in range(7):
        i = 2 + k * 2; x, _, zz = pts[i]; c = cores[k % 5]
        B.caixa(f"{nome}_r{k}", (random.uniform(.4, .7), .03, random.uniform(.5, .8)), B.toon(c, f"roupa{c}"), None, (x, y, zz - .35), .01)

def frasco(nome, tipo, loc, liq, pai=None, esc=1.0, brilha=False):
    """erlenmeyer | balao | proveta | garrafa; vidro claro + liquido colorido (brilha a noite se brilha=True)."""
    V = B.toon((200, 232, 240), "vidro_lab", sombra=(.7, .75, .85), brilho=1.35)
    L_ = B.emissivo(liq, 1.6, f"liqE{liq}", noite=(liq, 3.5)) if brilha else B.toon(liq, f"liq{liq}", brilho=1.3)
    r = B.raiz(nome, loc, pai=pai, esc=esc)
    if tipo == "erlenmeyer":
        B.torno(nome + "_v", [(0, 0), (.14, 0), (.14, .02), (.04, .2), (.04, .28), (0, .28)], V, r, (0, 0, 0), .006, 20)
        B.torno(nome + "_l", [(0, .005), (.13, .005), (.08, .1), (0, .1)], L_, r, (0, 0, 0), 0, 20)
    elif tipo == "balao":
        B.esfera(nome + "_v", .13, V, r, (0, 0, .13), esp=.006, seg=20)
        B.cilindro(nome + "_g", .035, .18, V, r, (0, 0, .33), .005, 12)
        B.esfera(nome + "_l", .115, L_, r, (0, 0, .11), (1, 1, .7), 0, 20)
    elif tipo == "proveta":
        B.cilindro(nome + "_v", .04, .32, V, r, (0, 0, .16), .005, 14)
        B.cilindro(nome + "_l", .034, .2, L_, r, (0, 0, .11), 0, 14)
    else:
        B.torno(nome + "_v", [(0, 0), (.07, 0), (.07, .2), (.025, .28), (.025, .34), (0, .34)], V, r, (0, 0, 0), .006, 16)
        B.cilindro(nome + "_l", .065, .14, L_, r, (0, 0, .075), 0, 16)
        B.cilindro(nome + "_rolha", .028, .05, B.P()["madeira_cl"], r, (0, 0, .36), .004, 10)
    return r

def microscopio(nome, loc, rz=0, pai=None):
    pal = B.P(); r = B.raiz(nome, loc, rz, pai)
    B.caixa(nome + "_b", (.22, .3, .04), pal["ferro"], r, (0, 0, .02), .006)
    B.tubo(nome + "_braco", [(0, .1, .04), (0, .12, .2), (0, .06, .36)], .025, pal["latao"], r)
    B.caixa(nome + "_mesa", (.18, .16, .02), pal["latao"], r, (0, -.03, .17), .005)
    t = B.cilindro(nome + "_t", .035, .26, pal["latao"], r, (0, -.02, .34), .006, 14, rot=(-15, 0, 0))
    B.cilindro(nome + "_oc", .025, .07, pal["ferro"], r, (0, .01, .49), .005, 12, rot=(-15, 0, 0))
    B.cilindro(nome + "_obj", .018, .06, pal["ferro"], r, (0, -.05, .21), .004, 10)
    return r

def engrenagem(nome, loc, r_, dentes, mat, pai=None, rot=(90, 0, 0), giro=0):
    rr = B.raiz(nome, loc, pai=pai); rr.rotation_euler = [radians(a) for a in rot]
    g = B.raiz(nome + "_g", (0, 0, 0), giro, rr)
    B.cilindro(nome + "_d", r_, .14, mat, g, (0, 0, 0), .014, 40)
    B.cilindro(nome + "_eixo", r_ * .18, .2, B.P()["ferro"], g, (0, 0, 0), .008, 16)
    for k in range(4): B.caixa(f"{nome}_furo{k}", (r_ * .5, r_ * .2, .16), B.P()["ferro"], g, (cos(k * pi / 2) * r_ * .55, sin(k * pi / 2) * r_ * .55, 0), 0, rot=(0, 0, k * 90))
    for k in range(dentes):
        a = 2 * pi * k / dentes; B.caixa(f"{nome}_dt{k}", (r_ * .22, .16, .14), mat, g, (cos(a) * (r_ + .06), sin(a) * (r_ + .06), 0), .008, rot=(0, 0, math_deg(a)))
    return rr

def math_deg(a): return a * 180 / pi

def correia(nome, c1, r1, c2, r2, y):
    """correia (x, z) entre duas polias no plano y."""
    import math
    (x1, z1), (x2, z2) = c1, c2; pts = []
    ang = math.atan2(z2 - z1, x2 - x1)
    for k in range(13): a = ang + pi / 2 + pi * k / 12; pts.append((x1 + cos(a) * r1, y, z1 + sin(a) * r1))
    for k in range(13): a = ang - pi / 2 + pi * k / 12; pts.append((x2 + cos(a) * r2, y, z2 + sin(a) * r2))
    return B.tubo(nome, pts, .03, B.toon((60, 40, 30), "couro_correia"), ciclico=True)

def caldeira(loc):
    pal = B.P(); r = B.raiz("caldeira", loc); C = B.toon((95, 100, 105), "caldeira_aco", brilho=1.25)
    B.cilindro("cald_corpo", 1.0, 3.2, C, r, (0, 0, 1.25), .02, 36, rot=(90, 0, 0))
    for k in range(5): B.anel(f"cald_an{k}", 1.02, .03, pal["ferro"], r, (0, -1.4 + k * .7, 1.25), rot=(90, 0, 0))
    B.cilindro("cald_tampa", 1.0, .1, pal["ferro"], r, (0, -1.62, 1.25), .014, 36, rot=(90, 0, 0))
    B.caixa("cald_fornalha", (1.8, 2.8, .6), toon_tij(), r, (0, 0, .3), .014)
    FOGO = B.emissivo((255, 120, 30), 4.0, "fogo", noite=((255, 130, 40), 6.0))
    B.caixa("cald_porta", (.7, .08, .45), pal["ferro"], r, (0, -1.45, .3), .01)
    B.caixa("cald_fogo", (.5, .05, .28), FOGO, r, (0, -1.5, .3), 0)
    B.luz_ponto("cald_luz", (0, -2.0, .4), 60, 380, (1, .5, .2), .3, r)
    B.cilindro("cald_cham", .22, 4.0, pal["ferro"], r, (0, .9, 4.1), .012, 16)
    m = B.raiz("cald_man", (.55, -1.58, 2.0), pai=r)
    B.cilindro("cald_man_c", .15, .06, pal["latao"], m, (0, 0, 0), .008, 20, rot=(90, 0, 0))
    B.cilindro("cald_man_f", .12, .02, pal["branco"], m, (0, -.035, 0), 0, 20, rot=(90, 0, 0))
    B.tubo("cald_man_p", [(0, -.05, 0), (.06, -.05, .07)], .008, B.TINTA, m)
    B.tubo("cald_cano", [(-.7, -1.0, 2.0), (-.7, -1.0, 3.2), (-2.5, -1.0, 3.2)], .07, pal["latao"], r)
    B.cilindro("cald_valv", .12, .05, B.P()["vermelho"], r, (-.7, -1.1, 2.6), .008, 12, rot=(90, 0, 0))
    return r

def toon_tij():
    return B.toon((150, 70, 50), "tijolo_f", tex=B.tex_tijolo((150, 70, 50), (125, 58, 42), (190, 180, 160), 4, .5, .25, .03, "xz"))

def ferramentas(nome, loc, rz=0):
    pal = B.P(); r = B.raiz(nome, loc, rz)
    B.mesa(nome + "_bc", (0, 0, 0), 0, 2.0, .8, .9, pal["madeira_esc"]).parent = r
    B.caixa(nome + "_painel", (2.0, .05, 1.2), pal["madeira_cl"], r, (0, .42, 1.6), .01)
    for k in range(5):
        x = -.8 + k * .4
        if k % 2: B.caixa(f"{nome}_chv{k}", (.05, .03, .5), pal["ferro"], r, (x, .38, 1.6), .006); B.anel(f"{nome}_chva{k}", .06, .018, pal["ferro"], r, (x, .37, 1.88), rot=(90, 0, 0))
        else: B.tubo(f"{nome}_mc{k}", [(x, .37, 1.3), (x, .37, 1.75)], .025, pal["madeira"], r); B.caixa(f"{nome}_mch{k}", (.2, .07, .08), pal["ferro"], r, (x, .36, 1.78), .006)
    B.caixa(nome + "_morsa", (.25, .2, .2), B.toon((50, 90, 140), "morsa"), r, (.7, -.2, 1.03), .008)
    B.caixa(nome + "_martelo_c", (.3, .08, .08), pal["ferro"], r, (-.4, -.1, .97), .006)
    B.tubo(nome + "_martelo_h", [(-.4, -.1, .97), (-.4, -.5, .95)], .02, pal["madeira"], r)
    return r

def bigorna(nome, loc, rz=0):
    pal = B.P(); r = B.raiz(nome, loc, rz)
    B.cilindro(nome + "_tora", .3, .5, pal["madeira"], r, (0, 0, .25), .012, 16)
    B.caixa(nome + "_c", (.5, .22, .18), pal["ferro"], r, (0, 0, .62), .01)
    B.caixa(nome + "_b", (.3, .16, .12), pal["ferro"], r, (0, 0, .5), .008)
    B.cilindro(nome + "_bico", .1, .3, pal["ferro"], r, (.38, 0, .64), .008, 12, r2=.01, rot=(0, 90, 0))
    return r


# ================= CENARIOS =================
def palacio():
    pal = B.P()
    B.sala(parede=(230, 200, 160), lambri=(120, 30, 42), piso="xadrez", teto="abobada", y1=5.0, alt=5.2,
           cor_piso=((238, 232, 220), (55, 45, 60)), cor_teto=(240, 228, 196))
    B.caixa("dais1", (3.4, 1.8, .15), B.toon((120, 30, 42), "dais"), loc=(0, 4.0, .075), esp=.012)
    B.caixa("dais2", (2.6, 1.2, .15), B.toon((120, 30, 42), "dais"), loc=(0, 4.2, .225), esp=.012)
    trono((0, 4.35, .3))
    B.tapete("tapete", (0, .4, 0), 0, 1.8, 6.6, (175, 25, 35), (230, 180, 60))
    for x in (-2.6, 2.6):
        for y in (-1.0, 2.0): coluna(f"col{x}{y}", (x, y, 0), 5.0)
    for x in (-6.6, 6.6): coluna(f"colL{x}", (x, 3.4, 0), 5.0)
    B.luminaria("lustre0", "lustre", (0, 1.2, 5.2), dia=30, noite=320)
    B.luminaria("lustre1", "lustre", (-4.8, 1.8, 5.2), dia=30, noite=320)
    B.luminaria("lustre2", "lustre", (4.8, 1.8, 5.2), dia=30, noite=320)
    estandarte("estA", (-2.0, 4.9, 4.3), (40, 60, 140)); estandarte("estB", (2.0, 4.9, 4.3), (40, 60, 140))
    estandarte("estC", (-5.0, 4.9, 4.3), (150, 30, 40), (240, 220, 200)); estandarte("estD", (5.0, 4.9, 4.3), (150, 30, 40), (240, 220, 200))
    armadura("arm0", (-1.6, 3.7, 0), 0); armadura("arm1", (1.6, 3.7, 0), 0)
    armadura("arm2", (-7.2, 1.0, 0), 90, (40, 60, 140)); armadura("arm3", (7.2, 1.0, 0), -90, (40, 60, 140))
    vitral("vitral", (0, 4.88, 3.9), 1.6, 1.4)
    for i, y in enumerate((-1.5, 1.8)):
        B.janela(f"janE{i}", (-7.88, y, 2.4), 90, 1.2, 2.2, cortina=(150, 30, 40), moldura=pal["ouro"])
        B.janela(f"janD{i}", (7.88, y, 2.4), -90, 1.2, 2.2, cortina=(150, 30, 40), moldura=pal["ouro"])
    B.quadro("ret0", (-7.85, -3.5, 2.6), 90, 1.0, 1.3, (120, 40, 50), retrato=True)
    B.quadro("ret1", (7.85, -3.5, 2.6), -90, 1.0, 1.3, (40, 60, 120), retrato=True)
    B.quadro("ret2", (-3.6, 4.88, 2.4), 0, .9, 1.2, (60, 90, 60), retrato=True)
    B.quadro("ret3", (3.6, 4.88, 2.4), 0, .9, 1.2, (120, 80, 40), retrato=True)
    for i, x in enumerate((-6.8, 6.8)): vaso_planta(f"vaso{i}", (x, 4.4, 0), .6, (60, 90, 160))
    for i, (x, y) in enumerate(((-3.6, 4.4), (3.6, 4.4))):
        B.cilindro(f"ped{i}", .25, .9, B.toon((235, 228, 215), "marmore_p"), loc=(x, y, .45), esp=.01)
        B.luminaria(f"vela{i}", "vela", (x, y, .9), dia=30, noite=200)
    # 1o plano: pedestal com vaso perto da camera
    # 1o plano: pedestais dourados com cordao de veludo
    for k, (x, y) in enumerate(((.72, -1.9), (1.5, -.9), (-1.5, -.9))):
        B.cilindro(f"fp_post{k}", .05, 1.0, pal["ouro"], loc=(x, y, .5), esp=.008, seg=12)
        B.cilindro(f"fp_base{k}", .2, .06, pal["ouro"], loc=(x, y, .03), esp=.008, seg=16)
        B.esfera(f"fp_bola{k}", .08, pal["ouro"], loc=(x, y, 1.04), esp=.006)
    B.tubo("fp_cordao", [(.72 + .78 * i / 8, -1.9 + i / 8, .95 - .25 * sin(pi * i / 8)) for i in range(9)], .035, B.toon((170, 25, 40), "veludo"))
    B.luz_geral(sol=2.6, fill=240, mundo=(90, 70, 60))

ANG_NAVIO = {"frente": ((0.0, -4.0, 1.4), (0.0, 6.0, 2.0)),
             "direita": ((2.2, -3.2, 1.4), (6.4, 5.0, 1.7)),
             "esquerda": ((-2.2, -3.2, 1.4), (-6.4, 5.0, 1.7))}
CAL_NAVIO = {"frente": [(-0.8, 0.0), (0.8, 0.0), (-1.4, 2.0), (1.3, 1.6)],
             "direita": [(3.4, 0.6), (4.4, 1.6), (2.9, 2.4), (3.2, -0.8)],
             "esquerda": [(-3.4, 0.6), (-4.4, 1.6), (-2.9, 2.4), (-3.2, -0.8)]}

def navio():
    pal = B.P()
    B.ceu(dia=((250, 225, 185), (90, 160, 230))); B.sol_lua((-16, 38, 16), 2.4); B.mar()
    B.caixa("conves", (13.0, 22, .3), B.toon((170, 120, 75), "conves", tex=B.tex_tijolo((175, 125, 78), (160, 112, 70), (70, 45, 28), 1, .25, 2.5, .01)), loc=(0, 3, -.15), esp=.01)
    B.caixa("casco", (13.2, 22, 2.4), B.toon((90, 50, 30), "casco"), loc=(0, 3, -1.45), esp=.02)
    BUL = B.toon((120, 40, 35), "amurada"); FX = pal["ouro"]
    for s in (-1, 1):
        B.caixa(f"amur{s}", (.25, 20, .8), BUL, loc=(s * 6.45, 2.5, .4), esp=.014)
        B.caixa(f"amur_t{s}", (.4, 20, .1), pal["madeira"], loc=(s * 6.45, 2.5, .85), esp=.01)
        B.caixa(f"amur_f{s}", (.27, 20, .1), FX, loc=(s * 6.45, 2.5, .55), esp=0)
        B.caixa(f"proa{s}", (.25, 5.6, 1.2), BUL, loc=(s * 3.3, 14.2, .6), esp=.014, rot=(0, 0, s * 50))
    B.tubo("gurupes", [(0, 15.8, 1.2), (0, 22, 4.0)], .14, pal["madeira"])
    for i, (y, h) in enumerate(((3.5, 17), (10.5, 15))):
        B.cilindro(f"mastro{i}", .26, h, pal["madeira"], loc=(0, y, h / 2), esp=.016, seg=20)
        B.cilindro(f"cesto{i}", .7, .4, pal["madeira_esc"], loc=(0, y, h * .62), esp=.012, seg=20)
        for k, (z, l) in enumerate(((h * .42, 9.5), (h * .64, 8.0), (h * .84, 6.0))):
            B.cilindro(f"verga{i}{k}", .1, l, pal["madeira_esc"], loc=(0, y - .25, z + .1), esp=.01, seg=12, rot=(0, 90, 0))
            vela_navio(f"vela{i}{k}", (0, y - .35, z), l * .94, (h * .2 if k < 2 else h * .17), bojo=.7)
        for s in (-1, 1):  # enxarcias
            for d in (-.8, 0, .8): B.tubo(f"enx{i}{s}{d}", [(s * 6.3, y + d, 1.05), (s * .3, y, h * .6)], .018, pal["corda"])
            for k in range(5): B.tubo(f"enxh{i}{s}{k}", [(s * (6.3 - k * 1.1), y - .8 + k * .16, 1.05 + k * 1.75), (s * (6.3 - k * 1.1), y + .8 - k * .16, 1.05 + k * 1.75)], .012, pal["corda"])
        B.caixa(f"bandeira{i}", (.03, 1.2, .7), pal["vermelho"], loc=(0, y + .6, h + .3), esp=.008)
        B.luminaria(f"lantM{i}", "lampiao", (.35, y - .3, 2.2), dia=0, noite=380)
    B.tubo("estai", [(0, 3.5, 16), (0, 10.5, 14.5), (0, 20, 4)], .02, pal["corda"])
    for s in (-1, 1):
        for k, y in enumerate((-1.0, 2.5, 6.5, 9.5)): canhao(f"can{s}{k}", (s * 5.75, y, 0), -s * 90)
    for k, (x, y) in enumerate(((-4.6, 3.2), (-5.2, 3.9), (-4.3, 4.2))): B.barril(f"barril{k}", (x, y, 0), k * 30)
    B.barril("barril_d", (-5.0, 3.7, .85), 0, .3, .8)
    for k, (x, y) in enumerate(((5.0, 4.4), (5.6, 5.2), (5.1, 5.0))): B.caixote(f"cx{k}", (x, y, .6 * (k == 2)), k * 15, .6)
    for k, (x, y) in enumerate(((-2.0, 5.6), (2.4, 7.4))):
        for j in range(4): B.anel(f"rolo{k}{j}", .32 - j * .02, .05, pal["corda"], loc=(x, y, .05 + j * .09))
    B.caixa("escotilha", (2.0, 1.6, .25), pal["madeira_esc"], loc=(0, 7.0, .12), esp=.012)
    for k in range(5): B.caixa(f"grade{k}", (1.8, .06, .05), pal["ferro"], loc=(0, 6.4 + k * .3, .27), esp=0)
    timao("timao", (-.95, -2.3, 0), 15)
    B.caixa("fp_ped", (.5, .5, .9), pal["madeira_esc"], loc=(1.0, -2.6, .45), esp=.012)
    B.luminaria("fp_lant", "lampiao", (1.0, -2.6, .9), dia=0, noite=300)
    B.luz_geral(sol=3.4, sol_rot=(50, -10, -40), fill=220, mundo=(120, 150, 190), mundo_f=.7)

ANG_RUA = {"frente": ((0.0, -3.0, 1.2), (0.0, 6.0, 1.9)),
           "direita": ((2.0, -2.6, 1.2), (5.8, 5.0, 1.7)),
           "esquerda": ((-2.0, -2.6, 1.2), (-5.8, 5.0, 1.7))}
CAL_RUA = {"frente": [(-0.8, 0.5), (0.8, 0.5), (-1.4, 2.4), (1.3, 2.0)],
           "direita": [(3.2, 1.0), (4.2, 2.0), (2.8, 3.0), (3.0, -0.4)],
           "esquerda": [(-3.2, 1.0), (-4.2, 2.0), (-2.8, 3.0), (-3.0, -0.4)]}

def rua_epoca():
    pal = B.P()
    B.ceu(dia=((250, 215, 170), (110, 165, 225))); B.sol_lua((10, 38, 20), 2.2)
    B.chao("paralelepipedo", -20, 20, -8, 40)
    CAL = B.toon((165, 160, 150), "calcada", tex=B.tex_tijolo((170, 165, 155), (150, 146, 138), (90, 86, 80), 1.2, .6, .6, .02))
    for s in (-1, 1):
        B.caixa(f"calc{s}", (2.4, 40, .18), CAL, loc=(s * 6.1, 12, .09), esp=.01)
        B.caixa(f"meiofio{s}", (.15, 40, .2), B.toon((120, 118, 112), "meiofio"), loc=(s * 4.9, 12, .1), esp=.008)
    lojas = [("PADARIA", (200, 150, 110), (60, 90, 70)), ("BOTICA", (150, 170, 190), (40, 60, 110)), (None, (215, 195, 140), None),
             ("ALFAIATE", (190, 120, 120), (90, 40, 40)), (None, (170, 190, 150), None)]
    lojas2 = [("TABERNA", (180, 140, 100), (90, 50, 30)), (None, (200, 180, 200), None), ("RELOJOARIA", (160, 180, 170), (30, 60, 60)),
              ("ARMAZÉM", (210, 170, 120), (110, 60, 30)), (None, (180, 160, 140), None)]
    for i, (lj, cor, cl) in enumerate(lojas):
        B.fachada(f"fd{i}", (7.3, -2.0 + i * 4.3, .18), -90, 4.2, 7 + (i % 2) * 1.5, cor, 2 + (i % 2), lj, cl or (60, 90, 70))
    for i, (lj, cor, cl) in enumerate(lojas2):
        B.fachada(f"fe{i}", (-7.3, -2.0 + i * 4.3, .18), 90, 4.2, 7.5 + (i % 2), cor, 2, lj, cl or (60, 90, 70))
    for i, x in enumerate((-6, -2, 2, 6)): B.fachada(f"ff{i}", (x, 22, 0), 0, 4.0, 8 + (i % 2) * 2, [(190, 150, 120), (160, 170, 190), (200, 190, 150), (170, 130, 130)][i], 3, None)
    B.cilindro("torre", 1.2, 12, B.toon((200, 190, 170), "torre"), loc=(0, 26, 6), esp=.02, seg=8)
    B.cilindro("torre_t", 1.5, 3, B.toon((90, 110, 120), "torre_tel"), loc=(0, 26, 13.5), esp=.02, seg=8, r2=.05)
    B.cilindro("relogio", .7, .1, pal["branco"], loc=(0, 24.75, 9), esp=.01, seg=24, rot=(90, 0, 0))
    for s in (-1, 1):
        for k, y in enumerate((-.5, 5.5, 11.5)): poste(f"poste{s}{k}", (s * 4.6, y, 0))
    carroca("carroca", (-2.6, 5.0, 0), 15)
    for k, (x, y) in enumerate(((5.6, 3.4), (6.1, 3.9), (5.7, 4.3))): B.barril(f"barril{k}", (x, y, .18), k * 40)
    B.barril("barril_dt", (-5.6, 8.6, .18), 0, .32, .85, deitado=True)
    for k, (x, y) in enumerate(((-5.8, 2.2), (-5.4, 2.8))): B.caixote(f"cx{k}", (x, y, .18), k * 20, .55)
    B.banco("banco", (6.3, 9.0, .18), -90, 1.6)
    varal("varal", -7.2, 7.2, 13.5, 6.2)
    B.caixa("placa_rua", (1.3, .05, .35), B.toon((30, 60, 120), "placa_azul"), loc=(-5.18, -.2, 3.3), esp=.008, rot=(0, 0, 90))
    B.texto("placa_rua_t", "RUA DIREITA", .13, pal["branco"], loc=(-5.14, -.2, 3.3), rot=(90, 0, 90))
    # 1o plano: pilha de barris perto da camera
    B.barril("fp_b1", (-1.05, -1.3, 0), 10); B.barril("fp_b2", (-.75, -1.8, 0), 60, .3, .8)
    B.luz_geral(sol=3.4, sol_rot=(52, -6, 30), fill=220, mundo=(120, 140, 170), mundo_f=.7)

def laboratorio():
    pal = B.P()
    B.sala(parede=(120, 145, 135), lambri=(80, 55, 40), piso="pedra", teto="vigas", alt=4.4, y1=5.0,
           cor_piso=((135, 125, 115), (115, 108, 100)), cor_teto=(200, 195, 180))
    # bancada do fundo com armario embaixo e vidraria
    for k, (x, l) in enumerate(((1.6, 4.0), (-5.0, 2.4))):
        B.caixa(f"banc{k}", (l, .9, .85), pal["madeira_esc"], loc=(x, 4.45, .425), esp=.014)
        B.caixa(f"banc_t{k}", (l + .1, 1.0, .08), B.toon((60, 60, 65), "tampo_pedra"), loc=(x, 4.45, .89), esp=.01)
        for j in range(int(l / .8)): B.caixa(f"banc_p{k}{j}", (.7, .04, .65), pal["madeira"], loc=(x - l / 2 + .4 + j * .8, 3.98, .43), esp=.008)
    cores = [(80, 220, 120), (230, 60, 160), (250, 150, 40), (60, 140, 240), (240, 220, 60)]
    tipos = ["erlenmeyer", "balao", "proveta", "garrafa"]
    for j in range(9): frasco(f"fr{j}", tipos[j % 4], (-.2 + j * .42, 4.4 + (j % 2) * .15, .93), cores[j % 5], brilha=(j % 4 == 1))
    for j in range(4): frasco(f"fe{j}", tipos[(j + 1) % 4], (-5.8 + j * .5, 4.4, .93), cores[(j + 2) % 5], brilha=(j == 2))
    microscopio("micro", (3.1, 4.3, .93), -20)
    # alambique
    B.cilindro("queimador", .12, .2, pal["latao"], loc=(.4, 4.3, 1.03), esp=.008, seg=16)
    B.esfera("chama", .05, B.emissivo((120, 170, 255), 4, "chama_azul", noite=((120, 170, 255), 6)), loc=(.4, 4.3, 1.18), esc=(1, 1, 1.8), esp=0)
    B.torno("alamb", [(0, 0), (.2, 0), (.26, .15), (.2, .3), (.06, .38), (.05, .5), (0, .5)], B.toon((200, 110, 60), "cobre", brilho=1.3), loc=(.4, 4.3, 1.23), esp=.01, seg=24)
    B.tubo("serpentina", [(.4 + .02 * k, 4.3 + .35 * sin(k * .8) * (k > 6), 1.73 - .04 * k) if k <= 6 else (.9 + .25 * cos(k * 1.2), 4.3 + .25 * sin(k * 1.2), 1.7 - .06 * k) for k in range(16)], .02, B.toon((200, 110, 60), "cobre", brilho=1.3))
    # quadro-negro
    qn = B.raiz("quadro_negro", (-2.0, 4.82, 2.3))
    B.caixa("qn_m", (2.6, .06, 1.5), pal["madeira"], qn, (0, 0, 0), .012)
    B.caixa("qn_t", (2.4, .05, 1.3), B.toon((40, 62, 52), "lousa", tex=B.tex_ruido((40, 62, 52), .15, 2)), qn, (0, -.02, 0), 0)
    GIZ = B.toon((235, 235, 225), "giz")
    for k, (t, x, z) in enumerate((("H2O", -.7, .35), ("NaCl", .5, .4), ("2H2 + O2", -.3, -.05), ("Fe + S", .6, -.45))):
        B.texto(f"qn_txt{k}", t, .17, GIZ, qn, (x, -.06, z))
    B.anel("qn_at", .18, .012, GIZ, qn, (-.8, -.06, -.45), rot=(90, 0, 0))
    for k in range(3): B.esfera(f"qn_el{k}", .03, GIZ, qn, (-.8 + cos(k * 2.1) * .18, -.06, -.45 + sin(k * 2.1) * .18), esp=0, seg=8)
    B.caixa("qn_bandeja", (2.4, .12, .04), pal["madeira"], qn, (0, -.06, -.72), .006)
    # prateleiras com potes
    for k, (x, rz) in enumerate(((-7.6, 90), (7.6, -90))):
        e = B.estante(f"est{k}", (x, 1.5, 0), rz, 2.0, .4, 2.6, livros=(k == 1), n=4)
        if k == 0:
            for j in range(4):
                for i in range(5):
                    c = cores[(i + j) % 5]
                    B.torno(f"pote{j}{i}", [(0, 0), (.09, 0), (.09, .2), (.06, .23), (0, .23)], B.toon(c, f"pote{c}"), e, (-.8 + i * .4, -.02, .1 + j * .62), .006, 14)
    B.estante("est2", (5.6, 4.6, 0), 0, 1.6, .4, 2.4, n=4)
    B.janela("jan", (-5.0, 4.86, 2.6), 0, 1.4, 1.8, cortina=None)
    B.luminaria("lamp0", "lampiao", (1.2, 1.8, 3.0), dia=20, noite=380)
    B.tubo("lamp0_cor", [(1.2, 1.8, 3.75), (1.2, 1.8, 4.4)], .01, pal["ferro"])
    B.luminaria("aran0", "arandela", (4.2, 4.86, 2.2), dia=20, noite=220)
    B.luminaria("aran1", "arandela", (-7.86, -1.5, 2.2), -90 + 180, dia=20, noite=220)
    # globo e esqueleto de livros
    B.cilindro("globo_p", .04, .9, pal["madeira_esc"], loc=(6.3, 3.9, .45), esp=.008, seg=8)
    B.esfera("globo", .3, B.toon((60, 110, 170), "globo", tex=B.tex_ruido((70, 120, 170), .5, 2.2)), loc=(6.3, 3.9, 1.15), esp=.012)
    B.anel("globo_a", .34, .015, pal["latao"], loc=(6.3, 3.9, 1.15), rot=(90, 0, 23))
    for k in range(4): B.caixa(f"livro_p{k}", (.4, .3, .08), B.toon([(150, 40, 45), (40, 70, 130), (60, 110, 60), (150, 110, 50)][k], f"lvp{k}"), loc=(2.4, 4.6, .97 + k * .08), esp=.005, rot=(0, 0, k * 12))
    # 1o plano: mesinha com frascos perto da camera
    B.mesa("fp_mesa", (-1.15, -1.5, 0), 10, 1.0, .6, .85, pal["madeira_esc"])
    frasco("fp_f1", "balao", (-.78, -1.6, .89), (80, 220, 120), brilha=True, esc=1.3)
    frasco("fp_f2", "erlenmeyer", (-1.1, -1.4, .89), (230, 60, 160), esc=1.3)
    # ilhas laterais (meio do quadro)
    for k, x in enumerate((-2.0, 2.0)):
        B.mesa(f"ilha{k}", (x, 2.7, 0), 0, 1.6, .8, .9, pal["madeira_esc"])
        for j in range(3): frasco(f"il{k}{j}", tipos[(j + k) % 4], (x - .5 + j * .45, 2.7, .97), cores[(j + 2 * k) % 5], brilha=(j == 1))
    microscopio("micro2", (-1.6, 2.5, .97), 25)
    for k in range(3): B.caixa(f"livro_i{k}", (.35, .26, .07), B.toon([(150, 40, 45), (40, 70, 130), (150, 110, 50)][k], f"lvi{k}"), loc=(2.4, 2.6, 1.0 + k * .07), esp=.005, rot=(0, 0, k * 15))
    B.estante("est3", (-3.6, 4.7, 0), 0, 1.4, .4, 2.6, n=5)
    B.cilindro("barril_q", .35, .9, B.toon((200, 110, 60), "cobre", brilho=1.3), loc=(4.0, 4.4, .45), esp=.012)
    B.luz_geral(sol=2.6, fill=220, mundo=(70, 75, 70))

def fabrica():
    pal = B.P()
    vaos = [(x, 2.5, 1.8, 2.2) for x in (-5.4, -2.7, 0, 2.7, 5.4)]
    tij = B.por_plano(lambda p: B.tex_tijolo((150, 70, 50), (128, 60, 44), (190, 180, 160), 2, .5, .25, .04, p))
    B.sala(parede=(150, 70, 50), lambri=None, piso="pedra", teto="liso", alt=5.6, x0=-8, x1=8, y1=5.0,
           cor_piso=((125, 122, 118), (110, 108, 104)), cor_teto=(110, 100, 90), vaos_fundo=vaos, tex_parede=tij, cornija=False)
    # lado de fora: ceu, telhados e chamines com fumaca
    B.ceu(dia=((235, 210, 175), (130, 160, 200)), dist=30, estrelas=True)
    B.caixa("fora_chao", (60, 20, .1), B.toon((90, 85, 80), "fora_chao"), loc=(0, 15, -.05), esp=0)
    for i, (x, y, h) in enumerate(((-6, 12, 14), (-1.5, 15, 18), (3.5, 11, 12), (7.5, 16, 16))):
        B.cilindro(f"chamine{i}", .8, h, toon_tij(), loc=(x, y, h / 2), esp=.02, seg=16, r2=.6)
        B.anel(f"cham_an{i}", .66, .08, pal["ferro"], loc=(x, y, h - .2))
        for k in range(4): B.esfera(f"fumaca{i}{k}", .9 + k * .45, B.toon((150, 150, 155), "fumaca", sombra=(.65, .65, .72)), loc=(x + k * .9, y + k * .3, h + .7 + k * 1.1), esp=.02, seg=16)
    for i, (x, y) in enumerate(((-4, 9), (1, 8.5), (6, 9.5))): B.caixa(f"galpao{i}", (4, 3, 2.4), toon_tij(), loc=(x, y, 1.2), esp=.014)
    for i, (x, _, l, a) in enumerate(vaos):
        B.janela(f"jan{i}", (x, 5.0, 2.5 + a / 2), 0, l, a, cortina=None, aberta=True, moldura=pal["ferro"])
        for k in (1, 2, 3): B.caixa(f"jgr{i}{k}", (l, .06, .04), pal["ferro"], loc=(x, 4.95, 2.5 + a * k / 4), esp=0)
        B.caixa(f"jgv{i}", (.04, .06, a), pal["ferro"], loc=(x - l / 4, 4.95, 2.5 + a / 2), esp=0)
        B.caixa(f"jgv2{i}", (.04, .06, a), pal["ferro"], loc=(x + l / 4, 4.95, 2.5 + a / 2), esp=0)
    # trelicas do telhado
    for i, x in enumerate((-6, -2, 2, 6)):
        B.caixa(f"tesoura{i}", (.2, 11, .25), pal["ferro"], loc=(x, -.5, 5.3), esp=.01)
        for k in range(6): B.tubo(f"diag{i}{k}", [(x, -5 + k * 1.8, 5.3), (x, -4.1 + k * 1.8, 4.8)], .04, pal["ferro"])
        B.caixa(f"tirante{i}", (.12, 11, .12), pal["ferro"], loc=(x, -.5, 4.8), esp=.008)
    # eixo de transmissao com polias e correias ate as maquinas
    B.cilindro("eixo", .07, 15, pal["ferro"], loc=(0, 3.6, 4.4), esp=.008, seg=12, rot=(0, 90, 0))
    POL = B.toon((150, 40, 40), "polia")
    for i, x in enumerate((-3.5, 1.5, 5.0)):
        B.cilindro(f"polia{i}", .35, .2, POL, loc=(x, 3.6, 4.4), esp=.01, seg=24, rot=(0, 90, 0))
    # maquina de engrenagens na parede do fundo
    maq = B.raiz("maquina", (1.6, 4.2, 0))
    B.caixa("maq_base", (2.6, 1.0, .9), B.toon((60, 85, 70), "maq_verde"), maq, (0, 0, .45), .014)
    B.caixa("maq_col", (.3, .5, 2.0), B.toon((60, 85, 70), "maq_verde"), maq, (-1.0, 0, 1.9), .012)
    engrenagem("eng0", (-.2, -.35, 1.7), .7, 16, B.toon((180, 140, 60), "eng_latao", brilho=1.3), maq)
    engrenagem("eng1", (.86, -.35, 2.3), .42, 10, pal["ferro"], maq, giro=10)
    engrenagem("eng2", (.75, -.35, 1.15), .3, 8, B.toon((150, 40, 40), "eng_verm"), maq, giro=5)
    B.cilindro("maq_polia", .3, .2, POL, maq, (-.1, 0, 3.0), .01, 24, rot=(0, 90, 0))
    correia("correia0", (1.5, 4.4), .35, (1.5, 3.0), .3, 3.95)
    correia("correia1", (-3.5, 4.4), .35, (-3.5, 1.4), .3, 3.6)
    B.caixa("maq2", (1.4, 1.0, 1.2), B.toon((60, 85, 70), "maq_verde"), loc=(-3.5, 3.6, .6), esp=.014)
    B.cilindro("maq2_pol", .3, .2, POL, loc=(-3.5, 3.6, 1.4), esp=.01, seg=24, rot=(0, 90, 0))
    caldeira((-6.2, 1.6, 0))
    ferramentas("bancada", (5.6, 4.3, 0))
    for k, (x, y, z) in enumerate(((6.9, 2.4, 0), (6.9, 1.7, 0), (6.9, 2.05, .62), (-2.6, 4.2, 0), (-2.0, 4.3, 0))): B.caixote(f"cx{k}", (x, y, z), k * 12, .62)
    for k, (x, y) in enumerate(((6.8, -.6), (7.2, -1.2))): B.barril(f"barril{k}", (x, y, 0), k * 20, .3, .85)
    for i, x in enumerate((-4.0, 0.0, 4.0)): B.luminaria(f"pend{i}", "pendente", (x, 1.2, 5.6), dia=20, noite=160)
    B.tubo("corrente", [(-1.6, 1.2, 5.6), (-1.6, 1.2, 2.6)], .025, pal["ferro"])
    B.tubo("gancho", [(-1.6, 1.2, 2.6), (-1.6, 1.2, 2.4), (-1.5, 1.2, 2.35), (-1.45, 1.2, 2.45)], .03, pal["ferro"])
    # 1o plano: bigorna perto da camera
    bigorna("fp_bigorna", (.8, -1.7, 0), 20)
    B.luz_geral(sol=2.8, sol_rot=(50, -5, 15), fill=220, mundo=(80, 70, 65))


ANG_HOSP = {"frente": ((-0.75, -3.0, 1.2), (-0.75, 4.0, 1.42)),
            "direita": ((3.4, -2.6, 1.2), (5.6, 4.0, 1.48)),
            "esquerda": ((-3.4, -2.6, 1.2), (-5.2, 4.0, 1.42))}
CAL_HOSP = {"frente": [(-0.55, 0.55), (0.3, 0.6), (-1.2, 2.0), (0.9, 1.4)],
            "direita": [(5.0, 1.0), (5.75, 1.7), (4.3, 1.9), (4.6, 0.2)],
            "esquerda": [(-4.0, 1.5), (-3.0, 0.8), (-5.0, 2.4)]}

def hospital():
    """corredor do hospital de Viena (1847) do piloto, refeito com o kit (mesmas cameras e pontos) + noite real."""
    pal = B.P()
    B.sala(parede=(150, 175, 150), lambri=(105, 62, 40), piso="xadrez", teto="vigas", y1=3.9, x1=9, alt=4.2)
    B.porta("porta", (-1.2, 3.86, 0), 0, 1.7, 2.5, dupla=True, placa="ALA DOS MÉDICOS")
    for i, x in enumerate((-4.4, 2.6, 6.6)): B.janela(f"jan{i}", (x, 3.9, 2.3), 0, 1.3, 2.0)
    for i, x in enumerate((-2.9, .5, 4.6)): B.luminaria(f"arand{i}", "arandela", (x, 3.9, 2.1), dia=90, noite=300)
    for i, (x, c) in enumerate(((-3.2, (70, 95, 140)), (1.15, (150, 110, 60)), (4.0, (90, 120, 80)))): B.quadro(f"quadro{i}", (x, 3.9, 2.6), 0, .75, .95, c)
    B.banco("banco", (-4.6, 3.3, 0), 0, 1.8)
    B.armario("armario", (3.0, 3.6, 0))
    cb = B.raiz("cabideiro", (7.6, 1.4, 0))
    B.caixa("cab_h", (.05, .05, 1.9), pal["madeira_esc"], cb, (0, 0, .95), .008); B.cilindro("cab_b", .25, .06, pal["madeira_esc"], cb, (0, 0, .03), .008)
    B.cilindro("cab_cart", .2, .3, B.toon((32, 32, 38), "cartola"), cb, (0, 0, 2.0), .012); B.cilindro("cab_aba", .3, .025, B.toon((32, 32, 38), "cartola"), cb, (0, 0, 1.86), .01)
    vaso_planta("vaso", (-6.4, 3.2, 0), .45)
    B.torno("balde", [(0, 0), (.18, 0), (.22, .32), (.21, .33), (0, .02)], B.toon((150, 150, 160), "metal"), loc=(1.9, 2.4, 0), esp=.01)
    B.caixa("ped_t", (.75, .75, .06), pal["madeira"], loc=(0.3, 0.6, .92), esp=.012)
    for sx in (-1, 1):
        for sy in (-1, 1): B.caixa(f"ped_p{sx}{sy}", (.06, .06, .9), pal["madeira_esc"], loc=(0.3 + sx * .3, 0.6 + sy * .3, .45), esp=.008)
    B.torno("bacia", [(0, 0), (.16, 0), (.18, .03), (.36, .2), (.42, .26), (.40, .27), (.34, .22), (.14, .04), (0, .04)], B.toon((236, 238, 245), "louca", sombra=(.6, .64, .78)), loc=(0.3, 0.6, .95), esp=.014)
    B.cilindro("agua", .36, .01, B.toon((150, 225, 190), "agua", brilho=1.25), loc=(0.3, 0.6, 1.16), esp=0)
    B.luz_geral(sol=3.2, fill=260, mundo=(70, 62, 58))


CENARIOS = {"hospital": (hospital, ANG_HOSP, CAL_HOSP), "palacio": (palacio, None, None), "navio": (navio, ANG_NAVIO, CAL_NAVIO), "rua_epoca": (rua_epoca, ANG_RUA, CAL_RUA),
            "laboratorio": (laboratorio, None, None), "fabrica": (fabrica, None, None)}

if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    pasta = args[0] if args else "placas"
    nomes = [n for n in CENARIOS if n != "hospital"] if len(args) < 2 or args[1] == "todos" else args[1].split(",")
    so = args[2].split(",") if len(args) > 2 else None
    import time
    for n in nomes:
        t = time.time(); f, ang, cal = CENARIOS[n]
        B.render_placas(n, f, ang, cal, pasta, so_angulos=so)
        print(f"TEMPO {n} {time.time() - t:.0f}s", flush=True)
