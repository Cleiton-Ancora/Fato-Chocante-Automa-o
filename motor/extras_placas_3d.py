"""Fundos 3D pre-renderizados (Blender: claude/biblioteca_3d.py + cenarios_loteN.py) como cenario do motor 2D V2.
Uso no projeto.json: "extras": "extras_placas_3d.py" e no plano
  "cenario": {"tipo": "placa3d", "nome": "palacio", "angulo": "frente|direita|esquerda", "hora": "dia|noite"}
FUNDOS_DIR = pasta fundos/ do repositorio Cleiton-Ancora/Fato-Chocante-Automa-o (fundos/<nome>/<nome>_<angulo>_<hora>.jpg
+ calibracao.json). Aceita .jpg ou .png e tambem o layout antigo plano (PLACAS_DIR/<nome>_<angulo>_<hora>.png).
EXTRAS_BASE = extras.py da historia (opcional), para manter cenarios/props desenhados em 2D junto com os fundos 3D.
Posicao/escala dos bonecos: calibracao.json (pe/topo em px 1620x2880): x = pe_x/1,5; y = pe_y/1,5;
escala = ((pe_y - topo_y)/1,5)/359. Funcao calibracao(nome, angulo) devolve a lista de pontos.
Noite: os fundos de fundos/ ja saem noturnos do Blender (inclusive o hospital, refeito no Bloco 1). A escurecida na pos
so roda para arquivos antigos de PLACAS_DIR (piloto, antes do modo noite) ou se o plano pedir "pos_noite": true.
"""
import importlib.util, os, json
from PIL import Image, ImageEnhance
FUNDOS_DIR = os.environ.get("FUNDOS_DIR", "fundos")
PLACAS_DIR = os.environ.get("PLACAS_DIR", "/mnt/user-data/uploads/Downloads/piloto3d/placas")
EXTRAS_BASE = os.environ.get("EXTRAS_BASE", "extras.py")
CENARIOS, PROPS = {}, {}
if os.path.exists(EXTRAS_BASE):
    _spec = importlib.util.spec_from_file_location("ex_base", EXTRAS_BASE)
    _m = importlib.util.module_from_spec(_spec); _m.M = M; _spec.loader.exec_module(_m)
    CENARIOS.update(getattr(_m, "CENARIOS", {})); PROPS.update(getattr(_m, "PROPS", {}))

def _achar(nome, angulo, hora):
    base = f"{nome}_{angulo}_{hora}"
    for d in (f"{FUNDOS_DIR}/{nome}", FUNDOS_DIR, PLACAS_DIR):
        for ext in (".jpg", ".png"):
            if os.path.exists(f"{d}/{base}{ext}"): return f"{d}/{base}{ext}"
    raise FileNotFoundError(f"fundo {base} nao encontrado em {FUNDOS_DIR}/{nome} nem {PLACAS_DIR}")

def calibracao(nome, angulo="frente"):
    for p in (f"{FUNDOS_DIR}/{nome}/calibracao.json", f"{PLACAS_DIR}/{nome}_calibracao.json"):
        if os.path.exists(p): return json.load(open(p))[angulo]
    return []

def cen_placa(p):
    arq = _achar(p["nome"], p.get("angulo", "frente"), p.get("hora", "dia"))
    im = Image.open(arq).convert("RGBA")
    if im.size != (M.WW, M.WH): im = im.resize((M.WW, M.WH), Image.LANCZOS)
    if p.get("hora") == "noite" and (arq.startswith(PLACAS_DIR) or p.get("pos_noite")):
        im = ImageEnhance.Brightness(im).enhance(.55)
        im = Image.blend(im, Image.new("RGBA", im.size, (25, 35, 90, 255)), .22)
    return im, None
CENARIOS["placa3d"] = cen_placa
