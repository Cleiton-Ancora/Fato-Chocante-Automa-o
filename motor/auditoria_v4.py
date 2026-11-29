"""V4 (29/11/2026) - auditoria do projeto ANTES do render: mede os criterios em que o video perdia para os 5 exemplos
do canal (gancho, camera/transicao, cor e luz, atuacao, desenvolvimento, visual, retencao) e da uma nota 0-100 por topico.
Meta: gancho >= 90 e todos os outros >= 80. Sai com codigo 1 se algum ficar abaixo (a tarefa diaria corrige e roda de novo).
Uso: python3 auditoria_v4.py projeto.json [video.mp4]   (MOTOR=<motor_cinematico.py>, padrao: ao lado deste arquivo)
As notas sao proxies objetivos (contagem no projeto); a nota final de acuracidade continua sendo a comparacao visual."""
import sys, os, json, math, importlib.util, subprocess, re
spec = importlib.util.spec_from_file_location("motor_cinematico", os.environ.get("MOTOR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "motor_cinematico.py")))
M = importlib.util.module_from_spec(spec); sys.modules["motor_cinematico"] = M; spec.loader.exec_module(M)
proj = sys.argv[1]; video = sys.argv[2] if len(sys.argv) > 2 else None
os.chdir(os.path.dirname(os.path.abspath(proj))); cfg = json.load(open(os.path.basename(proj), encoding="utf-8"))
M.ativar_v4(cfg); shots = cfg["shots"]
pal = json.load(open(cfg["palavras"], encoding="utf-8")) if cfg.get("palavras") and os.path.exists(cfg["palavras"]) else []
dur = cfg.get("duracao") or (M.duracao(cfg["audio"]) if cfg.get("audio") and os.path.exists(cfg["audio"]) else (pal[-1]["end"] + .3 if pal else 60))
for i, sh in enumerate(shots):
    sh["fim"] = shots[i + 1]["inicio"] if i + 1 < len(shots) else dur
    try: M.resolver_ancoras(sh)
    except Exception: pass
    M.resolver_camera(sh)
def d_(sh): return sh["fim"] - sh["inicio"]
def atores(sh): return sh.get("atores", [])
def acao(sh): return any(a.get("pose") in M.GESTOS_ACAO or a.get("andando") or any(v in M.GESTOS_ACAO for _, v in a.get("pose_em", [])) for a in atores(sh))
def evento(sh): return acao(sh) or any(v["tipo"] in ("linhas", "explosao", "tremor", "fogo", "fumaca", "onda", "desabamento", "brilho") for v in sh.get("vfx", [])) or sh.get("transicao") == "flash"
def mov(sh):
    c = sh["camera"]; de, pa = c.get("de", [540, 960, 1]), c.get("para", c.get("de", [540, 960, 1]))
    return abs(pa[2] / de[2] - 1) >= .1 or math.hypot(pa[0] - de[0], pa[1] - de[1]) >= 40 / de[2] or abs((pa + [0] * 4)[3] - (de + [0] * 4)[3]) >= 2
def interno(a): return any(a.get(k) for k in ("expr_em", "pose_em", "olhar_em", "gira_em", "fala", "fala_em", "andando", "para")) or a.get("pose") in M.GESTOS
def pts(cond, p): return p if cond else 0
def prop(x, alvo, p): return p * min(1, x / alvo) if alvo else p
R = {}; det = {}
# ---- gancho ----
s0 = shots[0]; n3 = sum(1 for s in shots if s["inicio"] < 3.0)
sfx0 = any(x.get("em", 0) < .5 for x in s0.get("sfx", [])) or any(v.get("em", 0) < .5 and v["tipo"] in ("linhas", "explosao", "tremor") for v in s0.get("vfx", [])) or (len(shots) > 1 and shots[1]["inicio"] < .6)
g = (pts(not pal or pal[0]["start"] <= .15, 10) + pts(d_(s0) <= 1.3, 20) + prop(n3, 3, 20) + pts(acao(s0) or any(v["tipo"] in ("explosao", "fogo", "onda", "desabamento") for v in s0.get("vfx", [])), 25)
     + pts(s0.get("entrada") == "snap" or mov(s0), 15) + pts(sfx0, 10))
R["Gancho"] = g; det["Gancho"] = f"1o plano {d_(s0):.2f}s, {n3} planos em 3s, acao={acao(s0)}, snap={s0.get('entrada') == 'snap'}, 1a palavra {pal[0]['start'] if pal else 0:.2f}s"
# ---- camera e transicoes ----
pm = sum(mov(s) for s in shots) / len(shots); pt = sum(s.get("transicao", "corte") != "corte" for s in shots[1:]) / max(1, len(shots) - 1)
R["Câmera e transição"] = prop(pm, .95, 50) + prop(pt, .9, 50); det["Câmera e transição"] = f"planos com movimento {pm:.0%}, transicoes sem corte seco {pt:.0%}"
# ---- cor e luz ----
looks = [s.get("_look") for s in shots]; distintos = len(set(l for l in looks if l))
fim_quente = looks[-1] in ("fogo", "noite", "entardecer", "tempestade") or any(v["tipo"] in ("fogo", "explosao") for v in shots[-1].get("vfx", []))
R["Cor e luz"] = pts(M.V4, 20) + prop(distintos, 3, 30) + pts(distintos >= 2 and looks[0] != looks[-1], 25) + pts(fim_quente, 25)
det["Cor e luz"] = f"looks {sorted(set(looks), key=looks.index)}, fim={looks[-1]}"
# ---- atuacao ----
com = [s for s in shots if atores(s)]; pi_ = sum(any(interno(a) for a in atores(s)) for s in com) / max(1, len(com))
poses = {a.get("pose", "normal") for s in com for a in atores(s)} | {v for s in com for a in atores(s) for _, v in a.get("pose_em", [])}
nacao = sum(acao(s) for s in shots)
R["Atuação"] = pts(M.V4 and M.V4CFG.get("atuacao", True), 20) + prop(pi_, .85, 40) + prop(len(poses), 7, 20) + prop(nacao, 4, 20)
det["Atuação"] = f"planos com reacao interna {pi_:.0%}, poses distintas {len(poses)}, planos com gesto de acao {nacao}"
# ---- desenvolvimento ----
def lugar(s): c = s.get("cenario", {}); return (c.get("tipo"), c.get("nome"))
cont = {}
for s in shots: cont[lugar(s)] = cont.get(lugar(s), 0) + d_(s)
maior = max(cont.values()) / dur
jan_l = all(len({lugar(s) for s in shots if s["inicio"] < t0 + 12 and s["fim"] > t0}) >= 2 for t0 in [x * 2 for x in range(int(max(0, dur - 12) / 2) + 1)])
falta_ev = [round(t0) for t0 in [x * 1.0 for x in range(int(max(0, dur - 8)) + 1)] if not any(evento(s) for s in shots if s["inicio"] < t0 + 8 and s["fim"] > t0)]
R["Desenvolvimento"] = pts(maior <= .30, 35) + pts(jan_l, 35) + pts(not falta_ev, 30) - 0
det["Desenvolvimento"] = f"maior lugar {maior:.0%} do tempo, troca de lugar a cada 12s={jan_l}, janelas de 8s sem evento: {falta_ev[:6]}"
# ---- visual ----
pfp = sum(any(p.get("frente") for p in s.get("props", [])) or s.get("desfoque_fundo", 0) > 0 for s in shots) / len(shots)
combos = len({(lugar(s), s.get("cenario", {}).get("angulo"), s.get("cenario", {}).get("modo")) for s in shots})
R["Visual"] = pts(M.V4 and M.V4CFG.get("integra", True), 30) + prop(pfp, .5, 35) + prop(combos, 12, 35)
det["Visual"] = f"planos com 1o plano/desfoque {pfp:.0%}, enquadramentos de cenario distintos {combos}"
# ---- retencao ----
gaps = [pal[i]["start"] - pal[i - 1]["end"] for i in range(1, len(pal))]; pausas = sum(gp > .25 for gp in gaps)
fim_seco = (dur - pal[-1]["end"]) <= .45 if pal else True
ev_fim = any(evento(s) for s in shots if s["fim"] > dur - 3)
R["Retenção"] = pts(pausas == 0, 25) + pts(55 <= dur <= 66.5, 15) + (30 if g >= 90 else 15 if g >= 75 else 0) + pts(ev_fim, 15) + pts(fim_seco, 15)
det["Retenção"] = f"pausas > 0,25 s: {pausas}, duracao {dur:.1f}s, evento nos ultimos 3s={ev_fim}, fim seco={fim_seco}"
if video:
    au = subprocess.run(["ffmpeg", "-hide_banner", "-i", video, "-af", "ebur128=framelog=quiet,silencedetect=n=-35dB:d=0.25", "-vn", "-f", "null", "-"], capture_output=True, text=True).stderr
    det["Retenção"] += f" | video: silencios {au.count('silence_end')}, LUFS {re.findall(r'I:\s+(-?[\d.]+) LUFS', au)[-1:]}"
ok = True
print(f"{'Tópico':<22}{'Nota':>6}  Detalhe")
for k, v in R.items():
    meta = 90 if k == "Gancho" else 80; flag = "" if v >= meta else f"  <-- abaixo de {meta}"; ok &= v >= meta
    print(f"{k:<22}{v:>5.0f}%  {det[k]}{flag}")
print("MEDIA", round(sum(R.values()) / len(R)), "| OK" if ok else "| CORRIGIR")
sys.exit(0 if ok else 1)
