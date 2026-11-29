import sys,glob,os
from PIL import Image,ImageDraw
pasta,saida=sys.argv[1],sys.argv[2]; larg=int(sys.argv[3]) if len(sys.argv)>3 else 200
cens=sorted(d for d in os.listdir(pasta) if os.path.isdir(f"{pasta}/{d}"))
cols=[(a,h) for a in("frente","direita","esquerda") for h in("dia","noite")]
H=int(larg*16/9); F=Image.new("RGB",(larg*6+70,(H+22)*len(cens)+10),"white"); d=ImageDraw.Draw(F)
for i,c in enumerate(cens):
    for j,(a,h) in enumerate(cols):
        hh=h
        if h=="dia" and not glob.glob(f"{pasta}/{c}/{c}_{a}_dia.*"): hh="entardecer"   # cenarios sem dia (cidade_noite)
        p=f"{pasta}/{c}/{c}_{a}_{hh}.png"
        if not os.path.exists(p): p=p[:-4]+".jpg"
        if os.path.exists(p): F.paste(Image.open(p).convert("RGB").resize((larg,H)),(10+j*(larg+10),20+i*(H+22)))
        d.text((10+j*(larg+10),5+i*(H+22)),f"{c} {a} {hh}",fill="black")
F.save(saida,quality=88)
