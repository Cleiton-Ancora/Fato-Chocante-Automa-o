"""Lote 2 da biblioteca de fundos 3D: mina, estacao_trem, tribunal, sala_aula, taverna_cozinha.
Uso: blender -b --python cenarios_lote2.py -- <pasta_saida> [cenario1,cenario2|todos] [angulo1,angulo2]
     (nuvem: python3 cenarios_lote2.py <pasta> ...; PLACA_ESC=0.2 para teste rapido)
Requer biblioteca_3d.py e cenarios_lote1.py na mesma pasta.
Licao do Bloco 1 aplicada: objetos de 1o plano posicionados pela camera (fp: 1,5 m a frente, 0,5 m para o lado).
"""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import biblioteca_3d as B
import cenarios_lote1 as L1
from math import radians, sin, cos, pi


def fp(ang, d=1.5, lat=.5, angs=None):
    """ponto (x, y) no chao a d metros a frente da camera do angulo e lat metros para a direita (negativo = esquerda)."""
    (px, py, _), (tx, ty, _) = (angs or B.ANG_PADRAO)[ang]
    dx, dy = tx - px, ty - py; n = (dx * dx + dy * dy) ** .5; dx /= n; dy /= n
    return (px + dx * d + dy * lat, py + dy * d - dx * lat)


def relogio(nome, loc, rz=0, r=.4, pai=None, aro=None):
    """relogio de parede/estacao (mostrador para -Y local), ponteiros 10:10."""
    pal = B.P(); rr = B.raiz(nome, loc, rz, pai)
    B.cilindro(nome + "_cx", r, .1, aro or pal["madeira_esc"], rr, (0, 0, 0), .012, 32, rot=(90, 0, 0))
    B.cilindro(nome + "_mo", r * .86, .02, pal["branco"], rr, (0, -.055, 0), 0, 32, rot=(90, 0, 0))
    for k in range(12):
        a = 2 * pi * k / 12; B.caixa(f"{nome}_h{k}", (.025, .01, r * .14), B.TINTA, rr, (sin(a) * r * .72, -.07, cos(a) * r * .72), 0, rot=(0, -k * 30, 0))
    B.caixa(nome + "_pm", (.03, .01, r * .5), B.TINTA, rr, (-r * .16, -.075, r * .12), 0, rot=(0, 60, 0))
    B.caixa(nome + "_pg", (.025, .01, r * .7), B.TINTA, rr, (r * .2, -.08, r * .2), 0, rot=(0, -45, 0))
    B.esfera(nome + "_ct", .03, B.TINTA, rr, (0, -.08, 0), esp=0, seg=8)
    return rr


def placa_txt(nome, txt, loc, rz=0, l=None, a=.4, cor=(40, 60, 110), cor_txt=(245, 235, 200), tam=.2, pai=None):
    r = B.raiz(nome, loc, rz, pai); l = l or max(1.0, len(txt) * tam * .75)
    B.caixa(nome + "_p", (l, .05, a), B.toon(cor, f"placa{cor}"), r, (0, 0, 0), .01)
    B.texto(nome + "_t", txt, tam, B.toon(cor_txt, f"ptxt{cor_txt}"), r, (0, -.04, 0))
    return r


# ================= MINA =================
def rocha(nome, loc, r, cor=(110, 92, 76), pai=None, esc=None):
    M = B.toon(cor, f"rocha{cor}", sombra=(.5, .5, .6), tex=B.tex_ruido(cor, .22, 3))
    return B.esfera(nome, r, M, pai, loc, esc or (random.uniform(.9, 1.2), random.uniform(.8, 1.1), random.uniform(.55, .8)), .014, 7)


def cristais(nome, loc, cor, n=6, esc=1.0, pai=None, luz=True, rot=(0, 0, 0)):
    r = B.raiz(nome, loc, 0, pai, esc); r.rotation_euler = [radians(a) for a in rot]
    M = B.emissivo(cor, 1.3, f"cristal{cor}", noite=(cor, 3.2))
    for k in range(n):
        a = 2 * pi * k / n + random.uniform(-.3, .3); h = random.uniform(.3, .75) * (1.4 if k == 0 else 1)
        inc = 0 if k == 0 else random.uniform(18, 38)
        c = B.cilindro(f"{nome}_{k}", random.uniform(.06, .1), h, M, r, (cos(a) * .1 * (k > 0), sin(a) * .1 * (k > 0), h * .4), .01, 6, r2=.0)
        c.rotation_euler = (radians(inc * sin(a)), radians(inc * cos(a)), 0)
    B.esfera(nome + "_base", .22, B.toon((80, 70, 62), "rocha_cr"), r, (0, 0, 0), (1.3, 1.1, .5), .01, 7)
    if luz: B.luz_ponto(nome + "_luz", (0, -.35, .5), 4, 45, tuple(v / 255 for v in cor), .3, r)
    return r


def trilhos_y(nome, xc, y0, y1, z=0, bit=.76):
    pal = B.P(); L = y1 - y0
    for s in (-1, 1): B.caixa(f"{nome}_r{s}", (.07, L, .09), pal["ferro"], loc=(xc + s * bit / 2, (y0 + y1) / 2, z + .125), esp=.006)
    for k in range(int(L / .6) + 1): B.caixa(f"{nome}_d{k}", (1.25, .2, .08), pal["madeira_esc"], loc=(xc, y0 + k * .6, z + .04), esp=.006)


def trilhos_x(nome, yc, x0, x1, z=0, bit=1.1):
    pal = B.P(); L = x1 - x0
    for s in (-1, 1): B.caixa(f"{nome}_r{s}", (L, .08, .1), pal["ferro"], loc=((x0 + x1) / 2, yc + s * bit / 2, z + .15), esp=.006)
    for k in range(int(L / .7) + 1): B.caixa(f"{nome}_d{k}", (.24, 1.8, .1), pal["madeira_esc"], loc=(x0 + k * .7, yc, z + .05), esp=.006)


def vagonete(nome, loc, rz=0, carga=True, tomb=0):
    pal = B.P(); r = B.raiz(nome, loc, rz); r.rotation_euler = (0, radians(tomb), radians(rz))
    FE = B.toon((140, 70, 40), "ferrugem", tex=B.tex_ruido((140, 70, 40), .25, 4))
    bm = B.bmesh.new()
    vs = [bm.verts.new(p) for p in [(-.42, -.6, .3), (.42, -.6, .3), (.42, .6, .3), (-.42, .6, .3), (-.55, -.75, 1.0), (.55, -.75, 1.0), (.55, .75, 1.0), (-.55, .75, 1.0)]]
    for f in ((0, 1, 2, 3), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): bm.faces.new([vs[i] for i in f])
    B.malha(nome + "_cx", bm, FE, r, (0, 0, 0), .016, lisa=False)
    B.caixa(nome + "_aro", (1.15, 1.55, .07), pal["ferro"], r, (0, 0, 1.0), .008)
    for s in (-1, 1):
        for t in (-1, 1): B.cilindro(f"{nome}_rd{s}{t}", .17, .08, pal["ferro"], r, (s * .38, t * .42, .2), .008, 16, rot=(0, 90, 0))
    B.caixa(nome + "_chassi", (.7, 1.3, .1), pal["ferro"], r, (0, 0, .28), .006)
    if carga:
        for k in range(7): rocha(f"{nome}_car{k}", (random.uniform(-.3, .3), random.uniform(-.45, .45), 1.0 + random.uniform(0, .15)), random.uniform(.18, .28), (95, 85, 78), r)
        cristais(nome + "_cri", (.15, .1, 1.15), (200, 90, 255), 4, .6, r, luz=False)
    return r


def picareta(nome, loc, rz=0, inc=18):
    pal = B.P(); r = B.raiz(nome, loc, rz); r.rotation_euler = (radians(-inc), 0, radians(rz))
    B.tubo(nome + "_c", [(0, 0, 0), (0, 0, 1.0)], .025, pal["madeira"], r)
    B.tubo(nome + "_h", [(-.35, 0, .86), (-.15, 0, .97), (0, 0, 1.0), (.15, 0, .97), (.35, 0, .86)], .035, pal["ferro"], r)
    return r


def pa(nome, loc, rz=0, inc=15):
    pal = B.P(); r = B.raiz(nome, loc, rz); r.rotation_euler = (radians(-inc), 0, radians(rz))
    B.tubo(nome + "_c", [(0, 0, .3), (0, 0, 1.3)], .022, pal["madeira"], r)
    B.caixa(nome + "_l", (.28, .03, .36), pal["ferro"], r, (0, 0, .15), .006)
    return r


def caixa_dinamite(nome, loc, rz=0):
    pal = B.P(); r = B.raiz(nome, loc, rz)
    B.caixa(nome + "_c", (.7, .45, .42), B.toon((165, 115, 65), "caixote"), r, (0, 0, .21), .012)
    B.texto(nome + "_t", "DINAMITE", .1, B.toon((170, 30, 30), "letra_din"), r, (0, -.235, .24))
    for k in range(4): B.cilindro(f"{nome}_b{k}", .04, .32, B.toon((200, 40, 35), "banana"), r, (-.15 + k * .1, 0, .46), .006, 10, rot=(0, 90, 0))
    B.tubo(nome + "_pav", [(.17, 0, .46), (.3, -.05, .5), (.36, .05, .45)], .008, B.TINTA, r)
    return r


def escada(nome, loc, rz=0, h=3.0, inc=12):
    pal = B.P(); r = B.raiz(nome, loc, rz); r.rotation_euler = (radians(inc), 0, radians(rz))
    for s in (-1, 1): B.caixa(f"{nome}_l{s}", (.07, .07, h), pal["madeira"], r, (s * .25, 0, h / 2), .008)
    for k in range(int(h / .32)): B.caixa(f"{nome}_d{k}", (.5, .05, .05), pal["madeira_cl"], r, (0, 0, .25 + k * .32), .006)
    return r


def armacao(nome, y, xa, xb, h=3.5, mat=None):
    """moldura de escoramento: 2 esteios + travessa + mãos-francesas."""
    pal = B.P(); M = mat or pal["madeira"]
    for x in (xa, xb): B.caixa(f"{nome}_e{x:.1f}", (.26, .26, h), M, loc=(x, y, h / 2), esp=.014)
    B.caixa(nome + "_t", (xb - xa + .6, .3, .3), M, loc=((xa + xb) / 2, y, h + .1), esp=.014)
    for x, s in ((xa, 1), (xb, -1)): B.tubo(f"{nome}_mf{x:.1f}", [(x, y - .14, h - .6), (x + s * .6, y - .14, h - .05)], .06, pal["madeira_esc"])


def mina():
    pal = B.P(); random.seed(11)
    ROC = (96, 80, 66)
    B.sala(parede=ROC, lambri=None, piso="liso", teto="liso", alt=3.9, y1=5.0, cor_piso=((110, 90, 70), (100, 82, 64)),
           cor_teto=(70, 58, 48), tex_parede=B.tex_ruido(ROC, .35, 1.3), cornija=False, vaos_fundo=[(0, 0, 2.6, 3.0)])
    B.caixa("terra", (18, 12, .01), B.toon((112, 90, 68), "terra_mina", tex=B.tex_ruido((112, 90, 68), .28, 1.1)), loc=(0, -1, .005), esp=0)
    # tunel atras da abertura (escuro, lampioes sumindo na distancia)
    TR = B.toon((70, 58, 48), "rocha_tunel", tex=B.tex_ruido((70, 58, 48), .3, 1.5))
    for s in (-1, 1): B.caixa(f"tun_p{s}", (.3, 12, 3.2), TR, loc=(s * 1.45, 11, 1.6), esp=0)
    B.caixa("tun_teto", (3.2, 12, .2), TR, loc=(0, 11, 3.1), esp=0)
    B.caixa("tun_fim", (3.2, .3, 3.2), B.toon((30, 26, 24), "fundo_escuro"), loc=(0, 17, 1.6), esp=0)
    B.caixa("tun_chao", (3, 12, .02), B.toon((90, 74, 58), "terra_tunel"), loc=(0, 11, .01), esp=0)
    trilhos_y("trilho", 0, -3.5, 16.5)
    for k, y in enumerate((7.5, 10.5, 13.5)):
        armacao(f"tun_arm{k}", y, -1.15, 1.15, 2.7)
        B.luminaria(f"tun_lamp{k}", "lampiao", (.9, y - .2, 1.9), dia=25, noite=140)
    # escoramentos da galeria
    armacao("arm_portal", 4.75, -1.6, 1.6, 3.3)
    armacao("arm_meio", 2.2, -2.1, 2.1, 3.4)
    armacao("arm_frente", -1.0, -7.4, 7.4, 3.4)
    for s in (-1, 1):
        for y in (1.0, 3.2): B.caixa(f"arm_lat{s}{y}", (.26, .26, 3.4), pal["madeira"], loc=(s * 7.5, y, 1.7), esp=.014)
        B.caixa(f"arm_viga{s}", (.3, 6.5, .3), pal["madeira"], loc=(s * 7.5, 1.6, 3.55), esp=.014)
    # rochas que quebram as paredes
    for k in range(16):
        x = random.choice((-1, 1)) * random.uniform(2.0, 7.8); rocha(f"rp_f{k}", (x, 4.95, random.uniform(.2, 3.4)), random.uniform(.5, 1.0), ROC)
    for s in (-1, 1):
        for k in range(8): rocha(f"rp_l{s}{k}", (s * 7.95, random.uniform(-3, 4.8), random.uniform(.2, 3.4)), random.uniform(.5, .95), ROC)
    # cristais
    cristais("cr0", (2.9, 4.55, 0), (190, 80, 255), 7, 1.5)
    cristais("cr1", (-2.8, 4.5, 0), (60, 220, 255), 6, 1.3)
    cristais("cr2", (7.55, 3.6, 1.4), (190, 80, 255), 5, 1.0, rot=(0, -70, 0))
    cristais("cr3", (6.4, 4.7, 2.3), (255, 90, 170), 5, .9, rot=(70, 0, 0))
    cristais("cr4", (-7.55, 3.4, 1.0), (80, 255, 140), 6, 1.0, rot=(0, 70, 0))
    cristais("cr5", (-5.6, 4.65, 2.6), (60, 220, 255), 4, .8, rot=(70, 0, 0))
    cristais("cr6", (1.15, 9.0, .3), (190, 80, 255), 4, .6)
    # vagonetes, pedras, ferramentas
    vagonete("vag0", (0, 3.3, 0), 0)
    vagonete("vag1", (5.8, 3.7, 0), 32, tomb=14)
    for k in range(9): rocha(f"pilha{k}", (4.6 + random.uniform(-.6, .6), 4.4 + random.uniform(-.4, .3), random.uniform(0, .5)), random.uniform(.22, .42), (100, 88, 80))
    for k in range(7): rocha(f"pilhaE{k}", (-5.2 + random.uniform(-.6, .6), 3.9 + random.uniform(-.4, .4), random.uniform(0, .4)), random.uniform(.2, .38), (100, 88, 80))
    picareta("pic0", (6.3, 4.75, 0), 0, 16); picareta("pic1", (-3.3, 4.7, 0), 10, 14)
    pa("pa0", (6.8, 4.8, 0), -8, 14)
    for k, (x, y, z, rz) in enumerate(((-6.3, 1.7, 0, 10), (-6.6, 2.4, 0, -15), (-6.45, 2.05, .42, 5))): caixa_dinamite(f"din{k}", (x, y, z), rz)
    B.barril("bar0", (7.0, 1.3, 0), 0); B.barril("bar1", (6.8, .5, 0), 40, .3, .8)
    escada("esc", (-6.0, 4.75, 0), 0, 3.4, 8)
    B.torno("balde", [(0, 0), (.16, 0), (.2, .3), (.19, .31), (0, .02)], pal["ferro"], loc=(-4.2, 4.3, 0), esp=.01)
    B.tubo("balde_al", [(-4.4, 4.3, .3), (-4.2, 4.3, .45), (-4.0, 4.3, .3)], .01, pal["ferro"])
    for s in (-1, 1): B.luminaria(f"lamp{s}", "lampiao", (s * 1.9, 2.0, 2.7), dia=120, noite=320)
    for s in (-1, 1): B.luminaria(f"lampL{s}", "lampiao", (s * 6.9, 3.0, 2.7), dia=110, noite=300)
    # 1o plano (pela camera)
    x, y = fp("frente", 1.5, -.5); B.caixote("fp_cx", (x, y, 0), 12, .55)
    for j in range(4): B.anel(f"fp_corda{j}", .2 - j * .015, .035, pal["corda"], loc=(x, y, .6 + j * .06))
    x, y = fp("frente", 1.5, .55); rocha("fp_r", (x, y, .1), .38, ROC); cristais("fp_cr", (x - .05, y + .05, .25), (190, 80, 255), 5, .8)
    x, y = fp("direita", 1.5, .5); rocha("fp_rd", (x, y, .1), .4, ROC); picareta("fp_pic", (x - .2, y + .2, .15), 30, 25)
    x, y = fp("esquerda", 1.5, -.5); caixa_dinamite("fp_din", (x, y, 0), 20)
    B.luz_geral(sol=1.8, sol_rot=(60, -10, 20), fill=160, mundo=(55, 46, 40), mundo_f=.5, lua=.2)


# ================= ESTACAO DE TREM =================
def mala(nome, loc, rz=0, t=(.6, .25, .42), cor=(130, 70, 40)):
    pal = B.P(); r = B.raiz(nome, loc, rz)
    B.caixa(nome + "_c", t, B.toon(cor, f"mala{cor}"), r, (0, 0, t[2] / 2), .01)
    for s in (-1, 1): B.caixa(f"{nome}_ci{s}", (.05, t[1] + .02, t[2] + .02), B.toon((80, 50, 30), "cinta"), r, (s * t[0] * .3, 0, t[2] / 2), 0)
    B.tubo(nome + "_al", [(-.08, 0, t[2]), (-.06, 0, t[2] + .07), (.06, 0, t[2] + .07), (.08, 0, t[2])], .012, B.toon((80, 50, 30), "cinta"), r)
    return r


def latao_leite(nome, loc):
    M = B.toon((190, 195, 200), "zinco", brilho=1.3); r = B.raiz(nome, loc)
    B.torno(nome + "_c", [(0, 0), (.2, 0), (.2, .5), (.12, .62), (.1, .72), (0, .72)], M, r, (0, 0, 0), .01, 20)
    B.cilindro(nome + "_t", .12, .06, M, r, (0, 0, .75), .008, 16)
    return r


def coluna_ferro(nome, loc, h=4.6):
    pal = B.P(); M = B.toon((45, 75, 70), "ferro_verde"); r = B.raiz(nome, loc)
    B.cilindro(nome + "_b", .22, .5, M, r, (0, 0, .25), .01, 12)
    B.cilindro(nome + "_f", .1, h - .8, M, r, (0, 0, .5 + (h - .8) / 2), .01, 12)
    B.cilindro(nome + "_cap", .1, .3, M, r, (0, 0, h - .15), .01, 12, r2=.3)
    for s in (-1, 1): B.tubo(f"{nome}_mf{s}", [(0, 0, h - 1.2), (s * .2, 0, h - .5), (s * .9, 0, h - .05)], .035, M, r)
    return r


def locomotiva(xf, yc, z):
    """locomotiva a vapor com frente em x=xf (aponta para +X), tender e um vagao de passageiros."""
    pal = B.P(); r = B.raiz("loco", (xf, yc, z))
    PR = B.toon((30, 32, 38), "loco_preto", brilho=1.25); VM = B.toon((160, 30, 35), "loco_verm"); VD = B.toon((40, 95, 70), "loco_verde")
    B.caixa("lc_chassi", (7.0, 1.4, .3), PR, r, (-3.5, 0, .8), .012)
    for s in (-1, 1):
        for k, x in enumerate((-1.7, -3.0, -4.3)): L1.roda(f"lc_rd{s}{k}", .62, r, (x, s * .72, .72), (90, 0, 0), VM)
        for k, x in enumerate((-.4, -.95)): L1.roda(f"lc_rp{s}{k}", .34, r, (x, s * .72, .44), (90, 0, 0), VM)
        B.tubo(f"lc_biela{s}", [(-1.7, s * .84, .55), (-4.3, s * .84, .55)], .04, pal["ferro"], r)
        B.cilindro(f"lc_pist{s}", .26, 1.0, PR, r, (-.75, s * .78, 1.0), .012, 20, rot=(0, 90, 0))
        B.tubo(f"lc_haste{s}", [(-1.25, s * .84, 1.0), (-1.7, s * .84, .6)], .035, pal["ferro"], r)
    B.cilindro("lc_caldeira", .78, 4.4, VD, r, (-2.9, 0, 1.75), .016, 32, rot=(0, 90, 0))
    for k in range(4): B.anel(f"lc_cint{k}", .8, .025, pal["latao"], r, (-1.1 - k * 1.2, 0, 1.75), rot=(0, 90, 0))
    B.cilindro("lc_fumeira", .82, .6, PR, r, (-.3, 0, 1.75), .016, 32, rot=(0, 90, 0))
    B.cilindro("lc_porta", .62, .06, PR, r, (.02, 0, 1.75), .012, 32, rot=(0, 90, 0))
    B.esfera("lc_porta_c", .08, pal["latao"], r, (.07, 0, 1.75), esp=.006)
    pn = B.raiz("lc_num", (.06, 0, 1.4), -90, r); B.caixa("lc_num_p", (.5, .03, .2), pal["latao"], pn, (0, 0, 0), .006)
    B.texto("lc_num_t", "1889", .13, B.toon((30, 30, 35), "num_loco"), pn, (0, -.03, 0))
    B.torno("lc_chamine", [(0, 0), (.22, 0), (.2, .7), (.4, 1.15), (.4, 1.25), (0, 1.25)], PR, r, (-.45, 0, 2.4), .014, 24)
    B.esfera("lc_domo", .34, pal["latao"], r, (-2.2, 0, 2.45), (1, 1, .9), .012)
    B.esfera("lc_areia", .28, VD, r, (-3.3, 0, 2.45), (1, 1, .9), .012)
    B.cilindro("lc_apito", .05, .3, pal["latao"], r, (-4.0, 0, 2.65), .006, 12)
    farol = B.raiz("lc_farol", (-.1, 0, 2.6), pai=r)
    B.caixa("lc_far_c", (.35, .4, .4), PR, farol, (0, 0, .2), .01)
    B.cilindro("lc_far_v", .14, .04, B.emissivo((255, 235, 170), 3, "farol", noite=((255, 235, 170), 8)), farol, (.18, 0, .2), 0, 20, rot=(0, 90, 0))
    B.luz_ponto("lc_far_luz", (.6, 0, .2), 0, 500, (1, .9, .7), .2, farol)
    B.caixa("lc_traves", (.18, 1.7, .35), VM, r, (.1, 0, .8), .012)
    for s in (-1, 1): B.cilindro(f"lc_buf{s}", .1, .25, pal["ferro"], r, (.3, s * .6, .8), .008, 14, rot=(0, 90, 0))
    for k in range(7):  # limpa-trilhos
        y = -.7 + k * .233; B.caixa(f"lc_lt{k}", (.75, .05, .05), pal["ferro"], r, (.45, y, .4), 0, rot=(0, 40, 0))
    # cabine
    B.caixa("lc_cab", (1.9, 1.9, 1.9), VM, r, (-5.4, 0, 1.9), .014)
    B.caixa("lc_cab_t", (2.3, 2.2, .14), PR, r, (-5.4, 0, 2.92), .012)
    for s in (-1, 1):
        J = B.toon((60, 85, 120), "jan_fech"); v = B.caixa(f"lc_cab_j{s}", (.7, .04, .6), J, r, (-5.3, s * .96, 2.3), 0)
        B.por_hora(v, J, B.emissivo((255, 200, 110), 3.0, "jan_acesa_l", hora=False))
    for k in range(5): B.esfera(f"lc_vapor{k}", .5 + k * .3, B.toon((235, 235, 240), "vapor", sombra=(.7, .72, .8)), r, (-.45 - k * .8, k * .15, 4.0 + k * .7), esp=.018, seg=16)
    # tender
    B.caixa("lc_tender", (2.8, 1.9, 1.5), PR, r, (-7.8, 0, 1.45), .014)
    for s in (-1, 1):
        for x in (-7.0, -8.6): L1.roda(f"lc_tr{s}{x}", .4, r, (x, s * .72, .5), (90, 0, 0), VM)
    for k in range(10): B.esfera(f"lc_carvao{k}", random.uniform(.2, .32), B.toon((25, 25, 30), "carvao"), r, (-7.8 + random.uniform(-1.1, 1.1), random.uniform(-.6, .6), 2.25), (1, 1, .6), .01, 7)
    # vagao de passageiros
    B.caixa("vg_corpo", (7.0, 2.3, 2.3), VD, r, (-13.0, 0, 1.95), .016)
    B.caixa("vg_teto", (7.4, 2.5, .2), PR, r, (-13.0, 0, 3.2), .012)
    B.caixa("vg_faixa", (7.02, 2.32, .15), pal["latao"], r, (-13.0, 0, 1.4), 0)
    J = B.toon((60, 85, 120), "jan_fech")
    for k in range(6):
        for s in (-1, 1):
            v = B.caixa(f"vg_j{k}{s}", (.7, .04, .7), J, r, (-15.8 + k * 1.1, s * 1.16, 2.2), 0)
            B.por_hora(v, J, B.emissivo((255, 200, 110), 3.0, "jan_acesa_v", hora=False))
    for s in (-1, 1):
        for x in (-10.5, -11.4, -14.6, -15.5): L1.roda(f"vg_rd{s}{x}", .4, r, (x, s * .72, .5), (90, 0, 0), PR)
    return r


def estacao_trem():
    pal = B.P(); random.seed(12)
    B.ceu(dia=((250, 220, 180), (100, 165, 230))); B.sol_lua((16, 38, 18), 2.2); B.montanhas(34, 8, (5, 11), (110, 135, 160))
    CON = B.toon((175, 170, 160), "plataforma", tex=B.tex_tijolo((180, 175, 165), (165, 160, 150), (110, 105, 98), .8, .9, .9, .015))
    B.caixa("plat", (60, 11.4, .9), CON, loc=(0, -2.3, -.45), esp=0)
    B.caixa("plat_borda", (60, .3, .02), B.toon((240, 200, 40), "faixa_amarela"), loc=(0, 3.15, .01), esp=0)
    B.caixa("plat_face", (60, .05, .9), B.toon((140, 135, 128), "plat_face"), loc=(0, 3.42, -.45), esp=0)
    B.caixa("vala", (80, 3.2, .1), B.toon((120, 110, 100), "brita", tex=B.tex_ruido((120, 110, 100), .3, 6)), loc=(0, 4.95, -.95), esp=0)
    B.caixa("plat2", (60, 7, .9), CON, loc=(0, 10.0, -.45), esp=0)
    B.caixa("campo", (120, 40, .1), B.toon((110, 150, 80), "campo", tex=B.tex_ruido((110, 150, 80), .2, .8)), loc=(0, 30, -.1), esp=0)
    trilhos_x("trilho", 4.95, -40, 40, -.9)
    locomotiva(4.2, 4.95, -.9)
    # predio da estacao do outro lado
    for i, (x, cor, lj, cl) in enumerate(((-6.5, (190, 150, 115), None, None), (0, (205, 175, 130), "ESTAÇÃO CENTRAL", (40, 60, 110)),
                                          (6.5, (190, 150, 115), "BAGAGENS", (90, 40, 40)))):
        B.fachada(f"est{i}", (x, 11.2, 0), 0, 6.0, 8.5 if i == 1 else 6.5, cor, 2, lj, cl or (60, 90, 70))
    relogio("rel_fach", (0, 11.05, 7.6), 0, .7, aro=pal["latao"])
    for k, x in enumerate((-10, 10)):
        B.cilindro(f"arv_t{k}", .2, 2.0, pal["madeira_esc"], loc=(x, 9.5, 1.0), esp=.01)
        for j in range(4): B.esfera(f"arv_c{k}{j}", 1.0, pal["verde"], loc=(x + cos(j * 1.6) * .6, 9.5 + sin(j * 1.6) * .4, 2.6 + (j % 2) * .5), esp=.016, seg=14)
    # cobertura da plataforma
    for k, x in enumerate((-7.0, -2.6, 2.6, 7.0)):
        coluna_ferro(f"colf{k}", (x, 3.0, 0))
        B.luminaria(f"col_lamp{k}", "lampiao", (x, 2.72, 3.0), dia=0, noite=360)
        B.tubo(f"col_lamp_b{k}", [(x, 3.0, 3.7), (x, 2.72, 3.7)], .02, pal["ferro"])
    B.caixa("cob", (30, 9.6, .14), B.toon((120, 60, 45), "telha_cob", tex=B.tex_listras((120, 60, 45), (100, 50, 38), 3)), loc=(0, -1.3, 4.65), esp=.01)
    B.caixa("cob_beiral", (30, .08, .45), B.toon((235, 225, 200), "beiral"), loc=(0, 3.5, 4.4), esp=.008)
    for k in range(60): B.caixa(f"cob_dente{k}", (.22, .06, .22), B.toon((235, 225, 200), "beiral"), loc=(-15 + k * .5, 3.5, 4.12), esp=0, rot=(0, 45, 0))
    for k, x in enumerate((-7.0, -2.6, 2.6, 7.0)): B.caixa(f"cob_viga{k}", (.18, 9.6, .25), B.toon((45, 75, 70), "ferro_verde"), loc=(x, -1.3, 4.45), esp=.008)
    rg = B.raiz("rel_susp", (0, 3.05, 3.85)); B.tubo("rel_haste", [(0, 0, .25), (0, 0, .8)], .03, pal["ferro"], rg)
    relogio("rel_plat", (0, 0, 0), 0, .42, rg, pal["latao"])
    # quadro de partidas e bilheteria (lado direito)
    qp = B.raiz("partidas", (5.0, 3.1, 3.3))
    B.caixa("part_p", (2.0, .06, 1.0), B.toon((25, 35, 45), "quadro_part"), qp, (0, 0, 0), .012)
    B.texto("part_t", "PARTIDAS", .17, B.toon((240, 200, 60), "letra_amar"), qp, (0, -.04, .33))
    for k, t in enumerate(("SANTOS  10:15", "CAMPINAS  11:40", "RIO  14:05")): B.texto(f"part_l{k}", t, .11, B.toon((235, 235, 225), "giz"), qp, (0, -.04, .08 - k * .2))
    for s in (-1, 1): B.tubo(f"part_c{s}", [(5.0 + s * .9, 3.1, 3.8), (5.0 + s * .9, 3.1, 4.6)], .012, pal["ferro"])
    bl = B.raiz("bilheteria", (6.6, 2.5, 0))
    B.caixa("bil_c", (1.4, 1.2, 2.5), B.toon((120, 75, 45), "bil_mad"), bl, (0, 0, 1.25), .014)
    B.caixa("bil_t", (1.7, 1.5, .15), B.toon((45, 75, 70), "ferro_verde"), bl, (0, 0, 2.58), .01)
    J = B.toon((60, 85, 120), "jan_fech"); v = B.caixa("bil_jan", (.9, .04, .7), J, bl, (0, -.61, 1.55), 0)
    B.por_hora(v, J, B.emissivo((255, 200, 110), 3.0, "jan_acesa_b", hora=False))
    B.caixa("bil_balc", (1.1, .3, .06), pal["madeira_cl"], bl, (0, -.7, 1.15), .006)
    placa_txt("bil_pl", "BILHETERIA", (0, -.63, 2.2), 0, 1.3, .3, (40, 60, 110), tam=.15, pai=bl)
    # sinal semaforico
    sg = B.raiz("sinal", (9.0, 6.8, 0))
    B.cilindro("sin_p", .07, 5.0, pal["ferro"], sg, (0, 0, 2.5), .01, 10)
    B.caixa("sin_b", (1.2, .05, .2), pal["vermelho"], sg, (.5, -.05, 4.6), .008, rot=(0, -20, 0))
    B.esfera("sin_l", .1, B.emissivo((255, 60, 50), 2, "sinal_verm", noite=((255, 60, 50), 6)), sg, (0, -.1, 4.3), esp=.006)
    # bancos, malas, carrinho
    for k, (x, y) in enumerate(((-2.5, 2.6), (-5.2, 2.6))): B.banco(f"banco{k}", (x, y, 0), 180, 1.6)
    ct = B.raiz("carrinho", (2.4, 2.6, 0), 10)
    B.caixa("car_p", (1.2, .7, .08), pal["madeira"], ct, (0, 0, .3), .01)
    for s in (-1, 1): B.cilindro(f"car_rd{s}", .2, .06, pal["ferro"], ct, (s * .4, -.38, .2), .008, 16, rot=(90, 0, 0))
    B.tubo("car_al", [(-.6, .35, .34), (-.6, .35, 1.1), (.6, .35, 1.1), (.6, .35, .34)], .025, pal["ferro"], ct)
    for k, (dx, dz, cor) in enumerate(((-.25, .34, (130, 70, 40)), (.25, .34, (60, 80, 110)), (0, .76, (150, 110, 60)))): mala(f"car_m{k}", (dx, 0, dz), 0, (.5, .45, .4), cor).parent = ct
    for k, (x, y) in enumerate(((-6.7, 1.9), (-6.3, 2.2), (-6.9, 2.5))): latao_leite(f"latao{k}", (x, y, 0))
    mala("mala_s", (-4.8, 2.3, 0), 20, (.7, .3, .5), (90, 50, 35))
    # 1o plano
    x, y = fp("frente", 1.5, .55); mala("fp_m1", (x, y, 0), 8, (.7, .45, .45), (130, 70, 40)); mala("fp_m2", (x - .05, y + .05, .45), -6, (.55, .4, .35), (60, 80, 110))
    x, y = fp("frente", 1.5, -.55); latao_leite("fp_lat", (x, y, 0))
    x, y = fp("direita", 1.5, .5); mala("fp_bau", (x, y, 0), 25, (.8, .5, .55), (80, 60, 45))
    x, y = fp("esquerda", 1.5, -.5); latao_leite("fp_lat2", (x, y, 0)); latao_leite("fp_lat3", (x - .3, y + .35, 0))
    B.luz_geral(sol=3.4, sol_rot=(52, -8, 35), fill=230, mundo=(120, 150, 190), mundo_f=.7)


# ================= TRIBUNAL =================
def balanca(nome, loc, pai=None, esc=1.0):
    pal = B.P(); r = B.raiz(nome, loc, 0, pai, esc); O = pal["ouro"]
    B.cilindro(nome + "_b", .14, .04, O, r, (0, 0, .02), .006, 16)
    B.cilindro(nome + "_h", .02, .55, O, r, (0, 0, .3), .004, 10)
    B.caixa(nome + "_tr", (.6, .03, .03), O, r, (0, 0, .57), .004)
    B.esfera(nome + "_tp", .035, O, r, (0, 0, .6), esp=.004)
    for s in (-1, 1):
        for a in (-1, 0, 1): B.tubo(f"{nome}_ct{s}{a}", [(s * .3, 0, .57), (s * .3 + a * .07, (a == 0) * .07, .32)], .004, O, r)
        B.torno(f"{nome}_pt{s}", [(0, 0), (.09, 0), (.12, .03), (0, .015)], O, r, (s * .3, 0, .3), .005, 16)
    return r


def bandeira(nome, loc, cor, faixa):
    pal = B.P(); r = B.raiz(nome, loc)
    B.cilindro(nome + "_b", .18, .1, pal["ouro"], r, (0, 0, .05), .008, 16)
    B.cilindro(nome + "_m", .03, 2.9, pal["ouro"], r, (0, 0, 1.5), .006, 10)
    B.esfera(nome + "_t", .07, pal["ouro"], r, (0, 0, 3.0), esp=.006)
    bm = B.bmesh.new(); nx, nz = 10, 6; vs = []
    for j in range(nz + 1):
        lin_ = []
        for i in range(nx + 1):
            u, v = i / nx, j / nz; lin_.append(bm.verts.new((.04 + u * .95, .06 * sin(u * 5) * (1 - v * .3), -v * 1.5 * (1 - .15 * u))))
        vs.append(lin_)
    for j in range(nz):
        for i in range(nx): bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    B.malha(nome + "_p", bm, B.toon(cor, f"band{cor}", tex=B.tex_listras(cor, faixa, 1.6)), r, (0, 0, 2.85), .01)
    return r


def tribunal():
    pal = B.P(); random.seed(13)
    B.sala(parede=(222, 205, 172), lambri=(100, 60, 38), piso="tabua", teto="liso", alt=5.0, y1=5.0,
           cor_piso=((150, 96, 56), (136, 86, 50)), cor_teto=(235, 228, 205))
    MD = pal["madeira"]; ME = pal["madeira_esc"]
    for k in range(5): B.caixa(f"forro{k}", (16, .2, .2), B.toon((200, 185, 150), "forro"), loc=(0, -4 + k * 2.2, 4.88), esp=.008)
    # tribuna do juiz
    B.caixa("dais", (5.2, 2.2, .3), ME, loc=(0, 3.9, .15), esp=.012)
    B.caixa("trib_f", (3.6, .5, 1.3), MD, loc=(0, 3.25, .95), esp=.014)
    for k in range(4): B.caixa(f"trib_pn{k}", (.7, .04, .8), ME, loc=(-1.2 + k * .8, 2.98, .95), esp=.008)
    B.caixa("trib_top", (3.9, .9, .08), ME, loc=(0, 3.4, 1.64), esp=.01)
    pj = B.raiz("plaq_juiz", (0, 2.96, 1.42)); B.caixa("pj_p", (.9, .03, .22), pal["latao"], pj, (0, 0, 0), .006)
    B.texto("pj_t", "JUIZ", .14, B.toon((40, 30, 25), "placa_txt"), pj, (0, -.03, 0))
    cj = B.raiz("cad_juiz", (0, 4.3, .3)); VR = B.toon((130, 25, 35), "couro_verm")
    B.caixa("cj_a", (.8, .7, .5), VR, cj, (0, 0, .25), .012); B.caixa("cj_e", (.9, .18, 1.9), VR, cj, (0, .3, 1.2), .014)
    B.caixa("cj_m", (1.0, .2, .12), pal["ouro"], cj, (0, .3, 2.2), .008)
    for k in range(6): B.esfera(f"cj_tach{k}", .03, pal["ouro"], cj, (-.4 + k * .16, .2, 2.05), esp=0, seg=8)
    mt = B.raiz("martelo", (.75, 3.35, 1.68), 25)
    B.cilindro("mt_base", .1, .04, ME, mt, (0, 0, .02), .006, 16)
    B.cilindro("mt_cab", .055, .22, ME, mt, (0, 0, .12), .006, 16, rot=(0, 90, 0))
    B.tubo("mt_cabo", [(0, 0, .12), (0, -.3, .1)], .015, MD, mt)
    balanca("balanca", (-1.15, 3.4, 1.68))
    for k in range(3): B.caixa(f"trib_liv{k}", (.35, .26, .07), B.toon([(150, 40, 45), (40, 70, 130), (60, 110, 60)][k], f"lvt{k}"), loc=(-.4, 3.5, 1.72 + k * .07), esp=.005, rot=(0, 0, k * 10))
    # parede do fundo: brasao, letreiro, bandeiras, janelas altas
    br = B.raiz("brasao", (0, 4.88, 3.5))
    B.cilindro("br_d", .7, .06, pal["ouro"], br, (0, 0, 0), .012, 40, rot=(90, 0, 0))
    B.cilindro("br_i", .55, .06, B.toon((40, 60, 120), "br_azul"), br, (0, -.03, 0), 0, 40, rot=(90, 0, 0))
    balanca("br_bal", (0, -.08, -.32), br, 1.0)
    for k in range(14): B.caixa(f"br_raio{k}", (.05, .03, .25), pal["ouro"], br, (sin(2 * pi * k / 14) * .82, 0, cos(2 * pi * k / 14) * .82), 0, rot=(0, -k * 360 / 14, 0))
    B.texto("letreiro", "JUSTIÇA", .32, pal["ouro"], loc=(0, 4.87, 4.45))
    bandeira("band0", (-1.75, 4.55, .3), (30, 120, 70), (240, 200, 50)); bandeira("band1", (1.75, 4.55, .3), (40, 60, 140), (235, 235, 230))
    for k, x in enumerate((-3.3, 3.3, -6.2, 6.2)): B.janela(f"jan{k}", (x, 4.98, 2.8), 0, 1.3, 3.0, cortina=(130, 25, 35))
    B.janela("janD", (7.98, 3.6, 2.8), -90, 1.3, 3.0, cortina=(130, 25, 35)); B.janela("janE", (-7.98, 3.6, 2.8), 90, 1.3, 3.0, cortina=(130, 25, 35))
    for k, x in enumerate((-4.6, 4.6)): B.luminaria(f"aran{k}", "arandela", (x, 4.88, 2.4), dia=40, noite=240)
    relogio("relogio", (4.75, 4.9, 4.2), 0, .38)
    # grade (balaustrada) com passagem no meio
    for s in (-1, 1):
        xa, xb = s * 1.0, s * 5.6
        B.caixa(f"grade_c{s}", (4.6, .12, .08), MD, loc=((xa + xb) / 2, 2.75, .98), esp=.01)
        B.caixa(f"grade_b{s}", (4.6, .14, .1), MD, loc=((xa + xb) / 2, 2.75, .05), esp=.008)
        for k in range(17): B.torno(f"grade_bl{s}{k}", [(0, 0), (.04, 0), (.06, .3), (.035, .6), (.05, .85), (0, .85)], MD, loc=(xa + s * k * .27, 2.75, .1), esp=.005, seg=10)
        B.cilindro(f"grade_pt{s}", .09, 1.1, ME, loc=(xa, 2.75, .55), esp=.008, seg=12)
    # mesas das partes
    for k, x in enumerate((-2.7, 2.7)):
        B.mesa(f"mesa{k}", (x, 1.6, 0), 0, 1.8, .8, .8, ME)
        for j in range(2): B.cadeira(f"mc{k}{j}", (x - .45 + j * .9, 1.0, 0), 180, ME, (130, 25, 35))
        B.caixa(f"papel{k}", (.35, .25, .01), pal["papel"], loc=(x + .3, 1.6, .845), esp=.003, rot=(0, 0, 10))
        B.torno(f"jarra{k}", [(0, 0), (.07, 0), (.08, .15), (.05, .22), (0, .22)], B.toon((200, 232, 240), "vidro_lab", brilho=1.35), loc=(x - .5, 1.7, .84), esp=.005, seg=14)
    # juri (direita) e testemunha
    B.caixa("juri_f", (.12, 3.4, 1.0), MD, loc=(6.0, 1.6, .5), esp=.012)
    B.caixa("juri_deg", (1.8, 3.4, .3), ME, loc=(7.0, 1.6, .15), esp=.01)
    for j in range(4):
        B.cadeira(f"juri_a{j}", (6.5, .3 + j * .85, 0), -90, ME, (40, 70, 110))
        B.cadeira(f"juri_b{j}", (7.4, .3 + j * .85, .3), -90, ME, (40, 70, 110))
    ts = B.raiz("testemunha", (3.1, 3.6, 0))
    B.caixa("ts_d", (1.2, 1.0, .25), ME, ts, (0, 0, .125), .01); B.caixa("ts_f", (1.2, .08, 1.0), MD, ts, (0, -.5, .75), .01)
    B.cadeira("ts_c", (0, .1, .25), 0, ME, (130, 25, 35)).parent = ts
    # escrivao e estante (esquerda)
    B.mesa("escriv", (-3.0, 3.4, 0), 0, 1.4, .7, .8, ME)
    mq = B.raiz("maquina_esc", (-3.0, 3.35, .84))
    B.caixa("mq_c", (.42, .32, .12), B.toon((35, 38, 42), "maq_preta"), mq, (0, 0, .06), .008)
    B.cilindro("mq_rolo", .04, .5, B.toon((35, 38, 42), "maq_preta"), mq, (0, .12, .16), .006, 12, rot=(0, 90, 0))
    B.caixa("mq_papel", (.3, .01, .22), pal["papel"], mq, (0, .14, .28), .003, rot=(-10, 0, 0))
    B.cadeira("escriv_c", (-3.0, 4.0, 0), 0, ME)
    B.estante("est0", (-5.2, 4.75, 0), 0, 1.6, .4, 2.6, n=5); B.estante("est1", (-7.6, 3.0, 0), 90, 1.8, .4, 2.6, n=5)
    for k, y in enumerate((-1.6, -.4)): B.banco(f"galeria{k}", (-6.4, y, 0), 180, 2.2)
    for k, (x, y) in enumerate(((0, 1.0), (-4.8, 1.4), (4.8, 1.4))): B.luminaria(f"lustre{k}", "lustre", (x, y, 5.0), dia=25, noite=300)
    # 1o plano
    x, y = fp("frente", 1.5, .6); B.banco("fp_banco", (x + .35, y, 0), 180, 1.2)
    x, y = fp("frente", 1.5, -.55); B.cilindro("fp_ped", .2, .9, ME, loc=(x, y, .45), esp=.01)
    for k in range(3): B.caixa(f"fp_liv{k}", (.34, .26, .07), B.toon([(150, 40, 45), (40, 70, 130), (150, 110, 50)][k], f"lvf{k}"), loc=(x, y, .94 + k * .07), esp=.005, rot=(0, 0, k * 14))
    x, y = fp("direita", 1.5, .5); B.cilindro("fp_postD", .09, 1.1, ME, loc=(x, y, .55), esp=.008, seg=12); B.esfera("fp_postD_b", .11, ME, loc=(x, y, 1.15), esp=.008)
    x, y = fp("esquerda", 1.5, -.55); B.banco("fp_bancoE", (x - .3, y, 0), 160, 1.2)
    B.luz_geral(sol=3.0, sol_rot=(55, -8, -30), fill=240, mundo=(80, 70, 60))


# ================= SALA DE AULA =================
def carteira(nome, loc, rz=0, itens=True):
    pal = B.P(); r = B.raiz(nome, loc, rz); FE = B.toon((60, 70, 80), "ferro_cart")
    B.caixa(nome + "_t", (.65, .45, .04), pal["madeira_cl"], r, (0, 0, .74), .008, rot=(-6, 0, 0))
    B.caixa(nome + "_g", (.6, .38, .02), pal["madeira"], r, (0, 0, .6), .005)
    for sx in (-1, 1): B.caixa(f"{nome}_p{sx}", (.04, .4, .7), FE, r, (sx * .28, 0, .36), .005)
    B.caixa(nome + "_ass", (.42, .38, .04), pal["madeira_cl"], r, (0, -.5, .44), .008)
    B.caixa(nome + "_enc", (.42, .04, .3), pal["madeira_cl"], r, (0, -.7, .72), .008)
    for sx in (-1, 1): B.caixa(f"{nome}_pa{sx}", (.04, .04, .86), FE, r, (sx * .18, -.68, .43), .005)
    for sx in (-1, 1): B.caixa(f"{nome}_pf{sx}", (.04, .04, .44), FE, r, (sx * .18, -.34, .22), .005)
    if itens:
        k = random.random()
        cc = random.choice([(150, 40, 45), (40, 70, 130), (60, 110, 60), (200, 150, 50)])
        B.caixa(nome + "_cad", (.24, .3, .02), B.toon(cc, f"cad{cc}"), r, (random.uniform(-.15, .1), 0, .77), .004, rot=(-6, 0, random.uniform(-15, 15)))
        if k < .5: B.cilindro(nome + "_lap", .008, .16, B.toon((240, 200, 40), "lapis"), r, (.2, .05, .775), 0, 6, rot=(0, 90, 30))
        if k > .7: B.esfera(nome + "_maca", .045, B.toon((200, 30, 30), "maca"), r, (.22, -.05, .8), esp=.004, seg=12)
    return r


def mochila(nome, loc, rz=0, cor=(40, 90, 160)):
    r = B.raiz(nome, loc, rz); M = B.toon(cor, f"moch{cor}")
    B.capsula(nome + "_c", .16, .18, M, r, (0, 0, .26), (1, .6, 1), .01)
    B.caixa(nome + "_b", (.22, .08, .16), B.toon(tuple(int(v * .7) for v in cor), f"mochb{cor}"), r, (0, -.1, .18), .008)
    return r


def mapa_parede(nome, loc, rz=0, l=1.8, a=1.2):
    pal = B.P(); r = B.raiz(nome, loc, rz)
    B.caixa(nome + "_m", (l, .04, a), pal["madeira"], r, (0, 0, 0), .01)
    B.caixa(nome + "_o", (l * .92, .04, a * .88), B.toon((90, 150, 210), "oceano"), r, (0, -.01, 0), 0)
    for k, (x, z, sx, sz, c) in enumerate(((-.5, .15, .32, .28, (110, 170, 90)), (-.3, -.25, .14, .26, (200, 180, 90)), (.15, .2, .2, .2, (200, 120, 90)),
                                           (.2, -.15, .17, .27, (170, 150, 80)), (.55, .15, .32, .2, (120, 170, 100)), (.65, -.3, .14, .1, (210, 160, 90)))):
        B.esfera(f"{nome}_c{k}", 1, B.toon(c, f"cont{c}"), r, (x * l / 1.8, -.03, z * a / 1.2), (sx, .02, sz), .006, 12)
    B.cilindro(nome + "_rolo", .04, l + .1, pal["madeira_esc"], r, (0, -.02, a / 2 + .04), .006, 12, rot=(0, 90, 0))
    return r


CAL_AULA = {"frente": [(-0.75, 0.4), (0.75, 0.4), (-0.9, 2.0), (0.85, 1.9)],
            "direita": B.CAL_PADRAO["direita"], "esquerda": B.CAL_PADRAO["esquerda"]}


def sala_aula():
    pal = B.P(); random.seed(14)
    B.sala(parede=(205, 218, 190), lambri=(120, 80, 50), piso="tabua", teto="liso", alt=3.9, y1=4.8,
           cor_piso=((170, 120, 75), (155, 108, 66)), cor_teto=(238, 235, 222))
    qn = B.raiz("quadro_negro", (0, 4.75, 1.95))
    B.caixa("qn_m", (3.8, .06, 1.6), pal["madeira"], qn, (0, 0, 0), .012)
    B.caixa("qn_t", (3.6, .05, 1.4), B.toon((40, 70, 55), "lousa", tex=B.tex_ruido((40, 70, 55), .15, 2)), qn, (0, -.02, 0), 0)
    GIZ = B.toon((240, 240, 230), "giz")
    for k, (t, x, z, tm) in enumerate((("LIÇÃO DE HOJE", 0, .45, .2), ("3 x 4 = 12", -.9, 0, .17), ("ÁGUA = H2O", .9, 0, .17), ("BOM DIA, TURMA!", 0, -.4, .15))):
        B.texto(f"qn_txt{k}", t, tm, GIZ, qn, (x, -.06, z))
    B.caixa("qn_band", (3.6, .12, .04), pal["madeira"], qn, (0, -.07, -.76), .006)
    for k in range(3): B.caixa(f"giz{k}", (.07, .02, .02), GIZ, qn, (-1.2 + k * .15, -.09, -.73), 0)
    B.caixa("apagador", (.2, .07, .05), pal["madeira_cl"], qn, (1.2, -.09, -.72), .004)
    ab = B.raiz("alfabeto", (0, 4.76, 3.25)); B.caixa("ab_f", (6.4, .03, .32), B.toon((240, 230, 200), "faixa_alf"), ab, (0, 0, 0), .006)
    for k, ch in enumerate("ABCDEFGHIJKLM"): B.texto(f"ab_{k}", ch, .2, B.toon([(190, 40, 40), (40, 80, 170), (40, 140, 70)][k % 3], f"alf{k % 3}"), ab, (-2.9 + k * .48, -.03, 0))
    mapa_parede("mapa", (3.9, 4.75, 2.1), 0)
    relogio("relogio", (-2.65, 4.76, 3.0), 0, .3)
    mu = B.raiz("mural", (-4.2, 4.76, 1.9)); B.caixa("mu_c", (1.5, .04, 1.0), B.toon((175, 130, 85), "cortica", tex=B.tex_ruido((175, 130, 85), .2, 8)), mu, (0, 0, 0), .01)
    for k in range(6):
        c = [(250, 240, 150), (240, 170, 170), (170, 210, 240), (200, 240, 180)][k % 4]
        B.caixa(f"mu_p{k}", (.3, .02, .36), B.toon(c, f"post{c}"), mu, (-.5 + (k % 3) * .5, -.03, .22 - (k // 3) * .45), .004, rot=(0, random.uniform(-8, 8), 0))
    # mesa do professor
    B.mesa("mesa_prof", (.6, 3.6, 0), 0, 1.7, .8, .8, pal["madeira_esc"])
    B.caixa("mesa_prof_f", (1.7, .05, .7), pal["madeira"], loc=(.6, 3.2, .42), esp=.008)
    B.cadeira("cad_prof", (.6, 4.2, 0), 0, pal["madeira_esc"], (60, 90, 70))
    B.cilindro("globo_b", .12, .03, pal["madeira_esc"], loc=(1.15, 3.6, .85), esp=.006); B.cilindro("globo_h", .015, .35, pal["latao"], loc=(1.15, 3.6, 1.02), esp=.004, seg=8)
    B.esfera("globo", .2, B.toon((60, 110, 170), "globo", tex=B.tex_ruido((70, 120, 170), .5, 3)), loc=(1.15, 3.6, 1.22), esp=.01)
    B.anel("globo_a", .23, .012, pal["latao"], loc=(1.15, 3.6, 1.22), rot=(90, 0, 23))
    for k in range(4): B.caixa(f"liv_prof{k}", (.32, .24, .06), B.toon([(150, 40, 45), (40, 70, 130), (60, 110, 60), (150, 110, 50)][k], f"lvp{k}"), loc=(.05, 3.55, .87 + k * .06), esp=.005, rot=(0, 0, k * 9))
    B.esfera("maca_prof", .055, B.toon((200, 30, 30), "maca"), loc=(.5, 3.4, .89), esp=.005, seg=12)
    B.torno("sino", [(0, 0), (.06, 0), (.04, .07), (.015, .09), (.015, .14), (0, .14)], pal["latao"], loc=(.75, 3.55, .84), esp=.005, seg=14)
    # carteiras (corredor central livre para os bonecos)
    for x in (-6.4, -3.1, -1.9, 1.9, 3.1, 6.4):
        for y in (0.2, 1.4, 2.6): carteira(f"cart{x}{y}", (x, y, 0))
    for k, (x, c) in enumerate(((-5.6, (40, 90, 160)), (-5.2, (190, 50, 50)), (-4.8, (60, 140, 70)))):
        B.cilindro(f"gancho{k}", .015, .12, pal["ferro"], loc=(x, 4.72, 1.5), esp=0, seg=6, rot=(90, 0, 0))
        mochila(f"moch_p{k}", (x, 4.62, 1.05), 0, c)
    B.estante("est0", (-7.6, 3.4, 0), 90, 1.8, .4, 2.2, n=4)
    B.armario("arm0", (6.6, 4.5, 0), 0, 1.2, .45, 1.9, frascos=False)
    for k in range(3): B.caixa(f"arm_liv{k}", (.3, .3, .3), B.toon([(150, 40, 45), (40, 70, 130), (60, 110, 60)][k], f"arml{k}"), loc=(6.25 + k * .35, 4.45, 2.05), esp=.006)
    B.torno("lixeira", [(0, 0), (.16, 0), (.2, .4), (0, .4)], B.toon((70, 110, 80), "lixeira"), loc=(-1.0, 4.4, 0), esp=.01, seg=16)
    for k, y in enumerate((-2.0, 1.0, 3.6)): B.janela(f"janD{k}", (7.98, y, 2.0), -90, 1.4, 2.0, cortina=(230, 200, 120))
    for k, y in enumerate((-2.0, 1.0)): B.janela(f"janE{k}", (-7.98, y, 2.0), 90, 1.4, 2.0, cortina=(230, 200, 120))
    L1.vaso_planta("vaso", (7.4, 3.0, 0), .5, (180, 90, 60))
    for k, (x, y) in enumerate(((-2.0, .9), (2.0, .9), (-5.4, 1.6), (5.4, 1.6))): B.luminaria(f"pend{k}", "pendente", (x, y, 3.9), dia=30, noite=220)
    # 1o plano
    x, y = fp("frente", 1.5, .65); carteira("fp_cart", (x + .1, y, 0), 0)
    x, y = fp("frente", 1.5, -.55); B.torno("fp_lix", [(0, 0), (.16, 0), (.2, .4), (0, .4)], B.toon((70, 110, 80), "lixeira"), loc=(x, y, 0), esp=.01, seg=16)
    for k in range(3): B.esfera(f"fp_bola{k}", .06, pal["papel"], loc=(x + .25 + k * .1, y - .1 + k * .08, .06), esp=.005, seg=8)
    x, y = fp("direita", 1.5, .5); mochila("fp_mochD", (x, y, 0), 20, (190, 50, 50)); B.caixa("fp_livD", (.3, .24, .06), B.toon((40, 70, 130), "lvfd"), loc=(x + .3, y - .1, .03), esp=.005)
    x, y = fp("esquerda", 1.5, -.5); mochila("fp_mochE", (x, y, 0), -20, (60, 140, 70))
    B.luz_geral(sol=3.2, sol_rot=(55, -10, 70), fill=250, mundo=(80, 80, 70))


# ================= TAVERNA / COZINHA =================
def garrafa(nome, loc, cor, h=.32, pai=None):
    r = B.raiz(nome, loc, 0, pai)
    B.torno(nome + "_g", [(0, 0), (h * .2, 0), (h * .2, h * .6), (h * .07, h * .78), (h * .07, h), (0, h)], B.toon(cor, f"garr{cor}", brilho=1.3), r, (0, 0, 0), .005, 14)
    B.cilindro(nome + "_r", h * .06, h * .1, B.P()["madeira_cl"], r, (0, 0, h + .02), 0, 8)
    B.caixa(nome + "_rot", (h * .3, .01, h * .2), B.P()["papel"], r, (0, -h * .2, h * .35), 0)
    return r


def caneca(nome, loc, pai=None):
    pal = B.P(); r = B.raiz(nome, loc, 0, pai)
    B.cilindro(nome + "_c", .06, .15, pal["madeira_cl"], r, (0, 0, .075), .005, 14)
    for z in (.03, .12): B.anel(f"{nome}_a{z}", .062, .006, pal["ferro"], r, (0, 0, z))
    B.tubo(nome + "_al", [(.06, 0, .12), (.1, 0, .11), (.1, 0, .04), (.06, 0, .03)], .012, pal["madeira_cl"], r)
    B.cilindro(nome + "_esp", .055, .01, B.toon((250, 245, 230), "espuma"), r, (0, 0, .155), 0, 14)
    return r


def panela(nome, loc, r_=.22, h=.22, cor=None, pai=None):
    M = B.toon(cor or (50, 50, 55), f"panela{cor}", brilho=1.25); r = B.raiz(nome, loc, 0, pai)
    B.torno(nome + "_c", [(0, 0), (r_, 0), (r_, h), (r_ - .015, h), (r_ - .015, .015), (0, .015)], M, r, (0, 0, 0), .008, 20)
    B.torno(nome + "_t", [(0, h + .06), (r_ * .3, h + .05), (r_ + .01, h), (0, h)], M, r, (0, 0, 0), .006, 20)
    for s in (-1, 1): B.tubo(f"{nome}_al{s}", [(s * r_, 0, h * .8), (s * (r_ + .07), 0, h * .85)], .015, M, r)
    return r


def fogao_lenha(nome, loc, rz=0):
    pal = B.P(); r = B.raiz(nome, loc, rz)
    TJ = B.toon((175, 85, 60), "tijolo_fog", tex=B.tex_tijolo((175, 85, 60), (150, 72, 50), (215, 205, 185), 5, .5, .25, .04, "xz"))
    B.caixa(nome + "_c", (2.2, 1.0, .85), TJ, r, (0, 0, .425), .014)
    B.caixa(nome + "_ch", (2.3, 1.1, .08), B.toon((35, 35, 40), "chapa"), r, (0, 0, .89), .01)
    for k, x in enumerate((-.6, 0, .6)): B.anel(f"{nome}_boca{k}", .17, .02, pal["ferro"], r, (x, -.05, .94))
    B.caixa(nome + "_porta", (.5, .06, .35), pal["ferro"], r, (-.6, -.51, .45), .008)
    FOGO = B.emissivo((255, 120, 30), 4.0, "fogo", noite=((255, 130, 40), 6.0))
    B.caixa(nome + "_fogo", (.36, .03, .2), FOGO, r, (-.6, -.55, .45), 0)
    B.luz_ponto(nome + "_luz", (-.6, -1.0, .6), 70, 360, (1, .5, .2), .3, r)
    B.caixa(nome + "_forno", (.6, .06, .45), pal["ferro"], r, (.4, -.51, .45), .008)
    B.cilindro(nome + "_cano", .13, 3.0, pal["ferro"], r, (.85, .25, 2.4), .01, 14)
    panela(nome + "_p0", (0, -.05, .93), .2, .26, pai=r); panela(nome + "_p1", (.6, -.05, .93), .17, .16, (150, 80, 50), r)
    ch = B.raiz(nome + "_chal", (-.6, -.05, .93), pai=r)
    B.torno(nome + "_chal_c", [(0, 0), (.14, 0), (.16, .1), (.1, .2), (.03, .24), (0, .24)], B.toon((60, 60, 70), "chaleira", brilho=1.3), ch, (0, 0, 0), .006, 18)
    B.tubo(nome + "_chal_b", [(.12, 0, .1), (.25, 0, .2)], .02, B.toon((60, 60, 70), "chaleira", brilho=1.3), ch)
    B.esfera(nome + "_vapor", .15, B.toon((240, 240, 245), "vapor", sombra=(.7, .72, .8)), ch, (.33, 0, .35), esp=.01, seg=12)
    return r


def taverna_cozinha():
    pal = B.P(); random.seed(15)
    B.sala(parede=(200, 170, 128), lambri=(100, 60, 35), piso="pedra", teto="vigas", alt=3.9, y1=5.0,
           cor_piso=((150, 122, 92), (132, 104, 78)), cor_teto=(170, 140, 105), tex_parede=B.tex_ruido((200, 170, 128), .16, 1.4))
    MD, ME, MC = pal["madeira"], pal["madeira_esc"], pal["madeira_cl"]
    # balcao
    B.caixa("balc_f", (5.6, .6, 1.05), MD, loc=(0, 3.0, .525), esp=.014)
    for k in range(6): B.caixa(f"balc_pn{k}", (.7, .04, .65), ME, loc=(-2.3 + k * .92, 2.69, .5), esp=.008)
    B.caixa("balc_t", (5.9, .85, .08), MC, loc=(0, 3.05, 1.09), esp=.01)
    B.caixa("balc_r", (5.6, .06, .08), pal["latao"], loc=(0, 2.62, .25), esp=.006)
    for k, x in enumerate((-2.0, -.9, .3, 1.5, 2.3)): caneca(f"can{k}", (x, 2.95 + (k % 2) * .1, 1.13))
    B.torno("jarra", [(0, 0), (.1, 0), (.12, .18), (.07, .3), (.09, .34), (0, .34)], B.toon((200, 120, 70), "barro"), loc=(-1.4, 3.15, 1.13), esp=.008, seg=16)
    B.luminaria("vela_b", "vela", (.9, 3.1, 1.13), dia=40, noite=220)
    for k in range(3): B.cilindro(f"prato{k}", .14, .02, B.toon((235, 232, 220), "louca_t"), loc=(2.0, 3.2, 1.14 + k * .02), esp=.004, seg=20)
    for k, x in enumerate((-2.0, 0, 2.0)):
        bq = B.raiz(f"banq{k}", (x, 2.3, 0))
        B.cilindro(f"banq{k}_a", .2, .06, MC, bq, (0, 0, .72), .008, 16)
        for j in range(3): B.tubo(f"banq{k}_p{j}", [(cos(j * 2.1) * .12, sin(j * 2.1) * .12, .7), (cos(j * 2.1) * .2, sin(j * 2.1) * .2, 0)], .025, ME, bq)
    # prateleiras com garrafas na parede do fundo
    cores = [(40, 110, 60), (110, 60, 30), (200, 210, 200), (120, 30, 40), (180, 140, 50)]
    for k, z in enumerate((1.5, 2.1, 2.7)):
        B.caixa(f"prat{k}", (6.2, .35, .05), ME, loc=(0, 4.8, z), esp=.008)
        for j in range(15):
            x = -2.9 + j * .41 + random.uniform(-.05, .05)
            if random.random() < .82: garrafa(f"gar{k}{j}", (x, 4.8, z + .025), random.choice(cores), random.uniform(.25, .36))
    placa_txt("placa", "TAVERNA DO PORTO", (0, 4.88, 3.35), 0, 3.2, .45, (110, 50, 30), (245, 215, 140), .22)
    for k, x in enumerate((-2.4, 2.4)):
        B.caixa(f"supB{k}", (.9, .6, .3), ME, loc=(x, 4.55, .15), esp=.01)
        B.barril(f"barD{k}", (x, 4.55, .3), 90, .3, .8, deitado=True)
        B.tubo(f"torn{k}", [(x, 4.1, .62), (x, 4.0, .62), (x, 4.0, .52)], .02, pal["latao"])
    # penduricalhos nas vigas
    for k, x in enumerate((-4.0, -1.6, 1.6, 4.0)):
        if k % 2 == 0:
            B.tubo(f"cord{k}", [(x, 2.0, 3.8), (x, 2.0, 3.2)], .01, pal["corda"])
            B.esfera(f"presunto{k}", .16, B.toon((170, 85, 60), "presunto"), loc=(x, 2.0, 2.95), esc=(1, 1, 1.7), esp=.01, seg=14)
        else:
            for j in range(5): B.esfera(f"cebola{k}{j}", .07, B.toon((210, 160, 90), "cebola"), loc=(x + (j % 2) * .07, 2.0, 3.6 - j * .14), esp=.006, seg=10)
            B.tubo(f"restia{k}", [(x, 2.0, 3.8), (x, 2.0, 3.0)], .012, pal["corda"])
    for s in (-1, 1): B.luminaria(f"lamp{s}", "lampiao", (s * 1.2, 1.6, 3.0), dia=40, noite=300)
    # cozinha (direita)
    fogao_lenha("fogao", (6.0, 4.3, 0))
    B.caixa("coifa", (2.4, 1.2, .5), TJ_coifa(), loc=(6.0, 4.4, 3.1), esp=.012)
    for k in range(8): B.cilindro(f"lenha{k}", .07, .6, pal["madeira"], loc=(7.55, 2.5 + (k % 4) * .15, .07 + (k // 4) * .13), esp=.006, seg=10, rot=(90, 0, 0))
    gr = B.raiz("gancheira", (7.95, 3.3, 2.4), -90)
    B.caixa("ganch_b", (1.6, .05, .08), ME, gr, (0, 0, 0), .006)
    for k in range(4):
        B.tubo(f"ganch{k}", [(-.6 + k * .4, -.04, 0), (-.6 + k * .4, -.08, -.15)], .008, pal["ferro"], gr)
        p = B.raiz(f"frig{k}", (-.6 + k * .4, -.1, -.45), pai=gr); p.rotation_euler = (radians(90), 0, 0)
        B.cilindro(f"frig{k}_c", .16 - k * .015, .05, B.toon((60, 60, 65), "frigideira", brilho=1.25), p, (0, 0, 0), .006, 18)
        B.tubo(f"frig{k}_cb", [(0, .14, 0), (0, .35, 0)], .015, ME, p)
    B.mesa("mesa_coz", (6.4, 2.6, 0), 0, 1.3, .7, .85, ME)
    for k in range(3): B.esfera(f"pao{k}", .1, B.toon((210, 150, 80), "pao"), loc=(6.0 + k * .25, 2.6, .95), esc=(1.6, 1, .7), esp=.008, seg=12)
    for k, c in enumerate(((220, 60, 40), (240, 180, 40), (90, 150, 60))): B.esfera(f"leg{k}", .06, B.toon(c, f"leg{c}"), loc=(6.8 + k * .1, 2.45 + (k % 2) * .1, .93), esp=.005, seg=10)
    B.caixa("tabua_c", (.4, .25, .03), MC, loc=(6.7, 2.75, .9), esp=.004)
    B.luminaria("aran_coz", "arandela", (4.6, 4.9, 2.3), dia=30, noite=220)
    # salao (esquerda)
    for k, (x, y) in enumerate(((-6.3, 3.4), (-6.3, .2))):
        B.mesa(f"mesa{k}", (x, y, 0), 0, 1.4, .9, .78, ME)
        for j, (dx, dy) in enumerate(((-.5, -.75), (.5, -.75), (-.5, .75), (.5, .75))):
            bq = B.raiz(f"tb{k}{j}", (x + dx, y + dy, 0)); B.cilindro(f"tb{k}{j}_a", .18, .05, MC, bq, (0, 0, .46), .006, 14)
            for i in range(3): B.tubo(f"tb{k}{j}_p{i}", [(cos(i * 2.1) * .1, sin(i * 2.1) * .1, .44), (cos(i * 2.1) * .17, sin(i * 2.1) * .17, 0)], .02, ME, bq)
        caneca(f"cm{k}a", (x - .3, y, .82)); caneca(f"cm{k}b", (x + .25, y + .1, .82))
        B.luminaria(f"vela_m{k}", "vela", (x, y - .1, .82), dia=30, noite=200)
    B.janela("janE", (-7.98, 3.6, 2.0), 90, 1.2, 1.6, cortina=(150, 90, 40))
    B.janela("janD", (7.98, .6, 2.0), -90, 1.2, 1.6, cortina=(150, 90, 40))
    for k, (x, y, z) in enumerate(((-4.9, 4.4, 0), (-4.3, 4.5, 0), (-4.6, 4.45, .85))): B.barril(f"barP{k}", (x, y, z), k * 25)
    for k, (x, y) in enumerate(((-3.4, 4.4), (-3.0, 4.6))):
        B.esfera(f"saco{k}", .3, B.toon((215, 195, 155), "saco"), loc=(x, y, .3), esc=(1, .9, 1.2), esp=.012, seg=14)
        B.esfera(f"saco{k}_n", .08, B.toon((215, 195, 155), "saco"), loc=(x, y, .66), esp=.006, seg=10)
    B.caixote("cx0", (-7.2, 1.8, 0), 10, .6)
    # 1o plano
    x, y = fp("frente", 1.5, .6); B.mesa("fp_mesa", (x + .4, y, 0), 0, 1.1, .7, .78, ME)
    caneca("fp_can", (x + .05, y - .05, .82)); B.cilindro("fp_prato", .15, .02, B.toon((235, 232, 220), "louca_t"), loc=(x + .35, y + .1, .83), esp=.004, seg=20)
    B.esfera("fp_pao", .09, B.toon((210, 150, 80), "pao"), loc=(x + .35, y + .1, .88), esc=(1.6, 1, .7), esp=.008, seg=12)
    x, y = fp("frente", 1.5, -.55); B.barril("fp_bar", (x, y, 0), 15)
    x, y = fp("direita", 1.5, .5); B.esfera("fp_saco", .3, B.toon((215, 195, 155), "saco"), loc=(x, y, .3), esc=(1, .9, 1.2), esp=.012, seg=14)
    B.torno("fp_cesto", [(0, 0), (.15, 0), (.22, .25), (0, .25)], B.toon((190, 150, 90), "cesto", tex=B.tex_listras((190, 150, 90), (160, 120, 70), 20)), loc=(x - .35, y + .15, 0), esp=.008, seg=16)
    x, y = fp("esquerda", 1.5, -.5); B.barril("fp_barE", (x, y, 0), 0, .3, .8)
    B.luz_geral(sol=2.8, sol_rot=(55, -8, -40), fill=220, mundo=(90, 70, 55))


def TJ_coifa():
    return B.toon((175, 85, 60), "tijolo_coifa", tex=B.tex_tijolo((175, 85, 60), (150, 72, 50), (215, 205, 185), 5, .5, .25, .04, "xz"))


CENARIOS = {"mina": (mina, None, None), "estacao_trem": (estacao_trem, None, None), "tribunal": (tribunal, None, None),
            "sala_aula": (sala_aula, None, CAL_AULA), "taverna_cozinha": (taverna_cozinha, None, None)}

if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    pasta = args[0] if args else "placas"
    nomes = list(CENARIOS) if len(args) < 2 or args[1] == "todos" else args[1].split(",")
    so = args[2].split(",") if len(args) > 2 else None
    import time
    for n in nomes:
        t = time.time(); f, ang, cal = CENARIOS[n]
        B.render_placas(n, f, ang, cal, pasta, so_angulos=so)
        print(f"TEMPO {n} {time.time() - t:.0f}s", flush=True)
