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
        try: return o.type in ("MESH", "CURVE", "SURFACE", "FONT") and not o.hide_render and o.name not in reg
        except ReferenceError: return False
    objs = [o for o in objs if ok_(o)]
    for o_ in objs: o_.hide_set(False)
    for i in range(0, len(objs), lote):
        g = objs[i:i + lote]; bpy.ops.object.select_all(action="DESELECT")
        for o in g: o.select_set(True)
        bpy.context.view_layer.objects.active = g[0]
        bpy.ops.object.convert(target="MESH"); bpy.ops.object.join()
    for k in ("mats", "vis"):                                                     # registros de hora que apontavam para objetos que viraram parte de outro
        ok = []
        for e in B.HORA.get(k, []):
            try: e[0].name; ok.append(e)
            except ReferenceError: pass
        B.HORA[k] = ok


def mundo_cidade(xs, extras=True):
    """cidade continua entre os lugares (reaproveita predio/carro/arvore/poste do lote 3): avenida principal ao sul dos lugares (y=-16), ruas transversais
    entre eles, quarteiroes com predios, arvores, carros e postes. xs = x de cada lugar. Tudo com os mesmos materiais toon da biblioteca."""
    import random as _r; import cenarios_lote3 as L3
    R = _r.Random(11); M = L3.M; x0, x1 = min(xs) - 70, max(xs) + 70; YA = -16.0
    asf = M((58, 60, 66), "asfalto_mundo", tex=B.tex_ruido((58, 60, 66), .12, 3)); cal = M((172, 170, 164), "calcada_mundo")
    amar = M((240, 200, 50), "tinta_amarela"); bran = M((235, 235, 230), "tinta_rua")
    B.caixa("av_asf", (x1 - x0, 9, .1), asf, loc=((x0 + x1) / 2, YA, -.05), esp=0)
    for sd, nm in ((-1, "s"), (1, "n")): B.caixa("av_cal_" + nm, (x1 - x0, 3.4, .18), cal, loc=((x0 + x1) / 2, YA + sd * 6.2, .09), esp=.01)
    x = x0
    while x < x1: B.caixa(f"av_div{x:.0f}", (2.2, .16, .02), amar, loc=(x, YA, .012), esp=0); x += 5.5
    trans = [(xs[i] + xs[i + 1]) / 2 for i in range(len(xs) - 1)] + [xs[0] - 45, xs[-1] + 45]
    for k, xt in enumerate(trans):
        B.caixa(f"rua_asf{k}", (8, 150, .1), asf, loc=(xt, 10, -.07), esp=0)
        for sd in (-1, 1): B.caixa(f"rua_cal{k}{sd}", (3.0, 150, .18), cal, loc=(xt + sd * 5.5, 10, .08), esp=.01)
        y = -80.0
        while y < 70:
            if abs(y - YA) > 7: B.caixa(f"rua_div{k}_{y:.0f}", (.16, 2.2, .02), amar, loc=(xt, y, .012), esp=0)
            y += 5.5
        for j in range(5): B.caixa(f"zebra{k}_{j}", (.5, 4.6, .02), bran, loc=(xt - 2 + j * 1.0, YA + 6.6, .012), esp=0)
    cores = [(150, 155, 170), (185, 160, 135), (120, 130, 150), (170, 175, 165), (140, 115, 110), (160, 165, 185), (200, 175, 130), (130, 150, 140)]
    nomes_let = ["FARMÁCIA", "PIZZARIA", "HOTEL", None, "CINEMA", "LANCHES", "BAR", "MERCADO", None, "BANCO", "SORVETES", None]
    def livre(x, y):                                                           # fora de lugares, avenidas e ruas
        if any(abs(x - xp) < 20 and -9 < y < 20 for xp in xs): return False
        if abs(y - YA) < 11 and True: return False
        if any(abs(x - xt) < 7 for xt in trans): return False
        return True
    n = 0
    x = x0 + 4                                                                 # fileira ao sul da avenida (fachada para o norte, de frente para quem voa)
    while x < x1 - 4:
        if livre(x, YA - 14):
            l = R.choice((5, 6, 7)); a = R.choice((9, 12, 15, 18, 22, 26)); lt = R.choice(nomes_let)
            L3.predio(f"pa{n}", (x, YA - 11.2, .16), 180, l, 6, a, R.choice(cores), acesas=.45, letreiro=lt, cor_let=R.choice(((60, 230, 120), (255, 90, 160), (80, 220, 255), (255, 200, 60))) if lt else (255, 255, 255), vidro=(n % 5 == 0)); n += 1
        x += R.choice((7.5, 8.5))
    for xt in trans:                                                           # fileiras ao longo das ruas transversais
        for sd in (-1, 1):
            y = -48.0
            while y < 60:
                if abs(y - YA) > 14 and not any(abs(xt + sd * 8 - xp) < 18 and -9 < y < 20 for xp in xs):
                    a = R.choice((8, 12, 16, 20, 24)); L3.predio(f"pt{n}", (xt + sd * 8.2, y, .16), -90 * sd * (-1), 6, 6, a, R.choice(cores), acesas=.4, vidro=(n % 6 == 0)); n += 1
                y += R.choice((7.5, 8.5))
    for i in range(14):                                                        # skyline ao fundo
        L3.predio(f"sk{i}", (x0 + 12 + i * (x1 - x0 - 24) / 13, 52 + R.random() * 16, 0), 0, 8, 7, R.choice((30, 38, 46, 54)), R.choice(cores), acesas=.4, vidro=(i % 2 == 0), terreo=False)
    # arvores nas calcadas, postes e carros
    for x in range(int(x0), int(x1), 11):
        for sd in (-1, 1):
            if livre(x, YA + sd * 6.2) or (sd > 0 and not any(abs(x - xp) < 20 and -9 < YA + 6.2 < 20 for xp in xs)):
                if R.random() < .6: L3.arvore(f"arv{x}{sd}", (x, YA + sd * 6.9, .1), R.choice((2.6, 3.0, 3.4)), R.choice((1.0, 1.2, 1.4)), R.choice(((60, 130, 70), (80, 150, 60), (50, 120, 80))))
        if x % 22 == 0: L3.poste_mod(f"po{x}", (x, YA + 5.9, .16), 90)
    for k in range(16):
        L3.carro(f"car{k}", (x0 + R.random() * (x1 - x0), YA + (-2.1 if k % 2 else 2.1), 0), 0 if k % 2 else 180, R.choice(((40, 90, 200), (230, 230, 225), (220, 180, 40), (60, 60, 65), (200, 40, 40), (40, 150, 90))))
    for k, xt in enumerate(trans[:-2]):
        for j in range(3): L3.carro(f"carT{k}{j}", (xt + (-2.1 if j % 2 else 2.1), -60 + R.random() * 40 + j * 38, 0), 90 if j % 2 else -90, R.choice(((40, 90, 200), (230, 230, 225), (200, 40, 40), (220, 180, 40))))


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
        juntar(novos)
    sc.world, B.HORA["mundo"] = mundo0
    antes_c = set(bpy.data.objects); mundo_cidade([pos[n].x for n in nomes])
    juntar([o for o in bpy.data.objects if o not in antes_c])
    if not extras: return pos
    # chao e ceu unicos
    g = B.chao("grama", -600, 600, -600, 600); g.location.z = -.13
    c0, c1 = ((250, 215, 170), (95, 160, 230)), ((45, 55, 110), (8, 12, 38))
    M = B.gradiente(c0[0], c0[1], -20, 380, 1.0, "ceu_mapa", c1)
    B.esfera("ceu_mapa", 900, M, None, (0, 0, 0), esp=0, seg=24)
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


def pos_cartao(ob, p, t, fit, retrato, Dc=6.0):
    """posiciona o cartao como se a camera da placa (p, t, lente 24) o visse no enquadramento fit=(cx, cy, zoom) do motor: identico de la, cartao em pe visto de fora."""
    from mathutils import Matrix
    Wm, Hm = (1080, 1920) if retrato else (1920, 1080); cx, cy, z = fit
    f = (t - p).normalized(); r = f.cross(Vector((0, 0, 1))).normalized(); u = r.cross(f).normalized()
    if retrato: Hp = 1.5 * Dc; Wp = Hp * Wm / Hm
    else: Wp = 1.5 * Dc; Hp = Wp * Hm / Wm
    c = p + f * Dc + r * ((cx / Wm - .5) * Wp) + u * (-(cy / Hm - .5) * Hp)
    rot = Matrix(((r.x, u.x, -f.x, 0), (r.y, u.y, -f.y, 0), (r.z, u.z, -f.z, 0), (0, 0, 0, 1)))
    ob.matrix_world = Matrix.Translation(c) @ rot @ Matrix.Diagonal((Wp / z, Hp / z, 1, 1))


def trajetoria(pt, pos, retrato):
    """quadros do voo de uma ponte: [{p, t, lens, cx, cy, z, foco, m, hora}] em coordenadas do Blender (z para cima). Compartilhado com exportar_mapa.py (three.js)."""
    N = int(pt["n"]); A, Bn = pt["de"], pt["para"]; Wm, Hm = (1080, 1920) if retrato else (1920, 1080)
    pa, ta = pose_placa(A, pos[A], pt.get("ang_de", "frente")); pb, tb = pose_placa(Bn, pos[Bn], pt.get("ang_para", "frente")); d = pt.get("dir", 1)
    fa = pt.get("fit_de", [Wm / 2, Hm / 2, 1.0]); fb = pt.get("fit_para", [Wm / 2, Hm / 2, 1.0]); ce = (Wm / 2, Hm / 2, 1.0)
    D = (pb - pa).length; H = 26.0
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
                    "m": math.sin(math.pi * u) ** 1.2, "hora": pt.get("hora_de", "dia") if u < .5 else pt.get("hora_para", "dia")})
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
    if os.environ.get("VOO_SEM_SOMBRA"):
        for l_ in bpy.data.lights: l_.use_shadow = False
    print("OBJETOS", len(bpy.data.objects), "LUZES", len(bpy.data.lights), flush=True)
    cd = bpy.data.cameras.new("voo"); cd.sensor_width = 36; cd.clip_end = 2500; cd.clip_start = .1
    cam = bpy.data.objects.new("voo", cd); B.link(cam); sc.camera = cam
    alvo = bpy.data.objects.new("voo_alvo", None); B.link(alvo)
    tc = cam.constraints.new("TRACK_TO"); tc.target = alvo; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
    cd.dof.use_dof = True
    retrato = WH > WW; mx = WH if retrato else WW

    def lente(fit, base=24.0):                         # camera 2D do motor (cx, cy, zoom no mundo W x H) -> lente + shift do Blender
        cx, cy, z = fit; Wm, Hm = (1080, 1920) if retrato else (1920, 1080); mxd = Hm if retrato else Wm
        return base * z, z * (cx / Wm - .5) * (Wm / mxd), -z * (cy / Hm - .5) * (Hm / mxd)

    hora_atual = None
    print("OBJETOS", len(bpy.data.objects), flush=True)
    for k, pt in enumerate(spec["pontes"]):
        out = os.path.join(sd, f"p{k}"); N = int(pt["n"])
        if os.path.exists(os.path.join(out, f"f{N - 1:06d}.jpg")): continue
        os.makedirs(out, exist_ok=True); A, Bn = pt["de"], pt["para"]; cards = pt.get("cards")
        if cards:
            cA, txA = criar_cartao("cartaoA", retrato); cB, txB = criar_cartao("cartaoB", retrato)
            pa_, ta_ = pose_placa(A, pos[A], pt.get("ang_de", "frente")); pb_, tb_ = pose_placa(Bn, pos[Bn], pt.get("ang_para", "frente"))
        for i, f in enumerate(trajetoria(pt, pos, retrato)):
            cam.location = f["p"]; alvo.location = f["t"]; cd.lens, cd.shift_x, cd.shift_y = lente((f["cx"], f["cy"], f["z"]), f["lens"])
            m = f["m"]; cd.dof.focus_distance = f["foco"]; cd.dof.aperture_fstop = 64 if m < .05 else max(3.5, 18 - 14 * m)
            if f["hora"] != hora_atual: B.set_hora(f["hora"]); hora_atual = f["hora"]
            if cards:
                for ob, tx, nm, (pp, tt) in ((cA, txA, "A", (pa_, ta_)), (cB, txB, "B", (pb_, tb_))):
                    img = tx.image
                    arq = os.path.join(cards["dir"], f"{nm}{i:05d}.png")
                    if img is None: img = tx.image = bpy.data.images.load(arq)
                    else: img.filepath = arq; img.reload()
                    pos_cartao(ob, pp, tt, cards["de" if nm == "A" else "para"][i], retrato)
            bpy.context.view_layer.update(); sc.render.filepath = os.path.join(out, f"f{i:06d}.jpg"); bpy.ops.render.render(write_still=True)
        if cards:
            for o_ in (cA, cB): bpy.data.objects.remove(o_)
        print(f"PONTE {k + 1}/{len(spec['pontes'])} {A}->{Bn} {N} quadros {time.time() - t0:.0f}s", flush=True)
    print("MAPA OK", flush=True)


if __name__ == "__main__": main()
