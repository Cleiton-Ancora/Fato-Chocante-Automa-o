"""Folha de planos (Bloco 6): 3 quadros por plano (inicio/meio/fim) sem renderizar o video - pega enquadramento antes do render.
Uso (na pasta do projeto, com FUNDOS_DIR se usar fundos 3D): python3 folha_planos.py projeto.json folha.jpg [S01,S02,...]
MOTOR=<caminho do motor_cinematico.py> (padrao: ao lado deste arquivo)."""
import sys, os, json, importlib.util
from PIL import Image, ImageDraw, ImageFilter
spec = importlib.util.spec_from_file_location("motor_cinematico", os.environ.get("MOTOR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "motor_cinematico.py")))
M = importlib.util.module_from_spec(spec); sys.modules["motor_cinematico"] = M; spec.loader.exec_module(M)
cfg = json.load(open(sys.argv[1], encoding="utf-8")); M.ativar_v4(cfg); so = sys.argv[3].split(",") if len(sys.argv) > 3 else None
M.carregar_extras(cfg); M.VINHETA = M.vinheta(M.W, M.H, 150); M.PALAVRAS = json.load(open(cfg["palavras"], encoding="utf-8")); M.BOCA_SYNC = True
shots = cfg["shots"]; dur = cfg["duracao"] if cfg.get("sem_audio") or not cfg.get("audio") else M.duracao(cfg["audio"]); cache = {}; tiles = []
for i, sh in enumerate(shots):
    sh["fim"] = shots[i + 1]["inicio"] if i + 1 < len(shots) else dur
for i, sh in enumerate(shots):
    if so and sh.get("id") not in so: continue
    M.resolver_ancoras(sh); M.resolver_camera(sh)
    cp = sh.get("cenario", {"tipo": "cor"}); k = json.dumps(cp, sort_keys=True)
    if k not in cache: cache[k] = M.CENARIOS[cp["tipo"]](cp)
    img, dyn = cache[k]
    if sh.get("desfoque_fundo"): img = img.filter(ImageFilter.GaussianBlur(sh["desfoque_fundo"]))
    sh["_bg"], sh["_dyn"] = img, dyn
    lz = sh.get("luz_cor") or cp.get("luz")
    sh["_grade"] = {"quente": (255, 150, 60), "fria": (60, 110, 255), "noite": (30, 50, 140), "por_do_sol": (255, 120, 80)}.get(lz) if isinstance(lz, str) else (tuple(lz) if lz else None)
    for p in sh.get("props", []): p["_img"] = M.PROPS[p["tipo"]](p)
    d = sh["fim"] - sh["inicio"]
    for f in (0.02, .5, .98):
        lt = d * f; fr = M.montar_quadro(sh, lt, sh["inicio"] + lt).convert("RGB").resize((270, 480))
        ImageDraw.Draw(fr).text((6, 6), f"{sh.get('id')} {sh['inicio']:.1f}", fill="yellow"); tiles.append(fr)
n = len(tiles); cols = 12; rows = (n + cols - 1) // cols
out = Image.new("RGB", (cols * 270, rows * 480), "black")
for j, t in enumerate(tiles): out.paste(t, ((j % cols) * 270, (j // cols) * 480))
out.save(sys.argv[2], quality=85); print("ok", n)
