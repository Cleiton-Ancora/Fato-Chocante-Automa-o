"""Capa 16:9 do longo "E se voce ganhasse R$ 1 a cada SEGUNDO?" - so por codigo (motor fc-v4-16x9 + Pillow, sem IA).
Molde: protagonista com reacao forte + numero grande da regra; 2 a 4 palavras em caixa alta; fundo de cor unica com contraste.
Uso: FUNDOS_DIR=../../fundos python3 capa.py  ->  capa_youtube.jpg (1280x720, < 2 MB)"""
import json, os, sys, importlib.util
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
FUNDO, AMARELO, BRANCO, PRETO = [16, 34, 96], (255, 214, 40), (255, 255, 255), (10, 10, 20)
VC = {"chapeu": "cabelo", "roupa": [40, 110, 200], "detalhe": "botoes", "seed": 5}
cfg = {"sem_audio": True, "duracao": 4, "roteiro": "capa", "legenda": "nenhuma", "extras": "../../motor/extras_placas_3d.py", "v4": True,
       "shots": [{"inicio": 0, "cenario": {"tipo": "cor", "cor": FUNDO}, "camera": {"de": [960, 540, 1.0], "para": [960, 540, 1.0]},
                  "atores": [dict(VC, x=1430, y=1060, escala=1.45, expr="chocado", pose="maos_rosto")],
                  "overlays": [{"tipo": "celular", "tela": "saldo", "pos": "centro", "x": 560, "y": 610, "altura": 860, "inclina": -6,
                                "nome": "Olá, Gui", "de": 31536000, "para": 31536000, "em": 0, "conta_em": 0, "conta_dur": .1, "som": False,
                                "extrato": [{"texto": "Pix recebido", "valor": "+R$ 1,00", "em": 0}, {"texto": "Pix recebido", "valor": "+R$ 1,00", "em": 0},
                                            {"texto": "Pix recebido", "valor": "+R$ 1,00", "em": 0}]}]}]}
os.makedirs(os.path.join(AQUI, "_capa"), exist_ok=True); proj = os.path.join(AQUI, "_capa", "projeto_capa.json")
json.dump(cfg, open(proj, "w", encoding="utf-8"), ensure_ascii=False)
spec = importlib.util.spec_from_file_location("m16", os.path.join(AQUI, "..", "..", "motor", "motor_16x9.py"))
m16 = importlib.util.module_from_spec(spec); spec.loader.exec_module(m16)
c, dur, leg, shots, *_ = m16.preparar(proj)
fr = m16.quadro(c, leg, shots, 3.0).convert("RGB")

d = ImageDraw.Draw(fr)
def F(t): return next((ImageFont.truetype(p, t) for p in ["/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf", "/usr/share/fonts/truetype/google-fonts/Poppins-Black.ttf"] if os.path.exists(p)))
# titulo: 2 linhas a direita/alto, "R$ 1" em amarelo
d.text((1430, 70), "R$ 1 POR", font=F(150), fill=AMARELO, anchor="ma", stroke_width=12, stroke_fill=PRETO)
d.text((1430, 250), "SEGUNDO", font=F(150), fill=BRANCO, anchor="ma", stroke_width=12, stroke_fill=PRETO)
# selo do numero da regra sobre o celular (legivel em miniatura)
selo = Image.new("RGBA", (900, 230), (0, 0, 0, 0)); ds = ImageDraw.Draw(selo)
ds.rounded_rectangle((10, 10, 890, 220), 40, fill=AMARELO + (255,), outline=PRETO, width=10)
ds.text((450, 112), "R$ 31 MILHÕES", font=F(120), fill=PRETO, anchor="mm")
selo = selo.rotate(6, resample=Image.BICUBIC, expand=True); fr = fr.convert("RGBA"); fr.alpha_composite(selo, (110, 700)); fr = fr.convert("RGB")
out = os.path.join(AQUI, "capa_youtube.jpg"); fr.resize((1280, 720), Image.LANCZOS).save(out, quality=90)
print(out, os.path.getsize(out) // 1024, "KB")
