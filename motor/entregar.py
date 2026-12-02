"""Entrega do video diario pelo GitHub (02/12/2026): faz numa chamada so a receita de claude/metodo-imagens-codigo.md.
Copia o MP4 final (sem recomprimir) e a capa para finais/ da branch "videos", faz commit e push e confere os links raw (HTTP 200).
Uso: python3 <clone>/motor/entregar.py AAAA-MM-DD-<tema> saida.mp4 [thumb_youtube.jpg]
Gera finais/AAAA-MM-DD-<tema>.mp4 e finais/AAAA-MM-DD-<tema>-thumb.jpg. Imprime as URLs raw (use a do mp4 no vidiq_video_upload
e a do jpg no vidiq_upload_image). Worktree da branch videos: <clone>/../videos-wt (fora do clone). Saida 1 se algo falhar."""
import sys, os, shutil, subprocess, time

CLONE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WT = os.environ.get("VIDEOS_WT", os.path.join(os.path.dirname(CLONE), "videos-wt"))
RAW = "https://raw.githubusercontent.com/Cleiton-Ancora/Fato-Chocante-Automa-o/videos/finais/"


def git(*a, cwd=CLONE, ok=True):
    r = subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True)
    if ok and r.returncode: sys.exit(f"FALHA git {' '.join(a)}: {(r.stderr or r.stdout).strip()[-400:]}")
    return r


def main(nome, video, thumb=None):
    git("fetch", "--depth", "1", "origin", "+videos:refs/remotes/origin/videos")
    if os.path.isdir(WT): git("checkout", "-q", "-B", "videos", "origin/videos", cwd=WT)
    else: git("worktree", "add", "-q", WT, "-B", "videos", "origin/videos")
    os.makedirs(os.path.join(WT, "finais"), exist_ok=True)
    arqs = [(video, f"{nome}.mp4")] + ([(thumb, f"{nome}-thumb.jpg")] if thumb else [])
    for src, dst in arqs: shutil.copyfile(src, os.path.join(WT, "finais", dst))
    git("add", *[f"finais/{d}" for _, d in arqs], cwd=WT)
    if git("diff", "--cached", "--quiet", cwd=WT, ok=False).returncode:
        git("commit", "-q", "-m", f"Video final {nome}", cwd=WT)
        for i in range(5):
            r = git("-c", "push.negotiate=true", "push", "origin", "videos", cwd=WT, ok=False)
            if not r.returncode: break
            if i == 4: sys.exit(f"FALHA push: {r.stderr.strip()[-400:]}")
            time.sleep(2 ** (i + 1))
    print("OK    push na branch videos")
    falha = False
    for _, dst in arqs:
        url = RAW + dst; cod = "?"
        for i in range(6):
            cod = subprocess.run(["curl", "-s", "-o", "/dev/null", "-I", "-w", "%{http_code}", url], capture_output=True, text=True).stdout
            if cod == "200": break
            time.sleep(10)
        print(("OK    " if cod == "200" else "FALHA ") + f"HTTP {cod} {url}"); falha |= cod != "200"
    print("RESULTADO:", "OK" if not falha else "CORRIGIR"); sys.exit(1 if falha else 0)


if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(__doc__)
    main(*sys.argv[1:4])
