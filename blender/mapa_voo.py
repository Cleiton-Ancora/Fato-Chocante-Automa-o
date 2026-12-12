"""mapa_voo.py - MAPA UNICO em 3D real (Blender) com os cenarios do Fato Chocante e VOO DE CAMERA entre eles (drone).
Reaproveita os mesmos cenarios de blender/cenarios_lote*.py (nada novo e modelado): cada lugar vira um "bairro" do mapa, todos sobre o mesmo
chao e o mesmo ceu. Interiores ficam abertos por cima (teto escondido) e pela frente (ja sao abertos), como casa de boneca.
A camera sai do enquadramento da placa A (mesma lente e mesmo ponto de vista da placa 2D), sobe, cruza em arco e desce ate o enquadramento da placa B.
Uso (nuvem): python3 mapa_voo.py <pasta_saida> <voo.json>      (Blender: blender -b --python mapa_voo.py -- <pasta_saida> <voo.json>)
voo.json: {"formato": "9x16"|"16x9", "res": [w, h], "amostras": 8, "dist": 90,
           "cenarios": ["palacio", "escritorio", ...],               # ordem = posicao no mapa (so o que as pontes usam)
           "pontes": [{"de": "palacio", "para": "escritorio", "hora_de": "dia", "hora_para": "dia", "n": 60, "dir": 1,
                       "fit_de": [cx, cy, zoom], "fit_para": [cx, cy, zoom]}]}     # fit_*: camera 2D do motor no corte (mundo 1080x1920 / 1920x1080)
Saida: <pasta>/p<k>/f000000.jpg ... (n quadros por ponte). Sem sobrescrever: pontes ja prontas sao puladas.
"""
import sys, os, json, math, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
spec = json.load(open(args[1])); os.environ["PLACA_FORMATO"] = spec.get("formato", "9x16")
import bpy
import biblioteca_3d as B
from mathutils import Vector

CAT = {}
for _m in ("cenarios_lote1", "cenarios_lote2", "cenarios_lote3", "cenarios_lote4"):
    CAT.update(__import__(_m).CENARIOS)


def ease(k):
    k = max(0.0, min(1.0, k)); return k * k * k * (k * (k * 6 - 15) + 10)


def catmull(pts, u):
    n = len(pts); x = max(0.0, min(1.0, u)) * (n - 1); i = min(int(x), n - 2); t = x - i
    p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, n - 1)]
    return tuple(0.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3) for a, b, c, d in zip(p0, p1, p2, p3))


def juntar(objs, lote=250):
    """junta malhas da cidade em poucos objetos (aplica o contorno antes): o EEVEE sincroniza milhares de objetos a cada quadro (~12 s); com poucos, bem menos."""
    reg = set()
    for k in ("mats", "vis"):
        for e in B.HORA.get(k, []):
            try: reg.add(e[0].name)
            except ReferenceError: pass
    def ok_(o):
        try: return o.type in ("MESH", "CURVE", "SURFACE", "FONT") and not o.hide_render and o.name not in reg and not o.get("fc_junto")
        except ReferenceError: return False
    objs = [o for o in objs if ok_(o)]
    for o_ in objs: o_.hide_set(False)
    for i in range(0, len(objs), lote):
        g = objs[i:i + lote]; bpy.ops.object.select_all(action="DESELECT")
        for o in g: o.select_set(True)
        bpy.context.view_layer.objects.active = g[0]
        bpy.ops.object.convert(target="MESH"); bpy.ops.object.join(); bpy.context.view_layer.objects.active["fc_junto"] = 1
    for k in ("mats", "vis"):                                                     # registros de hora que apontavam para objetos que viraram parte de outro
        ok = []
        for e in B.HORA.get(k, []):
            try: e[0].name; ok.append(e)
            except ReferenceError: pass
        B.HORA[k] = ok


def mundo_cidade(xs, extras=True):
    """cidade continua entre os lugares (predio/carro/arvore/poste do lote 3): 3 avenidas paralelas (y=-16 principal, y=44, y=-76), ruas transversais entre os lugares,
    quarteiroes preenchidos de predios, parques, arvores, postes e carros. Sem grama vazia: o chao e pavimento. xs = x de cada lugar."""
    import random as _r; import cenarios_lote3 as L3
    R = _r.Random(11); M = L3.M; x0, x1 = min(xs) - 120, max(xs) + 120; YA = -16.0; AVS = (-76.0, YA, 44.0)
    asf = M((58, 60, 66), "asfalto_mundo", tex=B.tex_ruido((58, 60, 66), .12, 3)); cal = M((172, 170, 164), "calcada_mundo")
    amar = M((240, 200, 50), "tinta_amarela"); bran = M((235, 235, 230), "tinta_rua"); gram = M((95, 150, 70), "grama_parque", tex=B.tex_ruido((95, 150, 70), .2, .9))
    for ya in AVS:
        B.caixa(f"av_asf{ya:.0f}", (x1 - x0, 9, .1), asf, loc=((x0 + x1) / 2, ya, -.05), esp=0)
        for sd, nm in ((-1, "s"), (1, "n")): B.caixa(f"av_cal_{nm}{ya:.0f}", (x1 - x0, 3.4, .18), cal, loc=((x0 + x1) / 2, ya + sd * 6.2, .09), esp=.01)
        x = x0
        while x < x1: B.caixa(f"av_div{ya:.0f}_{x:.0f}", (2.2, .16, .02), amar, loc=(x, ya, .012), esp=0); x += 5.5
    trans = [(xs[i] + xs[i + 1]) / 2 for i in range(len(xs) - 1)] + [xs[0] - 45, xs[-1] + 45, xs[0] - 100, xs[-1] + 100]
    for k, xt in enumerate(trans):
        B.caixa(f"rua_asf{k}", (8, 300, .1), asf, loc=(xt, -10, -.07), esp=0)
        for sd in (-1, 1): B.caixa(f"rua_cal{k}{sd}", (3.0, 300, .18), cal, loc=(xt + sd * 5.5, -10, .08), esp=.01)
        y = -150.0
        while y < 140:
            if all(abs(y - ya) > 7 for ya in AVS): B.caixa(f"rua_div{k}_{y:.0f}", (.16, 2.2, .02), amar, loc=(xt, y, .012), esp=0)
            y += 5.5
        for ya in AVS:
            for j in range(5): B.caixa(f"zebra{k}_{ya:.0f}_{j}", (.5, 4.6, .02), bran, loc=(xt - 2 + j * 1.0, ya + 6.6, .012), esp=0)
    cores = [(150, 155, 170), (185, 160, 135), (120, 130, 150), (170, 175, 165), (140, 115, 110), (160, 165, 185), (200, 175, 130), (130, 150, 140), (205, 120, 100), (110, 140, 175)]
    nomes_let = ["FARMÁCIA", "PIZZARIA", "HOTEL", None, "CINEMA", "LANCHES", "BAR", "MERCADO", None, "BANCO", "SORVETES", None, "CAFÉ", None]
    neon = ((60, 230, 120), (255, 90, 160), (80, 220, 255), (255, 200, 60))
    def perto_lugar(x, y, m=0): return any(abs(x - xp) < 20 + m and -10 - m < y < 22 + m for xp in xs)
    def perto_rua(x, m=7): return any(abs(x - xt) < m for xt in trans)
    n = 0; ja = [set(bpy.data.objects)]
    def parcial():
        novos = [o for o in bpy.data.objects if o not in ja[0]]; juntar(novos); ja[0] = set(bpy.data.objects)
    def pred(x, y, rz, tops=(9, 12, 15, 18, 22, 26, 30)):
        nonlocal n
        if n and n % 10 == 0: parcial()
        lt = R.choice(nomes_let); L3.predio(f"b{n}", (x, y, .16), rz, R.choice((5, 6, 7, 8)), 6, R.choice(tops), R.choice(cores), acesas=.45, letreiro=lt,
                                            cor_let=R.choice(neon) if lt else (255, 255, 255), vidro=(n % 5 == 0)); n += 1
    for ya in AVS:                                                              # fileiras de predios ao longo de cada avenida (os dois lados)
        for sd, rz in ((-1, 180), (1, 0)):
            x = x0 + 4
            while x < x1 - 4:
                y = ya + sd * 8.6
                if not perto_rua(x) and not perto_lugar(x, y, 2): pred(x, y, rz)
                x += R.choice((7.5, 8.5, 9.5))
    for xt in trans:                                                            # fileiras ao longo das ruas transversais
        for sd in (-1, 1):
            y = -140.0
            while y < 130:
                if all(abs(y - ya) > 14 for ya in AVS) and not perto_lugar(xt + sd * 8.2, y, 2): pred(xt + sd * 8.2, y, -90 * sd * (-1), tops=(8, 12, 16, 20, 24))
                y += R.choice((7.5, 8.5, 9.5))
    for i in range(16):                                                         # skyline ao fundo
        L3.predio(f"sk{i}", (x0 + 12 + i * (x1 - x0 - 24) / 15, 100 + R.random() * 25, 0), 0, 9, 7, R.choice((38, 46, 54, 62, 70)), R.choice(cores), acesas=.4, vidro=(i % 2 == 0), terreo=False)
    for i in range(14):                                                         # parques (quadras verdes com arvores) nos vazios entre as fileiras
        px, py = R.uniform(x0 + 20, x1 - 20), R.choice((-46, 14, 74, -106))
        if perto_rua(px, 14) or perto_lugar(px, py, 6): continue
        B.caixa(f"parque{i}", (16, 14, .14), gram, loc=(px, py, -.04), esp=.01)
        for j in range(4): L3.arvore(f"arvp{i}_{j}", (px + R.uniform(-6, 6), py + R.uniform(-5, 5), .0), R.choice((2.8, 3.4, 4.0)), R.choice((1.2, 1.5, 1.8)), R.choice(((60, 130, 70), (80, 150, 60), (50, 120, 80))))
    cor_ = lambda x: any(abs(x - xp) < 14 for xp in xs)                         # corredor de chegada dos lugares: sem arvore/poste/carro
    for ya in AVS:
        for x in range(int(x0), int(x1), 11):
            if cor_(x): continue
            for sd in (-1, 1):
                if R.random() < .6: L3.arvore(f"arv{ya:.0f}_{x}{sd}", (x, ya + sd * 6.9, .1), R.choice((2.6, 3.0, 3.4)), R.choice((1.0, 1.2, 1.4)), R.choice(((60, 130, 70), (80, 150, 60), (50, 120, 80))))
            if x % 22 == 0: L3.poste_mod(f"po{ya:.0f}_{x}", (x, ya + 5.9, .16), 90)
        for k in range(14):
            cx_ = x0 + R.random() * (x1 - x0)
            if cor_(cx_): continue
            L3.carro(f"car{ya:.0f}_{k}", (cx_, ya + (-2.1 if k % 2 else 2.1), 0), 0 if k % 2 else 180, R.choice(((40, 90, 200), (230, 230, 225), (220, 180, 40), (60, 60, 65), (200, 40, 40), (40, 150, 90))))
    for k, xt in enumerate(trans[:-4]):
        for j in range(4): L3.carro(f"carT{k}{j}", (xt + (-2.1 if j % 2 else 2.1), -120 + R.random() * 220, 0), 90 if j % 2 else -90, R.choice(((40, 90, 200), (230, 230, 225), (200, 40, 40), (220, 180, 40))))


def vivos(lista):
    out = []
    for o in lista:
        try: o.name; out.append(o)
        except ReferenceError: pass
    return out


def integrar_lugar(nome, novos, off, interior):
    """encaixa o lugar na cidade: base de concreto, caminho ate a calcada da avenida, arvores e predios vizinhos (so interiores, que tem piso e paredes)."""
    import cenarios_lote3 as L3
    pisos = [o for o in novos if o.name.startswith("piso") and not o.hide_render]
    if not interior or not pisos: return
    pw = pisos[0].matrix_world; xs_ = [(pw @ Vector(c)).x for c in pisos[0].bound_box]; ys_ = [(pw @ Vector(c)).y for c in pisos[0].bound_box]
    x0, x1, y0, y1 = min(xs_) - 1.2, max(xs_) + 1.2, min(ys_) - 1.2, max(ys_) + 1.2; YA = -16.0; cx = (x0 + x1) / 2
    conc = L3.M((150, 150, 145), "concreto_mundo"); cal = L3.M((172, 170, 164), "calcada_mundo")
    if nome == "mina":                                                         # mina: terreno de terra, estrada de terra e montes de rocha ao redor (parece entrada de mina, nao caixa solta)
        terra = L3.M((112, 90, 68), "terra_mina_mundo", tex=B.tex_ruido((112, 90, 68), .28, 1.1)); roc = L3.M((96, 80, 66), "rocha_mundo", tex=B.tex_ruido((96, 80, 66), .35, 1.3)); cx = (x0 + x1) / 2
        B.caixa("terreno_mina", (x1 - x0 + 10, y1 - y0 + 8, .14), terra, loc=(cx, (y0 + y1) / 2 - 1, -.07), esp=.01)
        ya = YA + 4.9; B.caixa("estrada_mina", (4.6, y0 - 2 - ya, .12), terra, loc=(cx, (y0 - 2 + ya) / 2, -.06), esp=.01)
        for k, (dx, dy, rx, ry, rz) in enumerate(((-7, 6.5, 8, 6, 6), (6, 8, 9, 6.5, 7.5), (0, 12, 12, 7, 9), (-13, 1, 5, 6, 4.5), (13, 2, 5, 6, 5))):
            B.esfera(f"monte_mina{k}", 1.0, roc, None, (cx + dx, y1 + dy, 0), (rx, ry, rz), esp=.02, seg=14)
        for k, (dx, dy) in enumerate(((-6, -2), (6, -3), (-9, -1), (9, -1.5))): B.esfera(f"pedra_mina{k}", 1.0, roc, None, (cx + dx, y0 - 1 + dy, .3), (1.3, 1.0, .8), esp=.015, seg=8)
        return
    B.caixa("base_" + str(int(off[0])), (x1 - x0, y1 - y0, .12), conc, loc=(cx, (y0 + y1) / 2, -.06), esp=.01)
    ya = YA + 4.9; B.caixa("caminho_" + str(int(off[0])), (4.2, y0 - ya, .1), cal, loc=(cx, (y0 + ya) / 2, -.05), esp=.01)
    for sx in (-1, 1):
        L3.arvore(f"arvl{sx}_{int(off[0])}", (cx + sx * (x1 - x0) / 2 + sx * 1.8, y0 - 1.5, .0), 3.0, 1.2, (70, 140, 60))
        L3.predio(f"viz{sx}_{int(off[0])}", (cx + sx * ((x1 - x0) / 2 + 7.5), y0 + 1.0, .0), 0, 9, 9, 14 + (int(off[0]) // 75 * 5 + (3 if sx > 0 else 0)) % 9, (170, 160, 150) if sx > 0 else (150, 160, 175), acesas=.4, vidro=(sx > 0))


def construir_mapa(nomes, dist, extras=True):
    B.nova_cena(); sc = B.sc
    pos, mundo0 = {}, None
    n = len(nomes)
    for i, nome in enumerate(nomes):
        a = (i - (n - 1) / 2) * math.pi / (max(n, 2) * .9)                         # lugares em arco suave
        off = (math.sin(a) * dist * n / 2.2 if n > 1 else 0, (1 - math.cos(a)) * dist * n / 2.6 if n > 1 else 0, 0)
        off = (i * dist, 0, 0)
        pos[nome] = Vector(off)
        antes = set(bpy.data.objects)
        CAT[nome][0]()
        novos = [o for o in bpy.data.objects if o not in antes]
        em = bpy.data.objects.new("lugar_" + nome, None); B.link(em); em.location = off
        interior = any(o.name.startswith("par_fundo") for o in novos)
        for o in novos:
            if o.parent is None and o is not em: o.parent = em
            if o.name.startswith(("ceu", "estrela", "sol_disco", "lua_disco")): o.hide_render = True
            if interior and o.name.startswith(("teto", "arco", "viga")): o.hide_render = True
            if i > 0 and o.type == "LIGHT" and o.data.type == "SUN": bpy.data.objects.remove(o)
        if i == 0: mundo0 = (sc.world, B.HORA.get("mundo"))
        bpy.context.view_layer.update(); novos = vivos(novos); integrar_lugar(nome, novos, off, interior); juntar(novos + [o for o in bpy.data.objects if o not in antes and o not in novos])
    sc.world, B.HORA["mundo"] = mundo0
    antes_c = set(bpy.data.objects); mundo_cidade([pos[n].x for n in nomes])
    juntar([o for o in bpy.data.objects if o not in antes_c])
    if not extras: return pos
    # chao e ceu unicos
    g = B.chao("concreto", -700, 700, -700, 700); g.location.z = -.13
    c0, c1 = ((215, 230, 245), (70, 140, 225)), ((45, 55, 110), (8, 12, 38))
    M = B.gradiente(c0[0], c0[1], -20, 380, 1.0, "ceu_mapa", c1)
    B.esfera("ceu_mapa", 900, M, None, (0, 0, 0), esp=0, seg=24)
    import random as _r2; R2 = _r2.Random(5); NU = B.toon((245, 247, 252), "nuvem", sombra=(.8, .84, .92)); xs_ = [pos[n].x for n in nomes]
    for i in range(22):
        cx, cy, cz = R2.uniform(min(xs_) - 150, max(xs_) + 150), R2.uniform(-150, 260), R2.uniform(75, 140)
        for j in range(R2.randint(3, 5)):
            B.esfera(f"nuvem{i}_{j}", 1.0, NU, None, (cx + j * R2.uniform(6, 11), cy + R2.uniform(-4, 4), cz + R2.uniform(-1.5, 1.5)), (R2.uniform(8, 14), R2.uniform(6, 9), R2.uniform(3, 5)), esp=0, seg=12)
    return pos


def pose_placa(nome, off, ang="frente"):
    ang_d = CAT[nome][1] or B.ANG_PADRAO
    p, t = ang_d[ang]; return Vector(p) + off, Vector(t) + off


def criar_cartao(nome, retrato):
    """plano 1x1 com material sem sombra (emissao x transparencia pelo alfa) para o recorte dos bonecos 2D; a imagem troca a cada quadro."""
    me = bpy.data.meshes.new(nome); me.from_pydata([(-.5, -.5, 0), (.5, -.5, 0), (.5, .5, 0), (-.5, .5, 0)], [], [(0, 1, 2, 3)]); me.update()
    uv = me.uv_layers.new(name="UVMap"); [setattr(d, "uv", u) for d, u in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1)))]
    ob = bpy.data.objects.new(nome, me); B.link(ob)
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    out = nt.nodes.new("ShaderNodeOutputMaterial"); tx = nt.nodes.new("ShaderNodeTexImage"); tx.interpolation = "Linear"; tx.extension = "CLIP"
    em = nt.nodes.new("ShaderNodeEmission"); tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
    L(tx.outputs[0], em.inputs[0]); L(tx.outputs[1], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0])
    try: m.surface_render_method = "BLENDED"
    except Exception:
        try: m.blend_method = "BLEND"
        except Exception: pass
    me.materials.append(m)
    try: ob.visible_shadow = False
    except Exception: pass
    return ob, tx


def pos_cartao(ob, p, t, fit, retrato, cam_p=None, Dc=6.0):
    """posiciona o cartao como se a camera da placa (p, t, lente 24) o visse no enquadramento fit=(cx, cy, zoom) do motor: identico de la. Longe da placa o cartao
    gira (so em torno do eixo vertical) para ficar de frente para a camera do voo: os bonecos nao somem de perfil."""
    from mathutils import Matrix
    Wm, Hm = (1080, 1920) if retrato else (1920, 1080); cx, cy, z = fit; Z = Vector((0, 0, 1))
    f = (t - p).normalized(); r = f.cross(Z).normalized(); u = r.cross(f).normalized()
    if retrato: Hp = 1.5 * Dc; Wp = Hp * Wm / Hm
    else: Wp = 1.5 * Dc; Hp = Wp * Hm / Wm
    c = p + f * Dc + r * ((cx / Wm - .5) * Wp) + u * (-(cy / Hm - .5) * Hp)
    n = -f; esc = 1.0
    if cam_p is not None:
        d = (cam_p - p).length; k = max(0.0, min(1.0, (d - 2.0) / 8.0)); k = k * k * (3 - 2 * k); esc = 1.0 + .7 * k          # longe, o cartao cresce um pouco: o boneco continua legivel no voo
        nb = cam_p - c; nb.z = 0
        if k > 0 and nb.length > 1e-4:
            nb.normalize(); n = (n * (1 - k) + nb * k).normalized(); r = Z.cross(n).normalized(); u = n.cross(r).normalized()
    rot = Matrix(((r.x, u.x, n.x, 0), (r.y, u.y, n.y, 0), (r.z, u.z, n.z, 0), (0, 0, 0, 1)))
    ob.matrix_world = Matrix.Translation(c) @ rot @ Matrix.Diagonal((Wp / z * esc, Hp / z * esc, 1, 1))


def orientar(cam, p, t, roll):
    """camera olhando de p para t, com rolagem (inclinacao nas curvas, como drone)."""
    from mathutils import Matrix
    Z = Vector((0, 0, 1)); f = (t - p).normalized(); r = f.cross(Z).normalized(); u = r.cross(f).normalized(); a = math.radians(roll)
    rr = r * math.cos(a) + u * math.sin(a); uu = u * math.cos(a) - r * math.sin(a)
    cam.matrix_world = Matrix(((rr.x, uu.x, -f.x, p.x), (rr.y, uu.y, -f.y, p.y), (rr.z, uu.z, -f.z, p.z), (0, 0, 0, 1)))


NEB = None
def neblina_setup(sc):
    """neblina de distancia (perspectiva atmosferica) no compositor: mistura a imagem com a cor do horizonte pelo passe de nevoa."""
    global NEB
    try:
        sc.view_layers[0].use_pass_mist = True
        w = sc.world; w.mist_settings.start = 40; w.mist_settings.depth = 700; w.mist_settings.falloff = "QUADRATIC"
        ng = bpy.data.node_groups.new("neblina", "CompositorNodeTree"); sc.compositing_node_group = ng
        rl = ng.nodes.new("CompositorNodeRLayers"); ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor"); out = ng.nodes.new("NodeGroupOutput")
        NEB = ng.nodes.new("ShaderNodeMix"); NEB.data_type = "RGBA"; NEB.inputs[7].default_value = B.lin((205, 222, 240))
        ng.links.new(rl.outputs["Image"], NEB.inputs[6]); ng.links.new(rl.outputs["Mist"], NEB.inputs[0]); ng.links.new(NEB.outputs[2], out.inputs[0])
    except Exception as e: print("AVISO: neblina indisponivel:", e, flush=True); NEB = None


def hora_mix(w):
    """dia (w=0) -> noite (w=1) de forma gradual (a troca seca de B.set_hora vira transicao suave durante o voo)."""
    n = w > .5; L = lambda a, b: tuple(x + (y - x) * w for x, y in zip(a, b))
    for v in B.HORA["noite"]: v.default_value = w
    for em, d, nn in B.HORA["emis"]:
        em.inputs[0].default_value = L(d[0], nn[0]); em.inputs[1].default_value = d[1] + (nn[1] - d[1]) * w
    for rp, d, nn in B.HORA.get("grad", []):
        rp.elements[0].color = L(d[0], nn[0]); rp.elements[1].color = L(d[1], nn[1])
    for l, d, nn in B.HORA["luzes"]:
        l.energy = d[0] + (nn[0] - d[0]) * w; l.color = L(d[1], nn[1])
    for ob, md, mn in B.HORA["mats"]: ob.data.materials[0] = mn if n else md
    for o, hh in B.HORA["vis"]: o.hide_render = (hh != ("noite" if n else "dia"))
    if NEB is not None: NEB.inputs[7].default_value = L(B.lin((205, 222, 240)), B.lin((26, 32, 68)))
    if "mundo" in B.HORA:
        bg, d, nn = B.HORA["mundo"]; bg.inputs[0].default_value = L(d[0], nn[0]); bg.inputs[1].default_value = d[1] + (nn[1] - d[1]) * w


def trajetoria(pt, pos, retrato):
    """quadros do voo de uma ponte: [{p, t, lens, cx, cy, z, foco, m, hora}] em coordenadas do Blender (z para cima). Compartilhado com exportar_mapa.py (three.js)."""
    N = int(pt["n"]); A, Bn = pt["de"], pt["para"]; Wm, Hm = (1080, 1920) if retrato else (1920, 1080)
    pa, ta = pose_placa(A, pos[A], pt.get("ang_de", "frente")); pb, tb = pose_placa(Bn, pos[Bn], pt.get("ang_para", "frente")); d = pt.get("dir", 1)
    fa = pt.get("fit_de", [Wm / 2, Hm / 2, 1.0]); fb = pt.get("fit_para", [Wm / 2, Hm / 2, 1.0]); ce = (Wm / 2, Hm / 2, 1.0)
    D = (pb - pa).length; H = 19.0
    ha = (ta - pa); ha.z = 0; ha.normalize(); hb = (tb - pb); hb.z = 0; hb.normalize()
    lado = Vector((-ha.y, ha.x, 0)) * d
    av = Vector((0, -16, 0))                                                   # avenida principal (mundo_cidade): o voo segue por cima dela
    mid = (pa + pb) / 2; mid.y = pa.y - 22; mid.z = H
    ks = [(pa, ta, 24, *fa),
          (pa - ha * 10 + Vector((0, 0, 9)) + lado * 2, ta + lado * 3, 24, *ce),                # recua pela frente aberta e sobe (drone)
          (pa + (mid - pa) * .5 + Vector((0, 0, 4)), mid + (pb - pa).normalized() * 18 + Vector((0, 30, -H + 3)), 24, *ce),   # ganha altura, olhando a avenida
          (mid, pb + Vector((0, -10, 0)), 22, *ce),                                              # alto, sobre a avenida, em direcao ao destino
          (pb + (mid - pb) * .35 + Vector((0, 0, 3)), tb, 24, *ce),                              # desce em curva sobre os predios
          (pb - hb * 22 + Vector((0, 0, 8)), tb, 24, *ce),                                       # chega pela frente do cenario B
          (pb, tb, 24, *fb)]                                                                     # mergulha ate o enquadramento da placa B
    P = [tuple(x[0]) for x in ks]; T = [tuple(x[1]) for x in ks]; L = [tuple(x[2:]) for x in ks]; out = []
    for i in range(N):
        u = ease(i / max(1, N - 1)); p = Vector(catmull(P, u)); t = Vector(catmull(T, u)); ln = catmull(L, u)
        out.append({"p": list(p), "t": list(t), "lens": ln[0], "cx": ln[1], "cy": ln[2], "z": ln[3], "foco": max(.5, (p - t).length),
                    "m": math.sin(math.pi * u) ** 1.2, "roll": d * 6.0 * math.sin(2 * math.pi * u) * math.sin(math.pi * u) ** 1.2, "hora": pt.get("hora_de", "dia") if u < .5 else pt.get("hora_para", "dia")})
    return out


def main():
    t0 = time.time(); sd = args[0]; os.makedirs(sd, exist_ok=True)
    WW, WH = B.WW, B.WH; w, h = spec.get("res", [WW // 2, WH // 2])
    nomes = spec["cenarios"]; pos = construir_mapa(nomes, spec.get("dist", 75)); sc = B.sc
    try: sc.render.engine = "BLENDER_EEVEE"
    except TypeError: sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = int(spec.get("amostras", 8))
    sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "Standard"; sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 95
    for l_ in bpy.data.lights:                                                    # so o sol faz sombra: 40+ luzes pontuais com sombra deixavam cada quadro ~2x mais lento
        if l_.type != "SUN" or os.environ.get("VOO_SEM_SOMBRA"): l_.use_shadow = False
    print("OBJETOS", len(bpy.data.objects), "LUZES", len(bpy.data.lights), flush=True)
    cd = bpy.data.cameras.new("voo"); cd.sensor_width = 36; cd.clip_end = 2500; cd.clip_start = .1
    cam = bpy.data.objects.new("voo", cd); B.link(cam); sc.camera = cam
    alvo = bpy.data.objects.new("voo_alvo", None); B.link(alvo)
    cd.dof.use_dof = True; neblina_setup(sc)
    retrato = WH > WW; mx = WH if retrato else WW

    def lente(fit, base=24.0):                         # camera 2D do motor (cx, cy, zoom no mundo W x H) -> lente + shift do Blender
        cx, cy, z = fit; Wm, Hm = (1080, 1920) if retrato else (1920, 1080); mxd = Hm if retrato else Wm
        return base * z, z * (cx / Wm - .5) * (Wm / mxd), -z * (cy / Hm - .5) * (Hm / mxd)

    hora_atual = None
    print("OBJETOS", len(bpy.data.objects), flush=True)
    for k, pt in enumerate(spec["pontes"]):
        out = os.path.join(sd, f"p{k}"); N = int(pt["n"])
        if os.path.exists(os.path.join(out, f"f{N - 1:06d}.jpg")): continue
        os.makedirs(out, exist_ok=True)
        os.makedirs(out, exist_ok=True); A, Bn = pt["de"], pt["para"]; cards = pt.get("cards")
        if cards:
            cA, txA = criar_cartao("cartaoA", retrato); cB, txB = criar_cartao("cartaoB", retrato)
            pa_, ta_ = pose_placa(A, pos[A], pt.get("ang_de", "frente")); pb_, tb_ = pose_placa(Bn, pos[Bn], pt.get("ang_para", "frente"))
        for i, f in enumerate(trajetoria(pt, pos, retrato)):
            if os.path.exists(os.path.join(out, f"f{i:06d}.jpg")) and os.path.getsize(os.path.join(out, f"f{i:06d}.jpg")) > 2000: continue   # retoma de onde parou
            if os.environ.get("VOO_PASSO") and i % int(os.environ["VOO_PASSO"]): continue
            if os.environ.get("VOO_FRAMES") and not (int(os.environ["VOO_FRAMES"].split(":")[0]) <= i < int(os.environ["VOO_FRAMES"].split(":")[1])): continue
            orientar(cam, Vector(f["p"]), Vector(f["t"]), f["roll"]); cd.lens, cd.shift_x, cd.shift_y = lente((f["cx"], f["cy"], f["z"]), f["lens"])
            m = f["m"]; cd.dof.focus_distance = f["foco"]; cd.dof.aperture_fstop = 64 if m < .05 else max(3.5, 18 - 14 * m)
            wa = 0.0 if pt.get("hora_de", "dia") == "dia" else 1.0; wb = 0.0 if pt.get("hora_para", "dia") == "dia" else 1.0
            uu = max(0.0, min(1.0, (i / max(1, int(pt["n"]) - 1) - .3) / .4)); w_ = round(wa + (wb - wa) * uu * uu * (3 - 2 * uu), 3)
            if w_ != hora_atual: hora_mix(w_); hora_atual = w_
            if cards:
                for ob, tx, nm, (pp, tt) in ((cA, txA, "A", (pa_, ta_)), (cB, txB, "B", (pb_, tb_))):
                    img = tx.image
                    arq = os.path.join(cards["dir"], f"{nm}{i:05d}.png")
                    if img is None: img = tx.image = bpy.data.images.load(arq)
                    else: img.filepath = arq; img.reload()
                    pos_cartao(ob, pp, tt, cards["de" if nm == "A" else "para"][i], retrato, Vector(f["p"]))
            bpy.context.view_layer.update(); sc.render.filepath = os.path.join(out, f"f{i:06d}.jpg"); bpy.ops.render.render(write_still=True)
        if cards:
            for o_ in (cA, cB): bpy.data.objects.remove(o_)
        print(f"PONTE {k + 1}/{len(spec['pontes'])} {A}->{Bn} {N} quadros {time.time() - t0:.0f}s", flush=True)
    print("MAPA OK", flush=True)


if __name__ == "__main__": main()
