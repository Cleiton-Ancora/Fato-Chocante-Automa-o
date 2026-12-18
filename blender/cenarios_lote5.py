"""Lote 5 (06/12/2026): cenarios do Fato Chocante longo "R$ 1 a cada segundo" (Brasil de hoje): quarto, padaria, agencia,
sala_mae, concessionaria, apto_novo, predio_rua.
Uso: PLACA_FORMATO=16x9 python3 cenarios_lote5.py <pasta_saida> quarto [angulo1,angulo2]   (PLACA_ESC=0.25 = teste rapido)
Requer biblioteca_3d.py na mesma pasta.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import biblioteca_3d as B
import cenarios_lote3 as L3
from math import radians, sin, cos, pi
import random
M, cache = L3.M, L3.cache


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


def letreiro(nome, txt, loc, l, cor=(98, 40, 200), cor_txt=(255, 255, 255), tam=.32, a=.55):
    r = B.raiz(nome, loc)
    B.caixa(nome + "_p", (l, .08, a), B.emissivo(cor, 1.0, f"letr{cor}", noite=(cor, 1.6)), r, (0, 0, 0), .01)
    B.texto(nome + "_t", txt, tam, B.emissivo(cor_txt, 1.2, f"letr_t{cor_txt}", hora=False), r, (0, -.06, 0))
    return r


def pao(nome, loc, pai=None, tipo=0):
    c = [(205, 150, 80), (180, 110, 55), (225, 180, 110)][tipo % 3]
    return B.esfera(nome, .09, M(c, f"pao{c}"), pai, loc, (1.6, .8, .55), .006, 12)


def padaria():
    """padaria de bairro: balcao de vidro com paes e doces, caixa, prateleira de paes, cafeteira, letreiro."""
    pal = B.P()
    B.sala(parede=(245, 225, 185), lambri=(200, 70, 50), piso="xadrez", teto="liso", alt=3.4, cor_piso=((235, 230, 220), (190, 60, 50)),
           cor_teto=(250, 248, 240), cornija=False, tex_parede=B.tex_tijolo((245, 228, 190), (238, 220, 180), (210, 195, 160), 1, .3, .15, .01, plano="xz"))
    letreiro("letr", "PADARIA PÃO DOURADO", (0, 3.85, 2.9), 5.2, (190, 50, 40), (255, 235, 170))
    # prateleira de paes no fundo
    for k, z in enumerate((1.1, 1.55, 2.0)):
        B.caixa(f"prat{k}", (4.4, .4, .04), pal["madeira"], loc=(0, 3.7, z), esp=.008)
        for j in range(16): pao(f"p{k}_{j}", (-2.0 + j * .27, 3.65, z + .07), tipo=j + k)
    for k in range(3):
        B.cilindro(f"cesto{k}", .3, .25, M((190, 140, 80), "vime"), loc=(-1.4 + k * 1.4, 3.6, .55), esp=.01, seg=16)
    # balcao de vidro (frente da camera)
    VD = M((210, 235, 245), "vidro_balcao", brilho=1.4)
    for k, x in enumerate((-2.6, 2.6)):
        b = B.raiz(f"balcao{k}", (x, 1.4, 0))
        B.caixa(f"balcao{k}_b", (2.6, .8, .55), M((235, 235, 232), "balcao_base"), b, (0, 0, .28), .01)
        B.caixa(f"balcao{k}_v", (2.6, .8, .5), VD, b, (0, 0, .82), .01)
        B.caixa(f"balcao{k}_t", (2.66, .86, .04), M((90, 90, 95), "balcao_topo"), b, (0, 0, 1.08), .006)
        for j in range(10):
            cc = [(240, 200, 120), (120, 70, 40), (250, 240, 230), (230, 120, 140)][j % 4]
            B.esfera(f"doce{k}_{j}", .08, M(cc, f"doce{cc}"), b, (-1.1 + j * .24, -.05, .66), (1.2, 1.2, .6), .006, 10)
    caixa_reg = B.raiz("caixa_reg", (2.2, 1.3, 1.1))
    B.caixa("caixa_reg_b", (.45, .4, .2), M((50, 52, 60), "caixa_reg"), caixa_reg, (0, 0, .1), .008)
    B.caixa("caixa_reg_t", (.3, .03, .2), B.emissivo((120, 220, 140), 1.2, "visor"), caixa_reg, (0, -.1, .3), 0, rot=(-15, 0, 0))
    cf = B.raiz("cafeteira", (-3.6, 3.6, 1.1))
    B.caixa("cafe_c", (.7, .45, .6), M((180, 30, 35), "cafeteira", brilho=1.3), cf, (0, 0, .3), .01)
    for k in range(4): B.cilindro(f"xic{k}", .05, .07, pal["branco"], cf, (-.25 + k * .17, -.1, .64), .004, 12)
    for i, x in enumerate((-2.2, 0, 2.2)): B.luminaria(f"pend{i}", "pendente", (x, 1.0, 3.4), dia=60, noite=260)
    for k in range(3): B.cadeira(f"banq{k}", (-5.5 + k * .9, -.2, 0), 0, estofado=(200, 60, 50))
    B.caixa("bancada_jan", (3.0, .4, .05), pal["madeira"], loc=(-4.6, .3, 1.05), esp=.008)
    B.luz_geral(sol=2.6, fill=240, mundo=(110, 100, 90))


def agencia():
    """agencia bancaria moderna: guiches com monitores, mesa do gerente, logo roxo, plantas, porta giratoria de vidro."""
    pal = B.P()
    B.sala(parede=(238, 236, 232), lambri=None, piso="xadrez", teto="liso", alt=3.6, cor_piso=((215, 215, 218), (200, 200, 205)),
           cor_teto=(248, 248, 246), cornija=False)
    B.caixa("faixa_roxa", (16, .05, .5), M((98, 40, 200), "roxo_banco"), loc=(0, 3.93, 2.6), esp=0)
    letreiro("logo", "MEU BANCO", (0, 3.85, 2.6), 3.2, (98, 40, 200))
    for i, x in enumerate((-3.0, -1.0, 1.0, 3.0)):
        g = B.raiz(f"guiche{i}", (x, 3.0, 0))
        B.caixa(f"guiche{i}_b", (1.7, .7, 1.1), M((235, 235, 240), "guiche"), g, (0, 0, .55), .01)
        B.caixa(f"guiche{i}_v", (1.7, .03, .7), M((200, 225, 240), "vidro_guiche", brilho=1.4), g, (0, -.3, 1.45), 0)
        L3.monitor(f"guiche{i}_mon", (0, .1, 1.1), 180, g, (140, 110, 230))
        B.caixa(f"guiche{i}_n", (.4, .05, .25), B.emissivo((255, 255, 255), 1.0, "num_guiche"), g, (0, -.3, 2.0), 0)
    L3.estacao("gerente", (-5.2, 1.0, 0), 90, (98, 40, 200), (140, 110, 230), grafico=True, cadeira=False)
    L3.cadeira_esc("cad_ger", (-5.9, 1.0, 0), 90, (60, 40, 120))
    for k in range(2): L3.cadeira_esc(f"cad_cli{k}", (-4.3, .6 + k * .8, 0), -90, (80, 80, 90))
    L3.estacao("gerente2", (5.2, 1.0, 0), -90, (98, 40, 200), (140, 110, 230), cadeira=False)
    L3.cadeira_esc("cad_ger2", (5.9, 1.0, 0), -90, (60, 40, 120))
    for k, x in enumerate((-6.8, 6.8)): L3.planta_alta(f"planta{k}", (x, 3.2, 0))
    for k in range(5): B.cilindro(f"fila_p{k}", .03, 1.0, M((180, 182, 188), "inox", brilho=1.3), loc=(-2 + k * 1.0, -.2, .5), esp=.004, seg=10)
    B.caixa("fila_fita", (4.0, .02, .06), M((98, 40, 200), "roxo_banco"), loc=(0, -.2, .95), esp=0)
    for i, x in enumerate((-4, 0, 4)): B.caixa(f"lum{i}", (2.0, .4, .05), B.emissivo((255, 252, 240), 2.0, "painel_led", noite=((255, 250, 235), 3.0)), loc=(x, 1.0, 3.57), esp=0)
    B.luz_geral(sol=2.4, fill=300, mundo=(120, 120, 130))


def sala_mae():
    """sala simples de casa de periferia: sofa com manta, TV no rack, telefone fixo, quadro de santo, janela com grade."""
    pal = B.P()
    B.sala(parede=(225, 205, 160), lambri=None, piso="xadrez", teto="liso", alt=2.8, x0=-5, x1=5, y0=-5, y1=3.4,
           cor_piso=((190, 150, 120), (170, 130, 100)), cor_teto=(245, 240, 230), cornija=False)
    sf = B.raiz("sofa", (-.6, 2.7, 0))
    SF = M((120, 80, 60), "sofa", tex=B.tex_ruido((120, 80, 60), .08, 4))
    B.caixa("sofa_b", (2.4, .9, .45), SF, sf, (0, 0, .25), .03); B.caixa("sofa_e", (2.4, .25, .55), SF, sf, (0, .35, .7), .03)
    for s in (-1, 1): B.caixa(f"sofa_br{s}", (.22, .9, .35), SF, sf, (s * 1.2, 0, .55), .03)
    B.caixa("manta", (.9, .95, .03), M((210, 60, 60), "manta", tex=B.tex_listras((210, 60, 60), (240, 200, 80), 10)), sf, (.5, 0, .49), .01)
    for s in (-1, 1): B.esfera(f"almof{s}", .2, M((230, 190, 90), "almofada"), sf, (s * .8, .2, .65), (1.2, .5, 1), .01)
    rk = B.raiz("rack", (3.0, 2.0, 0), -90)
    B.caixa("rack_c", (1.6, .45, .5), pal["madeira"], rk, (0, 0, .25), .01)
    B.caixa("tv", (1.1, .06, .65), M((25, 25, 30), "tv"), rk, (0, 0, .9), .008)
    B.caixa("tv_t", (1.02, .02, .57), B.emissivo((120, 170, 230), 1.0, "tela_tv", noite=((140, 180, 240), 2.2)), rk, (0, -.04, .9), 0)
    mt = B.raiz("mesinha", (-2.9, 2.9, 0))
    B.caixa("mesinha_t", (.5, .4, .7), pal["madeira_cl"], mt, (0, 0, .35), .01)
    B.caixa("tel_base", (.22, .18, .07), M((200, 40, 40), "telefone"), mt, (0, 0, .74), .01)
    B.capsula("tel_fone", .03, .2, M((200, 40, 40), "telefone"), mt, (0, 0, .82), (1, 1, 1)).rotation_euler = (0, radians(90), 0)
    B.quadro("santo", (-.6, 3.4, 1.85), 0, .5, .65, (70, 110, 170), retrato=True)
    B.janela("jan", (-3.4, 3.42, 1.5), 0, 1.2, 1.1, cortina=(230, 210, 150), moldura=M((235, 235, 230), "esq_branca"))
    for k in range(6): B.caixa(f"grade{k}", (.03, .05, 1.1), pal["ferro"], loc=(-3.9 + k * .2, 3.3, 1.5), esp=0)
    B.tapete("tapete", (-.3, 1.3, 0), 0, 1.8, 1.4, (60, 110, 90), (200, 170, 90))
    L3.planta_alta("planta", (2.8, 3.0, 0), 1.0)
    B.luminaria("lustre", "pendente", (0, 1.2, 2.8), dia=50, noite=240)
    B.luz_geral(sol=2.6, fill=220, mundo=(105, 95, 85))


def concessionaria():
    """showroom: carros novos no piso brilhante, fachada de vidro ao fundo, letreiro e balcao de vendas."""
    pal = B.P()
    B.ceu(dia=((225, 235, 245), (110, 160, 225)), dist=50, larg=140, alt=70); B.sol_lua((-20, 46, 20), 2.6)
    B.sala(parede=(240, 240, 242), lambri=None, piso="liso", teto="liso", alt=4.6, cor_piso=((230, 232, 236), (230, 232, 236)),
           cor_teto=(245, 245, 246), cornija=False, y1=7.0, vaos_fundo=[(0, .2, 13.0, 3.8)])
    for k in range(9): B.caixa(f"mont{k}", (.08, .14, 3.8), M((60, 62, 70), "esquadria_esc"), loc=(-6.5 + k * 1.625, 7.0, 2.1), esp=.006)
    letreiro("letr", "AUTO PREMIUM", (0, 6.9, 4.3), 4.6, (25, 25, 30), (230, 200, 90))
    L3.carro("car0", (-3.6, 3.6, 0), 25, (200, 30, 30)); L3.carro("car1", (3.6, 3.6, 0), -25, (25, 25, 30))
    L3.carro("car2", (0, 5.6, 0), 90, (235, 235, 240))
    for k, x in enumerate((-3.4, 3.4)): B.cilindro(f"plat{k}", 2.4, .06, M((70, 72, 80), "plataforma", brilho=1.3), loc=(x, 3.6, .03), esp=.008, seg=40)
    bl = B.raiz("balcao", (-6.2, -1.2, 0), 90)
    B.caixa("balcao_c", (2.0, .7, 1.0), M((30, 30, 34), "balcao_preto"), bl, (0, 0, .5), .01)
    L3.monitor("balcao_mon", (0, .1, 1.0), 180, bl)
    for k in range(2): L3.planta_alta(f"planta{k}", (6.8 * (1 if k else -1), 6.2, 0))
    B.caixa("faixa_oferta", (3.0, .04, .5), M((230, 200, 60), "faixa_oferta"), loc=(5.6, 6.95, 3.3), esp=0)
    B.luz_geral(sol=3.0, fill=300, mundo=(130, 135, 150))


def apto_novo():
    """sala do apartamento novo, vazia: piso claro, porta de vidro aberta para a varanda e o mar; porta de entrada a direita."""
    pal = B.P()
    B.ceu(dia=((250, 220, 180), (90, 160, 230)), noite=((40, 50, 105), (8, 12, 36)), dist=60, larg=160, alt=80)
    B.sol_lua((-22, 56, 20), 2.6)
    B.mar(y0=14, y1=70, z=.25, cor=(40, 120, 180))
    B.sala(parede=(242, 240, 235), lambri=None, piso="tabua", teto="liso", alt=3.0, y1=3.8,
           cor_piso=((215, 195, 165), (200, 180, 150)), cor_teto=(250, 250, 248), cornija=False, vaos_fundo=[(-1.0, 0, 6.0, 2.6)])
    for k in range(5): B.caixa(f"esq{k}", (.07, .1, 2.6), M((40, 42, 48), "esq_preta"), loc=(-4.0 + k * 1.5, 3.85, 1.3), esp=.004)
    B.caixa("varanda_piso", (6.4, 2.0, .1), M((200, 200, 198), "varanda"), loc=(-1.0, 4.9, -.05), esp=0)
    for k in range(13): B.cilindro(f"guarda{k}", .02, 1.0, M((200, 202, 210), "inox", brilho=1.3), loc=(-4.0 + k * .5, 5.85, .5), esp=0, seg=8)
    B.caixa("guarda_t", (6.4, .06, .05), M((200, 202, 210), "inox", brilho=1.3), loc=(-1.0, 5.85, 1.0), esp=0)
    B.caixa("vidro_guarda", (6.4, .02, .9), M((200, 225, 240), "vidro_guarda", brilho=1.4), loc=(-1.0, 5.83, .5), esp=0)
    B.porta("porta_ent", (5.0, -1.0, 0), 90, 1.0, 2.2, cor=(110, 80, 55))
    for k in range(4): B.caixa(f"caixa{k}", (.6, .5, .45), M((190, 150, 100), "papelao"), loc=(3.6 + (k % 2) * .7, 2.8 - (k // 2) * .6, .23 + (k // 2) * 0), esp=.01)
    B.caixa("colchao_chao", (1.4, 1.9, .2), M((240, 240, 235), "colchao"), loc=(-3.8, .6, .1), esp=.03)
    B.luz_geral(sol=3.0, fill=260, mundo=(120, 125, 140))


def predio_rua():
    """frente do predio de apartamentos a beira-mar: portao, guarita, calcada, poste e carros (externo)."""
    pal = B.P()
    B.ceu(dia=((250, 215, 170), (95, 160, 230)), noite=((40, 45, 100), (6, 8, 26)), dist=60, larg=160, alt=90); B.sol_lua((16, 56, 34), 2.6)
    B.chao("concreto", -40, 40, -10, 50, (150, 150, 146))
    B.caixa("asfalto", (60, 7, .1), M((58, 60, 66), "asfalto", tex=B.tex_ruido((58, 60, 66), .12, 3)), loc=(0, -3.0, -.04), esp=0)
    L3.predio("pred", (0, 4.5, 0), 0, 12, 10, 30, (225, 220, 210), acesas=.6, vidro=True)
    L3.predio("viz0", (-13, 6, 0), 0, 9, 8, 22, (180, 185, 195), acesas=.5); L3.predio("viz1", (13, 6, 0), 0, 9, 8, 26, (200, 190, 170), acesas=.5)
    for k in range(17): B.cilindro(f"grade{k}", .025, 2.2, pal["ferro"], loc=(-8 + k * 1.0, 3.2, 1.1), esp=0, seg=8)
    B.caixa("grade_t", (16.2, .06, .06), pal["ferro"], loc=(0, 3.2, 2.2), esp=0)
    B.caixa("portao", (2.6, .08, 2.3), M((60, 62, 70), "portao", tex=B.tex_listras((60, 62, 70), (45, 47, 55), 14)), loc=(0, 3.2, 1.15), esp=.008)
    gt = B.raiz("guarita", (3.4, 3.6, 0))
    B.caixa("guarita_c", (1.6, 1.4, 2.4), M((225, 220, 210), "guarita"), gt, (0, 0, 1.2), .01)
    B.caixa("guarita_v", (1.2, .04, .8), B.emissivo((255, 230, 170), .6, "guarita_luz", noite=((255, 225, 160), 2.5)), gt, (0, -.72, 1.5), 0)
    letreiro("nome_pred", "RESIDENCIAL MIRANTE DO MAR", (0, 4.3, 2.9), 5.2, (40, 60, 90), (240, 220, 160), .26, .5)
    for k, x in enumerate((-6.5, 6.5)): L3.poste_mod(f"poste{k}", (x, .4, 0), 180)
    for k, x in enumerate((-5.5, 5.5)): L3.arvore(f"arv{k}", (x, 2.2, 0), 3.0, 1.3)
    L3.carro("car0", (-4.5, -2.0, 0), 0, (230, 230, 225)); L3.carro("car1", (6.0, -3.8, 0), 180, (40, 90, 200), farol=True)
    B.luz_geral(sol=2.8, fill=220, mundo=(120, 125, 150))


ANG_EXT = {"frente": ((0.0, -6.5, 1.6), (0.0, 4.0, 2.6)),
           "direita": ((4.4, -5.6, 1.5), (7.0, 4.0, 2.4)),
           "esquerda": ((-4.4, -5.6, 1.5), (-7.0, 4.0, 2.4))}
CAL_EXT = {"frente": [(-1.6, 0.5), (1.6, 0.5), (-2.6, 2.4), (2.4, 2.2)],
           "direita": [(5.4, 0.6), (6.6, 1.6), (4.6, 2.2), (5.0, -1.0)],
           "esquerda": [(-5.4, 0.6), (-6.6, 1.6), (-4.6, 2.2), (-5.0, -1.0)]}


ANG_QUARTO = dict(B.ANG_PADRAO, cama=((.9, .3, 1.75), (0.0, 2.6, .55)))
CAL_QUARTO = dict(B.CAL_PADRAO, cama=[(-1.1, 1.2), (1.1, 1.2), (-1.0, .8), (1.0, .8)])
CENARIOS = {"quarto": (quarto, ANG_QUARTO, CAL_QUARTO), "padaria": (padaria, None, None), "agencia": (agencia, None, None),
            "sala_mae": (sala_mae, None, None), "concessionaria": (concessionaria, None, None), "apto_novo": (apto_novo, None, None),
            "predio_rua": (predio_rua, ANG_EXT, CAL_EXT)}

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
