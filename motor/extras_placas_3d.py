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
Closes (Bloco 4): "angulo": "close_mesa" | "close_chao" (superficie/chao de perto, fundo desfocado). O ponto do objeto
fica em calibracao(nome, "close_mesa")[0]: "pe" (px 1620x2880) e "px_por_m". pos_close(nome, close) -> (x, y) do projeto.
Objetos 3D (OBJETOS_DIR = objetos/ do repositorio): prop {"tipo": "objeto3d", "nome": "lupa", "vista": "frente",
"cenario": "laboratorio", "close": "close_mesa", "x": .., "y": ..} -> PNG transparente ja no tamanho real do close
(tamanho_real_m x px_por_m). Sem cenario/close: "largura" (px do mundo) ou tamanho do arquivo. "aumento" multiplica.
"espelhar": true inverte na horizontal.
Bloco 6 (motor V3.1): ANCORA(cenario, ancora) -> {"x", "y", "escala"} para "ancora" nos atores/props do plano placa3d:
"frente:1" (angulo:indice), "1" (indice no angulo do plano) ou "close_mesa"/"close_chao" (ponto do objeto, sem escala).
"""
import importlib.util, os, json
from PIL import Image, ImageEnhance
FUNDOS_DIR = os.environ.get("FUNDOS_DIR", "fundos")
OBJETOS_DIR = os.environ.get("OBJETOS_DIR", os.path.join(os.path.dirname(os.path.abspath(FUNDOS_DIR)), "objetos"))
PLACAS_DIR = os.environ.get("PLACAS_DIR", "/mnt/user-data/uploads/Downloads/piloto3d/placas")
EXTRAS_BASE = os.environ.get("EXTRAS_BASE", "extras.py")
SUFIXO = os.environ.get("FUNDOS_SUFIXO", "")   # "_16x9": motor_16x9.py (fundos 2880x1620 + calibracao_16x9.json); vazio = Shorts
CENARIOS, PROPS = {}, {}
# Biblioteca 2D (02/12/2026): cenarios/props 2D de videos anteriores, reaproveitaveis sem reescrever codigo.
# motor/biblioteca_2d/<colecao>.py -> "tipo": "<colecao>.<nome>" (ex.: "para_raios.torre"). Catalogo: biblioteca_2d/CATALOGO.md.
# No extras.py da historia, BIB["<colecao>"] da acesso as funcoes auxiliares (ex.: BIB["para_raios"].relampago).
BIBLIOTECA_2D = os.environ.get("BIBLIOTECA_2D", os.path.join(os.path.dirname(os.path.abspath(FUNDOS_DIR)), "motor", "biblioteca_2d"))
BIB = {}
if os.path.isdir(BIBLIOTECA_2D):
    for _arq in sorted(os.listdir(BIBLIOTECA_2D)):
        if not _arq.endswith(".py"): continue
        _col = _arq[:-3]; _spec = importlib.util.spec_from_file_location(f"bib2d_{_col}", os.path.join(BIBLIOTECA_2D, _arq))
        _b = importlib.util.module_from_spec(_spec); _b.M = M; _spec.loader.exec_module(_b); BIB[_col] = _b
        CENARIOS.update({f"{_col}.{k}": v for k, v in getattr(_b, "CENARIOS", {}).items()})
        PROPS.update({f"{_col}.{k}": v for k, v in getattr(_b, "PROPS", {}).items()})
if os.path.exists(EXTRAS_BASE):
    _spec = importlib.util.spec_from_file_location("ex_base", EXTRAS_BASE)
    _m = importlib.util.module_from_spec(_spec); _m.M = M; _m.BIB = BIB; _spec.loader.exec_module(_m)
    CENARIOS.update(getattr(_m, "CENARIOS", {})); PROPS.update(getattr(_m, "PROPS", {}))

def _achar(nome, angulo, hora):
    base = f"{nome}_{angulo}_{hora}{SUFIXO}"
    for d in (f"{FUNDOS_DIR}/{nome}", FUNDOS_DIR, PLACAS_DIR):
        for ext in (".jpg", ".png"):
            if os.path.exists(f"{d}/{base}{ext}"): return f"{d}/{base}{ext}"
    dica = f" (gerar com blender/rodar_16x9.sh <pasta_temp> {nome})" if SUFIXO else ""
    raise FileNotFoundError(f"fundo {base} nao encontrado em {FUNDOS_DIR}/{nome} nem {PLACAS_DIR}{dica}")

def calibracao(nome, angulo="frente"):
    for p in (f"{FUNDOS_DIR}/{nome}/calibracao{SUFIXO}.json", f"{PLACAS_DIR}/{nome}_calibracao{SUFIXO}.json"):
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


def pos_close(nome, close="close_mesa"):
    """(x, y) do projeto (1080x1920) onde a base do objeto encosta no close."""
    pe = calibracao(nome, close)[0]["pe"]; return round(pe[0] / 1.5), round(pe[1] / 1.5)

def prop_objeto3d(p):
    cat = json.load(open(f"{OBJETOS_DIR}/catalogo.json")); o = cat[p["nome"]]
    v = o["vistas"][p.get("vista") or next(iter(o["vistas"]))]
    im = Image.open(f"{OBJETOS_DIR}/{v['arquivo']}").convert("RGBA")
    bx, by = v["base"]; im = im.crop((0, 0, im.width, int(min(im.height, by + 2))))   # base = borda de baixo
    dx = int(round(im.width - 2 * bx))                                                    # base no centro (o motor ancora no centro inferior)
    if dx:
        nv = Image.new("RGBA", (im.width + abs(dx), im.height)); nv.paste(im, (0 if dx > 0 else -dx, 0)); im = nv
    if p.get("espelhar"): im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if p.get("cenario") and p.get("close"):
        alvo = o["tamanho_real_m"] * calibracao(p["cenario"], p["close"])[0]["px_por_m"] * p.get("aumento", 1)
        k = alvo / max(im.width, im.height)
    elif p.get("largura"): k = p["largura"] / im.width * p.get("aumento", 1)
    else: k = p.get("aumento", 1)
    if abs(k - 1) > .01: im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
    return im
PROPS["objeto3d"] = prop_objeto3d


def ancora_placa(cen, anc):
    """Bloco 6: ponto de calibracao -> posicao (projeto 1080x1920) e escala do boneco (cabeca no 'topo' do ponto)."""
    ang, i = cen.get("angulo", "frente"), 0
    if isinstance(anc, int): i = anc
    elif ":" in str(anc): ang, i = str(anc).split(":"); i = int(i)
    elif str(anc).isdigit(): i = int(anc)
    else: ang = str(anc)
    pts = calibracao(cen["nome"], ang)
    if not pts: raise KeyError(f"sem calibracao {cen['nome']}/{ang}")
    p = pts[i]; r = {"x": round(p["pe"][0] / 1.5), "y": round(p["pe"][1] / 1.5)}
    if "topo" in p: r["escala"] = round((p["pe"][1] - p["topo"][1]) / 1.5 / 359, 3)
    return r
ANCORA = ancora_placa
