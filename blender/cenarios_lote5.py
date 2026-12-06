"""Lote 5 (06/12/2026): cenarios do Fato Chocante longo "R$ 1 a cada segundo" - quarto (apartamento atual, noite).
Uso: PLACA_FORMATO=16x9 python3 cenarios_lote5.py <pasta_saida> quarto [angulo1,angulo2]   (PLACA_ESC=0.25 = teste rapido)
Requer biblioteca_3d.py na mesma pasta.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import biblioteca_3d as B


def cama(nome, loc, l=1.6, c=2.05):
    pal = B.P(); r = B.raiz(nome, loc)
    B.caixa(nome + "_base", (l + .1, c, .32), B.toon((70, 72, 84), "box_cama"), r, (0, 0, .2), .012)
    B.caixa(nome + "_colchao", (l, c - .05, .22), B.toon((240, 240, 235), "colchao"), r, (0, 0, .47), .02)
    B.caixa(nome + "_cabeceira", (l + .3, .1, 1.1), B.toon((95, 110, 140), "cabeceira", tex=B.tex_listras((95, 110, 140), (82, 96, 124), 14)), r, (0, c / 2 + .02, .65), .02)
    ED = B.toon((60, 90, 150), "edredom", tex=B.tex_ruido((60, 90, 150), .1, 3))
    B.caixa(nome + "_edredom", (l + .08, c * .62, .08), ED, r, (0, -c * .19, .6), .03)
    B.caixa(nome + "_dobra", (l + .08, .25, .1), B.toon((235, 235, 245), "lencol"), r, (0, c * .12, .6), .03)
    for s in (-1, 1): B.esfera(f"{nome}_trav{s}", .3, B.toon((245, 245, 240), "travesseiro"), r, (s * l / 4, c / 2 - .3, .66), (1.25, .7, .35), .014)
    return r


def criado(nome, loc, abajur=True):
    pal = B.P(); r = B.raiz(nome, loc)
    B.caixa(nome + "_m", (.5, .42, .55), pal["madeira_cl"], r, (0, 0, .275), .01)
    B.caixa(nome + "_g", (.44, .02, .18), pal["madeira"], r, (0, -.21, .38), .006)
    if abajur:
        B.cilindro(nome + "_ab_b", .08, .3, B.toon((230, 225, 210), "abajur_base"), r, (0, 0, .7), .008, 20)
        LZ = B.emissivo((255, 214, 150), 1.5, "cupula", noite=((255, 196, 120), 4.0))
        B.cilindro(nome + "_ab_c", .2, .24, LZ, r, (0, 0, .95), 0, 24, r2=.13)
        B.luz_ponto(nome + "_luz", (0, -.25, 1.0), 15, 160, cor=(1, .76, .48), pai=r, raio=.2)
    return r


def celular(nome, loc, rz=0):
    r = B.raiz(nome, loc, rz)
    B.caixa(nome + "_c", (.08, .16, .012), B.toon((25, 25, 30), "celular"), r, (0, 0, 0), .004)
    T = B.emissivo((150, 205, 255), 2.0, "tela_cel", noite=((150, 205, 255), 4.0))
    B.caixa(nome + "_t", (.07, .145, .002), T, r, (0, 0, .007), 0)
    B.luz_ponto(nome + "_luz", (0, 0, .15), 2, 25, cor=(.6, .8, 1), pai=r, raio=.05)
    return r


def quarto():
    """quarto de apartamento atual: cama de casal no centro da parede do fundo, criados com abajur, janela com a cidade."""
    pal = B.P()
    B.sala(parede=(205, 200, 190), lambri=None, piso="tabua", teto="liso", x0=-4.5, x1=4.5, y0=-5, y1=3.6, alt=2.9,
           cor_piso=((170, 125, 85), (120, 82, 52)), cor_teto=(235, 232, 225), cornija=False)
    B.caixa("rodape", (9, .04, .1), B.toon((240, 238, 230), "rodape"), loc=(0, 3.58, .05), esp=.005)
    cama("cama", (0, 2.55, 0))
    celular("celular", (.25, 2.0, .65), 20)
    criado("criado_e", (-1.15, 3.3, 0)); criado("criado_d", (1.15, 3.3, 0))
    B.quadro("quadro", (0, 3.6, 1.85), 0, 1.3, .6, (60, 110, 150), moldura=B.toon((30, 30, 34), "moldura_preta"))
    B.janela("janela", (-3.0, 3.62, 1.5), 0, 1.4, 1.5, cortina=(70, 80, 100), moldura=B.toon((235, 235, 232), "esquadria"))
    B.armario("guarda_roupa", (3.4, 3.3, 0), 0, 1.6, .55, 2.3, frascos=False, vidro=False)
    B.tapete("tapete", (0, 1.0, 0), 90, 1.4, 2.6, (150, 150, 160), (110, 110, 122))
    B.cadeira("cadeira", (-3.4, 1.4, 0), 70, estofado=(180, 90, 60))
    B.luz_geral(sol=1.6, fill=120, mundo=(60, 62, 70), lua=.5)


ANG_QUARTO = dict(B.ANG_PADRAO, cama=((.9, .3, 1.75), (0.0, 2.6, .55)))
CAL_QUARTO = dict(B.CAL_PADRAO, cama=[(-1.1, 1.2), (1.1, 1.2), (-1.0, .8), (1.0, .8)])
CENARIOS = {"quarto": (quarto, ANG_QUARTO, CAL_QUARTO)}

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
