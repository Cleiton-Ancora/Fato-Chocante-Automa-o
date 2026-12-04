"""closes_3d.py - fundos em CLOSE (inserts do objeto-chave) para os 16 cenarios da biblioteca 3D.
Para cada cenario: 2 closes x horas do cenario (dia/noite; cidade_noite = entardecer/noite)
  close_mesa : superficie do cenario (mesa/bancada/balcao/caixote...) de perto, fundo desfocado (DOF)
  close_chao : chao do cenario de perto (objetos grandes: barril, bau, balde...), fundo desfocado
O objeto do dia NAO e desenhado aqui: vem do extras.py (2D) ou de objetos/ (objetos_3d.py).
Saida: <pasta>/<cenario>/<cenario>_close_mesa_<hora>.png (+ close_chao) e closes.json:
  {"close_mesa": [{"mundo": [x, y, z], "pe": [px, py], "ref_30cm": [px, py], "px_por_m": v, "superficie": "..."}], ...}
  (px no mundo 1620x2880, mesmo formato de lista do calibracao.json; "pe" = onde a base do objeto encosta).
Uso: blender -b --python closes_3d.py -- <pasta> [cen1,cen2|todos] [close_mesa,close_chao]
     (nuvem: python3 closes_3d.py <pasta> ...; PLACA_ESC=0.2 para teste)
"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import biblioteca_3d as B
import cenarios_lote1 as L1, cenarios_lote2 as L2, cenarios_lote3 as L3
from math import radians, atan2, degrees, sqrt
from mathutils import Vector

TODOS = {}
for _L in (L1, L2, L3):
    for _n, _t in _L.CENARIOS.items():
        TODOS[_n] = (_t[0], _t[1] or B.ANG_PADRAO, _t[2] or B.CAL_PADRAO, _t[3] if len(_t) > 3 else ("dia", "noite"))

# superficie por cenario: tipo, cor do tampo, cor da base, altura do tampo, largura, profundidade
SUP = {"hospital": ("mesa_metal", (238, 240, 238), (150, 155, 165), .85, 1.3, .7),
       "palacio": ("mesa_toalha", (240, 234, 218), (240, 190, 50), .82, 1.5, .85),
       "navio": ("caixote", (165, 115, 65), (90, 60, 35), .75, 1.2, .9),
       "rua_epoca": ("mesa_toalha", (200, 60, 50), (235, 225, 210), .85, 1.4, .8),
       "laboratorio": ("bancada", (55, 60, 62), (125, 75, 42), .92, 1.6, .8),
       "fabrica": ("bancada", (120, 125, 130), (70, 72, 80), .9, 1.6, .8),
       "mina": ("caixote", (150, 105, 60), (80, 55, 32), .7, 1.2, .9),
       "estacao_trem": ("balcao", (110, 62, 36), (80, 46, 28), 1.0, 1.6, .7),
       "tribunal": ("mesa_feltro", (40, 100, 60), (80, 46, 28), .82, 1.5, .85),
       "sala_aula": ("mesa", (180, 130, 80), (110, 70, 40), .78, 1.0, .65),
       "taverna_cozinha": ("balcao", (125, 75, 42), (80, 46, 28), 1.0, 1.6, .75),
       "escritorio": ("mesa_esc", (225, 225, 220), (70, 75, 85), .76, 1.5, .8),
       "cidade_noite": ("mureta", (160, 160, 155), (120, 120, 118), .6, 1.6, .6),
       "fazenda": ("mesa", (175, 120, 70), (110, 70, 40), .8, 1.4, .8),
       "faroeste": ("caixote", (160, 110, 62), (85, 55, 30), .72, 1.2, .9),
       "oriente": ("mesa_baixa", (120, 25, 25), (30, 22, 20), .38, 1.2, .7)}


def _dir(ang):
    (px, py, _), (tx, ty, _) = ang["frente"]
    dx, dy = tx - px, ty - py; n = sqrt(dx * dx + dy * dy); return dx / n, dy / n


def superficie(cen, P, d):
    """constroi a superficie do close em P (centro) virada para a direcao d; devolve a altura do tampo."""
    tipo, ct, cb, h, l, p = SUP[cen]; pal = B.P()
    rz = degrees(atan2(d[1], d[0])) - 90
    r = B.raiz("cl_sup", (P[0], P[1], 0), rz)
    tab = B.tex_tijolo(ct, tuple(v * .9 for v in ct), tuple(v * .55 for v in ct), 1.0, 2.2, .16, .01)
    if tipo in ("mesa", "mesa_toalha", "mesa_feltro", "mesa_esc", "mesa_metal", "mesa_baixa", "bancada"):
        madeira = tipo in ("mesa", "mesa_toalha", "mesa_feltro")
        MT = B.toon(ct, f"cl_tampo{cen}", tex=tab if tipo == "mesa" else None, brilho=1.25 if tipo in ("mesa_metal", "mesa_baixa") else 1.12)
        MB = B.toon(cb, f"cl_base{cen}", tex=B.tex_tijolo(cb, tuple(v * .9 for v in cb), tuple(v * .55 for v in cb), 1.0, 2.2, .16, .01) if tipo == "bancada" and cen == "laboratorio" else None)
        esp_t = .09 if tipo == "bancada" else .06
        if tipo == "mesa_toalha":
            B.caixa("cl_tampo", (l, p, .05), pal["madeira"], r, (0, 0, h - .025), .012)
            B.caixa("cl_toalha", (l + .06, p + .06, .02), MT, r, (0, 0, h + .01), .008)
            B.caixa("cl_barra", (l + .08, .02, .32), MT, r, (0, -p / 2 - .04, h - .14), .008)
            B.caixa("cl_franja", (l + .1, .025, .05), B.toon(cb, f"cl_fr{cen}", brilho=1.3), r, (0, -p / 2 - .055, h - .3), .006)
        elif tipo == "mesa_feltro":
            B.caixa("cl_tampo", (l, p, .07), pal["madeira_esc"], r, (0, 0, h - .035), .012)
            B.caixa("cl_feltro", (l * .86, p * .8, .012), MT, r, (0, 0, h + .006), .004)
        else:
            B.caixa("cl_tampo", (l, p, esp_t), MT, r, (0, 0, h - esp_t / 2), .012)
        if tipo == "bancada":
            B.caixa("cl_corpo", (l - .06, p - .08, h - .15), MB, r, (0, .02, (h - .15) / 2 + .06), .012)
            for k in range(2): B.caixa(f"cl_gav{k}", (l * .42, .03, .22), pal["madeira_esc"] if cen == "laboratorio" else pal["ferro"], r, ((k - .5) * l * .48, -p / 2 + .01, h - .3), .008)
        else:
            pe = .06 if tipo != "mesa_baixa" else .08
            for sx in (-1, 1):
                for sy in (-1, 1): B.caixa(f"cl_pe{sx}{sy}", (pe, pe, h - .05), MB, r, (sx * (l / 2 - .09), sy * (p / 2 - .09), (h - .05) / 2), .008)
    elif tipo == "balcao":
        MT = B.toon(ct, f"cl_tampo{cen}", tex=tab)
        B.caixa("cl_tampo", (l, p, .08), MT, r, (0, 0, h - .04), .014)
        B.caixa("cl_corpo", (l - .1, p - .12, h - .08), B.toon(cb, f"cl_base{cen}", tex=B.tex_tijolo(cb, tuple(v * .88 for v in cb), tuple(v * .55 for v in cb), 1.0, .3, 2.0, .012)), r, (0, .04, (h - .08) / 2), .014)
        B.caixa("cl_rodape", (l - .06, p - .06, .12), pal["madeira_esc"], r, (0, .04, .06), .01)
    elif tipo == "caixote":
        MT = B.toon(ct, f"cl_tampo{cen}", tex=B.tex_tijolo(ct, tuple(v * .9 for v in ct), (90, 60, 35), 1, 3, .22, .012))
        B.caixa("cl_corpo", (l, p, h), MT, r, (0, 0, h / 2), .014)
        for z in (.08, h - .05): B.caixa(f"cl_ripa{z:.2f}", (l + .03, p + .03, .08), B.toon(cb, f"cl_base{cen}"), r, (0, 0, z), .008)
        B.caixa("cl_x", (l * 1.15, .03, .08), B.toon(cb, f"cl_base{cen}"), r, (0, -p / 2 - .015, h / 2), 0, rot=(0, 32, 0))
    elif tipo == "mureta":
        B.caixa("cl_corpo", (l, p, h), B.toon(ct, f"cl_tampo{cen}", tex=B.tex_ruido(ct, .12, 2.0)), r, (0, 0, h / 2), .014)
        B.caixa("cl_capa", (l + .06, p + .06, .07), B.toon(cb, f"cl_base{cen}"), r, (0, 0, h + .035), .01)
        h += .07
    # enfeite pequeno no canto de tras (fica desfocado, da vida sem disputar com o objeto)
    if tipo in ("mesa", "mesa_toalha", "mesa_feltro", "bancada", "balcao", "mesa_esc", "mesa_metal"):
        x, y = -.27, p * .38
        if cen == "escritorio":
            B.caixa("cl_pap", (.22, .3, .02), pal["papel"], r, (x, y, h + .01), .004, rot=(0, 0, 12))
        elif cen == "hospital":
            B.caixa("cl_band", (.3, .22, .03), B.toon((200, 205, 210), "cl_bandeja", brilho=1.3), r, (x, y, h + .015), .005)
        else:
            for j in range(3): B.caixa(f"cl_liv{j}", (.24, .17, .045), B.toon(((150, 40, 45), (40, 70, 130), (60, 110, 60))[j], f"cl_liv{j}"), r, (x, y, h + .025 + j * .047), .005, rot=(0, 0, j * 7))
    return h


def construir_close(cen):
    f = TODOS[cen][0]
    def c():
        f()
        ang, cal = TODOS[cen][1], TODOS[cen][2]
        d = _dir(ang); (x0, y0), (x1, y1) = cal["frente"][0], cal["frente"][1]
        P = ((x0 + x1) / 2, (y0 + y1) / 2)
        h = superficie(cen, P, d)
        B.HORA["_close"] = (P, d, h)
        # luz de apoio do insert (fraca de dia, vela/lampada fora do quadro a noite)
        B.luz_ponto("cl_apoio", (P[0] - d[0] * .5 + d[1] * .6, P[1] - d[1] * .5 - d[0] * .6, h + .9), 10, 90, raio=.3)
    return c


def _esconder(cam_pos, alvo, raio=.35):
    """some com o 1o plano do cenario (fp_*) e com o que estiver colado na camera do close."""
    for o in bpy.data.objects:
        if o.type not in ("MESH", "CURVE", "FONT") or o.name.startswith(("cl_", "ceu", "piso", "chao", "par_", "teto", "estrela")): continue
        pp, fpai = o.parent, False
        while pp:
            fpai = fpai or pp.name.startswith("fp_"); pp = pp.parent
        if o.name.startswith("fp_") or fpai:
            o.hide_render = True; continue
        bb = [o.matrix_world @ Vector(v) for v in o.bound_box]
        lo = Vector([min(v[i] for v in bb) for i in range(3)]); hi = Vector([max(v[i] for v in bb) for i in range(3)])
        if (hi - lo).length > 6: continue
        for t in (0.0, .2, .4, .6, .8, 1.0):   # caminho camera -> ponto do objeto
            q = cam_pos.lerp(alvo, t); m = .12 if t < 1 else raio
            if all(lo[i] - m <= q[i] <= hi[i] + m for i in range(2)) and lo[2] - .12 <= q[2] <= hi[2] + (.12 if t < 1 else .6): o.hide_render = True; break


def render_closes(cen, pasta, so=None, lente=35, fstop=1.4):
    from bpy_extras.object_utils import world_to_camera_view
    B.nova_cena(); construir_close(cen)()
    P, d, h = B.HORA["_close"]; horas = TODOS[cen][3]; sc = B.sc
    saida = os.path.join(pasta, cen); os.makedirs(saida, exist_ok=True)
    sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = B.AMOSTRAS if B.ESC >= 1 else 1
    sc.render.resolution_x = int(B.WW * B.ESC); sc.render.resolution_y = int(B.WH * B.ESC)
    sc.view_settings.view_transform = "Standard"; sc.render.image_settings.file_format = "PNG"
    try: sc.eevee.shadow_pool_size = "1024"
    except Exception: pass
    cd = bpy.data.cameras.new("close"); cd.lens = lente; cd.sensor_width = 36; cd.clip_start = .02; cd.clip_end = 300
    cam = bpy.data.objects.new("close", cd); B.link(cam); sc.camera = cam
    alvo = bpy.data.objects.new("close_alvo", None); B.link(alvo)
    c = cam.constraints.new("TRACK_TO"); c.target = alvo; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    # (ponto do objeto, camera, alvo da camera)
    O_m = Vector((P[0] - d[0] * .1, P[1] - d[1] * .1, h))
    O_c = Vector((P[0], P[1], 0))
    defs = {"close_mesa": (O_m, O_m + Vector((-d[0] * .8, -d[1] * .8, .42)), O_m + Vector((d[0] * 1.2, d[1] * 1.2, 0)), SUP[cen][0]),
            "close_chao": (O_c, O_c + Vector((-d[0] * 1.1, -d[1] * 1.1, .55)), O_c + Vector((d[0] * 1.5, d[1] * 1.5, .05)), "chao")}
    if SUP[cen][0] == "mesa_baixa":   # mesa oriental baixa: camera mais perto do tampo
        defs["close_mesa"] = (O_m, O_m + Vector((-d[0] * .7, -d[1] * .7, .36)), O_m + Vector((d[0] * 1.2, d[1] * 1.2, .05)), "mesa_baixa")
    arq = os.path.join(saida, f"closes{B.SUF}.json")
    calib = json.load(open(arq)) if os.path.exists(arq) else {}
    sup = [o for o in bpy.data.objects if o.name.startswith("cl_") and o.type in ("MESH", "CURVE")]
    for nome in (so or defs):
        O, C, T, sup_nome = defs[nome]
        for o in bpy.data.objects:
            if o.type in ("MESH", "CURVE", "FONT"): o.hide_render = False
        cam.location = C; alvo.location = T; bpy.context.view_layer.update()
        cd.dof.focus_distance = (O - C).length
        p0 = world_to_camera_view(sc, cam, O); p1 = world_to_camera_view(sc, cam, O + Vector((0, 0, .3)))
        pe = [round(p0.x * B.WW, 1), round((1 - p0.y) * B.WH, 1)]; rf = [round(p1.x * B.WW, 1), round((1 - p1.y) * B.WH, 1)]
        calib[nome] = [{"mundo": [round(O.x, 3), round(O.y, 3), round(O.z, 3)], "pe": pe, "ref_30cm": rf,
                        "px_por_m": round((pe[1] - rf[1]) / .3, 1), "superficie": sup_nome}]
        for hh in horas:
            B.set_hora(hh)
            _esconder(C, O, SUP[cen][4] / 2 + .05 if nome == "close_mesa" else .35)
            if nome == "close_chao":
                for o in sup: o.hide_render = True
            sc.render.filepath = os.path.join(saida, f"{cen}_{nome}_{hh}{B.SUF}.png")
            bpy.ops.render.render(write_still=True)
    json.dump(calib, open(arq, "w"), indent=1, ensure_ascii=False)
    print(f"CLOSES OK {cen}", flush=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    pasta = args[0] if args else "closes"
    nomes = list(TODOS) if len(args) < 2 or args[1] == "todos" else args[1].split(",")
    so = args[2].split(",") if len(args) > 2 else None
    for n in nomes:
        t = time.time(); render_closes(n, pasta, so)
        print(f"TEMPO {n} {time.time() - t:.0f}s", flush=True)
