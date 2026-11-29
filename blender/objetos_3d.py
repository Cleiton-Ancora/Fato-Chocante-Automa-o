"""objetos_3d.py - 20 objetos genericos como figuras PNG transparentes (prop "imagem"/"objeto3d" do motor 2D).
Mesmo estilo dos fundos (toon + contorno preto, cores saturadas), fundo transparente, recortado no contorno.
Modelados em "escala de vitrine" (~0,5-1 m) para o contorno sair com a mesma espessura em todos;
a maior dimensao REAL de cada objeto (m) fica em "tamanho_real_m" no catalogo.json.
Vistas: frente / tres_quartos / lado (objetos simetricos: frente / alto).
Saida: <pasta>/<nome>_<vista>.png + <pasta>/catalogo.json
  {"<nome>": {"tamanho_real_m": a, "vistas": {"<vista>": {"arquivo", "w", "h", "base": [x, y]}}}}
  base = centro de apoio (px) na imagem recortada.
Uso: blender -b --python objetos_3d.py -- <pasta> [obj1,obj2|todos]   (nuvem: python3 objetos_3d.py <pasta>; OBJ_RES=300 teste)
"""
import sys, os, json, time, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import biblioteca_3d as B
from math import radians, sin, cos, pi
from mathutils import Vector

RES = int(os.environ.get("OBJ_RES", "1200"))
T = B.toon


def M(cor, nome, **k): return T(cor, nome, **k)


# ---------------- objetos (todos com a base em z=0, frente para -Y) ----------------
def lampiao():
    B.luminaria("lp", "lampiao", (0, 0, 0), dia=30)
    B.anel("lp_alca", .1, .014, B.P()["ferro"], loc=(0, 0, .82), rot=(90, 0, 0))

def barril(): B.barril("br", (0, 0, 0))

def caixote(): B.caixote("cx", (0, 0, 0), t=.6)

def bau():
    pal = B.P(); W = M((150, 92, 50), "bau_m", tex=B.tex_tijolo((150, 92, 50), (135, 82, 44), (80, 46, 28), 1, 3, .1, .01))
    B.caixa("bau_c", (.9, .55, .42), W, loc=(0, 0, .21), esp=.014)
    ob = B.cilindro("bau_t", .275, .9, W, None, (0, 0, .42), .014, 28, rot=(0, 90, 0)); ob.scale = (.6, 1, 1)
    F = pal["ferro"]
    for x in (-.36, 0, .36):
        B.caixa(f"bau_f{x}", (.06, .57, .44), F, loc=(x, 0, .21), esp=.006)
        B.tubo(f"bau_fa{x}", [(x, cos(radians(a)) * .285, .42 + sin(radians(a)) * .17) for a in range(0, 181, 15)], .022, F)
    B.caixa("bau_tr", (.14, .04, .16), pal["ouro"], loc=(0, -.29, .4), esp=.006)
    B.cilindro("bau_bur", .025, .05, M((20, 20, 24), "buraco"), loc=(0, -.31, .38), esp=0, rot=(90, 0, 0), seg=12)
    for s in (-1, 1): B.anel(f"bau_al{s}", .06, .012, F, loc=(s * .46, 0, .3), rot=(0, 90, 0))

def espada():
    pal = B.P(); A = M((200, 205, 220), "aco_e", brilho=1.4, sombra=(.45, .5, .65))
    bm = bmesh.new()
    pts = [(-.045, 0), (.045, 0), (.035, .78), (0, .9), (-.035, .78)]
    vs_f = [bm.verts.new((x, -.012, z)) for x, z in pts]; vs_b = [bm.verts.new((x, .012, z)) for x, z in pts]
    bm.faces.new(vs_f); bm.faces.new(list(reversed(vs_b)))
    for i in range(5): bm.faces.new((vs_f[i], vs_f[(i + 1) % 5], vs_b[(i + 1) % 5], vs_b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    B.malha("esp_l", bm, A, None, (0, 0, .3), .01, lisa=False)
    B.caixa("esp_sulco", (.012, .03, .62), M((150, 155, 175), "aco_s"), loc=(0, 0, .65), esp=0)
    B.caixa("esp_guarda", (.34, .06, .05), pal["ouro"], loc=(0, 0, .29), esp=.01)
    for s in (-1, 1): B.esfera(f"esp_gp{s}", .035, pal["ouro"], loc=(s * .18, 0, .29), esp=.006)
    B.cilindro("esp_cabo", .028, .22, M((110, 45, 35), "couro"), loc=(0, 0, .16), esp=.008, seg=16)
    for k in range(4): B.anel(f"esp_fi{k}", .03, .006, pal["ouro"], loc=(0, 0, .08 + k * .05))
    B.esfera("esp_pomo", .045, pal["ouro"], loc=(0, 0, .04), esp=.008)

def livro():
    pal = B.P(); C = M((140, 35, 40), "capa")
    B.caixa("lv_c", (.5, .36, .03), C, loc=(0, 0, .015), esp=.01)
    B.caixa("lv_p", (.48, .34, .1), M((245, 236, 210), "paginas", tex=B.tex_listras((245, 236, 210), (220, 210, 185), 60)), loc=(.01, 0, .08), esp=.008)
    B.caixa("lv_c2", (.5, .36, .03), C, loc=(0, 0, .145), esp=.01)
    B.cilindro("lv_lomb", .08, .36, C, loc=(-.25, 0, .08), esp=.01, rot=(90, 0, 0), seg=20)
    B.caixa("lv_tit", (.26, .16, .006), pal["ouro"], loc=(.04, 0, .163), esp=.004)
    B.caixa("lv_tit2", (.2, .1, .008), C, loc=(.04, 0, .165), esp=0)
    for y in (-.13, .13): B.caixa(f"lv_cant{y}", (.08, .08, .165), pal["ouro"], loc=(.22, y, .08), esp=.004)

def pergaminho():
    pal = B.P(); PP = M((236, 215, 165), "pergaminho", tex=B.tex_ruido((236, 215, 165), .12, 4))
    B.caixa("pg_f", (.5, .012, .62), PP, loc=(0, 0, .43), esp=.008)
    for z in (.1, .76):
        B.cilindro(f"pg_r{z}", .05, .56, PP, loc=(0, 0, z), esp=.01, rot=(0, 90, 0), seg=20)
        for s in (-1, 1): B.esfera(f"pg_k{z}{s}", .04, pal["madeira_esc"], loc=(s * .3, 0, z), esp=.006)
    TT = M((90, 60, 35), "tinta_pg")
    for k in range(7):
        l = random.uniform(.25, .38) if k else .22
        B.caixa(f"pg_l{k}", (l, .006, .022 if k else .04), TT, loc=(0 if k else 0, -.01, .66 - k * .065 - (.02 if k else 0)), esp=0)
    B.cilindro("pg_selo", .04, .015, M((170, 30, 35), "lacre"), loc=(.15, -.012, .2), esp=.006, rot=(90, 0, 0), seg=16)

def jornal():
    pal = B.P(); PP = M((232, 228, 214), "jornal_p")
    B.caixa("jn_f", (.56, .015, .76), PP, loc=(0, 0, .38), esp=.008, rot=(0, 0, 0))
    B.caixa("jn_dobra", (.56, .02, .006), M((190, 185, 170), "dobra"), loc=(0, -.009, .38), esp=0)
    B.texto("jn_tit", "GAZETA", .1, B.TINTA, None, (0, -.012, .69))
    B.caixa("jn_fio", (.5, .006, .008), B.TINTA, loc=(0, -.01, .63), esp=0)
    B.texto("jn_man", "EXTRA!", .085, M((170, 30, 35), "manchete"), None, (0, -.012, .57))
    B.caixa("jn_foto", (.22, .006, .17), M((120, 125, 130), "foto", tex=B.tex_ruido((120, 125, 130), .3, 8)), loc=(-.13, -.01, .41), esp=.004)
    C = M((150, 148, 140), "colunas")
    for k in range(6): B.caixa(f"jn_c{k}", (.22, .006, .014), C, loc=(.13, -.01, .49 - k * .033), esp=0)
    for k in range(5):
        for x in (-.13, .13): B.caixa(f"jn_d{k}{x}", (.22, .006, .014), C, loc=(x, -.01, .27 - k * .033), esp=0)

def saco_moedas():
    pal = B.P(); S = M((185, 150, 100), "saco", tex=B.tex_ruido((185, 150, 100), .14, 6))
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=.3)
    for v in bm.verts:
        v.co.z *= 1.0 if v.co.z < 0 else .85
        v.co.x *= 1 + .06 * sin(v.co.z * 30); v.co.y *= 1 + .06 * sin(v.co.z * 30 + 1)
        if v.co.z < -.22: v.co.z = -.22 + (v.co.z + .22) * .3
    B.malha("sc_c", bm, S, None, (0, 0, .25), .014)
    B.cilindro("sc_pesc", .1, .1, S, loc=(0, 0, .52), esp=.012, r2=.08)
    B.anel("sc_cord", .095, .02, pal["corda"], loc=(0, 0, .52))
    B.cilindro("sc_boca", .08, .12, S, loc=(0, 0, .62), esp=.012, r2=.15)
    B.texto("sc_cif", "$", .22, M((120, 80, 40), "cifrao"), None, (0, -.325, .27))
    O = pal["ouro"]
    for k, (x, y, rx) in enumerate(((.32, -.18, 0), (.42, -.05, 0), (-.34, -.2, 0), (.36, -.16, 70), (-.42, -.02, 0))):
        B.cilindro(f"sc_m{k}", .055, .018, O, loc=(x, y, .009 + (.04 if rx else 0)), esp=.006, rot=(rx, 0, 0), seg=20)

def relogio_bolso():
    pal = B.P(); O = pal["ouro"]
    B.cilindro("rb_cx", .22, .07, O, loc=(0, 0, .3), esp=.012, rot=(90, 0, 0), seg=40)
    B.cilindro("rb_mostr", .185, .02, M((250, 246, 232), "mostrador"), loc=(0, -.036, .3), esp=.004, rot=(90, 0, 0), seg=40)
    for k in range(12):
        a = 2 * pi * k / 12; l = .035 if k % 3 == 0 else .02
        B.caixa(f"rb_h{k}", (.012, .005, l), B.TINTA, loc=(sin(a) * .155, -.048, .3 + cos(a) * .155), esp=0, rot=(0, -k * 30, 0))
    B.caixa("rb_pm", (.014, .006, .12), B.TINTA, loc=(.0, -.052, .35), esp=0)
    B.caixa("rb_ph", (.016, .006, .085), B.TINTA, loc=(.03, -.054, .285), esp=0, rot=(0, -110, 0))
    B.esfera("rb_eixo", .014, O, loc=(0, -.056, .3), esp=0, seg=10)
    B.cilindro("rb_coroa", .035, .05, O, loc=(0, 0, .545), esp=.008, seg=16)
    B.anel("rb_arg", .05, .012, O, loc=(0, 0, .6), rot=(90, 0, 0))
    B.tubo("rb_cor", [(sin(t / 10 * pi) * .25 + .05 * t / 10, -.02, .62 - t * .062) for t in range(11)], .009, O)

def garrafa():
    G = M((40, 130, 70), "vidro_g", brilho=1.35)
    B.torno("gf_c", [(0, 0), (.12, 0), (.13, .02), (.13, .42), (.11, .5), (.05, .58), (.045, .72), (.05, .74), (0, .74)], G, None, (0, 0, 0), .012, 32)
    B.cilindro("gf_rolha", .04, .07, M((175, 125, 80), "rolha"), loc=(0, 0, .77), esp=.008, seg=16)
    B.cilindro("gf_rot", .133, .16, M((240, 225, 185), "rotulo"), loc=(0, 0, .24), esp=.006, seg=32)
    B.caixa("gf_rt", (.12, .02, .03), M((170, 40, 40), "rot_faixa"), loc=(0, -.13, .27), esp=0)

def frasco():
    V = M((200, 230, 240), "vidro_f", brilho=1.4, sombra=(.6, .68, .75)); L = M((90, 220, 110), "liquido", brilho=1.3)
    B.torno("fr_v", [(0, 0), (.08, 0), (.2, .08), (.24, .2), (.2, .33), (.07, .42), (.06, .62), (.075, .64), (0, .64)], V, None, (0, 0, 0), .012, 32)
    B.torno("fr_l", [(0, .001), (.085, .001), (.205, .08), (.245, .2), (.228, .26), (0, .26)], L, None, (0, 0, 0), .012, 32)
    for k, (x, z, r) in enumerate(((.05, .22, .025), (-.06, .15, .02), (.0, .3, .018))):
        B.esfera(f"fr_b{k}", r, M((200, 255, 210), "bolha", brilho=1.4), loc=(x, -.24, z), esp=0, seg=10)
    B.cilindro("fr_rolha", .055, .08, M((175, 125, 80), "rolha"), loc=(0, 0, .66), esp=.008, seg=16, r2=.065)

def vela():
    pal = B.P()
    B.torno("vl_pr", [(0, 0), (.2, 0), (.22, .03), (.2, .05), (.05, .06), (0, .06)], pal["latao"], None, (0, 0, 0), .01, 32)
    B.cilindro("vl_cop", .07, .1, pal["latao"], loc=(0, 0, .1), esp=.008, seg=24)
    B.anel("vl_alca", .07, .014, pal["latao"], loc=(.25, 0, .07), rot=(90, 0, 0))
    B.cilindro("vl_c", .055, .42, pal["branco"], loc=(0, 0, .36), esp=.01, seg=24)
    for k, (a, l) in enumerate(((20, .1), (140, .16), (250, .07))):
        B.capsula(f"vl_pg{k}", .016, l, pal["branco"], loc=(cos(radians(a)) * .055, sin(radians(a)) * .055, .56 - l / 2), esp=.006)
    B.cilindro("vl_pav", .006, .04, B.TINTA, loc=(0, 0, .59), esp=0, seg=8)
    B.esfera("vl_ch", .035, B.emissivo((255, 200, 90), 6.0, "chama", hora=False), loc=(0, 0, .64), esc=(1, 1, 1.8), esp=.008)
    B.esfera("vl_chi", .018, B.emissivo((255, 250, 220), 8.0, "chama_i", hora=False), loc=(0, -.02, .625), esc=(1, 1, 1.5), esp=0)

def bacia():
    E = M((236, 240, 242), "esmalte", brilho=1.25); A = M((40, 80, 160), "borda_az")
    B.torno("bc_c", [(0, 0), (.22, 0), (.25, .02), (.4, .18), (.42, .2), (.38, .2), (.23, .04), (0, .04)], E, None, (0, 0, 0), .012, 40)
    B.anel("bc_b", .415, .018, A, loc=(0, 0, .2))
    B.cilindro("bc_agua", .37, .01, M((110, 175, 220), "agua_b", brilho=1.3), loc=(0, 0, .14), esp=0, seg=40)

def balde():
    pal = B.P(); W = M((175, 120, 70), "balde_m", tex=B.tex_listras((175, 120, 70), (145, 95, 55), 14))
    B.torno("bd_c", [(0, 0), (.22, 0), (.27, .5), (.24, .5), (.2, .04), (0, .04)], W, None, (0, 0, 0), .012, 32)
    for z, r in ((.08, .232), (.42, .262)): B.anel(f"bd_ar{z}", r, .016, pal["ferro"], loc=(0, 0, z))
    B.tubo("bd_alca", [(cos(radians(a)) * .29, 0, .45 + sin(radians(a)) * .3) for a in range(0, 181, 12)], .012, pal["ferro"])
    B.cilindro("bd_agua", .245, .01, M((90, 160, 210), "agua_bd", brilho=1.3), loc=(0, 0, .44), esp=0, seg=32)

def roda_carroca():
    import cenarios_lote1 as L1
    r = B.raiz("rd", (0, 0, .5))
    L1.roda("rd_r", .5, r, (0, 0, 0), rot=(90, 0, 0))

def ancora():
    F = M((65, 70, 80), "ferro_anc", brilho=1.25)
    B.cilindro("an_h", .04, .9, F, loc=(0, 0, .55), esp=.012, seg=20)
    B.anel("an_ar", .08, .022, F, loc=(0, 0, 1.08), rot=(90, 0, 0))
    B.caixa("an_cep", (.5, .06, .06), M((120, 75, 45), "cepo"), loc=(0, 0, .92), esp=.01)
    for s in (-1, 1): B.esfera(f"an_cp{s}", .04, F, loc=(s * .26, 0, .92), esp=.006)
    B.tubo("an_braco", [(sin(radians(a)) * .38, 0, .42 - cos(radians(a)) * .32) for a in range(-80, 81, 8)], .038, F)
    for s in (-1, 1):
        bm = bmesh.new(); vs = [bm.verts.new(p) for p in ((0, -.03, 0), (0, .03, 0), (s * .16, -.03, .12), (s * .16, .03, .12), (s * .05, -.03, .2), (s * .05, .03, .2))]
        for f in ((0, 2, 4), (1, 5, 3), (0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 1, 0)): bm.faces.new([vs[i] for i in f])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        B.malha(f"an_unha{s}", bm, F, None, (s * .36, 0, .44), .01, lisa=False)
    B.esfera("an_base", .06, F, loc=(0, 0, .11), esp=.01)
    B.tubo("an_corda", [(.08 + .1 * sin(t * .6), -.02, 1.08 - t * .07) for t in range(10)], .018, B.P()["corda"])

def sino():
    BZ = M((200, 150, 60), "bronze", brilho=1.35)
    B.torno("sn_c", [(0, .62), (.1, .62), (.17, .58), (.2, .45), (.24, .2), (.33, .06), (.36, 0), (.33, 0), (.21, .18), (.17, .44), (.08, .58), (0, .58)], BZ, None, (0, 0, 0), .012, 40)
    for z, r in ((.12, .3), (.5, .19)): B.anel(f"sn_fx{z}", r, .012, BZ, loc=(0, 0, z))
    B.esfera("sn_bad", .06, M((90, 70, 40), "badalo"), loc=(0, 0, .05), esp=.008)
    B.cilindro("sn_has", .012, .5, M((90, 70, 40), "badalo"), loc=(0, 0, .3), esp=0)
    B.anel("sn_al", .08, .025, BZ, loc=(0, 0, .7), rot=(90, 0, 0))

def chave():
    F = M((180, 150, 80), "latao_chave", brilho=1.3)
    B.anel("ch_ar", .13, .035, F, loc=(0, 0, .82), rot=(90, 0, 0))
    B.anel("ch_ar2", .06, .02, F, loc=(0, 0, .82), rot=(90, 0, 0))
    B.esfera("ch_n", .05, F, loc=(0, 0, .66), esp=.008)
    B.cilindro("ch_h", .028, .56, F, loc=(0, 0, .36), esp=.01, seg=16)
    for k in range(3): B.anel(f"ch_an{k}", .035, .01, F, loc=(0, 0, .58 - k * .03))
    B.caixa("ch_d1", (.16, .04, .05), F, loc=(.09, 0, .11), esp=.008)
    B.caixa("ch_d2", (.1, .04, .05), F, loc=(.06, 0, .2), esp=.008)
    B.caixa("ch_d3", (.05, .04, .09), F, loc=(.15, 0, .13), esp=.008)
    B.esfera("ch_p", .03, F, loc=(0, 0, .08), esp=.006)

def lupa():
    pal = B.P(); R = pal["latao"]
    B.anel("lp_aro", .2, .03, R, loc=(0, 0, .62), rot=(90, 0, 0), n=48)
    B.cilindro("lp_v", .195, .015, M((190, 225, 245), "lente", brilho=1.45, sombra=(.6, .7, .8)), loc=(0, 0, .62), esp=0, rot=(90, 0, 0), seg=40)
    B.esfera("lp_brilho", .05, B.emissivo((255, 255, 255), 1.5, "reflexo", hora=False), loc=(-.08, -.02, .7), esc=(1, .2, .6), esp=0, seg=12)
    B.cilindro("lp_col", .04, .08, R, loc=(0, 0, .39), esp=.008, seg=16)
    B.cilindro("lp_cabo", .042, .34, pal["madeira_esc"], loc=(0, 0, .19), esp=.01, seg=16, r2=.034)
    B.esfera("lp_pt", .042, R, loc=(0, 0, .02), esp=.006)


# nome: (funcao, maior dimensao REAL em m, simetrico?)
OBJETOS = {"lampiao": (lampiao, .45, False), "barril": (barril, .9, True), "caixote": (caixote, .6, False), "bau": (bau, .8, False),
           "espada": (espada, 1.0, False), "livro": (livro, .3, False), "pergaminho": (pergaminho, .45, False), "jornal": (jornal, .55, False),
           "saco_moedas": (saco_moedas, .4, False), "relogio_bolso": (relogio_bolso, .12, False), "garrafa": (garrafa, .3, True),
           "frasco": (frasco, .2, True), "vela": (vela, .25, False), "bacia": (bacia, .4, True), "balde": (balde, .4, False),
           "roda_carroca": (roda_carroca, 1.2, False), "ancora": (ancora, 1.4, False), "sino": (sino, .4, True),
           "chave": (chave, .2, False), "lupa": (lupa, .25, False)}
# vista: (giro do objeto em graus, elevacao da camera em graus)
VISTAS = {"frente": (0, 14), "tres_quartos": (-38, 24), "lado": (-90, 14), "alto": (-20, 48)}


def render_objeto(nome, pasta):
    from PIL import Image
    f, alt_real, sim = OBJETOS[nome]
    B.nova_cena(); random.seed(3)
    f()
    pai = B.raiz("obj_raiz")
    for o in list(bpy.data.objects):
        if o is not pai and o.parent is None and o.type in ("MESH", "CURVE", "FONT", "EMPTY", "LIGHT"): o.parent = pai
    B.luz_geral(sol=3.4, sol_rot=(50, -10, -30), fill=200, mundo=(150, 150, 160), mundo_f=.8)
    B.set_hora("dia")
    for m in bpy.data.materials:   # lampadas/chamas: brilho contido (sem estourar em branco no fundo transparente)
        if m.name.startswith("lampada") and m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == "EMISSION": n.inputs[1].default_value = 1.3
    sc = B.sc; sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 8 if RES >= 800 else 1
    sc.render.resolution_x = sc.render.resolution_y = RES; sc.render.film_transparent = True
    sc.view_settings.view_transform = "Standard"; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
    cd = bpy.data.cameras.new("obj"); cd.type = "ORTHO"; cam = bpy.data.objects.new("obj_cam", cd); B.link(cam); sc.camera = cam
    os.makedirs(pasta, exist_ok=True)
    info = {"tamanho_real_m": alt_real, "vistas": {}}
    for v in (("frente", "alto") if sim else ("frente", "tres_quartos", "lado")):
        giro, elev = VISTAS[v]; pai.rotation_euler = (0, 0, radians(giro)); bpy.context.view_layer.update()
        pts = [o.matrix_world @ Vector(c) for o in bpy.data.objects if o.type in ("MESH", "CURVE", "FONT") for c in o.bound_box]
        lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
        ctr = (lo + hi) / 2; R = (hi - lo).length / 2
        cd.ortho_scale = 2 * R * 1.04; cd.clip_end = 50
        e = radians(elev); cam.location = ctr + Vector((0, -10 * cos(e), 10 * sin(e)))
        cam.rotation_euler = (radians(90) - e, 0, 0)
        sc.render.filepath = os.path.join(pasta, f"_{nome}_{v}.png"); bpy.ops.render.render(write_still=True)
        im = Image.open(sc.render.filepath); bb = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
        m = int(RES * .015); bb = (max(0, bb[0] - m), max(0, bb[1] - m), min(RES, bb[2] + m), min(RES, bb[3] + m))
        im = im.crop(bb); arq = f"{nome}_{v}.png"; im.save(os.path.join(pasta, arq), optimize=True); os.remove(sc.render.filepath)
        # base: projecao do centro de apoio (ctr.x, ctr.y, z=0) na imagem recortada
        from bpy_extras.object_utils import world_to_camera_view
        p0 = world_to_camera_view(sc, cam, Vector((ctr.x, ctr.y, lo.z)))
        info["vistas"][v] = {"arquivo": arq, "w": im.width, "h": im.height,
                             "base": [round(p0.x * RES - bb[0], 1), round((1 - p0.y) * RES - bb[1], 1)]}
    cj = os.path.join(pasta, "catalogo.json")
    cat = json.load(open(cj)) if os.path.exists(cj) else {}
    cat[nome] = info; json.dump(cat, open(cj, "w"), indent=1, ensure_ascii=False)
    print(f"OBJETO OK {nome}", flush=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    pasta = args[0] if args else "objetos"
    nomes = list(OBJETOS) if len(args) < 2 or args[1] == "todos" else args[1].split(",")
    for n in nomes:
        t = time.time(); render_objeto(n, pasta); print(f"TEMPO {n} {time.time() - t:.0f}s", flush=True)
