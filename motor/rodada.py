"""Rodada do video diario (02/12/2026): junta numa chamada so os passos mecanicos que a tarefa diaria fazia um a um.
Nao muda nenhum criterio nem o video: chama os mesmos scripts (build.py, auditoria_v4.py, folha_planos.py, motor_cinematico.py,
ffmpeg) e imprime um resumo curto. As folhas continuam sendo abertas com Read pelo agente, como antes.

Uso, na pasta de trabalho do video (fora do repositorio):
  python3 <clone>/motor/rodada.py pre    [projeto.json]              build.py, auditoria_v4.py e folha_planos.py -> folha.jpg
  python3 <clone>/motor/rodada.py render [projeto.json] [saida.mp4]  render (log em render.log) e em seguida o "pos"
  python3 <clone>/motor/rodada.py pos    [projeto.json] [saida.mp4]  checagens do video, auditoria com video e folhas
Variaveis: FUNDOS_DIR e MOTOR saem do proprio clone, se nao vierem definidas. FREEZE (padrao "freezedetect").
Codigo de saida 1 quando algo precisa de correcao (a linha comeca com FALHA)."""
import sys, os, json, subprocess, shutil, time

MOTOR_DIR = os.path.dirname(os.path.abspath(__file__))
CLONE = os.path.dirname(MOTOR_DIR)
ENV = dict(os.environ)
ENV.setdefault("FUNDOS_DIR", os.path.join(CLONE, "fundos"))
ENV.setdefault("MOTOR", os.path.join(MOTOR_DIR, "motor_cinematico.py"))
falhas = []


def rodar(cmd, log=None, mostrar=12):
    """roda e devolve (codigo, saida); imprime so as ultimas linhas."""
    r = subprocess.run(cmd, env=ENV, capture_output=True, text=True)
    out = (r.stdout or "") + (r.stderr or "")
    if log: open(log, "w", encoding="utf-8").write(out)
    linhas = [l for l in out.strip().splitlines() if l.strip()]
    if mostrar and linhas: print("\n".join(linhas[-mostrar:]))
    return r.returncode, out


def item(ok, texto):
    print(("OK    " if ok else "FALHA ") + texto)
    if not ok: falhas.append(texto)


def planos(proj, dur=None):
    cfg = json.load(open(proj, encoding="utf-8")); sh = cfg["shots"]
    if dur is None:
        pal = json.load(open(cfg["palavras"], encoding="utf-8")) if cfg.get("palavras") and os.path.exists(cfg["palavras"]) else []
        dur = cfg.get("duracao") or (pal[-1]["end"] + .3 if pal else sh[-1]["inicio"] + 2)
    ds = [((sh[i + 1]["inicio"] if i + 1 < len(sh) else dur) - s["inicio"], s.get("id", i)) for i, s in enumerate(sh)]
    longos = [f"{i} {d:.1f}s" for d, i in ds if d > 3.5]
    item(not longos, f"planos: {len(sh)}, maior {max(d for d, _ in ds):.1f}s" + (f" | acima de 3,5 s: {', '.join(longos)}" if longos else ""))


def pre(proj):
    shutil.copy(os.path.join(MOTOR_DIR, "extras_placas_3d.py"), "extras_placas_3d.py")
    if os.path.exists("build.py"):
        c, _ = rodar([sys.executable, "build.py"], log="build.log", mostrar=4)
        item(c == 0, "build.py" + ("" if c == 0 else " (ver build.log)"))
        if c: return
    print("-- auditoria V4 (projeto)")
    c, _ = rodar([sys.executable, os.path.join(MOTOR_DIR, "auditoria_v4.py"), proj], mostrar=20)
    item(c == 0, "auditoria V4 do projeto (gancho >= 90, demais >= 80)")
    planos(proj)
    c, _ = rodar([sys.executable, os.path.join(MOTOR_DIR, "folha_planos.py"), proj, "folha.jpg"], log="folha.log", mostrar=0)
    item(c == 0, "folha de planos -> " + os.path.abspath("folha.jpg") + ("" if c == 0 else " (ver folha.log)"))


def ffprobe(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate:format=duration",
                        "-of", "json", video], capture_output=True, text=True)
    j = json.loads(r.stdout); s = j["streams"][0]; n, d = s["r_frame_rate"].split("/")
    return s["width"], s["height"], float(n) / float(d), float(j["format"]["duration"])


def pos(proj, video):
    w, h, fps, dur = ffprobe(video)
    item((w, h) == (1080, 1920) and abs(fps - 30) < .01, f"formato {w}x{h} {fps:.0f} fps")
    item(60 <= dur <= 66, f"duracao {dur:.1f} s (60-66)")
    planos(proj, dur)
    fz = subprocess.run(["ffmpeg", "-hide_banner", "-i", video, "-vf", os.environ.get("FREEZE", "freezedetect"), "-an", "-f", "null", "-"],
                        capture_output=True, text=True).stderr
    ini = [l.split("freeze_start: ")[1].strip() for l in fz.splitlines() if "freeze_start" in l]
    item(not ini, "freezedetect: " + ("nenhum trecho parado" if not ini else f"{len(ini)} trecho(s) parado(s) em {', '.join(ini[:6])} s"))
    sl = subprocess.run(["ffmpeg", "-hide_banner", "-i", video, "-af", "silencedetect=n=-40dB:d=0.4", "-vn", "-f", "null", "-"],
                        capture_output=True, text=True).stderr
    si = [l.split("silence_start: ")[1].strip() for l in sl.splitlines() if "silence_start" in l]
    item(not si, "silencedetect -40dB/0,4s: " + ("nenhum" if not si else f"{len(si)} em {', '.join(si[:6])} s"))
    print("-- auditoria V4 (com video)")
    c, _ = rodar([sys.executable, os.path.join(MOTOR_DIR, "auditoria_v4.py"), proj, video], mostrar=20)
    item(c == 0, "auditoria V4 com video")
    n = int(dur) + 1; cols = 11; rows = (n + cols - 1) // cols
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video, "-vf", f"fps=1,scale=270:480,tile={cols}x{rows}", "-frames:v", "1", "folha_1s.jpg"])
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-t", "3", "-i", video, "-vf", "fps=6,scale=270:480,tile=9x2", "-frames:v", "1", "folha_gancho.jpg"])
    item(os.path.exists("folha_1s.jpg") and os.path.exists("folha_gancho.jpg"),
         f"folhas -> {os.path.abspath('folha_1s.jpg')} (1 q/s) e {os.path.abspath('folha_gancho.jpg')} (0-3 s a 6 q/s)")


def render(proj, video):
    t0 = time.time()
    c, _ = rodar([sys.executable, ENV["MOTOR"], proj, video], log="render.log", mostrar=2)
    item(c == 0 and os.path.exists(video), f"render {video} em {(time.time() - t0) / 60:.1f} min" + ("" if c == 0 else " (ver render.log)"))
    if c == 0: pos(proj, video)


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else ""
    proj = sys.argv[2] if len(sys.argv) > 2 else "projeto.json"
    video = sys.argv[3] if len(sys.argv) > 3 else "saida.mp4"
    if modo == "pre": pre(proj)
    elif modo == "render": render(proj, video)
    elif modo == "pos": pos(proj, video)
    else: sys.exit(__doc__)
    print("RESULTADO:", "OK" if not falhas else f"CORRIGIR ({len(falhas)})")
    sys.exit(1 if falhas else 0)
