"""biblioteca_3d.py - modulo Blender reutilizavel para fundos 3D (placas) do motor 2D V2.
Tudo modelado por codigo: sombreado toon, contorno preto (casco invertido), cores saturadas.
Uso (dentro de um script de cenarios rodado pelo Blender):
    import sys, os; sys.path.insert(0, os.path.dirname(__file__)); import biblioteca_3d as B
    def construir(): B.sala(...); B.mesa(...); ...
    B.render_placas("palacio", construir, pasta="saida")
Resolucao: 1620x2880 (mundo do motor 2D). PLACA_ESC=0.25 -> teste rapido (1 amostra).
Modo noite: set_hora("noite") multiplica a rampa de TODOS os materiais toon por um azul escuro
(no NOITE de cada material), troca janelas/ceu por versoes noturnas e acende as luminarias;
perto das lampadas a cor vira quente (a luz pontual "vence" o azul).
Saida: <pasta>/<nome>/<nome>_<angulo>_<hora>.png + calibracao.json (pe/topo em px 1620x2880).
"""
import bpy, bmesh, math, os, json, random
from math import radians, sin, cos, sqrt, pi
from mathutils import Vector

FORMATO = os.environ.get("PLACA_FORMATO", "9x16")   # 16x9: fundos horizontais 2880x1620 para o motor fc-v4-16x9 (04/12/2026)
WW, WH = (2880, 1620) if FORMATO == "16x9" else (1620, 2880)
SUF = "_16x9" if FORMATO == "16x9" else ""          # arquivo <nome>_<angulo>_<hora>_16x9.png + calibracao_16x9.json
ESC = float(os.environ.get("PLACA_ESC", "1"))
AMOSTRAS = int(os.environ.get("PLACA_AMOSTRAS", "8"))
NOITE_MUL = (0.13, 0.16, 0.38)      # azul escuro da noite (multiplica a rampa)
NOITE_QUENTE = (1.0, 0.74, 0.44)   # perto das luminarias acesas
FONTES = ["/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf", "C:/Windows/Fonts/Poppins-Bold.ttf",
          os.path.expanduser("~/AppData/Local/Microsoft/Windows/Fonts/Poppins-Bold.ttf"),
          "C:/Windows/Fonts/arialbd.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]

sc = col = None
_cache = {}
HORA = {}
PRETO = TINTA = None
_fonte = None


def lin(c):  # sRGB 0-255 -> linear (RGBA)
    return tuple(((v / 255) ** 2.2) for v in c[:3]) + (1,)


def nova_cena():
    """zera o Blender e os registros (chamar no inicio de cada cenario)."""
    global sc, col, PRETO, TINTA, _fonte
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; col = sc.collection
    _cache.clear(); _fonte = None
    HORA.clear(); HORA.update(luzes=[], mats=[], vis=[], noite=[], emis=[])
    PRETO = emissivo((14, 14, 18), 1.0, "contorno", hora=False); PRETO.use_backface_culling = True
    try: PRETO.use_backface_culling_shadow = True
    except Exception: pass
    TINTA = emissivo((20, 20, 24), 1.0, "tinta", hora=False)
    random.seed(7)


# ---------------- materiais ----------------
def toon(cor, nome=None, sombra=(0.50, 0.52, 0.62), brilho=1.12, tex=None):
    """cor base * rampa toon (3 faixas) * fator NOITE (azul, quente perto de luz)."""
    k = (nome or str(cor)) + (getattr(tex, "__name__", "") if tex else "")
    if k in _cache: return _cache[k]
    m = bpy.data.materials.new(nome or "toon"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    dif = nt.nodes.new("ShaderNodeBsdfDiffuse"); dif.inputs[0].default_value = (1, 1, 1, 1)
    s2r = nt.nodes.new("ShaderNodeShaderToRGB"); L(dif.outputs[0], s2r.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); r = ramp.color_ramp; r.interpolation = "EASE"
    r.elements[0].position = 0.02; r.elements[0].color = tuple(sombra) + (1,)
    r.elements[1].position = 0.30; r.elements[1].color = (1, 1, 1, 1)
    e = r.elements.new(0.85); e.color = (brilho, brilho, brilho * 0.97, 1)
    L(s2r.outputs[0], ramp.inputs[0])
    base = nt.nodes.new("ShaderNodeMix"); base.data_type = "RGBA"; base.blend_type = "MULTIPLY"; base.inputs[0].default_value = 1
    if tex is not None: L(tex(nt).outputs[0], base.inputs[6])
    else: base.inputs[6].default_value = lin(cor)
    L(ramp.outputs[0], base.inputs[7])
    # --- modo noite: multiplicador = mix(1, mix(azul, quente, luz_local), NOITE)
    bw = nt.nodes.new("ShaderNodeRGBToBW"); L(s2r.outputs[0], bw.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.clamp = True
    mr.inputs[1].default_value = 1.2; mr.inputs[2].default_value = 4.0; mr.inputs[3].default_value = 0; mr.inputs[4].default_value = 1
    L(bw.outputs[0], mr.inputs[0])
    nq = nt.nodes.new("ShaderNodeMix"); nq.data_type = "RGBA"; nq.blend_type = "MIX"
    nq.inputs[6].default_value = NOITE_MUL + (1,); nq.inputs[7].default_value = NOITE_QUENTE + (1,)
    L(mr.outputs[0], nq.inputs[0])
    val = nt.nodes.new("ShaderNodeValue"); val.name = "NOITE"; val.outputs[0].default_value = 0
    nm = nt.nodes.new("ShaderNodeMix"); nm.data_type = "RGBA"; nm.blend_type = "MIX"
    nm.inputs[6].default_value = (1, 1, 1, 1); L(nq.outputs[2], nm.inputs[7]); L(val.outputs[0], nm.inputs[0])
    fin = nt.nodes.new("ShaderNodeMix"); fin.data_type = "RGBA"; fin.blend_type = "MULTIPLY"; fin.inputs[0].default_value = 1
    L(base.outputs[2], fin.inputs[6]); L(nm.outputs[2], fin.inputs[7])
    em = nt.nodes.new("ShaderNodeEmission"); L(fin.outputs[2], em.inputs[0]); L(em.outputs[0], out.inputs[0])
    HORA["noite"].append(val.outputs[0])
    _cache[k] = m; return m


def emissivo(cor, forca=3.0, nome="emis", noite=None, hora=True):
    """material que brilha. noite=(cor, forca) troca no modo noite; hora=False: igual sempre."""
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = lin(cor); em.inputs[1].default_value = forca; nt.links.new(em.outputs[0], out.inputs[0])
    if hora:
        nc, nf = noite if noite else (tuple(v * .35 for v in cor), forca * .6)
        HORA["emis"].append((em, (lin(cor), forca), (lin(nc), nf)))
    return m


def gradiente(cor_baixo, cor_cima, z0, z1, forca=1.0, nome="ceu", noite=None):
    """emissao em gradiente vertical (coordenada do objeto em Z). noite=(baixo, cima)."""
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission"); em.inputs[1].default_value = forca
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = z0; mr.inputs[2].default_value = z1; L(sep.outputs[2], mr.inputs[0])
    rp = nt.nodes.new("ShaderNodeValToRGB"); L(mr.outputs[0], rp.inputs[0]); L(rp.outputs[0], em.inputs[0]); L(em.outputs[0], out.inputs[0])
    rp.color_ramp.elements[0].color = lin(cor_baixo); rp.color_ramp.elements[1].color = lin(cor_cima)
    nb, nc = noite if noite else ((40, 50, 95), (8, 12, 35))
    HORA.setdefault("grad", []).append((rp.color_ramp, (lin(cor_baixo), lin(cor_cima)), (lin(nb), lin(nc))))
    return m


# ---------------- texturas (fabricas: recebem o node_tree e devolvem um no com saida de cor) ----------------
def _coord(nt, plano="xy"):
    """posicao no MUNDO (textura continua entre pecas). plano: 'xy' piso, 'xz' parede de fundo, 'yz' parede lateral
    (para texturas 2D como tijolo)."""
    g = nt.nodes.new("ShaderNodeNewGeometry")
    if plano == "xy": return g.outputs["Position"]
    sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(g.outputs["Position"], sp.inputs[0])
    cb = nt.nodes.new("ShaderNodeCombineXYZ"); a, b = (0, 2) if plano == "xz" else (1, 2)
    nt.links.new(sp.outputs[a], cb.inputs[0]); nt.links.new(sp.outputs[b], cb.inputs[1]); return cb.outputs[0]

def tex_xadrez(a, b, esc=1.4):
    def f(nt):
        t = nt.nodes.new("ShaderNodeTexChecker"); t.inputs[1].default_value = lin(a); t.inputs[2].default_value = lin(b); t.inputs[3].default_value = esc
        nt.links.new(_coord(nt), t.inputs[0]); return t
    f.__name__ = f"xadrez{a}{b}{esc}"; return f

def tex_tijolo(a, b, arg, esc=1.0, larg=0.5, alt=0.25, arg_tam=0.02, plano="xy"):
    """tijolo / tabua (larg grande, alt pequena) / pedra (blocos grandes)."""
    def f(nt):
        t = nt.nodes.new("ShaderNodeTexBrick"); t.inputs["Color1"].default_value = lin(a); t.inputs["Color2"].default_value = lin(b)
        t.inputs["Mortar"].default_value = lin(arg); t.inputs["Scale"].default_value = esc; t.inputs["Mortar Size"].default_value = arg_tam
        t.inputs["Brick Width"].default_value = larg; t.inputs["Row Height"].default_value = alt; t.inputs["Bias"].default_value = 0
        nt.links.new(_coord(nt, plano), t.inputs[0]); return t
    f.__name__ = f"tij{a}{b}{arg}{esc}{larg}{alt}{plano}"; return f

def por_plano(f):
    """marca uma funcao plano->textura para paredes (sala aplica 'xz' no fundo e 'yz' nas laterais)."""
    f.por_plano = True; return f

def tex_ruido(cor, var=0.14, esc=2.5):
    """cor com manchas suaves (paredes com variacao)."""
    def f(nt):
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = esc; n.inputs["Detail"].default_value = 3
        nt.links.new(_coord(nt), n.inputs[0])
        rp = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(n.outputs[0], rp.inputs[0])
        c0 = tuple(max(0, v * (1 - var)) for v in cor); c1 = tuple(min(255, v * (1 + var * .6)) for v in cor)
        rp.color_ramp.elements[0].position = .35; rp.color_ramp.elements[0].color = lin(c0)
        rp.color_ramp.elements[1].position = .65; rp.color_ramp.elements[1].color = lin(c1)
        return rp
    f.__name__ = f"ruido{cor}{var}{esc}"; return f

def tex_listras(a, b, esc=4.0):
    def f(nt):
        w = nt.nodes.new("ShaderNodeTexWave"); w.inputs["Scale"].default_value = esc; w.inputs["Distortion"].default_value = 0
        nt.links.new(_coord(nt), w.inputs[0])
        rp = nt.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.interpolation = "CONSTANT"; nt.links.new(w.outputs[1], rp.inputs[0])
        rp.color_ramp.elements[0].color = lin(a); rp.color_ramp.elements[1].position = .5; rp.color_ramp.elements[1].color = lin(b)
        return rp
    f.__name__ = f"listra{a}{b}{esc}"; return f


# ---------------- geometria base ----------------
def link(ob, pai=None):
    col.objects.link(ob)
    if pai: ob.parent = pai
    return ob

def raiz(nome, loc=(0, 0, 0), rz=0, pai=None, esc=1.0):
    e = bpy.data.objects.new(nome, None); e.location = loc; e.rotation_euler = (0, 0, radians(rz)); e.scale = (esc,) * 3; link(e, pai); return e

def contorno(ob, esp=0.016):
    ob.data.materials.append(PRETO)
    m = ob.modifiers.new("contorno", "SOLIDIFY"); m.thickness = esp; m.offset = 1; m.use_flip_normals = True
    m.material_offset = len(ob.data.materials) - 1; m.use_rim = False
    return ob

def suave(ob):
    for p in ob.data.polygons: p.use_smooth = True
    return ob

def malha(nome, bm, mat, pai=None, loc=(0, 0, 0), esp=0.016, lisa=True):
    me = bpy.data.meshes.new(nome); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(nome, me); ob.location = loc; me.materials.append(mat)
    if lisa: suave(ob)
    link(ob, pai)
    if esp: contorno(ob, esp)
    return ob

def esfera(nome, r, mat, pai=None, loc=(0, 0, 0), esc=(1, 1, 1), esp=0.016, seg=32):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(8, seg // 2), radius=r)
    ob = malha(nome, bm, mat, pai, loc, esp); ob.scale = esc; return ob

def capsula(nome, r, h, mat, pai=None, loc=(0, 0, 0), esc=(1, 1, 1), esp=0.018):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=r)
    for v in bm.verts: v.co.z += h / 2 if v.co.z > 0 else -h / 2
    ob = malha(nome, bm, mat, pai, loc, esp); ob.scale = esc; return ob

def caixa(nome, tam, mat, pai=None, loc=(0, 0, 0), esp=0.012, rot=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x * tam[0], v.co.y * tam[1], v.co.z * tam[2]))
    ob = malha(nome, bm, mat, pai, loc, esp, lisa=False); ob.rotation_euler = [radians(a) for a in rot]; return ob

def cilindro(nome, r, h, mat, pai=None, loc=(0, 0, 0), esp=0.012, seg=32, r2=None, rot=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r2 if r2 is not None else r, depth=h)
    ob = malha(nome, bm, mat, pai, loc, esp); ob.rotation_euler = [radians(a) for a in rot]; return ob

def torno(nome, perfil, mat, pai=None, loc=(0, 0, 0), esp=0.012, seg=32, rot=(0, 0, 0)):
    """perfil [(raio, z), ...] girado em volta de Z (bacia, vaso, garrafa, frasco)."""
    bm = bmesh.new(); vs = [bm.verts.new((r, 0, z)) for r, z in perfil]
    es = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), steps=seg, angle=radians(360))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = malha(nome, bm, mat, pai, loc, esp); ob.rotation_euler = [radians(a) for a in rot]; return ob

def tubo(nome, pts, raio, mat=None, pai=None, ciclico=False):
    cu = bpy.data.curves.new(nome, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = raio; cu.bevel_resolution = 3; cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1); sp.use_cyclic_u = ciclico
    for p, c in zip(sp.points, pts): p.co = (c[0], c[1], c[2], 1)
    ob = bpy.data.objects.new(nome, cu); cu.materials.append(mat or TINTA); link(ob, pai); return ob

def anel(nome, r, raio, mat, pai=None, loc=(0, 0, 0), rot=(0, 0, 0), n=32):
    ob = tubo(nome, [(cos(2 * pi * i / n) * r, sin(2 * pi * i / n) * r, 0) for i in range(n)], raio, mat, pai, ciclico=True)
    ob.location = loc; ob.rotation_euler = [radians(a) for a in rot]; return ob

def fonte():
    global _fonte
    if _fonte is None:
        for f in FONTES:
            if os.path.exists(f):
                try: _fonte = bpy.data.fonts.load(f); break
                except Exception: pass
        _fonte = _fonte or False
    return _fonte or None

def texto(nome, txt, tam, mat, pai=None, loc=(0, 0, 0), rot=(90, 0, 0)):
    cu = bpy.data.curves.new(nome, "FONT"); cu.body = txt; cu.size = tam; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = 0.004
    f = fonte()
    if f: cu.font = f
    ob = bpy.data.objects.new(nome, cu); cu.materials.append(mat); ob.location = loc; ob.rotation_euler = [radians(a) for a in rot]; link(ob, pai); return ob

def plano_grade(nome, larg, comp, nx, ny, f_z, mat, loc=(0, 0, 0), esp=0):
    """malha em grade com altura z = f_z(x, y) (mar com ondas, terreno)."""
    bm = bmesh.new(); vs = []
    for j in range(ny + 1):
        lin_ = []
        for i in range(nx + 1):
            x = -larg / 2 + larg * i / nx; y = -comp / 2 + comp * j / ny
            lin_.append(bm.verts.new((x, y, f_z(x + loc[0], y + loc[1]))))
        vs.append(lin_)
    for j in range(ny):
        for i in range(nx): bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    return malha(nome, bm, mat, None, loc, esp)


# ---------------- modo dia/noite ----------------
def por_hora(ob, mat_dia, mat_noite):
    """troca o material do objeto conforme a hora."""
    HORA["mats"].append((ob, mat_dia, mat_noite)); return ob

def so_na(obs, hora):
    for ob in obs if isinstance(obs, (list, tuple)) else [obs]:
        for o in [ob] + list(ob.children_recursive): HORA["vis"].append((o, hora))

def luz_ponto(nome, loc, dia=40, noite=260, cor=(1, .78, .5), raio=.25, pai=None, tipo="POINT"):
    l = bpy.data.lights.new(nome, tipo); l.color = cor; l.shadow_soft_size = raio
    o = bpy.data.objects.new(nome, l); o.location = loc; link(o, pai)
    HORA["luzes"].append((l, (dia, cor), (noite, cor))); return o

def luz_geral(sol=3.2, sol_rot=(55, -8, -35), fill=260, mundo=(70, 62, 58), mundo_f=.6, lua=0.35):
    """sol quente + area fria; na noite o sol vira luar azul fraco e o mundo escurece."""
    s = bpy.data.lights.new("sol", "SUN"); s.angle = radians(6)
    so = bpy.data.objects.new("sol", s); so.rotation_euler = [radians(a) for a in sol_rot]; link(so)
    HORA["luzes"].append((s, (sol, (1, .93, .82)), (lua, (.55, .65, 1))))
    f = bpy.data.lights.new("fill", "AREA"); f.size = 6
    fo = bpy.data.objects.new("fill", f); fo.location = (0, -6, 4); fo.rotation_euler = (radians(60), 0, 0); link(fo)
    HORA["luzes"].append((f, (fill, (.75, .85, 1)), (fill * .3, (.45, .55, 1))))
    w = bpy.data.worlds.new("mundo"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    HORA["mundo"] = (bg, (lin(mundo), mundo_f), (lin((22, 28, 60)), mundo_f * .45))

def set_hora(h):
    n = h != "dia"   # 'noite' e horas extras (ex.: 'entardecer') partem da noite; HORA['hook'](h) ajusta no fim
    for v in HORA["noite"]: v.default_value = 1.0 if n else 0.0
    for em, d, nn in HORA["emis"]:
        c, f = nn if n else d; em.inputs[0].default_value = c; em.inputs[1].default_value = f
    for rp, d, nn in HORA.get("grad", []):
        c0, c1 = nn if n else d; rp.elements[0].color = c0; rp.elements[1].color = c1
    for l, d, nn in HORA["luzes"]:
        e, c = nn if n else d; l.energy = e; l.color = c
    for ob, md, mn in HORA["mats"]:
        ob.data.materials[0] = mn if n else md
    for o, hh in HORA["vis"]: o.hide_render = (hh != h)
    if "mundo" in HORA:
        bg, d, nn = HORA["mundo"]; c, f = nn if n else d; bg.inputs[0].default_value = c; bg.inputs[1].default_value = f
    if HORA.get("hook"): HORA["hook"](h)


# ---------------- paleta comum ----------------
def P():
    return dict(
        madeira=toon((125, 75, 42), "madeira"), madeira_esc=toon((80, 46, 28), "madeira_esc"), madeira_cl=toon((175, 120, 70), "madeira_cl"),
        latao=toon((225, 175, 70), "latao", brilho=1.3), ferro=toon((70, 72, 80), "ferro"), ouro=toon((240, 190, 50), "ouro", brilho=1.35),
        vermelho=toon((185, 35, 40), "vermelho"), branco=toon((236, 234, 225), "branco_p"), pedra=toon((150, 145, 135), "pedra_c"),
        corda=toon((190, 160, 110), "corda"), papel=toon((240, 228, 195), "papel"), verde=toon((60, 140, 70), "folha"))


# ================= KIT: INTERIOR =================
def parede_vaos(nome, eixo, pos, a0, a1, alt, mat, vaos=(), esp=.2, z0=0):
    """parede plana com aberturas reais. eixo='y': parede no plano y=pos indo de x=a0 a a1;
    eixo='x': plano x=pos indo de y=a0 a a1. vaos=[(centro, z_baixo, largura, altura)]."""
    cortes = sorted({a0, a1} | {c - l / 2 for c, _, l, _ in vaos} | {c + l / 2 for c, _, l, _ in vaos})
    obs = []
    for i in range(len(cortes) - 1):
        u0, u1 = cortes[i], cortes[i + 1]; um = (u0 + u1) / 2
        if u1 - u0 < 1e-4: continue
        bloq = sorted((zb, zb + a) for c, zb, l, a in vaos if c - l / 2 <= um <= c + l / 2)
        zs, z = [], z0
        for zb, zt in bloq:
            if zb > z: zs.append((z, zb))
            z = max(z, zt)
        if z < z0 + alt: zs.append((z, z0 + alt))
        for k, (za, zb) in enumerate(zs):
            if eixo == "y": obs.append(caixa(f"{nome}{i}_{k}", (u1 - u0, esp, zb - za), mat, loc=(um, pos, (za + zb) / 2), esp=0))
            else: obs.append(caixa(f"{nome}{i}_{k}", (esp, u1 - u0, zb - za), mat, loc=(pos, um, (za + zb) / 2), esp=0))
    return obs

def sala(parede=(150, 175, 150), lambri=(105, 62, 40), piso="xadrez", teto="vigas", x0=-8, x1=8, y0=-6, y1=4.0, alt=4.2,
         cor_piso=((205, 190, 160), (120, 62, 48)), cor_teto=(225, 220, 200), vaos_fundo=(), vaos_esq=(), vaos_dir=(), tex_parede=None, cornija=True):
    """caixa de sala: piso, parede do fundo (y=y1) e laterais (x=x0, x1), teto, lambri e cornija."""
    pal = P(); a, b = cor_piso
    tx = {"xadrez": tex_xadrez(a, b, 1.4), "tabua": tex_tijolo(a, b, (60, 38, 24), 1.0, 2.0, 0.22, 0.012),
          "pedra": tex_tijolo(a, b, (70, 66, 60), 1.0, 0.9, 0.7, 0.03), "liso": None}[piso]
    caixa("piso", (x1 - x0 + 2, y1 - y0 + 2, .1), toon(a, "piso_" + piso, tex=tx), loc=((x0 + x1) / 2, (y0 + y1) / 2, -.05), esp=0)
    # tex_parede: textura pronta ou funcao(plano) -> textura (tijolo precisa do plano 'xz'/'yz')
    if callable(tex_parede) and getattr(tex_parede, "por_plano", False):
        PF = toon(parede, "parede_f", sombra=(0.55, 0.58, 0.66), tex=tex_parede("xz")); PL = toon(parede, "parede_l", sombra=(0.55, 0.58, 0.66), tex=tex_parede("yz"))
    else:
        PF = PL = toon(parede, "parede", sombra=(0.55, 0.58, 0.66), tex=tex_parede or tex_ruido(parede, .12, 1.6))
    hp = alt + (1.6 if teto == "abobada" else .2)
    parede_vaos("par_fundo", "y", y1 + .1, x0, x1, hp, PF, vaos_fundo)
    parede_vaos("par_esq", "x", x0 - .1, y0, y1 + .2, hp, PL, vaos_esq)
    parede_vaos("par_dir", "x", x1 + .1, y0, y1 + .2, hp, PL, vaos_dir)
    if lambri:
        LB = toon(lambri, "lambri")
        caixa("lambri_f", (x1 - x0, .1, 1.0), LB, loc=((x0 + x1) / 2, y1 - .02, .5), esp=.01)
        caixa("lambri_ft", (x1 - x0, .16, .07), pal["madeira_esc"], loc=((x0 + x1) / 2, y1 - .04, 1.02), esp=.01)
        for s, x in ((1, x0), (-1, x1)):
            caixa(f"lambri_l{s}", (.1, y1 - y0, 1.0), LB, loc=(x + s * .02, (y0 + y1) / 2, .5), esp=.01)
            caixa(f"lambri_lt{s}", (.16, y1 - y0, .07), pal["madeira_esc"], loc=(x + s * .04, (y0 + y1) / 2, 1.02), esp=.01)
    if cornija:
        CO = toon((230, 225, 205), "cornija")
        caixa("cornija_f", (x1 - x0, .28, .16), CO, loc=((x0 + x1) / 2, y1 - .1, alt - .25), esp=.01)
        for s, x in ((1, x0), (-1, x1)): caixa(f"cornija_l{s}", (.28, y1 - y0, .16), CO, loc=(x + s * .1, (y0 + y1) / 2, alt - .25), esp=.01)
    TT = toon(cor_teto, "teto")
    if teto == "abobada":
        caixa("teto", (x1 - x0 + 1, y1 - y0 + 1, .1), TT, loc=((x0 + x1) / 2, (y0 + y1) / 2, alt + 1.4), esp=0)
        for i, y in enumerate([y0 + k * 2.0 for k in range(int((y1 - y0) / 2) + 1)]):
            pts = [((x0 + x1) / 2 + cos(radians(a)) * (x1 - x0) / 2, y, alt - .2 + sin(radians(a)) * 1.5) for a in range(0, 181, 10)]
            tubo(f"arco{i}", pts, .12, toon((200, 190, 165), "arco"))
    else:
        caixa("teto", (x1 - x0 + 1, y1 - y0 + 1, .1), TT, loc=((x0 + x1) / 2, (y0 + y1) / 2, alt), esp=0)
        if teto == "vigas":
            n = int((x1 - x0) / 2.4) + 1
            for i in range(n): caixa(f"viga{i}", (.25, y1 - y0, .22), pal["madeira_esc"], loc=(x0 + .8 + i * 2.4, (y0 + y1) / 2, alt - .11), esp=.01)

def janela(nome, loc, rz=0, l=1.3, a=2.0, vidro="dia", cortina=(150, 40, 45), moldura=None, cruz=True, aberta=False):
    """janela na parede (frente da janela = -Y local). vidro emissivo azul de dia, azul-escuro a noite.
    aberta=True: sem vidro (usar com parede_vaos para ver o lado de fora)."""
    pal = P(); r = raiz(nome, loc, rz); MD = moldura or pal["madeira_esc"]
    if not aberta:
        V = _cache.get("_vidro") or emissivo((205, 230, 255), 2.2, "vidro", noite=((30, 45, 105), 1.0)); _cache["_vidro"] = V
        caixa(nome + "_v", (l, .05, a), V, r, (0, 0, 0), esp=0)
    caixa(nome + "_mt", (l + .2, .16, .12), MD, r, (0, -.05, a / 2 + .06), .01)
    caixa(nome + "_mb", (l + .3, .3, .1), MD, r, (0, -.1, -a / 2 - .05), .01)
    for s in (-1, 1): caixa(f"{nome}_ml{s}", (.1, .16, a), MD, r, (s * (l / 2 + .05), -.05, 0), .01)
    if cruz:
        caixa(nome + "_cv", (.06, .1, a), MD, r, (0, -.05, 0), 0); caixa(nome + "_ch", (l, .1, .06), MD, r, (0, -.05, a * .15), 0)
    if cortina:
        C = toon(cortina, f"cortina{cortina}", tex=tex_listras(cortina, tuple(v * .8 for v in cortina), 9))
        for s in (-1, 1): caixa(f"{nome}_c{s}", (.3, .1, a + .35), C, r, (s * (l / 2 + .18), -.14, .05), .012)
        caixa(nome + "_cb", (l + .9, .14, .22), C, r, (0, -.16, a / 2 + .25), .012)
    return r

def porta(nome, loc, rz=0, l=1.0, a=2.3, dupla=False, cor=None, placa=None):
    pal = P(); r = raiz(nome, loc, rz); MD = toon(cor, f"porta{cor}") if cor else pal["madeira"]
    n = 2 if dupla else 1; w = l / n
    for k in range(n):
        x = -l / 2 + w / 2 + k * w
        caixa(f"{nome}_f{k}", (w - .02, .08, a), MD, r, (x, 0, a / 2), .014)
        for j in (0, 1): caixa(f"{nome}_p{k}{j}", (w * .62, .04, a * .32), pal["madeira_esc"], r, (x, -.05, a * (.28 + j * .42)), .008)
        esfera(f"{nome}_m{k}", .045, pal["latao"], r, (x + (w * .36 if k == 0 else -w * .36) * (1 if n == 1 or k == 0 else 1), -.09, a * .45), esp=.006)
    caixa(nome + "_bt", (l + .3, .14, .14), pal["madeira_esc"], r, (0, -.02, a + .07), .012)
    for s in (-1, 1): caixa(f"{nome}_bl{s}", (.14, .14, a + .14), pal["madeira_esc"], r, (s * (l / 2 + .07), -.02, a / 2), .012)
    if placa:
        caixa(nome + "_pl", (max(1.2, len(placa) * .13), .04, .3), pal["papel"], r, (0, -.04, a + .45), .01)
        texto(nome + "_plt", placa, .15, toon((40, 30, 25), "placa_txt"), r, (0, -.07, a + .45))
    return r

def quadro(nome, loc, rz=0, l=.75, a=.95, cor=(70, 95, 140), moldura=None, retrato=False):
    pal = P(); r = raiz(nome, loc, rz)
    caixa(nome + "_m", (l, .05, a), moldura or pal["ouro"], r, (0, 0, 0), .01)
    caixa(nome + "_t", (l * .8, .05, a * .84), toon(cor, f"tela{cor}"), r, (0, -.02, 0), 0)
    if retrato:
        esfera(nome + "_cab", min(l, a) * .16, toon((235, 205, 175), "pele_q"), r, (0, -.05, a * .1), (1, .3, 1.2), 0)
        esfera(nome + "_om", min(l, a) * .3, toon(tuple(v * .5 for v in cor), f"roupa_q{cor}"), r, (0, -.05, -a * .3), (1.2, .3, .7), 0)
    else:
        esfera(nome + "_sol", min(l, a) * .1, toon((250, 220, 120), "q_sol"), r, (l * .2, -.05, a * .22), (1, .3, 1), 0)
        caixa(nome + "_mo", (l * .8, .02, a * .25), toon((80, 120, 70), "q_morro"), r, (0, -.05, -a * .26), 0, rot=(0, 8, 0))
    return r

def luminaria(nome, tipo, loc, rz=0, cor=(255, 205, 130), dia=40, noite=280, pai=None):
    """arandela (parede) | lampiao (pendurado/poste) | lustre (teto) | pendente (fabrica) | vela."""
    pal = P(); r = raiz(nome, loc, rz, pai)
    LZ = _cache.get(("lamp", cor)) or emissivo(cor, 5.0, f"lampada{cor}", noite=(cor, 9.0)); _cache[("lamp", cor)] = LZ
    if tipo == "arandela":
        caixa(nome + "_b", (.12, .14, .3), pal["latao"], r, (0, 0, 0), .008)
        tubo(nome + "_h", [(0, -.05, 0), (0, -.2, .12)], .02, pal["latao"], r)
        torno(nome + "_cup", [(0, 0), (.08, .02), (.1, .1), (0, .1)], pal["latao"], r, (0, -.2, .1), .006, 16)
        esfera(nome + "_l", .1, LZ, r, (0, -.2, .27), (1, 1, 1.3), 0)
        luz_ponto(nome + "_luz", (0, -.45, .3), dia, noite, pai=r)
    elif tipo == "lampiao":
        tubo(nome + "_g", [(0, 0, .45), (0, 0, .75)], .012, pal["ferro"], r)
        caixa(nome + "_tp", (.26, .26, .05), pal["ferro"], r, (0, 0, .42), .008)
        cilindro(nome + "_ch", .16, .14, pal["ferro"], r, (0, 0, .5), .008, 4, r2=.02, rot=(0, 0, 45))
        caixa(nome + "_vd", (.2, .2, .3), LZ, r, (0, 0, .24), 0)
        for sx in (-1, 1):
            for sy in (-1, 1): caixa(f"{nome}_ar{sx}{sy}", (.025, .025, .32), pal["ferro"], r, (sx * .1, sy * .1, .24), 0)
        caixa(nome + "_bs", (.24, .24, .05), pal["ferro"], r, (0, 0, .07), .008)
        luz_ponto(nome + "_luz", (0, -.2, .24), dia, noite, pai=r)
    elif tipo == "lustre":
        tubo(nome + "_c", [(0, 0, 0), (0, 0, -.7)], .015, pal["ouro"], r)
        anel(nome + "_a", .55, .035, pal["ouro"], r, (0, 0, -.95))
        anel(nome + "_a2", .3, .03, pal["ouro"], r, (0, 0, -.75))
        esfera(nome + "_ct", .12, pal["ouro"], r, (0, 0, -.85), esp=.008)
        for i in range(8):
            a = 2 * pi * i / 8; x, y = cos(a) * .55, sin(a) * .55
            cilindro(f"{nome}_v{i}", .025, .14, pal["branco"], r, (x, y, -.86), .005, 10)
            esfera(f"{nome}_ch{i}", .045, LZ, r, (x, y, -.75), (1, 1, 1.5), 0)
            esfera(f"{nome}_gt{i}", .03, toon((200, 230, 255), "cristal", brilho=1.4), r, (x, y, -1.05), (1, 1, 1.6), .004, 10)
        luz_ponto(nome + "_luz", (0, 0, -1.0), dia * 2, noite * 1.6, pai=r, raio=.6)
    elif tipo == "pendente":
        tubo(nome + "_c", [(0, 0, 0), (0, 0, -.8)], .012, pal["ferro"], r)
        torno(nome + "_cp", [(0, 0), (.06, 0), (.35, -.25), (.36, -.27), (0, -.05)], toon((60, 85, 70), "cupula_ind"), r, (0, 0, -.8), .01, 24)
        esfera(nome + "_l", .1, LZ, r, (0, 0, -1.02), esp=0)
        luz_ponto(nome + "_luz", (0, 0, -1.2), dia, noite, pai=r, raio=.4)
    elif tipo == "vela":
        cilindro(nome + "_pr", .08, .03, pal["latao"], r, (0, 0, .015), .006, 16)
        cilindro(nome + "_v", .03, .2, pal["branco"], r, (0, 0, .13), .005, 12)
        esfera(nome + "_ch", .03, LZ, r, (0, 0, .27), (1, 1, 1.7), 0)
        luz_ponto(nome + "_luz", (0, -.1, .35), dia * .3, noite * .35, pai=r, raio=.1)
    return r

def mesa(nome, loc, rz=0, l=1.6, p=.8, a=.8, mat=None, toalha=None):
    pal = P(); r = raiz(nome, loc, rz); M = mat or pal["madeira"]
    caixa(nome + "_t", (l, p, .07), M, r, (0, 0, a), .012)
    for sx in (-1, 1):
        for sy in (-1, 1): caixa(f"{nome}_p{sx}{sy}", (.07, .07, a), pal["madeira_esc"], r, (sx * (l / 2 - .08), sy * (p / 2 - .08), a / 2), .008)
    if toalha: caixa(nome + "_to", (l + .04, p * .5, .015), toon(toalha, f"toalha{toalha}"), r, (0, 0, a + .045), .006)
    return r

def cadeira(nome, loc, rz=0, mat=None, estofado=None):
    pal = P(); r = raiz(nome, loc, rz); M = mat or pal["madeira"]
    caixa(nome + "_a", (.45, .45, .06), toon(estofado, f"estof{estofado}") if estofado else M, r, (0, 0, .46), .01)
    caixa(nome + "_e", (.45, .05, .55), M, r, (0, .21, .78), .01)
    for sx in (-1, 1):
        for sy in (-1, 1): caixa(f"{nome}_p{sx}{sy}", (.05, .05, .46), pal["madeira_esc"], r, (sx * .19, sy * .19, .23), .006)
    return r

def banco(nome, loc, rz=0, l=1.8, encosto=True):
    pal = P(); r = raiz(nome, loc, rz)
    caixa(nome + "_a", (l, .45, .08), pal["madeira"], r, (0, 0, .48), .012)
    if encosto: caixa(nome + "_e", (l, .06, .5), pal["madeira"], r, (0, .25, .8), .012)
    for s in (-1, 1): caixa(f"{nome}_p{s}", (.08, .4, .46), pal["madeira_esc"], r, (s * (l / 2 - .1), 0, .23), .01)
    return r

def armario(nome, loc, rz=0, l=1.0, p=.45, a=1.9, frascos=True, vidro=True):
    pal = P(); r = raiz(nome, loc, rz)
    caixa(nome + "_c", (l, p, a), pal["madeira_esc"], r, (0, 0, a / 2), .014)
    cores = [(60, 120, 170), (170, 90, 60), (90, 160, 100), (200, 190, 120), (150, 70, 150)]
    for k in range(3):
        caixa(f"{nome}_pr{k}", (l * .9, p * .85, .04), pal["madeira"], r, (0, -.03, a * .28 + k * a * .26), .006)
        if frascos:
            for j in range(4):
                cc = cores[(j + k) % 5]
                torno(f"{nome}_f{k}{j}", [(0, 0), (.06, 0), (.06, .14), (.025, .2), (.025, .24), (0, .24)], toon(cc, f"frasco{cc}"), r,
                      (-l * .33 + j * l * .22, -.05, a * .28 + k * a * .26 + .02), .006, 14)
    return r

def estante(nome, loc, rz=0, l=1.4, p=.35, a=2.2, livros=True, n=4):
    pal = P(); r = raiz(nome, loc, rz)
    for s in (-1, 1): caixa(f"{nome}_l{s}", (.06, p, a), pal["madeira_esc"], r, (s * l / 2, 0, a / 2), .01)
    caixa(nome + "_fd", (l, .03, a), pal["madeira_esc"], r, (0, p / 2, a / 2), 0)
    cores = [(150, 40, 45), (40, 70, 130), (60, 110, 60), (150, 110, 50), (90, 50, 100), (180, 150, 90)]
    for k in range(n + 1):
        z = .05 + k * (a - .1) / n
        caixa(f"{nome}_pr{k}", (l, p, .05), pal["madeira"], r, (0, 0, z), .008)
        if livros and k < n:
            x = -l / 2 + .08
            while x < l / 2 - .12:
                w = random.uniform(.05, .1); h = random.uniform(.24, .36); cc = random.choice(cores)
                caixa(f"{nome}_lv{k}_{x:.2f}", (w, p * .8, h), toon(cc, f"livro{cc}"), r, (x + w / 2, -.02, z + .025 + h / 2), .005)
                x += w + .01
    return r

def barril(nome, loc, rz=0, r_=.32, h=.85, deitado=False):
    pal = P(); rr = raiz(nome, loc, rz)
    perf = [(0, 0), (r_ * .82, 0)] + [(r_ * (.82 + .18 * sin(pi * i / 8)), h * i / 8) for i in range(1, 8)] + [(r_ * .82, h), (0, h)]
    b = torno(nome + "_b", perf, pal["madeira_cl"], rr, (0, 0, 0), .014, 28)
    for k, z in enumerate((.12, .5, .88)): anel(f"{nome}_ar{k}", r_ * (.85 + .15 * sin(pi * z)) + .006, .018, pal["ferro"], rr, (0, 0, h * z))
    if deitado:
        rr.rotation_euler = (radians(90), 0, radians(rz)); rr.location.z += r_
    return rr

def caixote(nome, loc, rz=0, t=.6, tampa=True):
    pal = P(); r = raiz(nome, loc, rz)
    caixa(nome + "_c", (t, t, t), toon((165, 115, 65), "caixote", tex=tex_tijolo((165, 115, 65), (150, 100, 55), (90, 60, 35), 1, 3, t / 4, .01)), r, (0, 0, t / 2), .014)
    for z in (.08, t - .08): caixa(f"{nome}_r{z:.2f}", (t + .02, t + .02, .07), pal["madeira_esc"], r, (0, 0, z), 0)
    caixa(nome + "_x", (t * 1.3, .03, .07), pal["madeira_esc"], r, (0, -t / 2 - .01, t / 2), 0, rot=(0, 45, 0))
    return r

def tapete(nome, loc, rz=0, l=2.5, c=4.0, cor=(170, 30, 40), borda=(230, 180, 60)):
    r = raiz(nome, loc, rz)
    caixa(nome + "_b", (l, c, .02), toon(borda, f"tap_b{borda}"), r, (0, 0, .01), 0)
    caixa(nome + "_m", (l * .86, c - l * .14, .025), toon(cor, f"tap{cor}", tex=tex_ruido(cor, .08, 3)), r, (0, 0, .013), 0)
    return r

def cortina(nome, loc, rz=0, l=1.6, a=3.0, cor=(150, 40, 45)):
    r = raiz(nome, loc, rz)
    C = toon(cor, f"cortina{cor}", tex=tex_listras(cor, tuple(v * .8 for v in cor), 9))
    bm = bmesh.new(); n = 16; vs0 = []; vs1 = []
    for i in range(n + 1):
        x = -l / 2 + l * i / n; y = sin(i * pi / 2) * .06
        vs0.append(bm.verts.new((x, y, 0))); vs1.append(bm.verts.new((x, y, a)))
    for i in range(n): bm.faces.new((vs0[i], vs0[i + 1], vs1[i + 1], vs1[i]))
    malha(nome + "_p", bm, C, r, (0, 0, 0), .012)
    return r


# ================= KIT: EXTERIOR =================
def ceu(dia=((250, 215, 170), (95, 160, 230)), noite=((45, 55, 110), (8, 12, 38)), dist=40, larg=140, alt=60, estrelas=True):
    """paredao curvo de ceu em gradiente atras de tudo (y=dist). estrelas so a noite."""
    M = gradiente(dia[0], dia[1], 0, alt * .55, 1.0, "ceu", noite)
    bm = bmesh.new(); n = 24; v0 = []; v1 = []
    for i in range(n + 1):
        a = radians(-70 + 140 * i / n); x = sin(a) * dist * 1.6; y = cos(a) * dist
        v0.append(bm.verts.new((x, y, -8))); v1.append(bm.verts.new((x, y, alt)))
    for i in range(n): bm.faces.new((v0[i], v0[i + 1], v1[i + 1], v1[i]))
    c = malha("ceu", bm, M, None, (0, 0, 0), 0)
    if estrelas:
        E = emissivo((255, 255, 235), 4.0, "estrela", hora=False); obs = []
        for i in range(90):
            a = radians(random.uniform(-60, 60)); d = dist * .97
            obs.append(esfera(f"estrela{i}", random.uniform(.05, .13), E, None, (sin(a) * d * 1.6, cos(a) * d, random.uniform(8, alt * .9)), esp=0, seg=6))
        so_na(obs, "noite")
    return c

def sol_lua(loc=(-14, 38, 22), r=2.6):
    s = esfera("sol_disco", r, emissivo((255, 240, 190), 3.0, "sol_m", hora=False), None, loc, esp=0)
    l = esfera("lua_disco", r * .8, emissivo((235, 240, 255), 2.5, "lua_m", hora=False), None, loc, esp=0)
    so_na(s, "dia"); so_na(l, "noite"); return s, l

def chao(tipo="terra", x0=-30, x1=30, y0=-8, y1=40, cor=None):
    tx = {"paralelepipedo": tex_tijolo((125, 120, 115), (100, 96, 92), (60, 56, 52), 4, .5, .35, .05),
          "terra": tex_ruido((150, 115, 75), .18, .8), "grama": tex_ruido((95, 150, 70), .2, .9),
          "areia": tex_ruido((225, 200, 150), .1, .7), "concreto": tex_ruido((150, 150, 145), .12, 1.5)}[tipo]
    return caixa("chao_" + tipo, (x1 - x0, y1 - y0, .1), toon(cor or (150, 140, 120), "chao_" + tipo, tex=tx), loc=((x0 + x1) / 2, (y0 + y1) / 2, -.05), esp=0)

def montanhas(y=34, n=7, alt=(6, 13), cor=(95, 120, 150), x0=-50, x1=50):
    M = toon(cor, "montanha", sombra=(.6, .62, .72)); obs = []
    for i in range(n):
        x = x0 + (x1 - x0) * (i + .5) / n + random.uniform(-3, 3); h = random.uniform(*alt)
        obs.append(cilindro(f"mont{i}", random.uniform(7, 11), h, M, None, (x, y + random.uniform(-2, 2), h / 2 - .5), .03, 7, r2=.6))
    return obs

def mar(y0=-10, y1=45, x0=-50, x1=50, z=-1.2, cor=(40, 110, 170)):
    f = lambda x, y: z + .18 * sin(x * .9 + y * .4) + .12 * sin(y * 1.3 - x * .3)
    m = plano_grade("mar", x1 - x0, y1 - y0, 60, 40, f, toon(cor, "mar", sombra=(.55, .6, .75), brilho=1.25, tex=tex_listras(cor, tuple(min(255, v * 1.25) for v in cor), 1.2)), loc=((x0 + x1) / 2, (y0 + y1) / 2, 0))
    return m

def fachada(nome, loc, rz=0, l=4.0, a=7.0, cor=(200, 150, 110), andares=2, loja=None, cor_loja=(60, 90, 70), telhado=True, porta_=True):
    """predio de epoca (frente = -Y local): terreo com porta/vitrine e placa, andares com janelas
    (acesas a noite), cornija, telhado e chamine."""
    pal = P(); r = raiz(nome, loc, rz)
    caixa(nome + "_c", (l, 1.0, a), toon(cor, f"fach{cor}", tex=tex_ruido(cor, .1, 1.2)), r, (0, .5, a / 2), .014)
    caixa(nome + "_base", (l + .06, 1.04, .5), toon((120, 110, 100), "embasamento"), r, (0, .5, .25), .01)
    JD = _cache.get("_jfd") or toon((60, 85, 120), "jan_fech"); _cache["_jfd"] = JD
    JN = _cache.get("_jfn") or emissivo((255, 200, 110), 3.0, "jan_acesa", hora=False); _cache["_jfn"] = JN
    nj = max(2, int(l / 1.3)); h_and = (a - 2.8) / andares
    for k in range(andares):
        z = 2.9 + h_and * (k + .45)
        for j in range(nj):
            x = -l / 2 + l * (j + .5) / nj
            v = caixa(f"{nome}_j{k}{j}", (.62, .06, h_and * .55), JD, r, (x, -.02, z), 0)
            if random.random() < .6: por_hora(v, JD, JN)
            caixa(f"{nome}_jm{k}{j}", (.78, .12, .1), pal["branco"], r, (x, -.05, z + h_and * .3), .008)
            caixa(f"{nome}_jp{k}{j}", (.8, .2, .08), pal["branco"], r, (x, -.08, z - h_and * .3), .008)
            for s in (-1, 1): caixa(f"{nome}_jx{k}{j}{s}", (.18, .05, h_and * .58), toon((60, 90, 70), "persiana"), r, (x + s * .42, -.05, z), .006)
    caixa(nome + "_corn", (l + .2, 1.2, .2), pal["branco"], r, (0, .5, a + .1), .01)
    caixa(nome + "_div", (l + .1, 1.12, .12), pal["branco"], r, (0, .5, 2.75), .01)
    if telhado:
        bm = bmesh.new(); vs = [bm.verts.new(p) for p in [(-l / 2 - .1, -.15, 0), (l / 2 + .1, -.15, 0), (l / 2 + .1, 1.15, 0), (-l / 2 - .1, 1.15, 0), (-l / 2 - .1, .5, 1.3), (l / 2 + .1, .5, 1.3)]]
        for f in ((0, 1, 5, 4), (3, 2, 5, 4), (0, 3, 4), (1, 2, 5)): bm.faces.new([vs[i] for i in f])
        malha(nome + "_tel", bm, toon((150, 65, 45), "telha", tex=tex_tijolo((150, 65, 45), (130, 55, 40), (90, 40, 30), 3, .4, .25, .03)), r, (0, 0, a + .2), .014, lisa=False)
        caixa(nome + "_cham", (.4, .4, 1.4), toon((140, 80, 60), "chamine"), r, (l * .3, .6, a + 1.0), .01)
    if porta_:
        porta(nome + "_pt", (-l * .25 if loja else 0, -.02, 0), 0, 1.0, 2.2, cor=(90, 50, 30)).parent = r
    if loja:
        caixa(nome + "_vit", (l * .4, .06, 1.4), pal["madeira_esc"], r, (l * .22, -.03, 1.35), .01)
        por_hora(caixa(nome + "_vitv", (l * .36, .04, 1.2), JD, r, (l * .22, -.07, 1.35), 0), JD, JN)
        caixa(nome + "_plc", (l * .8, .1, .45), toon(cor_loja, f"loja{cor_loja}"), r, (0, -.08, 2.45), .012)
        texto(nome + "_plt", loja, .26, toon((245, 225, 160), "letra_loja"), r, (0, -.14, 2.45))
        caixa(nome + "_tol", (l * .45, .8, .05), toon((170, 50, 50), "toldo", tex=tex_listras((170, 50, 50), (235, 225, 210), 6)), r, (l * .22, -.4, 2.15), .01, rot=(-18, 0, 0))
    return r


# ================= RENDER =================
ANG_PADRAO = {"frente": ((0.0, -3.0, 1.2), (0.0, 4.0, 1.42)),
              "direita": ((3.4, -2.6, 1.2), (5.6, 4.0, 1.48)),
              "esquerda": ((-3.4, -2.6, 1.2), (-5.6, 4.0, 1.48))}
CAL_PADRAO = {"frente": [(-0.8, 0.5), (0.8, 0.5), (-1.3, 2.0), (1.2, 1.8)],
              "direita": [(4.4, 0.8), (5.4, 1.6), (3.9, 2.2), (4.2, -0.4)],
              "esquerda": [(-4.4, 0.8), (-5.4, 1.6), (-3.9, 2.2), (-4.2, -0.4)]}

def contar_objetos():
    return len([o for o in bpy.data.objects if o.type in ("MESH", "CURVE", "FONT") and not o.name.startswith(("estrela", "ceu", "piso", "par_", "chao", "teto"))])

def render_placas(nome, construir, angulos=None, pontos_cal=None, pasta="placas", horas=("dia", "noite"), lente=24, so_angulos=None):
    """monta o cenario, renderiza angulo x hora e grava calibracao.json (pe z=0 / topo z=1,92)."""
    from bpy_extras.object_utils import world_to_camera_view
    nova_cena(); construir()
    angulos = angulos or ANG_PADRAO; pontos_cal = pontos_cal or CAL_PADRAO
    saida = os.path.join(pasta, nome); os.makedirs(saida, exist_ok=True)
    sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = AMOSTRAS if ESC >= 1 else 1
    sc.render.resolution_x = int(WW * ESC); sc.render.resolution_y = int(WH * ESC)
    sc.view_settings.view_transform = "Standard"; sc.render.image_settings.file_format = "PNG"
    try: sc.eevee.shadow_pool_size = "1024"
    except Exception: pass
    cd = bpy.data.cameras.new("placa"); cd.lens = lente; cd.sensor_width = 36; cd.clip_end = 300
    cam = bpy.data.objects.new("placa", cd); link(cam); sc.camera = cam
    alvo = bpy.data.objects.new("placa_alvo", None); link(alvo)
    c = cam.constraints.new("TRACK_TO"); c.target = alvo; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    arq = os.path.join(saida, f"calibracao{SUF}.json")
    calib = json.load(open(arq)) if os.path.exists(arq) else {}   # varias execucoes (1 angulo cada) somam no mesmo arquivo
    calib.update({"cenario": nome, "tamanho": [WW, WH], "altura_boneco_m": 1.92, "objetos": contar_objetos()})
    for ang in (so_angulos or angulos):
        pos, alv = angulos[ang]
        cam.location = pos; alvo.location = alv; bpy.context.view_layer.update()
        pts = []
        for x, y in pontos_cal[ang]:
            p0 = world_to_camera_view(sc, cam, Vector((x, y, 0))); p1 = world_to_camera_view(sc, cam, Vector((x, y, 1.92)))
            pts.append({"mundo": [x, y], "pe": [round(p0.x * WW, 1), round((1 - p0.y) * WH, 1)], "topo": [round(p1.x * WW, 1), round((1 - p1.y) * WH, 1)]})
        calib[ang] = pts
        for h in horas:
            set_hora(h); sc.render.filepath = os.path.join(saida, f"{nome}_{ang}_{h}{SUF}.png")
            bpy.ops.render.render(write_still=True)
    json.dump(calib, open(arq, "w"), indent=1, ensure_ascii=False)
    print(f"PLACAS OK {nome} objetos={calib['objetos']}")
    return calib
