import os,sys,json,base64,urllib.request,urllib.error
MODEL="gemini-2.5-flash-image"
BASE=("Use the attached reference image as the exact character: same round white head with thick black outline, same simple dot eyes, "
 "same dark hair cap, same green outfit with yellow buttons, simple flat 2D cartoon style. Close-up of the character's head and shoulders filling the frame, "
 "centered, large readable face. Leave the top 20% of the frame as empty plain background. NO text, NO letters, NO numbers, NO logos, no phone, no UI.")
P={"p1":BASE+" Expression: neutral, tired, bored, half-lidded eyes, flat mouth, slouched. Background: cold saturated blue (deep blue to cyan), subtle cold glow behind the head, plain dim empty room.",
   "p2":BASE+" Expression: shocked and euphoric, eyes wide open, mouth wide open smiling, hands on cheeks, excited. Background: hot saturated orange and gold, bright warm glow behind the head, flying golden coins and green banknotes bursting around (no digits on them)."}
def gen(k):
    ref=base64.b64encode(open("ref_neutro.png" if k=="p1" else "ref_chocado.png","rb").read()).decode()
    body={"contents":[{"parts":[{"text":P[k]},{"inline_data":{"mime_type":"image/png","data":ref}}]}],"generationConfig":{"responseModalities":["IMAGE"],"imageConfig":{"aspectRatio":"3:4"}}}
    r=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",json.dumps(body).encode(),{"Content-Type":"application/json","x-goog-api-key":os.environ["GEMINI_API_KEY"]})
    try: d=json.load(urllib.request.urlopen(r,timeout=120))
    except urllib.error.HTTPError as e: print("ERRO",e.code,e.read()[:400].decode()); sys.exit(1)
    for p in d["candidates"][0]["content"]["parts"]:
        if "inlineData" in p: open(f"ia_{k}.png","wb").write(base64.b64decode(p["inlineData"]["data"])); print("ok",k); return
    print("sem imagem",json.dumps(d)[:300])
for k in sys.argv[1:]: gen(k)
