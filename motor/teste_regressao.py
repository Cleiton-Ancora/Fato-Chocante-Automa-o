"""Teste de regressao do motor (Bloco 5): roda main() com o ffmpeg trocado por um coletor de hash por quadro.
Uso: python3 teste_regressao.py motor.py projeto.json hashes.json [pasta_png passo]
Compare dois hashes.json (motor antigo x novo): planos que nao usam recurso novo tem que dar hash igual.
Sem voz: use no projeto "sem_audio": true e "duracao": X (o build do exemplo gera palavras.json)."""
import sys, hashlib, json, os, importlib.util, subprocess
motor, proj, saida = sys.argv[1:4]; pasta = sys.argv[4] if len(sys.argv) > 4 else None; passo = int(sys.argv[5]) if len(sys.argv) > 5 else 30
spec = importlib.util.spec_from_file_location("motor_cinematico", os.path.abspath(motor)); M = importlib.util.module_from_spec(spec); sys.modules["motor_cinematico"] = M; spec.loader.exec_module(M)
from PIL import Image
hashes = []
class In:
    def write(self, b):
        hashes.append(hashlib.md5(b).hexdigest()); i = len(hashes) - 1
        if pasta and i % passo == 0: Image.frombytes("RGB", (M.W, M.H), b).save(f"{pasta}/q{i:05d}.png")
    def close(self): pass
class Fake:
    def __init__(self, *a, **k): self.stdin = In()
    def wait(self): open("_video.mp4", "wb").close()
real = subprocess.Popen
def popen(cmd, *a, **k):
    return Fake() if cmd[0] == "ffmpeg" and "rawvideo" in cmd else real(cmd, *a, **k)
M.subprocess.Popen = popen
if pasta: pasta = os.path.abspath(pasta); os.makedirs(pasta, exist_ok=True)
saida = os.path.abspath(saida)
M.main(proj, os.path.abspath("_lixo.mp4"))
json.dump(hashes, open(saida, "w"))
print("quadros", len(hashes))
