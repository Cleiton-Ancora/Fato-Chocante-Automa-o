import re,json,sys,subprocess
def get(u):
    return subprocess.run(["curl","-sL","-m","30","-A","Mozilla/5.0","-H","Accept-Language: pt-BR",u],capture_output=True,text=True).stdout
for h in sys.argv[1:]:
  for tab in ("shorts","videos"):
    t=get(f"https://www.youtube.com/@{h}/{tab}")
    m=re.search(r'ytInitialData\s*=\s*(\{.*?\});</script>',t,re.S)
    if not m: print(h,tab,"sem data");continue
    d=json.loads(m.group(1))
    out=[]
    def walk(o):
        if isinstance(o,dict):
            if "videoId" in o and ("title" in o or "headline" in o):
                out.append(o)
            if "onTap" in o and "overlayMetadata" in o:
                try:
                    vid=o["onTap"]["innertubeCommand"]["reelWatchEndpoint"]["videoId"]
                    out.append({"videoId":vid,"t":o["overlayMetadata"]["primaryText"]["content"],"v":o["overlayMetadata"].get("secondaryText",{}).get("content")})
                except Exception: pass
            for v in o.values(): walk(v)
        elif isinstance(o,list):
            for v in o: walk(v)
    walk(d)
    seen=set();print("==",h,tab,len(out))
    for o in out:
        if o["videoId"] in seen: continue
        seen.add(o["videoId"])
        ti=o.get("t") or (o.get("title",{}).get("runs",[{}])[0].get("text") if isinstance(o.get("title"),dict) else "")
        v=o.get("v") or (o.get("viewCountText",{}).get("simpleText") if isinstance(o.get("viewCountText"),dict) else "")
        print(o["videoId"],"|",ti,"|",v,"|",(o.get("publishedTimeText",{}) or {}).get("simpleText",""))
