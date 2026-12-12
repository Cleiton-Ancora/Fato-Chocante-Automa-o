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


def construir_mapa(nomes, dist, extras=True):
    B.nova_cena(); sc = B.sc
    pos, mundo0 = {}, None
    n = len(nomes)
    for i, nome in enumerate(nomes):
        a = (i - (n - 1) / 2) * math.pi / (max(n, 2) * .9)                         # lugares em arco suave
        off = (math.sin(a) * dist * n / 2.2 if n > 1 else 0, (1 - math.cos(a)) * dist * n / 2.6 if n > 1 else 0, 0)
        off = (i * dist * (1 if i % 2 == 0 else 1), (0 if i % 2 == 0 else dist * .55), 0)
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
    sc.world, B.HORA["mundo"] = mundo0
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


def trajetoria(pt, pos, retrato):
    """quadros do voo de uma ponte: [{p, t, lens, cx, cy, z, foco, m, hora}] em coordenadas do Blender (z para cima). Compartilhado com exportar_mapa.py (three.js)."""
    N = int(pt["n"]); A, Bn = pt["de"], pt["para"]; Wm, Hm = (1080, 1920) if retrato else (1920, 1080)
    pa, ta = pose_placa(A, pos[A], pt.get("ang_de", "frente")); pb, tb = pose_placa(Bn, pos[Bn], pt.get("ang_para", "frente")); d = pt.get("dir", 1)
    fa = pt.get("fit_de", [Wm / 2, Hm / 2, 1.0]); fb = pt.get("fit_para", [Wm / 2, Hm / 2, 1.0]); ce = (Wm / 2, Hm / 2, 1.0)
    D = (pb - pa).length; H = max(30.0, D * .55)
    ha = (ta - pa); ha.z = 0; ha.normalize(); hb = (tb - pb); hb.z = 0; hb.normalize()
    lado = Vector((-ha.y, ha.x, 0)) * d
    mid = (pa + pb) / 2 + lado * D * .25; mid.z = H
    ks = [(pa, ta, 24, *fa),
          (pa - ha * 9 + Vector((0, 0, 8)) + lado * 1.5, ta + lado * 2, 24, *ce),                # recua pela frente aberta e sobe (drone)
          (mid, (pa + pb) / 2, 21, *ce),                                                         # alto, em arco, olhando o mapa
          (pb - hb * 22 - lado * 8 + Vector((0, 0, 10)), tb, 24, *ce),                           # desce em curva ate a frente do cenario B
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
    nomes = spec["cenarios"]; pos = construir_mapa(nomes, spec.get("dist", 90)); sc = B.sc
    try: sc.render.engine = "BLENDER_EEVEE"
    except TypeError: sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = int(spec.get("amostras", 8))
    sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "Standard"; sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 95
    cd = bpy.data.cameras.new("voo"); cd.sensor_width = 36; cd.clip_end = 2500; cd.clip_start = .1
    cam = bpy.data.objects.new("voo", cd); B.link(cam); sc.camera = cam
    alvo = bpy.data.objects.new("voo_alvo", None); B.link(alvo)
    tc = cam.constraints.new("TRACK_TO"); tc.target = alvo; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
    cd.dof.use_dof = True
    retrato = WH > WW; mx = WH if retrato else WW

    def lente(fit, base=24.0):                         # camera 2D do motor (cx, cy, zoom no mundo W x H) -> lente + shift do Blender
        cx, cy, z = fit; Wm, Hm = (1080, 1920) if retrato else (1920, 1080); mxd = Hm if retrato else Wm
        return base * z, z * (cx / Wm - .5) * (Wm / mxd), -z * (cy / Hm - .5) * (Hm / mxd)

    for k, pt in enumerate(spec["pontes"]):
        out = os.path.join(sd, f"p{k}"); N = int(pt["n"])
        if os.path.exists(os.path.join(out, f"f{N - 1:06d}.jpg")): continue
        os.makedirs(out, exist_ok=True); A, Bn = pt["de"], pt["para"]
        for i, f in enumerate(trajetoria(pt, pos, retrato)):
            cam.location = f["p"]; alvo.location = f["t"]; cd.lens, cd.shift_x, cd.shift_y = lente((f["cx"], f["cy"], f["z"]), f["lens"])
            m = f["m"]; cd.dof.focus_distance = f["foco"]; cd.dof.aperture_fstop = 64 if m < .05 else max(3.5, 18 - 14 * m)
            B.set_hora(f["hora"])
            bpy.context.view_layer.update(); sc.render.filepath = os.path.join(out, f"f{i:06d}.jpg"); bpy.ops.render.render(write_still=True)
        print(f"PONTE {k + 1}/{len(spec['pontes'])} {A}->{Bn} {N} quadros {time.time() - t0:.0f}s", flush=True)
    print("MAPA OK", flush=True)


if __name__ == "__main__": main()
