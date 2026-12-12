"""exportar_mapa.py - exporta o MAPA UNICO (blender/mapa_voo.py) para glTF + trilha de camera, para o voo ser renderizado em three.js (rapido, ~0,5 s/quadro).
Contornos pretos e formas saem como geometria (modificadores aplicados); materiais viram nomes T_rrggbb (toon) / E_rrggbb (emissivo) lidos pelo three.js.
Uso: python3 exportar_mapa.py <pasta_saida> <voo.json>   (mesmo voo.json do mapa_voo.py)  ->  <pasta>/mapa.glb, <pasta>/trilha<k>.json
"""
import sys, os, json
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import mapa_voo as V
import bpy
import biblioteca_3d as B

_toon, _emis = B.toon, B.emissivo
def _tag(m, tipo, cor): m["fc_tipo"] = tipo; m["fc_cor"] = [int(c) for c in cor[:3]]; return m
def toon2(cor, *a, **k): return _tag(_toon(cor, *a, **k), "T", cor)
def emissivo2(cor, *a, **k): return _tag(_emis(cor, *a, **k), "E", cor)
B.toon, B.emissivo = toon2, emissivo2

_novos = {}
def plano(tipo, cor, culling=False):
    nome = f"{tipo}_{cor[0]:02x}{cor[1]:02x}{cor[2]:02x}" + ("_c" if culling else "")
    if nome not in _novos:
        m = bpy.data.materials.new(nome); m.use_nodes = True; bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Base Color"].default_value = B.lin(cor); m.use_backface_culling = culling; _novos[nome] = m
    return _novos[nome]


def main():
    sd = V.args[0]; os.makedirs(sd, exist_ok=True); spec = V.spec; retrato = B.WH > B.WW
    pos = V.construir_mapa(spec["cenarios"], spec.get("dist", 90), extras=False)
    for o in list(bpy.data.objects):
        if o.hide_render or o.type in ("LIGHT", "CAMERA"): bpy.data.objects.remove(o); continue
        if o.type in ("MESH", "CURVE", "FONT", "SURFACE"):
            for i, sl in enumerate(o.material_slots):
                m = sl.material
                if m is None: continue
                if m.name.startswith(("contorno", "tinta")): sl.material = plano("E", (14, 14, 18), True)
                elif m.get("fc_tipo"): sl.material = plano(m["fc_tipo"], m["fc_cor"])
                else: sl.material = plano("T", (150, 150, 150))
    bpy.ops.export_scene.gltf(filepath=os.path.join(sd, "mapa.glb"), export_format="GLB", export_apply=True, export_lights=False, export_cameras=False, export_yup=True)
    for k, pt in enumerate(spec["pontes"]):
        fr = []
        for f in V.trajetoria(pt, pos, retrato):
            p, t = f["p"], f["t"]; g = dict(f); g["p"] = [p[0], p[2], -p[1]]; g["t"] = [t[0], t[2], -t[1]]; fr.append(g)     # Blender (x,y,z) -> glTF/three (x,z,-y)
        json.dump({"retrato": retrato, "res": spec.get("res"), "frames": fr}, open(os.path.join(sd, f"trilha{k}.json"), "w"))
    print("EXPORT OK", flush=True)


main()
