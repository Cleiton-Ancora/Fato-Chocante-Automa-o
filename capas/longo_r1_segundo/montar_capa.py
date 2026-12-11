"""Monta a capa 1280x720 a partir de gpt_p1.jpg e gpt_p2.jpg (texto/layout por codigo)."""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","motor"))
import capa_ctr as C
C.FONTES.insert(1,"/usr/share/fonts/opentype/inter/InterDisplay-Black.otf")  # fallback quando Anton nao existe
from PIL import Image,ImageDraw,ImageEnhance
AQ=os.path.dirname(os.path.abspath(__file__)); W,H=1280,720; lw=W//2
out=Image.new("RGB",(W,H))
for i,f in enumerate(("gpt_p1.jpg","gpt_p2.jpg")):
    im=Image.open(os.path.join(AQ,f)).convert("RGB"); s=lw/im.width; im=im.resize((lw,int(im.height*s)),Image.LANCZOS)
    out.paste(im.crop((0,0,lw,H)),(i*lw,0))
d=ImageDraw.Draw(out); d.rectangle((lw-4,0,lw+4,H),fill=C.PRETO)
C._texto(d,(lw//2,10),"R$ 1",150,C.BRANCO); C._texto(d,(lw+lw//2,10),"R$ 31 MI",150,C.AMARELO)
out=ImageEnhance.Contrast(ImageEnhance.Color(out).enhance(1.1)).enhance(1.05)
out.save(os.path.join(AQ,"capa_youtube.jpg"),quality=92); out.resize((320,180),Image.LANCZOS).save(os.path.join(AQ,"capa_miniatura_320x180.png"))
